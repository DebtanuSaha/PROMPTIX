"""
Result API - Content.

Return generated social media content (LinkedIn, Instagram, Twitter/X)
for a given source video.
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.database.repository import find_many, find_one
from app.database.schemas import Collections
from app.models.content import ContentListResponse, ContentResponse, Platform
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/content", tags=["Results - Content"])


@router.get(
    "/{video_id}",
    response_model=ContentListResponse,
    summary="List generated social media content for a video",
)
async def list_content(
    video_id: str,
    platform: Optional[Platform] = Query(None, description="Filter by platform"),
) -> ContentListResponse:
    """Return all generated social media content for the given video."""
    video = await find_one(Collections.VIDEOS, "video_id", video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    docs = await find_many(Collections.CONTENT, "video_id", video_id)
    if platform is not None:
        docs = [doc for doc in docs if doc.get("platform") == platform]

    content = [
        ContentResponse(
            content_id=doc["content_id"],
            video_id=doc["video_id"],
            platform=doc["platform"],
            status=doc["status"],
            text=doc.get("text"),
            hashtags=doc.get("hashtags", []),
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )
        for doc in docs
    ]

    return ContentListResponse(video_id=video_id, total=len(content), content=content)


@router.get(
    "/{video_id}/{content_id}",
    response_model=ContentResponse,
    summary="Get a single generated content item",
)
async def get_content(video_id: str, content_id: str) -> ContentResponse:
    """Return a single generated content item belonging to the given video."""
    doc = await find_one(Collections.CONTENT, "content_id", content_id)
    if doc is None or doc.get("video_id") != video_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")

    return ContentResponse(
        content_id=doc["content_id"],
        video_id=doc["video_id"],
        platform=doc["platform"],
        status=doc["status"],
        text=doc.get("text"),
        hashtags=doc.get("hashtags", []),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
