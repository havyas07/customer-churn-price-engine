"""
Dashboard Analytics API Endpoints.

GET /api/v1/dashboard/metrics
GET /api/v1/dashboard/high-risk-customers
GET /api/v1/dashboard/churn-distribution
GET /api/v1/dashboard/feature-importance
GET /api/v1/dashboard/revenue-trend
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.dependencies import get_db, get_model_loader
from backend.schemas.dashboard import (
    DashboardMetricsResponse, HighRiskCustomersResponse,
    ChurnDistributionResponse, ChurnDistributionItem, RevenueTrendItem, FeatureImportanceItem
)
from backend.services.dashboard_service import DashboardService
from backend.repositories.customer_repository import CustomerRepository
from backend.repositories.transaction_repository import TransactionRepository

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get(
    "/metrics",
    response_model=DashboardMetricsResponse,
    summary="Get High-Level Dashboard KPIs",
    description="Retrieve aggregated KPIs including total customer count, average churn rate, revenue at risk, mean price elasticity, and top feature importances."
)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    return DashboardService.get_dashboard_metrics(db, model_loader)

@router.get(
    "/high-risk-customers",
    response_model=HighRiskCustomersResponse,
    summary="Get High-Risk Customer Table",
    description="Retrieve paginated high churn risk customer records sorted by predicted churn probability descending."
)
def get_high_risk_customers(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=500, description="Items per page"),
    min_risk: str = Query("HIGH", description="Risk filter: HIGH or MEDIUM"),
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    return DashboardService.get_high_risk_customers(
        db=db,
        model_loader=model_loader,
        page=page,
        size=size,
        min_risk=min_risk
    )

@router.get(
    "/churn-distribution",
    response_model=ChurnDistributionResponse,
    summary="Get Churn Risk & Contract Breakdown",
    description="Retrieve churn statistics grouped by contract type and risk category."
)
def get_churn_distribution(
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    summary = CustomerRepository.get_churn_breakdown(db)
    total = summary["total_customers"]

    # Contract distribution
    customers, _ = CustomerRepository.get_all(db, skip=0, limit=10000)
    contract_counts = {}
    for c in customers:
        contract_counts[c.contract_type] = contract_counts.get(c.contract_type, 0) + 1

    contract_items = [
        ChurnDistributionItem(
            category=k,
            count=v,
            percentage=float(round((v / total) * 100.0, 2)) if total > 0 else 0.0
        )
        for k, v in contract_counts.items()
    ]

    # Risk category distribution
    high_risk_resp = DashboardService.get_high_risk_customers(db, model_loader, page=1, size=10000, min_risk="MEDIUM")
    high_cnt = sum(1 for item in high_risk_resp.items if item.risk_category == "HIGH")
    med_cnt = sum(1 for item in high_risk_resp.items if item.risk_category == "MEDIUM")
    low_cnt = total - high_cnt - med_cnt

    risk_items = [
        ChurnDistributionItem(category="LOW", count=low_cnt, percentage=float(round((low_cnt / total) * 100.0, 2))),
        ChurnDistributionItem(category="MEDIUM", count=med_cnt, percentage=float(round((med_cnt / total) * 100.0, 2))),
        ChurnDistributionItem(category="HIGH", count=high_cnt, percentage=float(round((high_cnt / total) * 100.0, 2)))
    ]

    return ChurnDistributionResponse(
        contract_distribution=contract_items,
        risk_category_distribution=risk_items
    )

@router.get(
    "/feature-importance",
    response_model=List[FeatureImportanceItem],
    summary="Get Model Feature Importance List",
    description="Retrieve ranked feature importance metrics extracted from the trained churn classifier."
)
def get_feature_importance():
    return DashboardService._load_top_feature_importance()

@router.get(
    "/revenue-trend",
    response_model=List[RevenueTrendItem],
    summary="Get Monthly Revenue Trend",
    description="Retrieve historical monthly revenue aggregations."
)
def get_revenue_trend(db: Session = Depends(get_db)):
    data = TransactionRepository.get_monthly_revenue_trend(db)
    return [
        RevenueTrendItem(
            year_month=str(d["year_month"]),
            total_txns=int(d["total_txns"]),
            monthly_revenue=float(d["monthly_revenue"])
        )
        for d in data
    ]
