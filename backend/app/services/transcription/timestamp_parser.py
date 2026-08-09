"""
Process and format timestamp information.
"""

import re

from app.services.utils.logger import get_logger

logger = get_logger(__name__)


def seconds_to_srt_timestamp(seconds: float) -> str:
    """
    Convert a float number of seconds into an SRT-formatted timestamp
    string, e.g. 90.5 -> '00:01:30,500'.
    """
    if seconds < 0:
        seconds = 0.0

    total_ms = round(seconds * 1000)
    hours, remainder_ms = divmod(total_ms, 3_600_000)
    minutes, remainder_ms = divmod(remainder_ms, 60_000)
    secs, millis = divmod(remainder_ms, 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def seconds_to_ffmpeg_timestamp(seconds: float) -> str:
    """
    Convert a float number of seconds into an ffmpeg-friendly timestamp
    string, e.g. 90.5 -> '00:01:30.500'. Used for -ss/-to arguments.
    """
    if seconds < 0:
        seconds = 0.0

    hours, remainder = divmod(seconds, 3600)
    minutes, remainder = divmod(remainder, 60)
    return f"{int(hours):02d}:{int(minutes):02d}:{remainder:06.3f}"


_TIMESTAMP_RANGE_RE = re.compile(
    r"^\s*(\d{1,2}:\d{2}:\d{2}(?:[.,]\d+)?)\s*-\s*(\d{1,2}:\d{2}:\d{2}(?:[.,]\d+)?)\s*$"
)


def _timestamp_to_seconds(timestamp: str) -> float:
    timestamp = timestamp.replace(",", ".")
    hours, minutes, secs = timestamp.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(secs)


def parse_timestamp_range(raw_range: str) -> tuple[float, float]:
    """
    Parse a human-provided timestamp range (e.g. '00:01:10-00:01:40')
    into a (start_seconds, end_seconds) tuple.
    """
    match = _TIMESTAMP_RANGE_RE.match(raw_range)
    if not match:
        raise ValueError(
            f"Invalid timestamp range '{raw_range}'. Expected format: "
            "'HH:MM:SS-HH:MM:SS' (e.g. '00:01:10-00:01:40')."
        )

    start = _timestamp_to_seconds(match.group(1))
    end = _timestamp_to_seconds(match.group(2))

    if end <= start:
        raise ValueError(f"End time must be after start time in range '{raw_range}'.")

    return start, end
