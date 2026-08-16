"""
Dashboard Service Module.

Computes high-level KPIs, Revenue at Risk, feature importance lists, and paginated high-risk customer tables.
"""

import os
import json
from typing import Dict, Any, List, Tuple
import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.repositories.customer_repository import CustomerRepository
from backend.repositories.product_repository import ProductRepository
from backend.repositories.transaction_repository import TransactionRepository
from backend.schemas.dashboard import (
    DashboardMetricsResponse, FeatureImportanceItem, HighRiskCustomerItem, HighRiskCustomersResponse
)
from ml.utils import categorize_risk

class DashboardService:
    """Service layer for business dashboard analytics."""

    @staticmethod
    def _load_top_feature_importance() -> List[FeatureImportanceItem]:
        """Load feature importances from reports/feature_importance.json."""
        fi_path = os.path.join(settings.ROOT_DIR, "reports", "feature_importance.json")
        if not os.path.exists(fi_path):
            return []

        try:
            with open(fi_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            items = []
            # Prefer logistic regression coefficients or random forest importances
            if "logistic_regression" in data:
                raw_list = data["logistic_regression"]
                for item in raw_list[:10]:
                    items.append(
                        FeatureImportanceItem(
                            feature=str(item["feature"]),
                            importance=float(round(item.get("abs_importance", 0.0), 4)),
                            coefficient=float(round(item.get("coefficient", 0.0), 4)),
                            odds_ratio=float(round(item.get("odds_ratio", 0.0), 4))
                        )
                    )
            elif "random_forest" in data:
                raw_list = data["random_forest"]
                for item in raw_list[:10]:
                    items.append(
                        FeatureImportanceItem(
                            feature=str(item["feature"]),
                            importance=float(round(item["importance"], 4))
                        )
                    )
            return items
        except Exception:
            return []

    @classmethod
    def get_dashboard_metrics(
        cls,
        db: Session,
        model_loader
    ) -> DashboardMetricsResponse:
        """Compute aggregated dashboard KPI metrics."""
        cust_summary = CustomerRepository.get_churn_breakdown(db)
        total_cust = cust_summary["total_customers"]
        avg_churn = cust_summary["churn_rate"]

        total_prod = ProductRepository.get_product_count(db)
        total_txns = TransactionRepository.get_transaction_count(db)
        total_rev = TransactionRepository.get_total_revenue(db)

        # Elasticity mean
        mean_ela = -1.25
        if model_loader.elasticity_loaded and model_loader.elasticity_estimates_df is not None and not model_loader.elasticity_estimates_df.empty:
            mean_ela = float(round(model_loader.elasticity_estimates_df["estimated_elasticity"].mean(), 4))

        # Run churn predictions on all customers to compute Revenue at Risk & High Risk Count
        customers, _ = CustomerRepository.get_all(db, skip=0, limit=10000)
        revenue_at_risk = 0.0
        high_risk_count = 0

        if customers and model_loader.churn_loaded:
            feat_list = []
            for c in customers:
                feat_list.append({
                    "tenure_months": c.tenure_months,
                    "monthly_charges": float(c.monthly_charges),
                    "total_spend": float(c.total_spend),
                    "contract_type": c.contract_type,
                    "support_tickets_raised": c.support_tickets_raised,
                    "discount_applied_pct": float(c.discount_applied_pct),
                    "usage_frequency": c.usage_frequency,
                    "last_transaction_days_ago": c.last_transaction_days_ago,
                    "price_change_pct": float(c.price_change_pct)
                })

            df_cust = pd.DataFrame(feat_list)
            probs = model_loader.predict_churn_proba(df_cust)

            for c, prob in zip(customers, probs):
                prob_f = float(prob)
                risk = categorize_risk(prob_f, settings.RISK_THRESHOLDS)
                if risk == "HIGH":
                    high_risk_count += 1

                # Revenue at Risk Formula: Expected annual revenue lost = annual_charges * churn_prob
                annual_charges = float(c.monthly_charges) * 12.0
                revenue_at_risk += annual_charges * prob_f

        top_fi = cls._load_top_feature_importance()

        return DashboardMetricsResponse(
            total_customer_count=total_cust,
            average_churn_rate=avg_churn,
            total_revenue=total_rev,
            revenue_at_risk=float(round(revenue_at_risk, 2)),
            mean_price_elasticity=mean_ela,
            high_risk_customer_count=high_risk_count,
            total_products=total_prod,
            total_transactions=total_txns,
            top_feature_importance=top_fi
        )

    @classmethod
    def get_high_risk_customers(
        cls,
        db: Session,
        model_loader,
        page: int = 1,
        size: int = 50,
        min_risk: str = "HIGH"
    ) -> HighRiskCustomersResponse:
        """Fetch high-risk customers sorted by predicted churn probability descending."""
        customers, total_cust = CustomerRepository.get_all(db, skip=0, limit=10000)

        if not customers or not model_loader.churn_loaded:
            return HighRiskCustomersResponse(items=[], total=0, page=page, size=size, pages=0)

        feat_list = []
        for c in customers:
            feat_list.append({
                "tenure_months": c.tenure_months,
                "monthly_charges": float(c.monthly_charges),
                "total_spend": float(c.total_spend),
                "contract_type": c.contract_type,
                "support_tickets_raised": c.support_tickets_raised,
                "discount_applied_pct": float(c.discount_applied_pct),
                "usage_frequency": c.usage_frequency,
                "last_transaction_days_ago": c.last_transaction_days_ago,
                "price_change_pct": float(c.price_change_pct)
            })

        df_cust = pd.DataFrame(feat_list)
        probs = model_loader.predict_churn_proba(df_cust)

        scored_items = []
        for c, prob in zip(customers, probs):
            prob_f = float(prob)
            risk = categorize_risk(prob_f, settings.RISK_THRESHOLDS)

            if min_risk == "HIGH" and risk != "HIGH":
                continue
            elif min_risk == "MEDIUM" and risk not in ("HIGH", "MEDIUM"):
                continue

            item = HighRiskCustomerItem(
                customer_id=c.customer_id,
                churn_probability=float(round(prob_f, 4)),
                risk_category=risk,
                tenure_months=c.tenure_months,
                monthly_charges=float(c.monthly_charges),
                total_spend=float(c.total_spend),
                contract_type=c.contract_type,
                support_tickets_raised=c.support_tickets_raised,
                usage_frequency=c.usage_frequency,
                last_transaction_days_ago=c.last_transaction_days_ago,
                price_change_pct=float(c.price_change_pct)
            )
            scored_items.append(item)

        # Sort by churn_probability DESC
        scored_items.sort(key=lambda x: x.churn_probability, reverse=True)

        total_matching = len(scored_items)
        pages = (total_matching + size - 1) // size if size > 0 else 0

        start_idx = (page - 1) * size
        end_idx = start_idx + size
        paged_items = scored_items[start_idx:end_idx]

        return HighRiskCustomersResponse(
            items=paged_items,
            total=total_matching,
            page=page,
            size=size,
            pages=pages
        )
