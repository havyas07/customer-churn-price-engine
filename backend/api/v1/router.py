"""
API v1 Master Router.

Consolidates all v1 sub-routers.
"""

from fastapi import APIRouter
from backend.api.v1.churn import router as churn_router
from backend.api.v1.elasticity import router as elasticity_router
from backend.api.v1.pricing import router as pricing_router
from backend.api.v1.dashboard import router as dashboard_router

api_router = APIRouter()

api_router.include_router(churn_router)
api_router.include_router(elasticity_router)
api_router.include_router(pricing_router)
api_router.include_router(dashboard_router)
