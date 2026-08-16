"""
Price Elasticity Service Module.

Provides product-level price elasticity summaries while strictly masking true_elasticity ground truth.
"""

from typing import List, Optional, Dict, Any
import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.repositories.product_repository import ProductRepository
from backend.schemas.elasticity import ElasticitySummaryResponse, ElasticityItemSchema

class ElasticityService:
    """Service layer for price elasticity data retrieval."""

    @staticmethod
    def get_elasticity_summary(
        db: Session,
        model_loader,
        category: Optional[str] = None,
        elasticity_category: Optional[str] = None
    ) -> ElasticitySummaryResponse:
        """
        Retrieve product-level price elasticity metrics.
        Strictly excludes true_elasticity ground truth.
        """
        if not model_loader.elasticity_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Price elasticity model is currently unavailable."
            )

        df_estimates = model_loader.elasticity_estimates_df.copy()
        if df_estimates.empty:
            return ElasticitySummaryResponse(items=[], total=0, mean_elasticity=0.0)

        # Filters
        if category:
            df_estimates = df_estimates[df_estimates["product_category"].str.lower() == category.lower()]
        if elasticity_category:
            df_estimates = df_estimates[df_estimates["elasticity_category"].str.lower() == elasticity_category.lower()]

        items = []
        for _, row in df_estimates.iterrows():
            item = ElasticityItemSchema(
                product_id=str(row["product_id"]),
                product_category=str(row.get("product_category", "General")),
                base_price=float(row.get("base_price", 0.0)),
                estimated_elasticity=float(round(row["estimated_elasticity"], 4)),
                elasticity_category=str(row["elasticity_category"]),
                std_error=float(round(row["std_error"], 4)) if "std_error" in row and not pd.isna(row["std_error"]) else None,
                p_value=float(round(row["p_value"], 6)) if "p_value" in row and not pd.isna(row["p_value"]) else None,
                conf_int_lower=float(round(row["conf_int_lower"], 4)) if "conf_int_lower" in row and not pd.isna(row["conf_int_lower"]) else None,
                conf_int_upper=float(round(row["conf_int_upper"], 4)) if "conf_int_upper" in row and not pd.isna(row["conf_int_upper"]) else None
            )
            items.append(item)

        mean_ela = float(round(df_estimates["estimated_elasticity"].mean(), 4)) if not df_estimates.empty else 0.0

        return ElasticitySummaryResponse(
            items=items,
            total=len(items),
            mean_elasticity=mean_ela
        )
