"""
Exploratory Data Analysis (EDA) Module.

Generates summary statistics and exports high-resolution visual plots to reports/figures/.
"""

import os
from typing import Tuple, Dict, Any
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns

from ml.utils import get_project_root, calculate_vif

# Set consistent plotting style
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 14,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.titlesize": 16
})

def run_eda(
    reports_dir: str = "reports/figures",
    data_dir: str = "data"
) -> Dict[str, Any]:
    """
    Run Exploratory Data Analysis on generated CSV datasets.

    Saves 10 PNG charts to reports/figures/ and prints summary statistics.
    """
    root_dir = get_project_root()
    figures_path = os.path.join(root_dir, reports_dir)
    os.makedirs(figures_path, exist_ok=True)

    cust_path = os.path.join(root_dir, data_dir, "customers.csv")
    prod_path = os.path.join(root_dir, data_dir, "products.csv")
    txn_path = os.path.join(root_dir, data_dir, "transactions.csv")

    customers = pd.read_csv(cust_path)
    products = pd.read_csv(prod_path)
    transactions = pd.read_csv(txn_path)

    print("\n" + "=" * 60)
    print("EXPLORATORY DATA ANALYSIS (EDA)")
    print("=" * 60)
    print(f"Dataset Shapes:")
    print(f"  Customers:    {customers.shape[0]:,} rows, {customers.shape[1]} columns")
    print(f"  Products:     {products.shape[0]:,} rows, {products.shape[1]} columns")
    print(f"  Transactions: {transactions.shape[0]:,} rows, {transactions.shape[1]} columns")

    churn_rate = customers["churned"].mean()
    print(f"\nOverall Customer Churn Rate: {churn_rate:.2%}")

    stats_summary = {
        "churn_rate": float(churn_rate),
        "mean_tenure": float(customers["tenure_months"].mean()),
        "mean_monthly_charges": float(customers["monthly_charges"].mean()),
        "mean_support_tickets": float(customers["support_tickets_raised"].mean()),
        "elasticity_mean": float(products["true_elasticity"].mean())
    }

    # 1. Churn Distribution
    plt.figure(figsize=(7, 5))
    ax = sns.countplot(data=customers, x="churned", hue="churned", palette=["#2ecc71", "#e74c3c"], legend=False)
    plt.title("Customer Churn Distribution")
    plt.xlabel("Churn Status (0 = Retained, 1 = Churned)")
    plt.ylabel("Customer Count")
    for p in ax.patches:
        height = p.get_height()
        ax.annotate(f"{height:,} ({height/len(customers):.1%})",
                    (p.get_x() + p.get_width() / 2., height / 2),
                    ha="center", va="center", color="white", fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "churn_distribution.png"), dpi=300)
    plt.close()

    # 2. Contract Type Distribution & Churn Rate
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.countplot(data=customers, x="contract_type", hue="contract_type", ax=axes[0], palette="Blues_d", legend=False)
    axes[0].set_title("Customer Count by Contract Type")
    axes[0].set_xlabel("Contract Type")
    axes[0].set_ylabel("Customer Count")

    contract_churn = customers.groupby("contract_type")["churned"].mean().reset_index()
    sns.barplot(data=contract_churn, x="contract_type", y="churned", hue="contract_type", ax=axes[1], palette="Reds_d", legend=False)
    axes[1].set_title("Churn Rate by Contract Type")
    axes[1].set_xlabel("Contract Type")
    axes[1].set_ylabel("Average Churn Rate")
    for p in axes[1].patches:
        height = p.get_height()
        axes[1].annotate(f"{height:.1%}", (p.get_x() + p.get_width() / 2., height + 0.01),
                         ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "contract_churn.png"), dpi=300)
    plt.close()

    # 3. Tenure Distribution by Churn
    plt.figure(figsize=(9, 5))
    sns.histplot(data=customers, x="tenure_months", hue="churned", kde=True, element="step",
                 palette=["#2ecc71", "#e74c3c"], common_norm=False)
    plt.title("Tenure Distribution by Churn Status")
    plt.xlabel("Tenure (Months)")
    plt.ylabel("Customer Count")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "tenure_distribution.png"), dpi=300)
    plt.close()

    # 4. Monthly Charges Distribution
    plt.figure(figsize=(9, 5))
    sns.kdeplot(data=customers, x="monthly_charges", hue="churned", fill=True,
                palette=["#2ecc71", "#e74c3c"], common_norm=False)
    plt.title("Monthly Charges Density by Churn Status")
    plt.xlabel("Monthly Charges ($)")
    plt.ylabel("Density")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "monthly_charges_distribution.png"), dpi=300)
    plt.close()

    # 5. Support Tickets vs Churn
    plt.figure(figsize=(8, 5))
    ticket_churn = customers.groupby("support_tickets_raised")["churned"].agg(["mean", "count"]).reset_index()
    sns.barplot(data=ticket_churn, x="support_tickets_raised", y="mean", hue="support_tickets_raised", palette="YlOrRd", legend=False)
    plt.title("Churn Rate by Support Tickets Raised")
    plt.xlabel("Support Tickets Raised")
    plt.ylabel("Average Churn Rate")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "support_tickets_vs_churn.png"), dpi=300)
    plt.close()

    # 6. Usage Frequency vs Churn
    plt.figure(figsize=(8, 5))
    sns.boxplot(data=customers, x="churned", y="usage_frequency", hue="churned", palette=["#2ecc71", "#e74c3c"], legend=False)
    plt.title("Usage Frequency by Churn Status")
    plt.xlabel("Churn Status (0 = Retained, 1 = Churned)")
    plt.ylabel("Monthly Usage Frequency")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "usage_vs_churn.png"), dpi=300)
    plt.close()

    # 7. Price Change % vs Churn
    plt.figure(figsize=(9, 5))
    sns.boxplot(data=customers, x="churned", y="price_change_pct", hue="churned", palette=["#2ecc71", "#e74c3c"], legend=False)
    plt.title("Price Change % Distribution by Churn Status")
    plt.xlabel("Churn Status (0 = Retained, 1 = Churned)")
    plt.ylabel("Price Change Percentage (%)")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "price_change_vs_churn.png"), dpi=300)
    plt.close()

    # 8. Price vs Quantity Demand Scatter
    plt.figure(figsize=(9, 6))
    sample_txn = transactions.sample(n=min(5000, len(transactions)), random_state=42)
    sns.scatterplot(data=sample_txn, x="actual_price", y="quantity_demanded",
                    alpha=0.4, hue="product_id", legend=False, palette="viridis")
    plt.title("Price vs Quantity Demanded (Sample of 5,000 Transactions)")
    plt.xlabel("Actual Price ($)")
    plt.ylabel("Quantity Demanded")
    plt.yscale("log")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "price_vs_quantity.png"), dpi=300)
    plt.close()

    # 9. Correlation Heatmap
    plt.figure(figsize=(10, 8))
    numeric_cols = customers.select_dtypes(include=[np.number]).columns
    corr = customers[numeric_cols].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True, linewidths=0.5)
    plt.title("Customer Feature Correlation Matrix")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "correlation_heatmap.png"), dpi=300)
    plt.close()

    # 10. True Elasticity Distribution
    plt.figure(figsize=(8, 5))
    sns.histplot(data=products, x="true_elasticity", bins=15, kde=True, color="#8e44ad")
    plt.axvline(x=-1.0, color="red", linestyle="--", label="Unit Elasticity (E = -1.0)")
    plt.title("True Price Elasticity Distribution Across 50 Products")
    plt.xlabel("Price Elasticity (E)")
    plt.ylabel("Product Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(figures_path, "elasticity_distribution.png"), dpi=300)
    plt.close()

    # Print VIF summary
    num_features = [
        "tenure_months", "monthly_charges", "total_spend",
        "support_tickets_raised", "discount_applied_pct",
        "usage_frequency", "last_transaction_days_ago", "price_change_pct"
    ]
    vif_df = calculate_vif(customers, num_features)
    print("\nVariance Inflation Factor (VIF) Analysis:")
    print(vif_df.to_string(index=False))

    print(f"\nSuccessfully generated 10 EDA figures in '{figures_path}'.")
    return stats_summary

if __name__ == "__main__":
    run_eda()
