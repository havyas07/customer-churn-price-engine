"""
Pydantic schemas for Pricing Simulation API.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, ConfigDict

class PricingSimulationRequest(BaseModel):
    product_id: str = Field(..., min_length=1, description="Target product ID e.g. PROD_001")
    price_change_pct: float = Field(..., ge=-30.0, le=30.0, description="Proposed price change percentage (-30% to +30%)")

class PricingSimulationResponse(BaseModel):
    product_id: str
    original_price: float
    new_price: float
    price_change_pct: float
    estimated_elasticity: float
    elasticity_category: str
    projected_quantity: int
    demand_change_pct: float
    original_revenue: float
    projected_revenue: float
    revenue_change_pct: float
    projected_churn_impact: Dict[str, Any]
    recommendation: str = Field(..., description="Business recommendation: INCREASE_PRICE, DECREASE_PRICE, MAINTAIN_PRICE, or CAUTION")

    model_config = ConfigDict(from_attributes=True)
