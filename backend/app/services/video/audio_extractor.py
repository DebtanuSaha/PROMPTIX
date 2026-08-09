"""
Extract audio from an uploaded video.

Produces a mono, 16kHz MP3 - a small file that's well suited for
Groq's Whisper transcription API (whisper_service.py).
"""

from pathlib import Path

from app.services.video.ffmpeg_service import run_command
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def extract_audio(video_path: Path, output_path: Path) -> Path:
    """
    Extract the audio track from a video file and save it as an MP3
    at `output_path`. Downmixes to mono at 16kHz, which is plenty for
    speech transcription and keeps upload size small.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    await run_command([
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vn",
        "-acodec", "libmp3lame",
        "-ar", "16000",
        "-ac", "1",
        "-q:a", "4",
        str(output_path),
    ])

    logger.info("Extracted audio %s -> %s", video_path, output_path)
    return output_path
