"""
Common FFmpeg utility functions.

Runs ffmpeg/ffprobe via the plain synchronous `subprocess` module,
wrapped in asyncio.to_thread() - deliberately NOT using asyncio's
native subprocess support (asyncio.create_subprocess_exec).

Why: asyncio.create_subprocess_exec() requires a ProactorEventLoop on
Windows; under a SelectorEventLoop it raises a bare, message-less
NotImplementedError. Which event loop implementation is actually active
can depend on uvicorn's --reload subprocess machinery, other installed
libraries, and Windows-specific quirks that are hard to fully control
from application code. Using plain `subprocess.run()` in a worker
thread via asyncio.to_thread() sidesteps this entirely: regular
subprocess.run() doesn't care about asyncio's event loop type at all,
so this works identically regardless of Proactor vs Selector, on
Windows, Linux, or macOS.

Requires the `ffmpeg` and `ffprobe` binaries to be on PATH. The
Dockerfile already installs ffmpeg via apt; if running locally without
Docker, install it from https://ffmpeg.org/download.html and make sure
it's on PATH.
"""

import asyncio
import json
import subprocess
from pathlib import Path
from typing import Optional

from app.services.transcription.timestamp_parser import seconds_to_ffmpeg_timestamp
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class FFmpegError(Exception):
    """Raised when an ffmpeg/ffprobe subprocess fails."""


def _run_command_sync(args: list[str]) -> tuple[str, str]:
    """
    Synchronous subprocess call. Only ever invoked via
    asyncio.to_thread() from run_command() below - never called
    directly from async code, so it can never block the event loop.
    """
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError as exc:
        raise FFmpegError(
            f"'{args[0]}' was not found on PATH. Make sure ffmpeg is installed."
        ) from exc

    if result.returncode != 0:
        logger.error("Command failed (%s): %s", args[0], result.stderr[-2000:])
        raise FFmpegError(f"{args[0]} exited with code {result.returncode}: {result.stderr[-500:]}")

    return result.stdout, result.stderr


async def run_command(args: list[str]) -> tuple[str, str]:
    """
    Run a subprocess command in a worker thread and return
    (stdout, stderr) as decoded strings. Raises FFmpegError on a
    non-zero exit code.
    """
    logger.debug("Running command: %s", " ".join(args))
    return await asyncio.to_thread(_run_command_sync, args)


async def get_video_duration(video_path: Path) -> Optional[float]:
    """
    Return the duration of a video file in seconds, or None if it
    could not be determined.
    """
    try:
        stdout, _ = await run_command([
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json",
            str(video_path),
        ])
        data = json.loads(stdout)
        duration = data.get("format", {}).get("duration")
        return float(duration) if duration is not None else None
    except (FFmpegError, ValueError, json.JSONDecodeError) as exc:
        logger.warning("Could not determine duration for %s: %s", video_path, exc)
        return None


async def has_audio_stream(video_path: Path) -> bool:
    """Return whether `video_path` contains at least one audio stream."""
    try:
        stdout, _ = await run_command([
            "ffprobe",
            "-v", "error",
            "-select_streams", "a",
            "-show_entries", "stream=index",
            "-of", "json",
            str(video_path),
        ])
        data = json.loads(stdout)
        return len(data.get("streams", [])) > 0
    except (FFmpegError, json.JSONDecodeError) as exc:
        logger.warning("Could not check for audio streams in %s: %s", video_path, exc)
        return False


async def get_video_metadata(video_path: Path) -> dict:
    """
    Return basic metadata (resolution, codec, fps, duration, audio
    presence) for a video. Returns an empty dict if metadata could not
    be read.
    """
    try:
        stdout, _ = await run_command([
            "ffprobe",
            "-v", "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
            "-of", "json",
            str(video_path),
        ])
        data = json.loads(stdout)

        streams = data.get("streams", [])
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        audio_stream_count = sum(1 for s in streams if s.get("codec_type") == "audio")

        fps = None
        raw_fps = video_stream.get("avg_frame_rate")
        if raw_fps and raw_fps != "0/0":
            num, _, den = raw_fps.partition("/")
            if den and int(den) != 0:
                fps = round(int(num) / int(den), 2)

        return {
            "duration_seconds": float(data.get("format", {}).get("duration", 0) or 0),
            "size_bytes": int(data.get("format", {}).get("size", 0) or 0),
            "width": video_stream.get("width"),
            "height": video_stream.get("height"),
            "video_codec": video_stream.get("codec_name"),
            "audio_codec": audio_stream.get("codec_name"),
            "audio_stream_count": audio_stream_count,
            "fps": fps,
        }
    except (FFmpegError, ValueError, json.JSONDecodeError) as exc:
        logger.warning("Could not read metadata for %s: %s", video_path, exc)
        return {}


async def extract_clip(video_path: Path, start_time: float, end_time: float, output_path: Path) -> Path:
    """
    Extract a sub-clip from `video_path` between `start_time` and
    `end_time` (both in seconds), saving it to `output_path`.

    Re-encodes (rather than stream-copying) so the cut lands exactly on
    the requested timestamps instead of snapping to the nearest keyframe.

    Explicitly maps the first video stream and, if present, the first
    audio stream (0:a:0), and logs a warning (rather than silently
    producing a mute clip) if the source has no audio at all.
    """
    if end_time <= start_time:
        raise ValueError("end_time must be greater than start_time")

    duration = end_time - start_time
    output_path.parent.mkdir(parents=True, exist_ok=True)

    source_has_audio = await has_audio_stream(video_path)
    if not source_has_audio:
        logger.warning(
            "Source video has no audio stream - clip %s will be silent: %s",
            output_path.name, video_path,
        )

    args = [
        "ffmpeg",
        "-y",
        "-ss", seconds_to_ffmpeg_timestamp(start_time),
        "-i", str(video_path),
        "-t", f"{duration:.3f}",
        "-map", "0:v:0",
    ]
    if source_has_audio:
        args += ["-map", "0:a:0"]
    args += [
        "-c:v", "libx264",
        "-preset", "fast",
        "-c:a", "aac",
        "-movflags", "+faststart",
        str(output_path),
    ]

    await run_command(args)

    logger.info(
        "Extracted clip %.2fs-%.2fs -> %s (audio=%s)",
        start_time, end_time, output_path, source_has_audio,
    )
    return output_path