"""
ML Model Loader Singleton.

Pre-loads churn pipeline and elasticity model artifacts into memory during application startup.
"""

import os
import joblib
import logging
from typing import Dict, Any, Optional
import numpy as np
import pandas as pd
from backend.core.config import settings

logger = logging.getLogger("backend.ml.model_loader")

class ModelLoader:
    """Singleton wrapper for managing serialized joblib ML models."""

    def __init__(self):
        self.churn_pipeline: Optional[Any] = None
        self.elasticity_artifact: Optional[Dict[str, Any]] = None
        self.elasticity_estimates_df: Optional[pd.DataFrame] = None
        self._churn_model_loaded: bool = False
        self._elasticity_model_loaded: bool = False

    def load_models(self) -> None:
        """Load churn classifier and price elasticity joblib models at application startup."""
        churn_path = settings.CHURN_MODEL_PATH
        elasticity_path = settings.ELASTICITY_MODEL_PATH

        # 1. Load Churn Classifier Pipeline
        if os.path.exists(churn_path):
            try:
                self.churn_pipeline = joblib.load(churn_path)
                self._churn_model_loaded = True
                logger.info(f"Successfully loaded churn classifier from '{churn_path}'.")
            except Exception as e:
                logger.error(f"Failed to load churn model from '{churn_path}': {e}")
                self._churn_model_loaded = False
        else:
            logger.warning(f"Churn model file not found at '{churn_path}'.")
            self._churn_model_loaded = False

        # 2. Load Price Elasticity Artifact
        if os.path.exists(elasticity_path):
            try:
                self.elasticity_artifact = joblib.load(elasticity_path)
                if isinstance(self.elasticity_artifact, dict) and "estimates" in self.elasticity_artifact:
                    self.elasticity_estimates_df = pd.DataFrame(self.elasticity_artifact["estimates"])
                else:
                    self.elasticity_estimates_df = pd.DataFrame()
                self._elasticity_model_loaded = True
                logger.info(f"Successfully loaded elasticity model from '{elasticity_path}'.")
            except Exception as e:
                logger.error(f"Failed to load elasticity model from '{elasticity_path}': {e}")
                self._elasticity_model_loaded = False
        else:
            logger.warning(f"Elasticity model file not found at '{elasticity_path}'.")
            self._elasticity_model_loaded = False

    @property
    def is_loaded(self) -> bool:
        """Check if both churn and elasticity models are loaded successfully."""
        return self._churn_model_loaded and self._elasticity_model_loaded

    @property
    def churn_loaded(self) -> bool:
        return self._churn_model_loaded

    @property
    def elasticity_loaded(self) -> bool:
        return self._elasticity_model_loaded

    def predict_churn_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Run churn probability inference using pre-loaded pipeline.

        Parameters:
        -----------
        X : pd.DataFrame
            DataFrame containing customer attributes.

        Returns:
        --------
        np.ndarray of churn probabilities (floats between 0.0 and 1.0).
        """
        if not self._churn_model_loaded or self.churn_pipeline is None:
            raise RuntimeError("Churn ML model is not loaded or unavailable.")

        # Full pipeline accepts raw features and executes feature engineering + preprocessor + classifier
        probs = self.churn_pipeline.predict_proba(X)[:, 1]
        return probs

    def get_elasticity_estimate(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve estimated elasticity metrics for a target product."""
        if not self._elasticity_model_loaded or self.elasticity_estimates_df is None or self.elasticity_estimates_df.empty:
            raise RuntimeError("Price elasticity model is not loaded or unavailable.")

        row = self.elasticity_estimates_df[self.elasticity_estimates_df["product_id"] == product_id]
        if row.empty:
            return None
        return row.iloc[0].to_dict()

# Global Singleton Instance
model_loader = ModelLoader()
