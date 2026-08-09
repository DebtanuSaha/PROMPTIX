"""
Detect the best/most engaging moments in a video for clip generation.
"""

from typing import List, TypedDict

from app.services.ai import llm_service, prompt_templates
from app.services.ai.response_parser import extract_json
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_MAX_HIGHLIGHTS = 5
DEFAULT_MIN_CLIP_DURATION = 15.0
DEFAULT_MAX_CLIP_DURATION = 90.0


class Highlight(TypedDict):
    start_time: float
    end_time: float
    reason: str
    score: float


def _format_transcript(transcript_segments: list) -> str:
    """Turn a list of {start, end, text} dicts into a plain-text block with timestamps."""
    lines = []
    for seg in transcript_segments:
        lines.append(f"[{seg['start']:.1f}-{seg['end']:.1f}] {seg['text']}")
    return "\n".join(lines)


def _validate_and_clean(
    raw_highlights: list,
    video_duration: float,
    max_highlights: int,
    min_clip_duration: float,
    max_clip_duration: float,
) -> List[Highlight]:
    """
    Enforce, in code, what the prompt only asks for: valid time ranges,
    reasonable clip lengths, and the requested cap on highlight count.

    The LLM is asked nicely to follow these rules, but nothing stops it
    from ignoring them (returning too many highlights, backwards or
    out-of-bounds timestamps, a 3-second or a 10-minute "highlight").
    This is the actual enforcement layer.

    When the model returns a short or invalid window, we fall back to a
    safe clip window instead of dropping the result entirely and leaving
    the pipeline with no clips to generate.
    """
    cleaned: List[Highlight] = []

    for item in raw_highlights:
        try:
            start_time = float(item["start_time"])
            end_time = float(item["end_time"])
        except (KeyError, TypeError, ValueError):
            logger.warning("Dropping highlight with missing/invalid timestamps: %s", item)
            continue

        if end_time <= start_time:
            logger.warning("Dropping highlight with end <= start: %s", item)
            continue

        # Clamp to the actual video length rather than trusting the LLM's math.
        start_time = max(0.0, start_time)
        end_time = min(video_duration, end_time) if video_duration else end_time

        duration = end_time - start_time
        if duration < min_clip_duration:
            fallback_end_time = min(video_duration, start_time + min_clip_duration)
            if fallback_end_time <= start_time:
                logger.warning(
                    "Unable to create a fallback clip for highlight %s; skipping it",
                    item,
                )
                continue
            logger.warning(
                "Highlight shorter than %.0fs (%.1fs); using fallback window %.1fs-%.1fs: %s",
                min_clip_duration,
                duration,
                start_time,
                fallback_end_time,
                item,
            )
            end_time = fallback_end_time
            duration = end_time - start_time

        if duration > max_clip_duration:
            # Trim instead of dropping - still a usable clip, just capped.
            logger.info(
                "Trimming highlight longer than %.0fs (%.1fs) down to the cap",
                max_clip_duration, duration,
            )
            end_time = start_time + max_clip_duration

        cleaned.append(
            Highlight(
                start_time=start_time,
                end_time=end_time,
                reason=str(item.get("reason", "")),
                score=float(item.get("score", 0.0)),
            )
        )

    # Highest-scoring first, then cap to the requested count.
    cleaned.sort(key=lambda h: h["score"], reverse=True)
    return cleaned[:max_highlights]


async def detect_highlights(
    transcript_segments: list,
    max_highlights: int = DEFAULT_MAX_HIGHLIGHTS,
    min_clip_duration: float = DEFAULT_MIN_CLIP_DURATION,
    max_clip_duration: float = DEFAULT_MAX_CLIP_DURATION,
) -> List[Highlight]:
    """
    Analyze transcript segments and return a ranked list of highlight
    windows suitable for short-form clips.

    `max_highlights` is both sent to the LLM as an instruction AND
    enforced in code afterward, since the LLM won't always comply
    exactly with the requested count or duration bounds.
    """
    transcript_text = _format_transcript(transcript_segments)
    video_duration = transcript_segments[-1]["end"] if transcript_segments else 0.0

    prompt = prompt_templates.HIGHLIGHT_DETECTION_PROMPT.format(
        transcript=transcript_text,
        max_highlights=max_highlights,
        min_duration=int(min_clip_duration),
        max_duration=int(max_clip_duration),
    )
    raw = await llm_service.generate_completion(prompt)
    raw_highlights = extract_json(raw)

    if not isinstance(raw_highlights, list):
        raise llm_service.LLMServiceError("Expected a JSON array of highlights from the LLM")

    highlights = _validate_and_clean(
        raw_highlights, video_duration, max_highlights, min_clip_duration, max_clip_duration
    )

    logger.info(
        "Highlight detection: LLM returned %d, %d passed validation (max_highlights=%d)",
        len(raw_highlights), len(highlights), max_highlights,
    )
    return highlights
