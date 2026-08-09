"""
Result API - Clips.

Return generated short video clips for a given source video.
"""

from fastapi import APIRouter, HTTPException, status

from app.database.repository import find_many, find_one
from app.database.schemas import Collections
from app.models.clip import ClipListResponse, ClipResponse
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/clips", tags=["Results - Clips"])


@router.get(
    "/{video_id}",
    response_model=ClipListResponse,
    summary="List generated clips for a video",
)
async def list_clips(video_id: str) -> ClipListResponse:
    """Return all clips generated for the given video."""
    video = await find_one(Collections.VIDEOS, "video_id", video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    clip_docs = await find_many(Collections.CLIPS, "video_id", video_id)
    clips = [
        ClipResponse(
            clip_id=doc["clip_id"],
            video_id=doc["video_id"],
            title=doc.get("title"),
            start_time=doc["start_time"],
            end_time=doc["end_time"],
            duration_seconds=doc.get("duration_seconds"),
            status=doc["status"],
            file_url=f"/outputs/clips/{doc['file_path']}" if doc.get("file_path") else None,
            thumbnail_url=f"/outputs/thumbnails/{doc['thumbnail_path']}" if doc.get("thumbnail_path") else None,
            subtitle_url=f"/outputs/subtitles/{doc['subtitle_path']}" if doc.get("subtitle_path") else None,
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )
        for doc in clip_docs
    ]

    return ClipListResponse(video_id=video_id, total=len(clips), clips=clips)


@router.get(
    "/{video_id}/{clip_id}",
    response_model=ClipResponse,
    summary="Get a single generated clip",
)
async def get_clip(video_id: str, clip_id: str) -> ClipResponse:
    """Return a single clip belonging to the given video."""
    doc = await find_one(Collections.CLIPS, "clip_id", clip_id)
    if doc is None or doc.get("video_id") != video_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    return ClipResponse(
        clip_id=doc["clip_id"],
        video_id=doc["video_id"],
        title=doc.get("title"),
        start_time=doc["start_time"],
        end_time=doc["end_time"],
        duration_seconds=doc.get("duration_seconds"),
        status=doc["status"],
        file_url=f"/outputs/clips/{doc['file_path']}" if doc.get("file_path") else None,
        thumbnail_url=f"/outputs/thumbnails/{doc['thumbnail_path']}" if doc.get("thumbnail_path") else None,
        subtitle_url=f"/outputs/subtitles/{doc['subtitle_path']}" if doc.get("subtitle_path") else None,
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
