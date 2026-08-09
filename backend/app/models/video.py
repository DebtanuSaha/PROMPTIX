"""
Pydantic models describing an uploaded video and its processing status.
"""

from datetime import datetime
from enum import Enum
from typing import List,Optional

from pydantic import BaseModel, Field

from app.services.utils.helpers import generate_uuid, utc_now


class VideoStatus(str, Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoBase(BaseModel):
    original_filename: str = Field(..., description="Original filename provided by the client")
    content_type: str = Field(..., description="MIME type of the uploaded file")
    size_bytes: int = Field(..., ge=0, description="File size in bytes")


class VideoCreate(VideoBase):
    video_id: str = Field(default_factory=generate_uuid)
    stored_filename: str = Field(..., description="Sanitized/unique filename on disk")
    storage_path: str = Field(..., description="Path to the file on disk")
    status: VideoStatus = VideoStatus.UPLOADED
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class VideoInDB(VideoCreate):
    duration_seconds: Optional[float] = None
    error_message: Optional[str] = None
    pipeline_stage: Optional[str] = None
    pipeline_progress: Optional[int] = None


class VideoResponse(BaseModel):
    video_id: str
    original_filename: str
    content_type: str
    size_bytes: int
    status: VideoStatus
    duration_seconds: Optional[float] = None
    error_message: Optional[str] = None
    pipeline_stage: Optional[str] = None
    pipeline_progress: Optional[int] = Field(None, ge=0, le=100)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class VideoUploadResponse(BaseModel):
    video_id: str
    original_filename: str
    size_bytes: int
    status: VideoStatus
    message: str = "Video uploaded successfully"


class VideoListItem(BaseModel):
    """
    Lightweight per-video summary for sidebar/history lists - deliberately
    excludes fields the list view doesn't need (error_message, content_type)
    to keep the payload small when many videos are listed at once.
    """

    video_id: str
    original_filename: str
    status: VideoStatus
    duration_seconds: Optional[float] = None
    pipeline_stage: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class VideoListResponse(BaseModel):
    total: int
    videos: List[VideoListItem]

