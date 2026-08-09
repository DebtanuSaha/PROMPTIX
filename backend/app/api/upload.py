"""
Upload API.

Handle video uploads: validate, persist to disk, and create a video
record in the database with an initial status of "uploaded".
"""

from fastapi import APIRouter, HTTPException, UploadFile, status

from app.database.repository import insert_document
from app.database.schemas import Collections
from app.models.video import VideoCreate, VideoStatus, VideoUploadResponse
from app.services.storage.storage_service import StorageError, storage_service
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post(
    "",
    response_model=VideoUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a video file",
)
async def upload_video(file: UploadFile) -> VideoUploadResponse:
    """
    Upload a video file for later processing.

    The file is validated (extension + size), streamed to disk, and a
    corresponding video record is created in the database.
    """
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No filename provided")

    try:
        stored_filename, storage_path, size_bytes = await storage_service.save_upload(file)
    except StorageError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    try:
        storage_service.validate_video_file(file.filename, size_bytes)
    except StorageError as exc:
        storage_service.delete_file(storage_service.get_upload_path(stored_filename))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    video = VideoCreate(
        original_filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=size_bytes,
        stored_filename=stored_filename,
        storage_path=storage_path,
        status=VideoStatus.UPLOADED,
    )

    await insert_document(Collections.VIDEOS, video.model_dump(mode="json"))
    logger.info("Video uploaded: video_id=%s filename=%s", video.video_id, file.filename)

    return VideoUploadResponse(
        video_id=video.video_id,
        original_filename=video.original_filename,
        size_bytes=video.size_bytes,
        status=video.status,
    )
