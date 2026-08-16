"""
Pydantic Schemas for Database Layer Validation and API Responses.

Defines input creation and output serialization schemas for Customer, Product, and Transaction.
Ensures ground-truth true_elasticity is hidden from standard API response payloads.
"""

from datetime import date
from typing import List, Generic, TypeVar, Optional
from pydantic import BaseModel, Field, ConfigDict

# Generic type variable for pagination
T = TypeVar("T")

# ============================================================
# CUSTOMER SCHEMAS
# ============================================================

class CustomerBase(BaseModel):
    tenure_months: int = Field(..., ge=1, description="Customer tenure in months")
    monthly_charges: float = Field(..., ge=0, description="Monthly recurring charge in USD")
    total_spend: float = Field(..., ge=0, description="Lifetime total spend in USD")
    contract_type: str = Field(..., description="Contract type: Month-to-month, 1-Year, or 2-Year")
    support_tickets_raised: int = Field(..., ge=0, description="Number of support tickets logged")
    discount_applied_pct: float = Field(..., ge=0, le=100, description="Discount percentage applied")
    usage_frequency: int = Field(..., ge=0, description="Monthly usage frequency/sessions")
    last_transaction_days_ago: int = Field(..., ge=0, description="Days since last activity")
    price_change_pct: float = Field(..., description="Recent price change percentage")
    churned: bool = Field(..., description="Churn status: True if churned, False if retained")

class CustomerCreate(CustomerBase):
    customer_id: str = Field(..., min_length=1, max_length=32, description="Unique customer ID e.g. CUST_000001")

class CustomerResponse(CustomerBase):
    customer_id: str

    model_config = ConfigDict(from_attributes=True)

class CustomerSummary(BaseModel):
    customer_id: str
    contract_type: str
    monthly_charges: float
    total_spend: float
    churned: bool

    model_config = ConfigDict(from_attributes=True)

# ============================================================
# PRODUCT SCHEMAS
# ============================================================

class ProductBase(BaseModel):
    product_category: str = Field(..., description="Product category")
    base_price: float = Field(..., gt=0, description="Base list price in USD")
    base_demand: int = Field(..., gt=0, description="Baseline monthly demand unit count")

class ProductCreate(ProductBase):
    product_id: str = Field(..., min_length=1, max_length=32, description="Unique product ID e.g. PROD_001")
    true_elasticity: float = Field(..., description="Ground truth elasticity (internal use only)")

class ProductResponse(ProductBase):
    """Public product API response — intentionally excludes true_elasticity to prevent leakage."""
    product_id: str

    model_config = ConfigDict(from_attributes=True)

# ============================================================
# TRANSACTION SCHEMAS
# ============================================================

class TransactionBase(BaseModel):
    customer_id: str = Field(..., min_length=1, max_length=32)
    product_id: str = Field(..., min_length=1, max_length=32)
    transaction_date: date = Field(..., description="Transaction execution date")
    price: float = Field(..., gt=0, description="List price in USD")
    discount_applied_pct: float = Field(..., ge=0, le=100, description="Applied discount %")
    actual_price: float = Field(..., gt=0, description="Final price after discount")
    quantity_demanded: int = Field(..., gt=0, description="Quantity purchased")

class TransactionCreate(TransactionBase):
    transaction_id: str = Field(..., min_length=1, max_length=32, description="Unique transaction ID e.g. TXN_0000001")

class TransactionResponse(TransactionBase):
    transaction_id: str

    model_config = ConfigDict(from_attributes=True)

# ============================================================
# PAGINATED RESPONSE WRAPPER
# ============================================================

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    pages: int
