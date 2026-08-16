"""
Churn Model Training & Explainability Module.

Trains Logistic Regression, Random Forest, and Gradient Boosting classifiers.
Applies strict 80/20 stratified split and fits preprocessing pipelines ONLY on train data.
Extracts model explainability (odds ratios for Logistic Regression, feature importances for tree models).
Selects the best model based on ROC-AUC (target > 0.85) and serializes artifacts to models/.
"""

import os
from datetime import datetime
from typing import Dict, Any, Tuple
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from ml.utils import get_project_root, set_seed, save_json, DEFAULT_RISK_THRESHOLDS
from ml.preprocessing import FeatureEngineer, build_preprocessing_pipeline
from ml.evaluate import evaluate_churn_models

def train_churn_models(
    data_path: str = "data/customers.csv",
    models_dir: str = "models",
    reports_dir: str = "reports",
    seed: int = 42
) -> Tuple[Dict[str, Any], str, Dict[str, Any]]:
    """
    Train, evaluate, and save churn classification models.
    """
    set_seed(seed)
    root_dir = get_project_root()
    abs_data_path = os.path.join(root_dir, data_path)
    abs_models_dir = os.path.join(root_dir, models_dir)
    os.makedirs(abs_models_dir, exist_ok=True)

    print("\n" + "=" * 60)
    print("CHURN MODEL TRAINING & EXPLAINABILITY")
    print("=" * 60)
    print(f"Loading customer dataset from '{abs_data_path}'...")
    df = pd.read_csv(abs_data_path)

    target_col = "churned"
    X = df.drop(columns=[target_col, "customer_id"])
    y = df[target_col]

    # Stratified Train/Test split (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=seed, stratify=y
    )

    print(f"Train Set: {len(X_train):,} samples (Churn: {y_train.mean():.2%})")
    print(f"Test Set:  {len(X_test):,} samples (Churn: {y_test.mean():.2%})")

    # Feature definitions
    base_numeric = [
        "tenure_months", "monthly_charges", "total_spend",
        "support_tickets_raised", "discount_applied_pct",
        "usage_frequency", "last_transaction_days_ago", "price_change_pct"
    ]
    engineered_numeric = ["spend_per_month", "support_ticket_rate", "inactivity_ratio"]
    numeric_features = base_numeric + engineered_numeric
    categorical_features = ["contract_type"]

    # Preprocessing Pipeline
    preprocessor = build_preprocessing_pipeline(
        numeric_features=numeric_features,
        categorical_features=categorical_features
    )

    # Instantiate Models
    logistic_clf = LogisticRegression(
        max_iter=1000, random_state=seed, class_weight="balanced", C=1.0
    )
    rf_clf = RandomForestClassifier(
        n_estimators=300, max_depth=10, min_samples_split=8,
        random_state=seed, class_weight="balanced", n_jobs=-1
    )
    gb_clf = GradientBoostingClassifier(
        n_estimators=200, max_depth=5, learning_rate=0.05,
        subsample=0.8, random_state=seed
    )

    models_to_train = {
        "Logistic Regression": logistic_clf,
        "Random Forest": rf_clf,
        "Gradient Boosting": gb_clf
    }

    trained_pipelines = {}
    saved_model_paths = {}

    for name, clf in models_to_train.items():
        print(f"\nFitting full pipeline for {name}...")
        pipeline = Pipeline([
            ("feature_engineer", FeatureEngineer()),
            ("preprocessor", preprocessor),
            ("classifier", clf)
        ])

        # Fit ONLY on training data
        pipeline.fit(X_train, y_train)
        trained_pipelines[name] = pipeline

        # Save individual model pipeline
        filename = f"{name.lower().replace(' ', '_')}_churn_model.joblib"
        filepath = os.path.join(abs_models_dir, filename)
        joblib.dump(pipeline, filepath)
        saved_model_paths[name] = filepath
        print(f"Saved: {filepath}")

    # Evaluate models on test set
    eval_metrics = evaluate_churn_models(
        models_dict=trained_pipelines,
        X_test=X_test,
        y_test=y_test,
        output_dir=reports_dir
    )

    # Feature Importance & Explainability extraction
    # Get feature names after OneHotEncoding
    fe_transformer = FeatureEngineer()
    X_train_fe = fe_transformer.fit_transform(X_train)

    # Extract OneHotEncoder feature names
    cat_encoder = trained_pipelines["Logistic Regression"].named_steps["preprocessor"].named_transformers_["categorical"].named_steps["encoder"]
    cat_feature_names = cat_encoder.get_feature_names_out(categorical_features).tolist()
    all_transformed_feature_names = numeric_features + cat_feature_names

    explainability = {}

    # Logistic Regression Coefficients & Odds Ratios
    log_coefs = trained_pipelines["Logistic Regression"].named_steps["classifier"].coef_[0]
    log_odds = np.exp(log_coefs)
    log_df = pd.DataFrame({
        "feature": all_transformed_feature_names,
        "coefficient": log_coefs,
        "odds_ratio": log_odds,
        "abs_importance": np.abs(log_coefs)
    }).sort_values("abs_importance", ascending=False)
    explainability["logistic_regression"] = log_df.to_dict(orient="records")

    # Random Forest Importance
    rf_importances = trained_pipelines["Random Forest"].named_steps["classifier"].feature_importances_
    rf_df = pd.DataFrame({
        "feature": all_transformed_feature_names,
        "importance": rf_importances
    }).sort_values("importance", ascending=False)
    explainability["random_forest"] = rf_df.to_dict(orient="records")

    # Gradient Boosting Importance
    gb_importances = trained_pipelines["Gradient Boosting"].named_steps["classifier"].feature_importances_
    gb_df = pd.DataFrame({
        "feature": all_transformed_feature_names,
        "importance": gb_importances
    }).sort_values("importance", ascending=False)
    explainability["gradient_boosting"] = gb_df.to_dict(orient="records")

    # Save feature importance output to JSON
    fi_path = os.path.join(root_dir, reports_dir, "feature_importance.json")
    save_json(explainability, fi_path)
    print(f"Saved feature importance & explainability metrics to '{fi_path}'")

    # Best Model Selection based primarily on ROC-AUC
    best_model_name = max(eval_metrics, key=lambda k: eval_metrics[k]["roc_auc"])
    best_pipeline = trained_pipelines[best_model_name]
    best_auc = eval_metrics[best_model_name]["roc_auc"]

    print("\n" + "=" * 60)
    print("BEST MODEL SELECTION")
    print("=" * 60)
    print(f"Selected Model: {best_model_name}")
    print(f"Test ROC-AUC:   {best_auc:.4f}")

    if best_auc < 0.85:
        print(f"[WARNING] Best model ROC-AUC ({best_auc:.4f}) is below target threshold of 0.85!")
    else:
        print(f"[SUCCESS] Target ROC-AUC achieved! ({best_auc:.4f} > 0.85)")

    best_model_path = os.path.join(abs_models_dir, "churn_model.joblib")
    joblib.dump(best_pipeline, best_model_path)
    print(f"Saved best churn pipeline to '{best_model_path}'")

    # Save model metadata JSON
    metadata = {
        "training_timestamp": datetime.now().isoformat(),
        "best_model_name": best_model_name,
        "best_roc_auc": best_auc,
        "feature_list": {
            "base_numeric": base_numeric,
            "engineered_numeric": engineered_numeric,
            "categorical": categorical_features
        },
        "metrics_summary": eval_metrics,
        "risk_thresholds": DEFAULT_RISK_THRESHOLDS
    }
    metadata_path = os.path.join(abs_models_dir, "model_metadata.json")
    save_json(metadata, metadata_path)
    print(f"Saved model metadata to '{metadata_path}'")

    return trained_pipelines, best_model_name, eval_metrics

if __name__ == "__main__":
    train_churn_models()
