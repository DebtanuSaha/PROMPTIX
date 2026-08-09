"""
Storage service.

Handles saving uploaded files to disk and resolving paths for generated
output artifacts (clips, subtitles, thumbnails, transcripts, posts).

This is plain filesystem storage for now; it could later be swapped for
S3 / GCS / Azure Blob without changing the calling code, since callers
only interact with the methods below.
"""

from pathlib import Path
from typing import BinaryIO

import aiofiles
from fastapi import UploadFile

from app.services.utils.config import settings
from app.services.utils.helpers import (
    build_unique_filename,
    ensure_directory,
    get_file_extension,
    sanitize_filename,
)
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class StorageError(Exception):
    """Raised when a storage operation fails or is not permitted."""


class StorageService:
    """Manages reading/writing files under the upload and output directories."""

    def __init__(self) -> None:
        self.upload_dir = ensure_directory(settings.upload_dir)
        self.output_dir = ensure_directory(settings.output_dir)

        # Output sub-directories, matching the project's folder structure.
        self.clips_dir = ensure_directory(self.output_dir / "clips")
        self.subtitles_dir = ensure_directory(self.output_dir / "subtitles")
        self.thumbnails_dir = ensure_directory(self.output_dir / "thumbnails")
        self.transcripts_dir = ensure_directory(self.output_dir / "transcripts")
        self.posts_dir = ensure_directory(self.output_dir / "posts")

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def validate_video_file(self, filename: str, size_bytes: int) -> None:
        """Raise StorageError if the file does not meet upload requirements."""
        extension = get_file_extension(filename)
        if extension not in settings.allowed_video_extensions_list:
            allowed = ", ".join(settings.allowed_video_extensions_list)
            raise StorageError(
                f"Unsupported file extension '{extension}'. Allowed: {allowed}"
            )

        if size_bytes > settings.max_upload_size_bytes:
            raise StorageError(
                f"File exceeds maximum allowed size of {settings.max_upload_size_mb} MB"
            )

    # ------------------------------------------------------------------
    # Upload handling
    # ------------------------------------------------------------------
    async def save_upload(self, upload_file: UploadFile) -> tuple[str, str, int]:
        """
        Stream an UploadFile to disk in chunks.

        Returns a tuple of (stored_filename, storage_path, size_bytes).
        """
        original_filename = sanitize_filename(upload_file.filename or "video")
        stored_filename = build_unique_filename(original_filename)
        destination = self.upload_dir / stored_filename

        size_bytes = 0
        chunk_size = 1024 * 1024  # 1 MB

        try:
            async with aiofiles.open(destination, "wb") as out_file:
                while True:
                    chunk = await upload_file.read(chunk_size)
                    if not chunk:
                        break
                    size_bytes += len(chunk)
                    if size_bytes > settings.max_upload_size_bytes:
                        raise StorageError(
                            f"File exceeds maximum allowed size of "
                            f"{settings.max_upload_size_mb} MB"
                        )
                    await out_file.write(chunk)
        except StorageError:
            self._safe_delete(destination)
            raise
        except Exception as exc:  # noqa: BLE001
            self._safe_delete(destination)
            logger.error("Failed to save uploaded file: %s", exc)
            raise StorageError("Failed to save uploaded file") from exc
        finally:
            await upload_file.close()

        logger.info("Saved upload '%s' -> '%s' (%d bytes)", original_filename, destination, size_bytes)
        return stored_filename, str(destination), size_bytes

    # ------------------------------------------------------------------
    # Path resolution helpers
    # ------------------------------------------------------------------
    def get_upload_path(self, stored_filename: str) -> Path:
        return self.upload_dir / stored_filename

    def get_clip_path(self, filename: str) -> Path:
        return self.clips_dir / filename

    def get_subtitle_path(self, filename: str) -> Path:
        return self.subtitles_dir / filename

    def get_thumbnail_path(self, filename: str) -> Path:
        return self.thumbnails_dir / filename

    def get_transcript_path(self, filename: str) -> Path:
        return self.transcripts_dir / filename

    def get_post_path(self, filename: str) -> Path:
        return self.posts_dir / filename

    def file_exists(self, path: Path) -> bool:
        return path.is_file()

    def delete_file(self, path: Path) -> bool:
        """Delete a file if it exists. Returns True if a file was removed."""
        if path.is_file():
            path.unlink()
            return True
        return False

    def _safe_delete(self, path: Path) -> None:
        try:
            if path.exists():
                path.unlink()
        except OSError:
            logger.warning("Could not clean up partial file: %s", path)


storage_service = StorageService()
