"""
Preprocessing and Feature Engineering Module.

Provides scikit-learn compatible transformers for:
- Engineered feature extraction (spend per month, support ticket rate, inactivity ratio)
- Outlier clipping using Interquartile Range (IQR) bounds fit on training data
- Unified ColumnTransformer preprocessing pipeline for numerical & categorical features
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

class FeatureEngineer(BaseEstimator, TransformerMixin):
    """Engineers domain-specific features without target leakage."""

    def __init__(self):
        pass

    def fit(self, X: pd.DataFrame, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X_out = X.copy()

        # 1. Spend per month ratio
        if "total_spend" in X_out.columns and "tenure_months" in X_out.columns:
            tenure_safe = np.maximum(X_out["tenure_months"].values, 1.0)
            X_out["spend_per_month"] = (X_out["total_spend"].values / tenure_safe).round(2)

        # 2. Annualized support ticket rate
        if "support_tickets_raised" in X_out.columns and "tenure_months" in X_out.columns:
            years_tenure = X_out["tenure_months"].values / 12.0 + 0.1
            X_out["support_ticket_rate"] = (X_out["support_tickets_raised"].values / years_tenure).round(2)

        # 3. Inactivity ratio (months inactive)
        if "last_transaction_days_ago" in X_out.columns:
            X_out["inactivity_ratio"] = (X_out["last_transaction_days_ago"].values / 30.0).round(2)

        return X_out

class IQRClipper(BaseEstimator, TransformerMixin):
    """Clips numerical values to [Q1 - k*IQR, Q3 + k*IQR] bounds learned during fit()."""

    def __init__(self, factor: float = 1.5):
        self.factor = factor
        self.lower_bounds_ = {}
        self.upper_bounds_ = {}

    def fit(self, X, y=None):
        X_df = pd.DataFrame(X)
        for col in X_df.columns:
            q1 = X_df[col].quantile(0.25)
            q3 = X_df[col].quantile(0.75)
            iqr = q3 - q1
            self.lower_bounds_[col] = q1 - self.factor * iqr
            self.upper_bounds_[col] = q3 + self.factor * iqr
        return self

    def transform(self, X):
        X_df = pd.DataFrame(X).copy()
        for col in X_df.columns:
            if col in self.lower_bounds_:
                X_df[col] = np.clip(X_df[col], self.lower_bounds_[col], self.upper_bounds_[col])
        return X_df.values

def build_preprocessing_pipeline(
    numeric_features: list,
    categorical_features: list
) -> ColumnTransformer:
    """
    Construct ColumnTransformer for numerical and categorical preprocessing.

    Numerical Pipeline:
    - Median Imputer
    - IQR Outlier Clipper
    - StandardScaler

    Categorical Pipeline:
    - Most Frequent Imputer
    - OneHotEncoder (handle_unknown='ignore')
    """
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("clipper", IQRClipper(factor=2.5)),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric_features),
            ("categorical", categorical_pipeline, categorical_features)
        ],
        remainder="drop"
    )

    return preprocessor
