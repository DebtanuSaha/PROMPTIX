"""
Pydantic models describing AI-generated social media content
(LinkedIn posts, Instagram captions, Twitter/X threads, hashtags, etc).
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field

from app.services.utils.helpers import generate_uuid, utc_now


class Platform(str, Enum):
    """Supported social media platforms."""

    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"


class ContentStatus(str, Enum):
    """Lifecycle states a content generation job can be in."""

    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    FAILED = "failed"


class ContentBase(BaseModel):
    """Fields common to content representations."""

    video_id: str = Field(..., description="ID of the source video")
    platform: Platform = Field(..., description="Target social media platform")


class ContentCreate(ContentBase):
    """Fields required to create a new generated-content record."""

    content_id: str = Field(default_factory=generate_uuid)
    status: ContentStatus = ContentStatus.PENDING
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ContentInDB(ContentCreate):
    """Representation of a content document as stored in MongoDB."""

    text: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    error_message: Optional[str] = None


class ContentResponse(BaseModel):
    """Representation of generated content returned to API clients."""

    content_id: str
    video_id: str
    platform: Platform
    status: ContentStatus
    text: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ContentListResponse(BaseModel):
    """Response wrapper for a list of generated content items for a video."""

    video_id: str
    total: int
    content: List[ContentResponse]
