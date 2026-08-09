"""
Generate video thumbnails.
"""

from pathlib import Path

from app.services.transcription.timestamp_parser import seconds_to_ffmpeg_timestamp
from app.services.video.ffmpeg_service import run_command
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_thumbnail(video_path: Path, output_path: Path, timestamp_seconds: float = 0.0) -> Path:
    """
    Capture a single frame from `video_path` at `timestamp_seconds` and
    save it as a JPEG thumbnail at `output_path`.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    await run_command([
        "ffmpeg",
        "-y",
        "-ss", seconds_to_ffmpeg_timestamp(timestamp_seconds),
        "-i", str(video_path),
        "-frames:v", "1",
        "-q:v", "2",
        str(output_path),
    ])

    logger.info("Generated thumbnail for %s at %.2fs -> %s", video_path, timestamp_seconds, output_path)
    return output_path
