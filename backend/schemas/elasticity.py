"""
Pydantic schemas for Price Elasticity Summary API.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class ElasticityItemSchema(BaseModel):
    product_id: str = Field(..., description="Unique product ID")
    product_category: str = Field(..., description="Product category")
    base_price: float = Field(..., description="Base list price")
    estimated_elasticity: float = Field(..., description="Estimated price elasticity coefficient")
    elasticity_category: str = Field(..., description="Elasticity classification: Elastic, Inelastic, or Unit Elastic")
    std_error: Optional[float] = Field(None, description="Standard error of elasticity estimate")
    p_value: Optional[float] = Field(None, description="Statistical p-value")
    conf_int_lower: Optional[float] = Field(None, description="95% Confidence interval lower bound")
    conf_int_upper: Optional[float] = Field(None, description="95% Confidence interval upper bound")

    model_config = ConfigDict(from_attributes=True)

class ElasticitySummaryResponse(BaseModel):
    items: List[ElasticityItemSchema]
    total: int
    mean_elasticity: float
