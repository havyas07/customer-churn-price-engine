"""
Pricing Simulation Service Module.

Executes product price change demand/revenue simulation (-30% to +30%),
projects customer churn impact shifts via the trained ML churn pipeline,
and derives strategic business recommendations.
"""

from typing import Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.repositories.product_repository import ProductRepository
from backend.schemas.pricing import PricingSimulationRequest, PricingSimulationResponse
from ml.simulation import PricingSimulator

class PricingService:
    """Service layer for pricing strategy and churn sensitivity simulations."""

    @staticmethod
    def simulate_pricing(
        req: PricingSimulationRequest,
        db: Session,
        model_loader
    ) -> PricingSimulationResponse:
        """
        Execute pricing simulation for target product_id and price_change_pct.
        """
        if req.price_change_pct < -30.0 or req.price_change_pct > 30.0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"price_change_pct ({req.price_change_pct}%) outside allowed range (-30% to +30%)."
            )

        # 1. Validate Product Existence in DB
        prod_db = ProductRepository.get_by_id(db, req.product_id)
        if not prod_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with ID '{req.product_id}' not found in catalog."
            )

        # 2. Check model loader availability
        if not model_loader.is_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ML models (churn classifier or price elasticity) are currently unavailable."
            )

        # 3. Reuse PricingSimulator engine
        try:
            simulator = PricingSimulator()
            joint_sim = simulator.simulate_joint_pricing_and_churn(
                product_id=req.product_id,
                price_change_pct=req.price_change_pct
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Pricing simulation execution failure: {str(e)}"
            )

        prod_sim = joint_sim["product_simulation"]
        churn_sim = joint_sim["churn_impact_simulation"]

        rev_change = prod_sim["revenue_change_pct"]
        churn_shift = churn_sim["net_churn_rate_change_pct_points"]

        # Derive Business Recommendation
        if req.price_change_pct > 0:
            if rev_change >= 1.0 and churn_shift < 5.0:
                recommendation = "INCREASE_PRICE"
            elif rev_change >= 1.0 and churn_shift >= 5.0:
                recommendation = "CAUTION"
            else:
                recommendation = "MAINTAIN_PRICE"
        elif req.price_change_pct < 0:
            if rev_change >= 1.0:
                recommendation = "DECREASE_PRICE"
            else:
                recommendation = "MAINTAIN_PRICE"
        else:
            recommendation = "MAINTAIN_PRICE"

        return PricingSimulationResponse(
            product_id=req.product_id,
            original_price=float(prod_sim["base_price"]),
            new_price=float(prod_sim["new_price"]),
            price_change_pct=float(req.price_change_pct),
            estimated_elasticity=float(prod_sim["estimated_elasticity"]),
            elasticity_category=str(prod_sim["elasticity_category"]),
            projected_quantity=int(prod_sim["projected_demand"]),
            demand_change_pct=float(prod_sim["demand_change_pct"]),
            original_revenue=float(prod_sim["base_revenue"]),
            projected_revenue=float(prod_sim["projected_revenue"]),
            revenue_change_pct=float(prod_sim["revenue_change_pct"]),
            projected_churn_impact=churn_sim,
            recommendation=recommendation
        )
