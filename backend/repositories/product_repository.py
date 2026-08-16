"""
Product Repository Module.

Handles database operations for Product entities.
"""

from typing import List, Tuple, Optional
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from database.models import Product

class ProductRepository:
    """Repository for Product catalog access."""

    @staticmethod
    def get_by_id(db: Session, product_id: str) -> Optional[Product]:
        """Fetch single product by ID."""
        stmt = select(Product).where(Product.product_id == product_id)
        return db.execute(stmt).scalar_one_or_none()

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None
    ) -> Tuple[List[Product], int]:
        """Fetch paginated product records."""
        query = select(Product)
        if category is not None:
            query = query.where(Product.product_category == category)

        total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
        items = db.execute(query.offset(skip).limit(limit)).scalars().all()
        return list(items), total

    @staticmethod
    def get_product_count(db: Session) -> int:
        """Get total product count."""
        return db.scalar(select(func.count(Product.product_id))) or 0
