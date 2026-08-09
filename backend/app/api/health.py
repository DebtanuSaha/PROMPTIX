"""
Health API.

Simple endpoint used by load balancers, uptime monitors, and the frontend
to verify the API (and its database connection) is up and running.
"""

from fastapi import APIRouter

from app.database.mongodb import is_connected
from app.models.common import HealthResponse
from app.services.utils.config import settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthResponse, summary="Health check")
async def health_check() -> HealthResponse:
    """Return the current health status of the API and its dependencies."""
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        app_env=settings.app_env,
        database_connected=is_connected(),
    )
