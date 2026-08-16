"""
Python Analytical Query Layer.

Provides reusable Python helper functions for executing dashboard analytics queries via SQLAlchemy.
"""

from typing import List, Dict, Any
from sqlalchemy import text, select, func
from sqlalchemy.orm import Session
from database.database import SessionLocal, engine
from database.models import Customer, Product, Transaction

def get_customer_count(db: Session = None) -> int:
    """Return total registered customer count."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        return db.scalar(select(func.count(Customer.customer_id))) or 0
    finally:
        if close:
            db.close()

def get_churn_rate(db: Session = None) -> Dict[str, Any]:
    """Return customer churn rate breakdown."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        total = db.scalar(select(func.count(Customer.customer_id))) or 0
        churned = db.scalar(select(func.count(Customer.customer_id)).where(Customer.churned == True)) or 0
        rate = float(churned / total) if total > 0 else 0.0
        return {
            "total_customers": total,
            "churned_customers": churned,
            "retained_customers": total - churned,
            "churn_rate_pct": float(round(rate * 100.0, 2))
        }
    finally:
        if close:
            db.close()

def get_total_revenue(db: Session = None) -> float:
    """Return total gross revenue across all transactions."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        query = select(func.sum(Transaction.actual_price * Transaction.quantity_demanded))
        res = db.scalar(query)
        return float(round(res, 2)) if res else 0.0
    finally:
        if close:
            db.close()

def get_revenue_by_product(db: Session = None) -> List[Dict[str, Any]]:
    """Return revenue breakdown by product."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        sql = text("""
            SELECT p.product_id, p.product_category, p.base_price,
                   ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS revenue,
                   SUM(t.quantity_demanded) AS total_units_sold
            FROM products p
            JOIN transactions t ON p.product_id = t.product_id
            GROUP BY p.product_id, p.product_category, p.base_price
            ORDER BY revenue DESC;
        """)
        result = db.execute(sql).mappings().all()
        return [dict(r) for r in result]
    finally:
        if close:
            db.close()

def get_revenue_by_category(db: Session = None) -> List[Dict[str, Any]]:
    """Return revenue breakdown by product category."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        sql = text("""
            SELECT p.product_category,
                   COUNT(DISTINCT p.product_id) AS product_count,
                   COUNT(t.transaction_id) AS total_transactions,
                   ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS category_revenue
            FROM products p
            JOIN transactions t ON p.product_id = t.product_id
            GROUP BY p.product_category
            ORDER BY category_revenue DESC;
        """)
        result = db.execute(sql).mappings().all()
        return [dict(r) for r in result]
    finally:
        if close:
            db.close()

def get_top_products(db: Session = None, limit: int = 10) -> List[Dict[str, Any]]:
    """Return top N revenue-generating products."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        sql = text("""
            SELECT p.product_id, p.product_category,
                   ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS revenue
            FROM products p
            JOIN transactions t ON p.product_id = t.product_id
            GROUP BY p.product_id, p.product_category
            ORDER BY revenue DESC
            LIMIT :limit;
        """)
        result = db.execute(sql, {"limit": limit}).mappings().all()
        return [dict(r) for r in result]
    finally:
        if close:
            db.close()

def get_high_risk_customers(db: Session = None, limit: int = 50) -> List[Dict[str, Any]]:
    """Return high churn risk customers based on recency and support tickets."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        sql = text("""
            SELECT customer_id, contract_type, tenure_months, support_tickets_raised,
                   last_transaction_days_ago, price_change_pct, monthly_charges, churned
            FROM customers
            WHERE last_transaction_days_ago >= 60 
               OR (support_tickets_raised >= 5 AND contract_type = 'Month-to-month')
            ORDER BY last_transaction_days_ago DESC, support_tickets_raised DESC
            LIMIT :limit;
        """)
        result = db.execute(sql, {"limit": limit}).mappings().all()
        return [dict(r) for r in result]
    finally:
        if close:
            db.close()

def get_monthly_revenue(db: Session = None) -> List[Dict[str, Any]]:
    """Return monthly aggregated revenue trend."""
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    try:
        sql = text("""
            SELECT TO_CHAR(transaction_date, 'YYYY-MM') AS year_month,
                   COUNT(transaction_id) AS total_txns,
                   ROUND(SUM(actual_price * quantity_demanded), 2) AS monthly_revenue
            FROM transactions
            GROUP BY TO_CHAR(transaction_date, 'YYYY-MM')
            ORDER BY year_month ASC;
        """)
        result = db.execute(sql).mappings().all()
        return [dict(r) for r in result]
    finally:
        if close:
            db.close()

if __name__ == "__main__":
    print("Testing Analytical Query Functions...")
    print("Total Customers:", get_customer_count())
    print("Churn Rate:", get_churn_rate())
    print("Total Revenue: $", get_total_revenue())
    print("Top 3 Products:", get_top_products(limit=3))
