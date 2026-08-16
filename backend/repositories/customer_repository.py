"""
Customer Repository Module.

Handles database operations for Customer entities.
"""

from typing import List, Tuple, Optional, Dict, Any
from sqlalchemy import select, func, text
from sqlalchemy.orm import Session
from database.models import Customer

class CustomerRepository:
    """Repository for Customer data access."""

    @staticmethod
    def get_by_id(db: Session, customer_id: str) -> Optional[Customer]:
        """Fetch single customer by ID."""
        stmt = select(Customer).where(Customer.customer_id == customer_id)
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        churned_only: Optional[bool] = None,
        contract_type: Optional[str] = None
    ) -> Tuple[List[Customer], int]:
        """Fetch paginated customer records."""
        query = select(Customer)
        if churned_only is not None:
            query = query.where(Customer.churned == churned_only)
        if contract_type is not None:
            query = query.where(Customer.contract_type == contract_type)

        total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
        items = db.execute(query.offset(skip).limit(limit)).scalars().all()
        return list(items), total

    @staticmethod
    def get_customer_count(db: Session) -> int:
        """Get total customer count."""
        return db.scalar(select(func.count(Customer.customer_id))) or 0

    @staticmethod
    def get_churn_breakdown(db: Session) -> Dict[str, Any]:
        """Get total customer count, churned count, and churn rate."""
        total = db.scalar(select(func.count(Customer.customer_id))) or 0
        churned = db.scalar(select(func.count(Customer.customer_id)).where(Customer.churned == True)) or 0
        rate = float(churned / total) if total > 0 else 0.0
        return {
            "total_customers": total,
            "churned_customers": churned,
            "retained_customers": total - churned,
            "churn_rate_pct": float(round(rate * 100.0, 2)),
            "churn_rate": float(round(rate, 4))
        }
