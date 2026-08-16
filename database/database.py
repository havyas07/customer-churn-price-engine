"""
Database Session & Connection Management Module.

Creates SQLAlchemy 2.0 Engine with connection pooling and provides SessionLocal sessionmaker.
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session
from database.config import DATABASE_URL

# Create robust SQLAlchemy Engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=False
)

# Session factory for generating database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a transactional database session.
    Ensures session is closed after request completion.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
