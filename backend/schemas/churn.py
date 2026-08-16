"""
Pydantic schemas for Churn Prediction API.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class CustomerInput(BaseModel):
    customer_id: Optional[str] = Field(None, description="Optional customer ID e.g. CUST_000001 for database lookup")
    tenure_months: Optional[int] = Field(None, ge=1, description="Customer tenure in months")
    monthly_charges: Optional[float] = Field(None, ge=0, description="Monthly recurring charges in USD")
    total_spend: Optional[float] = Field(None, ge=0, description="Total spend in USD")
    contract_type: Optional[str] = Field(None, description="Contract type: Month-to-month, 1-Year, or 2-Year")
    support_tickets_raised: Optional[int] = Field(None, ge=0, description="Number of support tickets")
    discount_applied_pct: Optional[float] = Field(None, ge=0, le=100, description="Discount percentage")
    usage_frequency: Optional[int] = Field(None, ge=0, description="Monthly usage sessions")
    last_transaction_days_ago: Optional[int] = Field(None, ge=0, description="Inactivity days")
    price_change_pct: Optional[float] = Field(None, description="Price change percentage")

class BatchChurnPredictRequest(BaseModel):
    customers: List[CustomerInput] = Field(..., min_length=1, description="List of customer records to predict")

class ChurnPredictionResult(BaseModel):
    customer_id: Optional[str] = Field(None, description="Customer ID if provided")
    churn_probability: float = Field(..., ge=0.0, le=1.0, description="Predicted probability of churn (0.0 to 1.0)")
    risk_category: str = Field(..., description="Risk category: LOW, MEDIUM, or HIGH")

    model_config = ConfigDict(from_attributes=True)

class BatchChurnPredictResponse(BaseModel):
    predictions: List[ChurnPredictionResult]
