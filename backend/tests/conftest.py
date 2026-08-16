"""
Pytest configuration and FastAPI TestClient fixture.
"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

@pytest.fixture(scope="session")
def client():
    """FastAPI TestClient fixture with lifespan startup execution."""
    with TestClient(app) as test_client:
        yield test_client
