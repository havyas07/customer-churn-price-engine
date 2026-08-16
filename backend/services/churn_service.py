"""
Churn Prediction Service.

Coordinates customer retrieval, ML inference execution, and risk tier categorization.
"""

from typing import List, Dict, Any, Optional
import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.repositories.customer_repository import CustomerRepository
from backend.schemas.churn import CustomerInput, ChurnPredictionResult
from ml.utils import categorize_risk

REQUIRED_FEATURE_COLS = [
    "tenure_months", "monthly_charges", "total_spend", "contract_type",
    "support_tickets_raised", "discount_applied_pct", "usage_frequency",
    "last_transaction_days_ago", "price_change_pct"
]

class ChurnService:
    """Business logic service for customer churn risk predictions."""

    @staticmethod
    def _build_customer_feature_dict(cust_input: CustomerInput, db: Session) -> Dict[str, Any]:
        """Resolve customer features from DB lookup or raw request attributes."""
        if cust_input.customer_id:
            cust_db = CustomerRepository.get_by_id(db, cust_input.customer_id)
            if not cust_db:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Customer with ID '{cust_input.customer_id}' not found in database."
                )

            # Extract fields from database entity, overriding with explicitly provided input attributes if present
            feature_dict = {
                "tenure_months": cust_input.tenure_months if cust_input.tenure_months is not None else cust_db.tenure_months,
                "monthly_charges": cust_input.monthly_charges if cust_input.monthly_charges is not None else float(cust_db.monthly_charges),
                "total_spend": cust_input.total_spend if cust_input.total_spend is not None else float(cust_db.total_spend),
                "contract_type": cust_input.contract_type if cust_input.contract_type is not None else cust_db.contract_type,
                "support_tickets_raised": cust_input.support_tickets_raised if cust_input.support_tickets_raised is not None else cust_db.support_tickets_raised,
                "discount_applied_pct": cust_input.discount_applied_pct if cust_input.discount_applied_pct is not None else float(cust_db.discount_applied_pct),
                "usage_frequency": cust_input.usage_frequency if cust_input.usage_frequency is not None else cust_db.usage_frequency,
                "last_transaction_days_ago": cust_input.last_transaction_days_ago if cust_input.last_transaction_days_ago is not None else cust_db.last_transaction_days_ago,
                "price_change_pct": cust_input.price_change_pct if cust_input.price_change_pct is not None else float(cust_db.price_change_pct),
            }
        else:
            # Check all required features are present in raw input
            missing = [col for col in REQUIRED_FEATURE_COLS if getattr(cust_input, col, None) is None]
            if missing:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Missing required customer features for prediction: {missing}. Provide customer_id or complete attributes."
                )

            feature_dict = {col: getattr(cust_input, col) for col in REQUIRED_FEATURE_COLS}

        return feature_dict

    @classmethod
    def predict_churn(
        cls,
        cust_input: CustomerInput,
        db: Session,
        model_loader
    ) -> ChurnPredictionResult:
        """Predict churn probability and risk category for a single customer."""
        if not model_loader.churn_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Churn ML model is currently unavailable."
            )

        feature_dict = cls._build_customer_feature_dict(cust_input, db)
        df_input = pd.DataFrame([feature_dict])

        try:
            prob = float(model_loader.predict_churn_proba(df_input)[0])
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Churn ML model inference failure: {str(e)}"
            )

        risk_category = categorize_risk(prob, settings.RISK_THRESHOLDS)

        return ChurnPredictionResult(
            customer_id=cust_input.customer_id,
            churn_probability=round(prob, 4),
            risk_category=risk_category
        )

    @classmethod
    def predict_churn_batch(
        cls,
        cust_inputs: List[CustomerInput],
        db: Session,
        model_loader
    ) -> List[ChurnPredictionResult]:
        """Predict churn probability and risk category for a batch of customer records."""
        if not model_loader.churn_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Churn ML model is currently unavailable."
            )

        feature_list = []
        customer_ids = []

        for cust_input in cust_inputs:
            feature_dict = cls._build_customer_feature_dict(cust_input, db)
            feature_list.append(feature_dict)
            customer_ids.append(cust_input.customer_id)

        df_input = pd.DataFrame(feature_list)

        try:
            probs = model_loader.predict_churn_proba(df_input)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Batch churn ML model inference failure: {str(e)}"
            )

        results = []
        for cid, prob in zip(customer_ids, probs):
            prob_float = float(prob)
            risk = categorize_risk(prob_float, settings.RISK_THRESHOLDS)
            results.append(
                ChurnPredictionResult(
                    customer_id=cid,
                    churn_probability=round(prob_float, 4),
                    risk_category=risk
                )
            )

        return results
