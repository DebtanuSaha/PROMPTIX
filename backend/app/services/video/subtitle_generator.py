"""
Burn subtitles into videos, and generate .srt subtitle files from
transcript segments.
"""

from pathlib import Path

from app.services.transcription.timestamp_parser import seconds_to_srt_timestamp
from app.services.video.ffmpeg_service import run_command
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


def generate_subtitle_file(transcript_segments: list, output_path: Path) -> Path:
    """
    Convert transcript segments (list of {start, end, text} dicts) into
    a standard .srt subtitle file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    for index, segment in enumerate(transcript_segments, start=1):
        start = seconds_to_srt_timestamp(float(segment["start"]))
        end = seconds_to_srt_timestamp(float(segment["end"]))
        text = str(segment["text"]).strip()

        lines.append(str(index))
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")  # blank line between entries

    output_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Generated subtitle file: %s (%d entries)", output_path, len(transcript_segments))
    return output_path


def _escape_subtitles_path(path: Path) -> str:
    """
    Escape a filesystem path for use inside ffmpeg's `subtitles` filter,
    which treats ':' and '\\' specially (particularly on Windows paths).
    """
    escaped = str(path).replace("\\", "/").replace(":", "\\:")
    return escaped


async def burn_subtitles(video_path: Path, subtitle_path: Path, output_path: Path) -> Path:
    """
    Burn a subtitle (.srt) file into a video, producing a new video file
    with the subtitles rendered directly into the frames.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    subtitles_filter = f"subtitles='{_escape_subtitles_path(subtitle_path)}'"

    await run_command([
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vf", subtitles_filter,
        "-c:v", "libx264",
        "-preset", "fast",
        "-c:a", "copy",
        str(output_path),
    ])

    logger.info("Burned subtitles into %s -> %s", video_path, output_path)
    return output_path
