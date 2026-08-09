"""
Shared Pydantic models used across multiple routers.
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from app.services.utils.helpers import utc_now


class HealthResponse(BaseModel):
    """Response returned by the health check endpoint."""

    status: str = Field(..., description="Overall API status, e.g. 'ok'")
    app_name: str
    app_env: str
    timestamp: datetime = Field(default_factory=utc_now)
    database_connected: bool


class ErrorResponse(BaseModel):
    """Standard error response shape."""

    detail: str
    error_code: Optional[str] = None


class MessageResponse(BaseModel):
    """Generic simple message response."""

    message: str
    data: Optional[Any] = None
