"""
Database Configuration Module.

Loads environment variables from .env and exposes validated database settings.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file at project root
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
env_path = os.path.join(root_dir, ".env")
load_dotenv(dotenv_path=env_path)

DEFAULT_DB_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/churn_engine"

def get_database_url() -> str:
    """
    Retrieve and validate the PostgreSQL connection string.

    Raises:
    -------
    ValueError: If DATABASE_URL environment variable is missing or empty.
    """
    db_url = os.getenv("DATABASE_URL", DEFAULT_DB_URL)

    if not db_url or not db_url.strip():
        raise ValueError(
            "CRITICAL: DATABASE_URL environment variable is missing or empty. "
            "Please copy .env.example to .env and configure valid PostgreSQL credentials."
        )

    # Convert legacy postgres:// to postgresql+psycopg:// if needed
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif db_url.startswith("postgresql://") and "+psycopg" not in db_url:
        db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)

    return db_url.strip()

DATABASE_URL = get_database_url()
