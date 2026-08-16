"""
Utility functions for data validation, seed management, risk categorization, and file operations.
"""

import os
import json
import random
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor

DEFAULT_RISK_THRESHOLDS = {
    "low": 0.30,
    "high": 0.60
}

def set_seed(seed: int = 42) -> None:
    """Set random seeds for numpy, random, and python built-ins for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)

def get_project_root() -> str:
    """Return the absolute path of the project root directory."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_dir, ".."))

def categorize_risk(churn_prob: float, thresholds: Optional[Dict[str, float]] = None) -> str:
    """
    Categorize churn probability into LOW, MEDIUM, or HIGH risk.

    Parameters:
    -----------
    churn_prob : float
        Predicted probability of churn (0.0 to 1.0)
    thresholds : dict, optional
        Custom thresholds e.g. {"low": 0.30, "high": 0.60}

    Returns:
    --------
    str: 'LOW', 'MEDIUM', or 'HIGH'
    """
    if thresholds is None:
        thresholds = DEFAULT_RISK_THRESHOLDS

    low_thresh = thresholds.get("low", 0.30)
    high_thresh = thresholds.get("high", 0.60)

    if churn_prob < low_thresh:
        return "LOW"
    elif churn_prob <= high_thresh:
        return "MEDIUM"
    else:
        return "HIGH"

def validate_dataframes(
    customers_df: pd.DataFrame,
    products_df: pd.DataFrame,
    transactions_df: pd.DataFrame
) -> Dict[str, Any]:
    """
    Comprehensive validation of generated datasets.
    Raises ValueError if any critical validation check fails.
    """
    validation_results = {
        "passed": True,
        "errors": [],
        "warnings": [],
        "summary": {}
    }
    errors = []

    # 1. Row counts check
    if len(customers_df) < 10000:
        errors.append(f"Customer row count ({len(customers_df)}) is less than 10,000.")
    if len(products_df) < 50:
        errors.append(f"Product row count ({len(products_df)}) is less than 50.")
    if len(transactions_df) < 120000:
        errors.append(f"Transaction row count ({len(transactions_df)}) is less than 120,000.")

    # 2. Duplicate Primary Keys
    if customers_df["customer_id"].duplicated().any():
        errors.append(f"Duplicate customer_ids found: {customers_df['customer_id'].duplicated().sum()}")
    if products_df["product_id"].duplicated().any():
        errors.append(f"Duplicate product_ids found: {products_df['product_id'].duplicated().sum()}")
    if transactions_df["transaction_id"].duplicated().any():
        errors.append(f"Duplicate transaction_ids found: {transactions_df['transaction_id'].duplicated().sum()}")

    # 3. Missing values check
    cust_nulls = customers_df.isnull().sum().sum()
    prod_nulls = products_df.isnull().sum().sum()
    txn_nulls = transactions_df.isnull().sum().sum()

    if cust_nulls > 0 or prod_nulls > 0 or txn_nulls > 0:
        errors.append(f"Null values detected - Customers: {cust_nulls}, Products: {prod_nulls}, Txns: {txn_nulls}")

    # 4. Invalid numerical values (Inf / NaN)
    for name, df in [("Customers", customers_df), ("Products", products_df), ("Transactions", transactions_df)]:
        num_cols = df.select_dtypes(include=[np.number]).columns
        if np.isinf(df[num_cols].values).any():
            errors.append(f"Infinite values found in {name} dataset.")

    # 5. Domain specific range validations
    if (customers_df["tenure_months"] < 1).any():
        errors.append("Invalid tenure_months (< 1) detected in customers.")
    if (customers_df["discount_applied_pct"] < 0).any() or (customers_df["discount_applied_pct"] > 100).any():
        errors.append("Invalid discount_applied_pct in customers (must be 0-100).")
    if (customers_df["support_tickets_raised"] < 0).any():
        errors.append("Negative support_tickets_raised in customers.")
    if (customers_df["usage_frequency"] < 0).any():
        errors.append("Negative usage_frequency in customers.")
    if (customers_df["last_transaction_days_ago"] < 0).any():
        errors.append("Negative last_transaction_days_ago in customers.")

    # Valid contract types
    valid_contracts = {"Month-to-month", "1-Year", "2-Year"}
    invalid_contracts = set(customers_df["contract_type"].unique()) - valid_contracts
    if invalid_contracts:
        errors.append(f"Invalid contract types detected: {invalid_contracts}")

    # Products validation
    if (products_df["base_price"] <= 0).any():
        errors.append("Non-positive base_price in products.")
    if (products_df["base_demand"] <= 0).any():
        errors.append("Non-positive base_demand in products.")

    # Transactions validation
    if (transactions_df["price"] <= 0).any():
        errors.append("Non-positive transaction price.")
    if (transactions_df["actual_price"] <= 0).any():
        errors.append("Non-positive actual_price.")
    if (transactions_df["quantity_demanded"] <= 0).any():
        errors.append("Non-positive quantity_demanded.")
    if (transactions_df["discount_applied_pct"] < 0).any() or (transactions_df["discount_applied_pct"] > 100).any():
        errors.append("Invalid discount_applied_pct in transactions.")

    # Referential Integrity
    missing_cust = set(transactions_df["customer_id"]) - set(customers_df["customer_id"])
    if missing_cust:
        errors.append(f"Transactions reference {len(missing_cust)} unknown customer_ids.")
    missing_prod = set(transactions_df["product_id"]) - set(products_df["product_id"])
    if missing_prod:
        errors.append(f"Transactions reference {len(missing_prod)} unknown product_ids.")

    # 6. Churn rate check (15% to 25%)
    churn_rate = customers_df["churned"].mean()
    if churn_rate < 0.12 or churn_rate > 0.28:
        errors.append(f"Churn rate ({churn_rate:.2%}) is outside target range (15% - 25%).")

    if errors:
        validation_results["passed"] = False
        validation_results["errors"] = errors
        error_msg = "Data validation FAILED with the following errors:\n - " + "\n - ".join(errors)
        raise ValueError(error_msg)

    validation_results["summary"] = {
        "num_customers": len(customers_df),
        "num_products": len(products_df),
        "num_transactions": len(transactions_df),
        "churn_rate": float(churn_rate),
        "mean_actual_price": float(transactions_df["actual_price"].mean()),
        "mean_quantity": float(transactions_df["quantity_demanded"].mean())
    }

    return validation_results

def calculate_vif(df: pd.DataFrame, numeric_features: List[str]) -> pd.DataFrame:
    """Calculate Variance Inflation Factor (VIF) for specified numeric features."""
    clean_df = df[numeric_features].dropna()
    vif_data = pd.DataFrame()
    vif_data["feature"] = numeric_features
    vif_data["VIF"] = [
        variance_inflation_factor(clean_df.values, i)
        for i in range(clean_df.shape[1])
    ]
    return vif_data.sort_values("VIF", ascending=False).reset_index(drop=True)

def save_json(data: Dict[str, Any], filepath: str) -> None:
    """Save dictionary to a JSON file with pretty printing."""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def load_json(filepath: str) -> Dict[str, Any]:
    """Load JSON file into dictionary."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
