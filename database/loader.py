"""
High-Performance CSV Data Loader Module.

Bulk-ingests generated CSV datasets (data/customers.csv, data/products.csv, data/transactions.csv)
into PostgreSQL using batch inserts and raw execution for maximum performance and idempotency.
"""

import os
import time
from typing import Dict, Any
import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from database.database import SessionLocal, engine
from database.config import get_database_url

def get_project_root() -> str:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_dir, ".."))

def truncate_tables(session: Session) -> None:
    """Clear existing database tables cleanly in foreign-key dependency order."""
    print("Truncating existing tables for idempotent bulk reload...")
    session.execute(text("TRUNCATE TABLE transactions, customers, products RESTART IDENTITY CASCADE;"))
    session.commit()

def load_customers_csv(session: Session, csv_path: str, batch_size: int = 2500) -> int:
    """Bulk load customers from CSV."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Customer data file missing: {csv_path}")

    print(f"Loading customers from '{csv_path}'...")
    df = pd.read_csv(csv_path)

    required_cols = {
        "customer_id", "tenure_months", "monthly_charges", "total_spend",
        "contract_type", "support_tickets_raised", "discount_applied_pct",
        "usage_frequency", "last_transaction_days_ago", "price_change_pct", "churned"
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Customer CSV missing columns: {missing}")

    # Convert churned 1/0 or boolean to python bool
    df["churned"] = df["churned"].astype(bool)

    records = df.to_dict(orient="records")
    total_rows = len(records)

    start_time = time.time()
    for i in range(0, total_rows, batch_size):
        chunk = records[i:i + batch_size]
        session.execute(
            text("""
                INSERT INTO customers (
                    customer_id, tenure_months, monthly_charges, total_spend,
                    contract_type, support_tickets_raised, discount_applied_pct,
                    usage_frequency, last_transaction_days_ago, price_change_pct, churned
                ) VALUES (
                    :customer_id, :tenure_months, :monthly_charges, :total_spend,
                    :contract_type, :support_tickets_raised, :discount_applied_pct,
                    :usage_frequency, :last_transaction_days_ago, :price_change_pct, :churned
                )
            """),
            chunk
        )

    session.commit()
    elapsed = time.time() - start_time
    print(f"  [OK] Ingested {total_rows:,} customer rows in {elapsed:.2f}s")
    return total_rows

def load_products_csv(session: Session, csv_path: str) -> int:
    """Bulk load products from CSV."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Product data file missing: {csv_path}")

    print(f"Loading products from '{csv_path}'...")
    df = pd.read_csv(csv_path)

    required_cols = {"product_id", "product_category", "base_price", "true_elasticity", "base_demand"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Product CSV missing columns: {missing}")

    records = df.to_dict(orient="records")
    total_rows = len(records)

    start_time = time.time()
    session.execute(
        text("""
            INSERT INTO products (
                product_id, product_category, base_price, true_elasticity, base_demand
            ) VALUES (
                :product_id, :product_category, :base_price, :true_elasticity, :base_demand
            )
        """),
        records
    )
    session.commit()
    elapsed = time.time() - start_time
    print(f"  [OK] Ingested {total_rows:,} product rows in {elapsed:.2f}s")
    return total_rows

def load_transactions_csv(session: Session, csv_path: str, batch_size: int = 15000) -> int:
    """Bulk load transactions from CSV using high-speed batching."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Transaction data file missing: {csv_path}")

    print(f"Loading transactions from '{csv_path}'...")
    df = pd.read_csv(csv_path)

    required_cols = {
        "transaction_id", "customer_id", "product_id", "transaction_date",
        "price", "discount_applied_pct", "actual_price", "quantity_demanded"
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Transaction CSV missing columns: {missing}")

    # Ensure transaction_date is string formatted for SQL DATE
    df["transaction_date"] = pd.to_datetime(df["transaction_date"]).dt.strftime("%Y-%m-%d")

    records = df.to_dict(orient="records")
    total_rows = len(records)

    start_time = time.time()
    for i in range(0, total_rows, batch_size):
        chunk = records[i:i + batch_size]
        session.execute(
            text("""
                INSERT INTO transactions (
                    transaction_id, customer_id, product_id, transaction_date,
                    price, discount_applied_pct, actual_price, quantity_demanded
                ) VALUES (
                    :transaction_id, :customer_id, :product_id, :transaction_date,
                    :price, :discount_applied_pct, :actual_price, :quantity_demanded
                )
            """),
            chunk
        )
        print(f"    - Ingested {min(i + batch_size, total_rows):,}/{total_rows:,} transaction records...")

    session.commit()
    elapsed = time.time() - start_time
    print(f"  [OK] Ingested {total_rows:,} transaction rows in {elapsed:.2f}s")
    return total_rows

def run_bulk_data_loader(data_dir: str = "data") -> Dict[str, int]:
    """Execute sequence: truncate tables -> customers -> products -> transactions."""
    root_dir = get_project_root()
    abs_data_dir = os.path.join(root_dir, data_dir)

    cust_csv = os.path.join(abs_data_dir, "customers.csv")
    prod_csv = os.path.join(abs_data_dir, "products.csv")
    txn_csv = os.path.join(abs_data_dir, "transactions.csv")

    print("\n" + "=" * 60)
    print("POSTGRESQL CSV DATA LOADER")
    print("=" * 60)
    print(f"Connecting to database via '{get_database_url().split('@')[-1]}'...")

    start_all = time.time()
    session = SessionLocal()
    try:
        truncate_tables(session)
        c_count = load_customers_csv(session, cust_csv)
        p_count = load_products_csv(session, prod_csv)
        t_count = load_transactions_csv(session, txn_csv)

        total_elapsed = time.time() - start_all
        print("\n" + "=" * 60)
        print(f"DATA LOADING COMPLETE IN {total_elapsed:.2f} SECONDS")
        print(f"  - Customers:    {c_count:,} rows")
        print(f"  - Products:     {p_count:,} rows")
        print(f"  - Transactions: {t_count:,} rows")
        print("=" * 60)

        return {"customers": c_count, "products": p_count, "transactions": t_count}
    except Exception as e:
        session.rollback()
        print(f"\n[LOADER FAILURE]: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    run_bulk_data_loader()
