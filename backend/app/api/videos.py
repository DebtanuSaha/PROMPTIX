"""
Video API.

Return metadata and pipeline progress for a single uploaded video. This
is the single endpoint to poll during/after processing instead of
inferring progress indirectly from /clips, /transcript, and /content.
"""

from fastapi import APIRouter, HTTPException, Query,status

from app.database.repository import find_one, find_all
from app.database.schemas import Collections
from app.models.video import VideoResponse,VideoListResponse

router = APIRouter(prefix="/videos", tags=["Videos"])


@router.get(
    "",
    response_model=VideoListResponse,
    summary="List all uploaded videos, newest first",
)
async def list_videos(
    limit: int = Query(50, ge=1, le=200, description="Max number of videos to return"),
) -> VideoListResponse:
    """
    Return a lightweight list of every uploaded video, most recent
    first. Intended for history/dashboard views - use GET
    /videos/{video_id} for full detail on a single video.
    """
    docs = await find_all(Collections.VIDEOS, sort_field="created_at", descending=True, limit=limit)
    return VideoListResponse(total=len(docs), videos=docs)


@router.get(
    "/{video_id}",
    response_model=VideoResponse,
    summary="Get a video's status and pipeline progress",
)
async def get_video(video_id: str) -> VideoResponse:
    """
    Return the current status, pipeline stage/progress, and metadata
    for a single video.
    """
    doc = await find_one(Collections.VIDEOS, "video_id", video_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    return VideoResponse(**doc)
