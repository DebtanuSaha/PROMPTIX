"""
Process API.

Starts the complete AI processing pipeline for a previously uploaded
video (transcription -> highlight detection -> clip generation ->
social content generation).

The pipeline runs as a FastAPI BackgroundTask: this endpoint validates
the video, marks it queued, and returns immediately (202 Accepted) while
the actual work continues after the response is sent. Poll
GET /videos/{video_id} for status/progress, and /clips, /transcript,
/content for results.
"""

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, status

from app.database.repository import find_one, update_document
from app.database.schemas import Collections
from app.models.common import MessageResponse
from app.models.video import VideoStatus
from app.services.pipeline.processing_pipeline import DEFAULT_MAX_CLIPS, run_pipeline
from app.services.utils.helpers import utc_now
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/process", tags=["Process"])


@router.post(
    "/{video_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start the AI processing pipeline for a video",
)
async def start_processing(
    video_id: str,
    background_tasks: BackgroundTasks,
    max_clips: int = Query(
        DEFAULT_MAX_CLIPS,
        ge=1,
        le=15,
        description="Maximum number of highlight clips to generate from this video",
    ),
) -> MessageResponse:
    """
    Queue a video for AI processing and start the pipeline in the
    background: transcription, highlight detection, clip/thumbnail
    generation, and social content generation.

    `max_clips` controls how many highlight clips get generated (1-15,
    default 5). Short videos may naturally produce fewer than requested
    if there aren't enough distinct engaging moments - that's expected,
    not a bug.
    """
    video = await find_one(Collections.VIDEOS, "video_id", video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    if video["status"] in (VideoStatus.PROCESSING, VideoStatus.QUEUED):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Video is already queued or being processed",
        )

    await update_document(
        Collections.VIDEOS,
        "video_id",
        video_id,
        {"status": VideoStatus.QUEUED, "updated_at": utc_now().isoformat()},
    )

    background_tasks.add_task(run_pipeline, video_id, video["stored_filename"], max_clips)
    logger.info("Video queued for processing: video_id=%s max_clips=%d", video_id, max_clips)

    return MessageResponse(
        message="Video queued for processing. The pipeline is now running in the background.",
        data={"video_id": video_id, "status": VideoStatus.QUEUED, "max_clips": max_clips},
    )
