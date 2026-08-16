"""
Unified Entrypoint: Customer Churn & Price Elasticity ML Pipeline.

Executes end-to-end data generation, validation, EDA, preprocessing, model training,
evaluation, elasticity estimation, simulation verification, and artifact creation.

Usage:
    python run_ml_pipeline.py
"""

import os
import sys
import joblib
import pandas as pd

from ml.utils import set_seed, get_project_root, load_json
from ml.data_generator import run_data_generation
from ml.eda import run_eda
from ml.train_churn import train_churn_models
from ml.train_elasticity import train_elasticity_model
from ml.simulation import PricingSimulator

def main():
    print("=" * 60)
    print("CUSTOMER CHURN & PRICE ELASTICITY ML PIPELINE")
    print("=" * 60)

    set_seed(42)
    root_dir = get_project_root()

    try:
        # 1. Data Generation & Validation
        print("\n--- STAGE 1 & 2: DATA GENERATION & VALIDATION ---")
        customers, products, transactions = run_data_generation(seed=42)

        # 2. EDA
        print("\n--- STAGE 3: EXPLORATORY DATA ANALYSIS ---")
        eda_summary = run_eda()

        # 3. Churn Model Training & Evaluation
        print("\n--- STAGE 4, 5 & 6: CHURN MODEL TRAINING & EVALUATION ---")
        trained_churn_pipelines, best_churn_model_name, churn_eval_metrics = train_churn_models(seed=42)

        # 4. Price Elasticity Model Training & Validation
        print("\n--- STAGE 7 & 8: PRICE ELASTICITY MODEL TRAINING & VALIDATION ---")
        elasticity_df, elasticity_val_metrics = train_elasticity_model()

        # 5. Pricing & Churn Simulator Verification
        print("\n--- STAGE 9: PRICING SIMULATOR VERIFICATION ---")
        simulator = PricingSimulator()
        sim_sample_1 = simulator.simulate_joint_pricing_and_churn("PROD_001", 10.0)
        sim_sample_2 = simulator.simulate_joint_pricing_and_churn("PROD_002", -5.0)
        sim_sample_3 = simulator.simulate_joint_pricing_and_churn("PROD_003", 0.0)
        print("Simulator Smoke Test Passed successfully!")

        # 6. Artifact Verification
        print("\n--- STAGE 10: ARTIFACT VERIFICATION ---")
        required_artifacts = [
            "models/churn_model.joblib",
            "models/logistic_churn_model.joblib",
            "models/random_forest_churn_model.joblib",
            "models/gradient_boosting_churn_model.joblib",
            "models/elasticity_model.joblib",
            "models/model_metadata.json",
            "reports/model_metrics.json",
            "reports/feature_importance.json",
            "reports/elasticity_validation.json"
        ]

        artifacts_status = {}
        for rel_path in required_artifacts:
            abs_path = os.path.join(root_dir, rel_path)
            exists = os.path.exists(abs_path)
            artifacts_status[rel_path] = exists
            status_str = "[OK]" if exists else "[X]"
            print(f"  {status_str} {rel_path}")
            if not exists:
                raise FileNotFoundError(f"Required pipeline artifact missing: {abs_path}")

        # Verification of model loading and predict_proba on 5 sample customers
        best_churn_path = os.path.join(root_dir, "models/churn_model.joblib")
        loaded_model = joblib.load(best_churn_path)

        sample_customers = customers.head(5).drop(columns=["customer_id", "churned"])
        sample_probs = loaded_model.predict_proba(sample_customers)[:, 1]
        print(f"\nModel Load & Prediction Smoke Test (5 sample customers):")
        for i, prob in enumerate(sample_probs, 1):
            print(f"  Sample Customer #{i}: Predicted Churn Prob = {prob:.4f}")

        best_metrics = churn_eval_metrics[best_churn_model_name]

        print("\n" + "=" * 60)
        print("CUSTOMER CHURN & PRICE ELASTICITY ML PIPELINE REPORT")
        print("=" * 60)
        print("Data:")
        print(f"  Customers:     {len(customers):,}")
        print(f"  Products:      {len(products):,}")
        print(f"  Transactions:  {len(transactions):,}")

        print("\nChurn:")
        print(f"  Churn rate:    {customers['churned'].mean():.2%}")

        print("\nBest Churn Model:")
        print(f"  Model Type:    {best_churn_model_name}")
        print(f"  ROC-AUC:       {best_metrics['roc_auc']:.4f}")
        print(f"  Precision:     {best_metrics['precision']:.4f}")
        print(f"  Recall:        {best_metrics['recall']:.4f}")
        print(f"  F1 Score:      {best_metrics['f1_score']:.4f}")

        print("\nElasticity:")
        print(f"  Mean absolute estimation error (MAE): {elasticity_val_metrics['mae']:.4f}")
        print(f"  RMSE:                                {elasticity_val_metrics['rmse']:.4f}")
        print(f"  Pearson Correlation (r):             {elasticity_val_metrics['pearson_correlation']:.4f}")

        print("\nArtifacts:")
        for path, exists in artifacts_status.items():
            print(f"  [OK] {path}")

        print("\nStatus:")
        print("SUCCESS")
        print("=" * 60)

    except Exception as e:
        print(f"\n[PIPELINE FAILURE]: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
