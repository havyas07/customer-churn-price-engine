"""
CRUD (Create, Read, Update, Delete) Data Access Layer.

Provides efficient, paginated database access methods for Customers, Products, and Transactions.
"""

from typing import List, Tuple, Optional, Any
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from database.models import Customer, Product, Transaction

# ============================================================
# CUSTOMER CRUD
# ============================================================

def get_customer_by_id(db: Session, customer_id: str) -> Optional[Customer]:
    """Retrieve single customer by customer_id PK."""
    stmt = select(Customer).where(Customer.customer_id == customer_id)
    return db.execute(stmt).scalar_one_or_none()

def get_customers(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    churned_only: Optional[bool] = None,
    contract_type: Optional[str] = None
) -> Tuple[List[Customer], int]:
    """Retrieve paginated list of customers with optional filters."""
    query = select(Customer)

    if churned_only is not None:
        query = query.where(Customer.churned == churned_only)
    if contract_type is not None:
        query = query.where(Customer.contract_type == contract_type)

    # Count total matching records
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0

    # Paginate
    items = db.execute(query.offset(skip).limit(limit)).scalars().all()
    return list(items), total

# ============================================================
# PRODUCT CRUD
# ============================================================

def get_product_by_id(db: Session, product_id: str) -> Optional[Product]:
    """Retrieve single product by product_id PK."""
    stmt = select(Product).where(Product.product_id == product_id)
    return db.execute(stmt).scalar_one_or_none()

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = None
) -> Tuple[List[Product], int]:
    """Retrieve paginated product catalog."""
    query = select(Product)

    if category is not None:
        query = query.where(Product.product_category == category)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.execute(query.offset(skip).limit(limit)).scalars().all()
    return list(items), total

# ============================================================
# TRANSACTION CRUD
# ============================================================

def get_transaction_by_id(db: Session, transaction_id: str) -> Optional[Transaction]:
    """Retrieve single transaction by transaction_id PK."""
    stmt = select(Transaction).where(Transaction.transaction_id == transaction_id)
    return db.execute(stmt).scalar_one_or_none()

def get_transactions(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    customer_id: Optional[str] = None,
    product_id: Optional[str] = None
) -> Tuple[List[Transaction], int]:
    """Retrieve paginated transactions with optional customer or product filtering."""
    query = select(Transaction)

    if customer_id is not None:
        query = query.where(Transaction.customer_id == customer_id)
    if product_id is not None:
        query = query.where(Transaction.product_id == product_id)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.execute(query.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit)).scalars().all()
    return list(items), total
