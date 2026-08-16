"""
Synthetic Data Generator for Customer Churn & Price Elasticity Decision Engine.

Generates reproducible synthetic datasets:
- 10,000 customers with probabilistic churn signal (target ROC-AUC > 0.85)
- 50 products with hidden constant price elasticity (-0.3 to -2.5)
- 120,000+ transactions spanning 12 months of historical purchase activity
"""

import os
from typing import Tuple
import numpy as np
import pandas as pd
from ml.utils import set_seed, validate_dataframes, get_project_root

def generate_customers(
    num_customers: int = 10_000,
    seed: int = 42
) -> pd.DataFrame:
    """Generate customer demographic, usage, billing, and probabilistic churn data."""
    set_seed(seed)

    customer_ids = [f"CUST_{i:06d}" for i in range(1, num_customers + 1)]

    # 1. Tenure in months (1 to 72)
    tenure_months = np.random.gamma(shape=2.5, scale=10, size=num_customers)
    tenure_months = np.clip(tenure_months, 1, 72).astype(int)

    # 2. Contract types
    contract_types = np.random.choice(
        ["Month-to-month", "1-Year", "2-Year"],
        size=num_customers,
        p=[0.55, 0.25, 0.20]
    )

    # 3. Usage frequency (sessions / actions per month)
    usage_frequency = np.random.gamma(shape=3.0, scale=12, size=num_customers)
    usage_frequency = np.clip(usage_frequency, 1, 150).round().astype(int)

    # 4. Monthly charges ($30 to $200)
    monthly_charges = 30 + usage_frequency * 0.85 + np.random.normal(0, 15, num_customers)
    monthly_charges = np.clip(monthly_charges, 20.0, 250.0).round(2)

    # 5. Discount applied percentage
    discount_applied_pct = np.random.choice(
        [0.0, 5.0, 10.0, 15.0, 20.0, 25.0],
        size=num_customers,
        p=[0.35, 0.25, 0.20, 0.10, 0.07, 0.03]
    )

    # 6. Support tickets raised
    support_tickets_raised = np.random.poisson(lam=1.8, size=num_customers)
    support_tickets_raised = np.clip(support_tickets_raised, 0, 15).astype(int)

    # 7. Last transaction days ago (0 to 120 days)
    last_transaction_days_ago = np.random.exponential(scale=22, size=num_customers)
    last_transaction_days_ago = np.clip(last_transaction_days_ago, 0, 120).round().astype(int)

    # 8. Price change percentage (-10% to +25%)
    price_change_pct = np.random.normal(loc=3.5, scale=6.5, size=num_customers)
    price_change_pct = np.clip(price_change_pct, -10.0, 25.0).round(2)

    # 9. Total Spend
    effective_monthly = monthly_charges * (1 - discount_applied_pct / 100.0)
    total_spend = effective_monthly * tenure_months * np.random.normal(1.0, 0.05, num_customers)
    total_spend = np.maximum(total_spend, monthly_charges).round(2)

    # 10. PROBABILISTIC CHURN GENERATION MECHANISM
    # Construct a strong, learnable risk score
    contract_risk = np.where(
        contract_types == "Month-to-month", 1.80,
        np.where(contract_types == "1-Year", 0.0, -1.60)
    )

    latent_risk = (
        -3.80
        + contract_risk
        + support_tickets_raised * 0.55
        + last_transaction_days_ago * 0.045
        + price_change_pct * 0.100
        + (monthly_charges / 100.0) * 0.50
        - usage_frequency * 0.030
        - tenure_months * 0.045
        + np.random.normal(0, 0.25, num_customers)  # Controlled natural randomness
    )

    churn_prob = 1.0 / (1.0 + np.exp(-latent_risk))
    churned = np.random.binomial(1, churn_prob)

    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "tenure_months": tenure_months,
        "monthly_charges": monthly_charges,
        "total_spend": total_spend,
        "contract_type": contract_types,
        "support_tickets_raised": support_tickets_raised,
        "discount_applied_pct": discount_applied_pct,
        "usage_frequency": usage_frequency,
        "last_transaction_days_ago": last_transaction_days_ago,
        "price_change_pct": price_change_pct,
        "churned": churned
    })

    return customers

def generate_products(
    num_products: int = 50,
    seed: int = 42
) -> pd.DataFrame:
    """Generate product catalog with hidden true price elasticities."""
    set_seed(seed)

    product_ids = [f"PROD_{i:03d}" for i in range(1, num_products + 1)]
    categories = [
        "Electronics",
        "Home & Kitchen",
        "Fashion & Apparel",
        "Beauty & Personal Care",
        "Sports & Outdoors"
    ]
    product_categories = np.random.choice(categories, size=num_products)

    # Base price between $20 and $1,500
    base_prices = np.random.uniform(20.0, 1500.0, size=num_products).round(2)

    # True elasticity between -2.5 (highly elastic) and -0.3 (inelastic)
    true_elasticities = np.random.uniform(-2.5, -0.3, size=num_products).round(3)

    # Base demand between 100 and 2000
    base_demands = np.random.uniform(100, 2000, size=num_products).round().astype(int)

    products = pd.DataFrame({
        "product_id": product_ids,
        "product_category": product_categories,
        "base_price": base_prices,
        "true_elasticity": true_elasticities,
        "base_demand": base_demands
    })

    return products

def generate_transactions(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    num_transactions: int = 120_000,
    seed: int = 42
) -> pd.DataFrame:
    """Generate transactions conforming to constant elasticity demand relationship."""
    set_seed(seed)

    transaction_ids = [f"TXN_{i:07d}" for i in range(1, num_transactions + 1)]

    cust_ids = customers["customer_id"].values
    prod_idx = np.random.randint(0, len(products), size=num_transactions)

    chosen_customers = np.random.choice(cust_ids, size=num_transactions)
    chosen_products = products.iloc[prod_idx]["product_id"].values
    base_prices = products.iloc[prod_idx]["base_price"].values
    true_elasticities = products.iloc[prod_idx]["true_elasticity"].values
    base_demands = products.iloc[prod_idx]["base_demand"].values

    # Dates spanning 12 months (2025-01-01 to 2025-12-31)
    start_date = pd.Timestamp("2025-01-01")
    random_days = np.random.randint(0, 365, size=num_transactions)
    transaction_dates = start_date + pd.to_timedelta(random_days, unit="D")

    # Price variation multiplier (0.75 to 1.30)
    price_multiplier = np.random.normal(1.0, 0.10, size=num_transactions)
    price_multiplier = np.clip(price_multiplier, 0.75, 1.30)

    list_price = (base_prices * price_multiplier).round(2)
    list_price = np.maximum(list_price, 5.0)

    # Transaction level discount
    discounts = np.random.choice(
        [0.0, 5.0, 10.0, 15.0, 20.0],
        size=num_transactions,
        p=[0.40, 0.25, 0.18, 0.12, 0.05]
    )

    actual_price = (list_price * (1.0 - discounts / 100.0)).round(2)
    actual_price = np.maximum(actual_price, 1.0)

    # Constant Elasticity Demand Relationship: Q = Q0 * (P / P0)^E * noise
    price_ratio = actual_price / base_prices
    raw_quantity = base_demands * (price_ratio ** true_elasticities)

    # Multiplicative noise
    noise = np.random.lognormal(mean=0.0, sigma=0.12, size=num_transactions)
    quantity_demanded = (raw_quantity * noise).round().astype(int)
    quantity_demanded = np.maximum(quantity_demanded, 1)

    transactions = pd.DataFrame({
        "transaction_id": transaction_ids,
        "customer_id": chosen_customers,
        "product_id": chosen_products,
        "transaction_date": transaction_dates,
        "price": list_price,
        "discount_applied_pct": discounts,
        "actual_price": actual_price,
        "quantity_demanded": quantity_demanded
    })

    return transactions

def run_data_generation(output_dir: str = "data", seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Execute complete data generation pipeline, validate, and save CSV files."""
    root_dir = get_project_root()
    target_data_dir = os.path.join(root_dir, output_dir)
    os.makedirs(target_data_dir, exist_ok=True)

    print("Generating customer records...")
    customers = generate_customers(num_customers=10_000, seed=seed)

    print("Generating product catalog...")
    products = generate_products(num_products=50, seed=seed)

    print("Generating transaction activity...")
    transactions = generate_transactions(customers=customers, products=products, num_transactions=120_000, seed=seed)

    print("Validating datasets...")
    validation_summary = validate_dataframes(customers, products, transactions)

    # Save to disk
    cust_path = os.path.join(target_data_dir, "customers.csv")
    prod_path = os.path.join(target_data_dir, "products.csv")
    txn_path = os.path.join(target_data_dir, "transactions.csv")

    customers.to_csv(cust_path, index=False)
    products.to_csv(prod_path, index=False)
    transactions.to_csv(txn_path, index=False)

    print(f"\nSuccessfully generated and saved datasets to '{target_data_dir}':")
    print(f"  - Customers:    {len(customers):,} rows ({cust_path})")
    print(f"  - Products:     {len(products):,} rows ({prod_path})")
    print(f"  - Transactions: {len(transactions):,} rows ({txn_path})")
    print(f"  - Churn Rate:   {validation_summary['summary']['churn_rate']:.2%}")

    return customers, products, transactions

if __name__ == "__main__":
    run_data_generation()
