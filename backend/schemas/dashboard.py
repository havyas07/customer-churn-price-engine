"""
Pydantic schemas for Dashboard Metrics & Reporting APIs.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ConfigDict

class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float
    coefficient: Optional[float] = None
    odds_ratio: Optional[float] = None

class DashboardMetricsResponse(BaseModel):
    total_customer_count: int
    average_churn_rate: float
    total_revenue: float
    revenue_at_risk: float
    mean_price_elasticity: float
    high_risk_customer_count: int
    total_products: int
    total_transactions: int
    top_feature_importance: List[FeatureImportanceItem]

class HighRiskCustomerItem(BaseModel):
    customer_id: str
    churn_probability: float
    risk_category: str
    tenure_months: int
    monthly_charges: float
    total_spend: float
    contract_type: str
    support_tickets_raised: int
    usage_frequency: int
    last_transaction_days_ago: int
    price_change_pct: float

    model_config = ConfigDict(from_attributes=True)

class HighRiskCustomersResponse(BaseModel):
    items: List[HighRiskCustomerItem]
    total: int
    page: int
    size: int
    pages: int

class ChurnDistributionItem(BaseModel):
    category: str
    count: int
    percentage: float

class ChurnDistributionResponse(BaseModel):
    contract_distribution: List[ChurnDistributionItem]
    risk_category_distribution: List[ChurnDistributionItem]

class RevenueTrendItem(BaseModel):
    year_month: str
    total_txns: int
    monthly_revenue: float
