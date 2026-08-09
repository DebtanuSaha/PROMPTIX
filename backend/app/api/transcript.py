"""
Result API - Transcript.

Return transcript data for a given source video, read from the JSON
file the pipeline writes to outputs/transcripts/{video_id}.json.
"""

import json

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.database.repository import find_one
from app.database.schemas import Collections
from app.models.video import VideoStatus
from app.services.storage.storage_service import storage_service
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/transcript", tags=["Results - Transcript"])


class TranscriptSegmentResponse(BaseModel):
    start: float
    end: float
    text: str


class TranscriptResponse(BaseModel):
    video_id: str
    status: VideoStatus
    full_text: str | None = None
    segments: list[TranscriptSegmentResponse] = []


@router.get(
    "/{video_id}",
    response_model=TranscriptResponse,
    summary="Get the transcript for a video",
)
async def get_transcript(video_id: str) -> TranscriptResponse:
    """
    Return the transcript for a given video, if available. Reads the
    JSON file the pipeline writes at outputs/transcripts/{video_id}.json
    once transcription has completed.
    """
    video = await find_one(Collections.VIDEOS, "video_id", video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    transcript_path = storage_service.get_transcript_path(f"{video_id}.json")

    if not transcript_path.is_file():
        # Not an error - transcription may not have run yet, may have
        # produced no speech, or the video may have failed before
        # reaching this stage.
        return TranscriptResponse(video_id=video_id, status=video["status"], full_text=None, segments=[])

    try:
        raw_segments = json.loads(transcript_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Could not read transcript file for video %s: %s", video_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transcript file exists but could not be read",
        ) from exc

    segments = [
        TranscriptSegmentResponse(start=seg["start"], end=seg["end"], text=seg["text"])
        for seg in raw_segments
    ]
    full_text = " ".join(seg["text"] for seg in raw_segments) if raw_segments else None

    return TranscriptResponse(
        video_id=video_id,
        status=video["status"],
        full_text=full_text,
        segments=segments,
    )