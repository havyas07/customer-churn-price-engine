"""
SQLAlchemy ORM Models for Customer Churn & Price Elasticity Decision Engine.

Defines Customer, Product, and Transaction entities, table constraints, indexes, and relationships.
"""

from datetime import date
from typing import List, Optional
from sqlalchemy import (
    String, Integer, Numeric, Boolean, Date, ForeignKey, CheckConstraint, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.database import Base

class Customer(Base):
    """Customer entity holding demographic, billing, usage, and churn status."""

    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    tenure_months: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("tenure_months >= 0", name="check_customer_tenure_non_negative"),
        nullable=False
    )
    monthly_charges: Mapped[float] = mapped_column(
        Numeric(10, 2),
        CheckConstraint("monthly_charges >= 0", name="check_customer_monthly_charges_non_negative"),
        nullable=False
    )
    total_spend: Mapped[float] = mapped_column(
        Numeric(12, 2),
        CheckConstraint("total_spend >= 0", name="check_customer_total_spend_non_negative"),
        nullable=False
    )
    contract_type: Mapped[str] = mapped_column(
        String(32),
        CheckConstraint("contract_type IN ('Month-to-month', '1-Year', '2-Year')", name="check_valid_contract_type"),
        nullable=False,
        index=True
    )
    support_tickets_raised: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("support_tickets_raised >= 0", name="check_support_tickets_non_negative"),
        nullable=False
    )
    discount_applied_pct: Mapped[float] = mapped_column(
        Numeric(5, 2),
        CheckConstraint("discount_applied_pct >= 0 AND discount_applied_pct <= 100", name="check_cust_discount_bounds"),
        nullable=False
    )
    usage_frequency: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("usage_frequency >= 0", name="check_usage_frequency_non_negative"),
        nullable=False
    )
    last_transaction_days_ago: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("last_transaction_days_ago >= 0", name="check_last_txn_days_non_negative"),
        nullable=False,
        index=True
    )
    price_change_pct: Mapped[float] = mapped_column(
        Numeric(5, 2),
        nullable=False
    )
    churned: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        index=True
    )

    # Relationships
    transactions: Mapped[List["Transaction"]] = relationship(
        "Transaction",
        back_populates="customer",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Customer(customer_id='{self.customer_id}', contract='{self.contract_type}', churned={self.churned})>"

class Product(Base):
    """Product entity holding catalog pricing and ground-truth elasticity data."""

    __tablename__ = "products"

    product_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    product_category: Mapped[str] = mapped_column(String(64), nullable=False)
    base_price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        CheckConstraint("base_price > 0", name="check_base_price_positive"),
        nullable=False
    )
    true_elasticity: Mapped[float] = mapped_column(
        Numeric(6, 3),
        nullable=False,
        comment="Synthetic data ground truth. Exists for validation only; never expose to public API consumers."
    )
    base_demand: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("base_demand > 0", name="check_base_demand_positive"),
        nullable=False
    )

    # Relationships
    transactions: Mapped[List["Transaction"]] = relationship(
        "Transaction",
        back_populates="product",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Product(product_id='{self.product_id}', category='{self.product_category}', base_price={self.base_price})>"

class Transaction(Base):
    """Transaction entity recording customer purchase activity."""

    __tablename__ = "transactions"

    transaction_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("customers.customer_id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    product_id: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("products.product_id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True
    )
    price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        CheckConstraint("price > 0", name="check_transaction_price_positive"),
        nullable=False
    )
    discount_applied_pct: Mapped[float] = mapped_column(
        Numeric(5, 2),
        CheckConstraint("discount_applied_pct >= 0 AND discount_applied_pct <= 100", name="check_txn_discount_bounds"),
        nullable=False
    )
    actual_price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        CheckConstraint("actual_price > 0", name="check_actual_price_positive"),
        nullable=False
    )
    quantity_demanded: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("quantity_demanded > 0", name="check_quantity_positive"),
        nullable=False
    )

    # Relationships
    customer: Mapped["Customer"] = relationship("Customer", back_populates="transactions")
    product: Mapped["Product"] = relationship("Product", back_populates="transactions")

    def __repr__(self) -> str:
        return f"<Transaction(id='{self.transaction_id}', customer='{self.customer_id}', product='{self.product_id}', qty={self.quantity_demanded})>"

# Explicit Indexes on high-frequency filter/join columns
Index("idx_transactions_customer_id", Transaction.customer_id)
Index("idx_transactions_product_id", Transaction.product_id)
Index("idx_transactions_date", Transaction.transaction_date)
Index("idx_customers_churned", Customer.churned)
Index("idx_customers_contract", Customer.contract_type)
Index("idx_customers_recency", Customer.last_transaction_days_ago)
