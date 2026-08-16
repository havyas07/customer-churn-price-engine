"""
Churn Prediction API Endpoint.

POST /api/v1/predict-churn
Supports single customer or batch churn probability prediction.
"""

from typing import Union, List
from fastapi import APIRouter, Depends, Body, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_db, get_model_loader
from backend.schemas.churn import (
    CustomerInput, BatchChurnPredictRequest, ChurnPredictionResult, BatchChurnPredictResponse
)
from backend.services.churn_service import ChurnService

router = APIRouter(tags=["Churn Prediction"])

@router.post(
    "/predict-churn",
    response_model=Union[ChurnPredictionResult, BatchChurnPredictResponse],
    summary="Predict Customer Churn Risk",
    description="Predict churn probability and risk tier (LOW, MEDIUM, HIGH) for a single customer or batch of customers."
)
def predict_churn(
    payload: Union[CustomerInput, BatchChurnPredictRequest, List[CustomerInput]] = Body(...),
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
):
    # Case 1: Batch request wrapped in BatchChurnPredictRequest
    if isinstance(payload, BatchChurnPredictRequest):
        results = ChurnService.predict_churn_batch(payload.customers, db, model_loader)
        return BatchChurnPredictResponse(predictions=results)

    # Case 2: Batch request sent as raw JSON array
    if isinstance(payload, list):
        results = ChurnService.predict_churn_batch(payload, db, model_loader)
        return BatchChurnPredictResponse(predictions=results)

    # Case 3: Single customer input
    return ChurnService.predict_churn(payload, db, model_loader)
