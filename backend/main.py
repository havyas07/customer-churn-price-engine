"""
FastAPI Application Entrypoint.

Configures application lifespan, CORS middleware, health diagnostics, router registration,
and global exception handling.
"""

import sys
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.core.dependencies import get_db, get_model_loader
from backend.api.v1.router import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("backend.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event context manager for application startup and shutdown."""
    logger.info("Initializing Customer Churn & Price Elasticity Decision Engine Backend...")

    # Load ML models into memory once at startup
    model_loader = get_model_loader()
    model_loader.load_models()

    if model_loader.is_loaded:
        logger.info("ML models successfully loaded and ready for inference.")
    else:
        logger.warning("One or more ML models failed to load during startup.")

    yield

    logger.info("Shutting down backend services...")

# Initialize FastAPI Application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Production-quality REST API backend connecting React frontend to PostgreSQL database and ML Decision Engine models.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS Middleware Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    logger.error(f"Unhandled Exception on '{request.url.path}': {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please contact system administrator."}
    )

# Register API v1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Health Diagnostics Endpoint
@app.get(
    "/health",
    tags=["Health Diagnostics"],
    summary="Application Health Diagnostics",
    description="Verifies database connectivity and ML model load status."
)
def health_check(
    db: Session = Depends(get_db),
    model_loader = Depends(get_model_loader)
) -> Dict[str, Any]:
    """
    Real health check verifying PostgreSQL connection and ML model load status.
    """
    db_status = "disconnected"
    try:
        db.execute(text("SELECT 1;"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"Health check DB ping failure: {e}")
        db_status = f"error: {str(e)}"

    models_status = "loaded" if model_loader.is_loaded else "unloaded"

    is_healthy = (db_status == "connected") and model_loader.is_loaded
    http_code = status.HTTP_200_OK if is_healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=http_code,
        content={
            "status": "healthy" if is_healthy else "unhealthy",
            "database": db_status,
            "models": models_status
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
