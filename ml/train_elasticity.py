"""
Price Elasticity Modeling & Validation Module.

Fits log-log OLS models via statsmodels to estimate product-level price elasticities:
    log(quantity_demanded) ~ log(actual_price)

Categorizes products into Elastic (|E| > 1.05), Inelastic (|E| < 0.95), or Unit Elastic (0.95 <= |E| <= 1.05).
Validates estimated elasticities against hidden true_elasticity (MAE, RMSE, Pearson r).
Exports model artifacts to models/elasticity_model.joblib and validation plot to reports/figures/.
"""

import os
from typing import Dict, Any, Tuple
import joblib
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from ml.utils import get_project_root, save_json

def categorize_elasticity(elasticity_val: float, tol: float = 0.05) -> str:
    """Categorize elasticity coefficient into Elastic, Unit Elastic, or Inelastic."""
    abs_e = abs(elasticity_val)
    if abs_e > (1.0 + tol):
        return "Elastic"
    elif abs_e < (1.0 - tol):
        return "Inelastic"
    else:
        return "Unit Elastic"

def train_elasticity_model(
    transactions_path: str = "data/transactions.csv",
    products_path: str = "data/products.csv",
    models_dir: str = "models",
    reports_dir: str = "reports"
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Fit log-log OLS elasticity models per product and validate against hidden true elasticity.
    """
    root_dir = get_project_root()
    abs_txn_path = os.path.join(root_dir, transactions_path)
    abs_prod_path = os.path.join(root_dir, products_path)
    abs_models_dir = os.path.join(root_dir, models_dir)
    figures_dir = os.path.join(root_dir, reports_dir, "figures")
    os.makedirs(abs_models_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    print("\n" + "=" * 60)
    print("PRICE ELASTICITY MODEL TRAINING & VALIDATION")
    print("=" * 60)
    print(f"Loading transaction dataset from '{abs_txn_path}'...")
    transactions = pd.read_csv(abs_txn_path)
    products = pd.read_csv(abs_prod_path)

    # Compute log variables
    transactions["log_quantity"] = np.log(transactions["quantity_demanded"])
    transactions["log_price"] = np.log(transactions["actual_price"])

    results_list = []
    product_models = {}

    product_ids = sorted(products["product_id"].unique())

    for pid in product_ids:
        df_p = transactions[transactions["product_id"] == pid].copy()

        # Log-log OLS model: log_quantity ~ log_price
        ols_model = smf.ols("log_quantity ~ log_price", data=df_p).fit()
        product_models[pid] = ols_model

        est_elasticity = ols_model.params["log_price"]
        std_err = ols_model.bse["log_price"]
        p_val = ols_model.pvalues["log_price"]
        ci_lower, ci_upper = ols_model.conf_int().loc["log_price"]

        category = categorize_elasticity(est_elasticity)

        results_list.append({
            "product_id": pid,
            "estimated_elasticity": float(round(est_elasticity, 4)),
            "std_error": float(round(std_err, 4)),
            "p_value": float(round(p_val, 6)),
            "conf_int_lower": float(round(ci_lower, 4)),
            "conf_int_upper": float(round(ci_upper, 4)),
            "elasticity_category": category
        })

    results_df = pd.DataFrame(results_list)

    # Merge with product catalog to retrieve ground truth for validation ONLY
    val_df = pd.merge(results_df, products[["product_id", "product_category", "base_price", "true_elasticity"]], on="product_id")

    # Compute validation statistics
    mae = np.mean(np.abs(val_df["true_elasticity"] - val_df["estimated_elasticity"]))
    rmse = np.sqrt(np.mean((val_df["true_elasticity"] - val_df["estimated_elasticity"]) ** 2))
    corr = np.corrcoef(val_df["true_elasticity"], val_df["estimated_elasticity"])[0, 1]

    val_metrics = {
        "mae": float(round(mae, 4)),
        "rmse": float(round(rmse, 4)),
        "pearson_correlation": float(round(corr, 4)),
        "num_products_modeled": len(val_df)
    }

    print("\nElasticity Model Performance Metrics (vs Hidden True Elasticity):")
    print(f"  Mean Absolute Error (MAE):     {mae:.4f}")
    print(f"  Root Mean Squared Error (RMSE): {rmse:.4f}")
    print(f"  Pearson Correlation (r):       {corr:.4f}")

    print("\nElasticity Categories Summary:")
    print(val_df["elasticity_category"].value_counts().to_string())

    # Generate Elasticity Validation Plot
    plt.figure(figsize=(8, 6))
    sns.scatterplot(
        data=val_df,
        x="true_elasticity",
        y="estimated_elasticity",
        hue="product_category",
        s=80,
        alpha=0.85
    )
    # 45-degree line y = x
    min_val = min(val_df["true_elasticity"].min(), val_df["estimated_elasticity"].min()) - 0.2
    max_val = max(val_df["true_elasticity"].max(), val_df["estimated_elasticity"].max()) + 0.2
    plt.plot([min_val, max_val], [min_val, max_val], "k--", label="Ideal Estimation (y = x)")

    plt.title(f"Price Elasticity Estimation vs True Elasticity (r = {corr:.4f})")
    plt.xlabel("True Elasticity (Hidden Ground Truth)")
    plt.ylabel("Estimated Elasticity (Statsmodels OLS)")
    plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "elasticity_validation.png"), dpi=300)
    plt.close()

    # Package artifact to save (dictionary of estimated elasticity lookup table + OLS models)
    elasticity_artifact = {
        "estimates": val_df.drop(columns=["true_elasticity"]).to_dict(orient="records"),
        "estimates_df": val_df.drop(columns=["true_elasticity"]),
        "validation_metrics": val_metrics,
        "product_models": product_models
    }

    model_save_path = os.path.join(abs_models_dir, "elasticity_model.joblib")
    joblib.dump(elasticity_artifact, model_save_path)
    print(f"\nSaved elasticity model artifact to '{model_save_path}'")

    # Save validation metrics JSON
    val_json_path = os.path.join(root_dir, reports_dir, "elasticity_validation.json")
    save_json(val_metrics, val_json_path)

    return val_df, val_metrics

if __name__ == "__main__":
    train_elasticity_model()
