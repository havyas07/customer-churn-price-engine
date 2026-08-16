"""
Transaction Repository Module.

Handles database operations for Transaction entities and financial revenue aggregations.
"""

from typing import List, Dict, Any
from sqlalchemy import select, func, text
from sqlalchemy.orm import Session
from database.models import Transaction

class TransactionRepository:
    """Repository for Transaction data access and financial queries."""

    @staticmethod
    def get_transaction_count(db: Session) -> int:
        """Get total transaction count."""
        return db.scalar(select(func.count(Transaction.transaction_id))) or 0

    @staticmethod
    def get_total_revenue(db: Session) -> float:
        """Calculate total gross revenue across all transactions."""
        query = select(func.sum(Transaction.actual_price * Transaction.quantity_demanded))
        res = db.scalar(query)
        return float(round(res, 2)) if res else 0.0

    @staticmethod
    def get_monthly_revenue_trend(db: Session) -> List[Dict[str, Any]]:
        """Calculate monthly revenue aggregations."""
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
