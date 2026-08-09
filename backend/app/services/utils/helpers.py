"""
General-purpose utility/helper functions shared across the application.
"""

import os
import uuid
from datetime import datetime, timezone
from pathlib import Path


def generate_uuid() -> str:
    """Generate a unique identifier string."""
    return str(uuid.uuid4())


def utc_now() -> datetime:
    """Return the current UTC timestamp (timezone-aware)."""
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    """Return the current UTC timestamp as an ISO-8601 string."""
    return utc_now().isoformat()


def get_file_extension(filename: str) -> str:
    """Return the lowercase file extension (including the dot), e.g. '.mp4'."""
    return Path(filename).suffix.lower()


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from a filename."""
    base_name = os.path.basename(filename)
    safe_chars = "-_. "
    cleaned = "".join(
        c for c in base_name if c.isalnum() or c in safe_chars
    ).strip()
    return cleaned or "file"

def build_unique_filename(original_filename: str) -> str:
    """Build a unique, filesystem-safe filename, preserving the original extension."""
    extension = get_file_extension(original_filename)
    return f"{generate_uuid()}{extension}"


def ensure_directory(path: str) -> Path:
    """Ensure a directory exists (creating it and parents if necessary)."""
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def human_readable_size(num_bytes: int) -> str:
    """Convert a byte count into a human-readable string (e.g. '12.3 MB')."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
