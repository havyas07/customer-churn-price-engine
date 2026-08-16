"""
Pricing Simulation API Endpoint.

POST /api/v1/simulate-pricing
Simulates product price changes (-30% to +30%), forecasted demand/revenue shifts, and customer churn impact.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.dependencies import get_db, get_model_loader
from backend.schemas.pricing import PricingSimulationRequest, PricingSimulationResponse
from backend.services.pricing_service import PricingService

router = APIRouter(tags=["Pricing Simulation"])

@router.post(
    "/simulate-pricing",
    response_model=PricingSimulationResponse,
    summary="Simulate Product Pricing & Churn Impact",
    description="Simulate price adjustments (-30% to +30%), forecast revenue/demand, and project customer churn sensitivity."
)
def simulate_pricing(
    payload: PricingSimulationRequest,
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    return PricingService.simulate_pricing(payload, db, model_loader)
