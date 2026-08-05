"""
Health Check API Endpoint.
"""

from fastapi import APIRouter
from app.core.config import settings
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def get_health() -> HealthResponse:
    """Return health status and version of the API."""
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
    )
