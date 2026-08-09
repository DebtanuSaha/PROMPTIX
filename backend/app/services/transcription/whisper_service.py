"""
Convert speech to text (transcription), via Groq's hosted Whisper API.

Runs the actual API call inside a worker thread (asyncio.to_thread)
so it can never block the FastAPI event loop, with a hard timeout so a
stalled network call fails loudly instead of hanging.
"""

import asyncio
from pathlib import Path
from typing import List, TypedDict

from app.services.ai.llm_service import LLMServiceError
from app.services.utils.config import settings
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

TRANSCRIPTION_TIMEOUT_SECONDS = 300  # 5 minutes


class TranscriptSegment(TypedDict):
    start: float
    end: float
    text: str


def _transcribe_sync(audio_path: Path) -> dict:
    """
    Synchronous transcription call. Only ever invoked via
    asyncio.to_thread() from transcribe_audio() below.

    Returns the raw response as a dict (via model_dump()) rather than
    the SDK's response object directly, so downstream code isn't
    coupled to the SDK's attribute-vs-dict access pattern, and so we
    can log/inspect exactly what came back for debugging.
    """
    from groq import Groq  # imported lazily, package is optional at startup

    client = Groq(api_key=settings.groq_api_key)

    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            file=(audio_path.name, audio_file.read()),
            model="whisper-large-v3",
            response_format="verbose_json",
            # Explicitly request segment-level timestamps. Without this,
            # some API responses under verbose_json return the full
            # transcribed text but an empty `segments` array - a silent
            # failure mode that's otherwise very hard to spot, since the
            # API call itself succeeds with a 200 and valid-looking JSON.
            timestamp_granularities=["segment"],
        )

    # Normalize to a plain dict regardless of whether the SDK returns a
    # pydantic model, a dict-like object, or something else.
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if isinstance(response, dict):
        return response
    return dict(response)


async def transcribe_audio(audio_path: Path) -> List[TranscriptSegment]:
    """
    Transcribe an audio file into timestamped text segments using
    Groq's whisper-large-v3 model.
    """
    if not settings.groq_api_key:
        raise LLMServiceError(
            "GROQ_API_KEY is not configured - required for transcription."
        )

    logger.info("Transcribing audio: %s", audio_path)

    try:
        raw_response = await asyncio.wait_for(
            asyncio.to_thread(_transcribe_sync, audio_path),
            timeout=TRANSCRIPTION_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError as exc:
        raise LLMServiceError(
            f"Transcription timed out after {TRANSCRIPTION_TIMEOUT_SECONDS}s - "
            f"the audio file may be too large, or the network connection to Groq stalled."
        ) from exc

    full_text = raw_response.get("text", "")
    raw_segments = raw_response.get("segments") or []

    logger.info(
        "Groq transcription response: text_length=%d chars, segments=%d, duration=%s",
        len(full_text), len(raw_segments), raw_response.get("duration"),
    )

    if not raw_segments:
        if full_text.strip():
            # The API DID transcribe real speech (full_text is non-empty)
            # but returned no segment-level timestamps. Rather than
            # silently continuing with an empty list (which is what
            # caused this exact bug), fail loudly with the actual
            # transcribed text visible in the error, so it's obvious
            # this is a segments-formatting issue, not "no speech found".
            raise LLMServiceError(
                f"Groq returned transcribed text ({len(full_text)} chars) but no "
                f"segment timestamps. Raw text preview: {full_text[:200]!r}. "
                f"This usually means the API response format changed - check "
                f"the Groq API docs for the current verbose_json/segments shape."
            )
        # Genuinely no speech detected - this is a legitimate outcome
        # for e.g. silent or music-only audio, not a bug.
        logger.warning(
            "No speech detected in audio (empty text and no segments): %s", audio_path
        )
        return []

    segments: List[TranscriptSegment] = [
        TranscriptSegment(
            start=float(seg["start"]),
            end=float(seg["end"]),
            text=str(seg["text"]).strip(),
        )
        for seg in raw_segments
    ]

    logger.info("Transcription complete: %d segments", len(segments))
    return segments