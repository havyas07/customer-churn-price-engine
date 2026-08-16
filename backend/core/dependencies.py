"""
FastAPI Dependencies Module.

Provides database session generators and ML model loader dependencies.
"""

from typing import Generator
from sqlalchemy.orm import Session
from database.database import SessionLocal
from backend.ml.model_loader import model_loader

def get_db() -> Generator[Session, None, None]:
    """FastAPI transactional database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_model_loader():
    """FastAPI ML Model Loader dependency."""
    return model_loader
