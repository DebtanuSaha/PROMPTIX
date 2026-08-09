"""
Pydantic models describing a generated short-form video clip.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from app.services.utils.helpers import generate_uuid, utc_now


class ClipStatus(str, Enum):
    """Lifecycle states a clip can be in."""

    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    FAILED = "failed"


class ClipBase(BaseModel):
    """Fields common to clip representations."""

    video_id: str = Field(..., description="ID of the source video")
    start_time: float = Field(..., ge=0, description="Clip start time in seconds")
    end_time: float = Field(..., gt=0, description="Clip end time in seconds")
    title: Optional[str] = Field(None, description="Short descriptive title for the clip")


class ClipCreate(ClipBase):
    """Fields required to create a new clip record."""

    clip_id: str = Field(default_factory=generate_uuid)
    status: ClipStatus = ClipStatus.PENDING
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ClipInDB(ClipCreate):
    """Representation of a clip document as stored in MongoDB."""

    file_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    subtitle_path: Optional[str] = None
    duration_seconds: Optional[float] = None
    error_message: Optional[str] = None


class ClipResponse(BaseModel):
    """Representation of a clip returned to API clients."""

    clip_id: str
    video_id: str
    title: Optional[str] = None
    start_time: float
    end_time: float
    duration_seconds: Optional[float] = None
    status: ClipStatus
    file_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    subtitle_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ClipListResponse(BaseModel):
    """Response wrapper for a list of clips belonging to a video."""

    video_id: str
    total: int
    clips: list[ClipResponse]
