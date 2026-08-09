"""
Clean and format raw transcript output.

NOTE: Not implemented yet - this defines the intended interface only.
"""

from typing import List

from app.services.utils.logger import get_logger

logger = get_logger(__name__)


def clean_transcript(segments: List[dict]) -> List[dict]:
    """
    Clean raw transcript segments: remove filler words, fix casing/
    punctuation, merge fragmented segments, etc.

    TODO: Implement text cleaning/normalization logic.
    """
    raise NotImplementedError("Transcript cleaning is not implemented yet.")


def transcript_to_plain_text(segments: List[dict]) -> str:
    """
    Flatten timestamped transcript segments into a single plain-text string.

    TODO: Implement once transcription is available.
    """
    raise NotImplementedError("Transcript formatting is not implemented yet.")
