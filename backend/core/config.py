"""
Backend Configuration Module.

Loads environment settings for database connection, ML model paths, CORS origins, and risk thresholds.
"""

import os
from typing import List
from dotenv import load_dotenv
from database.config import get_database_url

# Load environment variables from .env file at project root
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
env_path = os.path.join(root_dir, ".env")
load_dotenv(dotenv_path=env_path)

def get_env_list(key: str, default: List[str]) -> List[str]:
    val = os.getenv(key)
    if not val:
        return default
    return [item.strip() for item in val.split(",") if item.strip()]

class Settings:
    PROJECT_NAME: str = "Customer Churn & Price Elasticity Decision Engine"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Project Root
    ROOT_DIR: str = root_dir

    # Database
    DATABASE_URL: str = get_database_url()

    # ML Models
    CHURN_MODEL_PATH: str = os.getenv(
        "CHURN_MODEL_PATH",
        os.path.join(root_dir, "models", "churn_model.joblib")
    )
    ELASTICITY_MODEL_PATH: str = os.getenv(
        "ELASTICITY_MODEL_PATH",
        os.path.join(root_dir, "models", "elasticity_model.joblib")
    )

    # CORS
    CORS_ORIGINS: List[str] = get_env_list(
    "CORS_ORIGINS",
    [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "https://customer-churn-price-engine.vercel.app"
    ]
)

    # Risk Thresholds
    RISK_THRESHOLDS = {
        "low": 0.30,
        "high": 0.60
    }

settings = Settings()
