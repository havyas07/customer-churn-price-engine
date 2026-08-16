"""
Price Elasticity Summary API Endpoint.

GET /api/v1/elasticity/summary
Returns product price elasticities while strictly masking ground-truth true_elasticity.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.dependencies import get_db, get_model_loader
from backend.schemas.elasticity import ElasticitySummaryResponse
from backend.services.elasticity_service import ElasticityService

router = APIRouter(prefix="/elasticity", tags=["Price Elasticity"])

@router.get(
    "/summary",
    response_model=ElasticitySummaryResponse,
    summary="Get Product Price Elasticity Summary",
    description="Retrieve product-level price elasticity estimates. Ground-truth true_elasticity is strictly masked."
)
def get_elasticity_summary(
    category: Optional[str] = Query(None, description="Filter by product category e.g. Electronics"),
    elasticity_category: Optional[str] = Query(None, description="Filter by elasticity category: Elastic, Inelastic, Unit Elastic"),
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    return ElasticityService.get_elasticity_summary(
        db=db,
        model_loader=model_loader,
        category=category,
        elasticity_category=elasticity_category
    )
