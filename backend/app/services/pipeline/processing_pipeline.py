"""
Orchestrates the full AI content-repurposing pipeline for one video.

See run_pipeline() docstring for the full step list. This version adds
a configurable `max_clips` parameter, threaded through from the
/process API endpoint down to highlight detection.
"""

import asyncio
import json
import traceback
from pathlib import Path
from typing import Optional

from app.database.repository import insert_document, update_document
from app.database.schemas import Collections
from app.models.clip import ClipCreate, ClipStatus
from app.models.content import ContentCreate, ContentStatus, Platform
from app.models.video import VideoStatus
from app.services.ai import (
    hashtag_generator,
    highlight_detector,
    instagram_generator,
    linkedin_generator,
    twitter_generator,
)
from app.services.storage.storage_service import storage_service
from app.services.transcription.whisper_service import transcribe_audio
from app.services.utils.helpers import utc_now
from app.services.utils.logger import get_logger
from app.services.video import audio_extractor, ffmpeg_service, subtitle_generator, thumbnail_generator

logger = get_logger(__name__)

MAX_CONCURRENT_CLIPS = 2
LLM_MAX_ATTEMPTS = 3
LLM_BACKOFF_BASE_SECONDS = 2.0
DEFAULT_MAX_CLIPS = 5


# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------

async def _retry_with_backoff(coro_fn, *args, attempts: int = LLM_MAX_ATTEMPTS, **kwargs):
    """Call an async function, retrying on any exception with exponential backoff."""
    last_exc: Optional[Exception] = None
    for attempt in range(1, attempts + 1):
        try:
            return await coro_fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt == attempts:
                break
            wait_seconds = LLM_BACKOFF_BASE_SECONDS * (2 ** (attempt - 1))
            logger.warning(
                "%s failed (attempt %d/%d): %s - retrying in %.0fs",
                getattr(coro_fn, "__name__", "call"), attempt, attempts, exc, wait_seconds,
            )
            await asyncio.sleep(wait_seconds)
    raise last_exc


async def _set_video_status(video_id: str, status: VideoStatus, error_message: Optional[str] = None) -> None:
    updates = {"status": status, "updated_at": utc_now().isoformat()}
    if error_message is not None:
        updates["error_message"] = error_message
    await update_document(Collections.VIDEOS, "video_id", video_id, updates)


def _describe_exception(exc: Exception) -> str:
    """
    Return a human-readable description of an exception, guaranteed to
    be non-empty. Some exceptions (asyncio.TimeoutError, some network
    library exceptions) stringify to "" when raised without arguments,
    which produces a useless, blank error_message otherwise.
    """
    message = str(exc).strip()
    if message:
        return f"{type(exc).__name__}: {message}"
    return f"{type(exc).__name__} (no additional details - check backend logs for the full traceback)"


async def _set_progress(video_id: str, stage: str, percent: int) -> None:
    logger.info("Video %s progress: %s (%d%%)", video_id, stage, percent)
    await update_document(
        Collections.VIDEOS,
        "video_id",
        video_id,
        {"pipeline_stage": stage, "pipeline_progress": percent, "updated_at": utc_now().isoformat()},
    )


def _slice_transcript_for_clip(segments: list, start_time: float, end_time: float) -> list:
    """Return transcript segments overlapping [start_time, end_time), shifted to clip-local time."""
    sliced = []
    for seg in segments:
        seg_start, seg_end = float(seg["start"]), float(seg["end"])
        if seg_end <= start_time or seg_start >= end_time:
            continue
        sliced.append({
            "start": max(0.0, seg_start - start_time),
            "end": min(end_time, seg_end) - start_time,
            "text": seg["text"],
        })
    return sliced


# ----------------------------------------------------------------------
# Clip generation (bounded concurrency)
# ----------------------------------------------------------------------

async def _process_one_clip(
    video_id: str, video_path: Path, highlight: dict, transcript_segments: list, semaphore: asyncio.Semaphore
) -> None:
    """Generate a clip + thumbnail + subtitle-burned version for one highlight, and store it."""
    start_time = float(highlight["start_time"])
    end_time = float(highlight["end_time"])

    clip = ClipCreate(
        video_id=video_id,
        start_time=start_time,
        end_time=end_time,
        title=highlight.get("reason"),
        status=ClipStatus.GENERATING,
    )
    await insert_document(Collections.CLIPS, clip.model_dump(mode="json"))

    async with semaphore:
        try:
            raw_clip_filename = f"{clip.clip_id}_raw.mp4"
            raw_clip_path = storage_service.get_clip_path(raw_clip_filename)
            await ffmpeg_service.extract_clip(video_path, start_time, end_time, raw_clip_path)

            thumbnail_filename = f"{clip.clip_id}.jpg"
            thumbnail_path = storage_service.get_thumbnail_path(thumbnail_filename)
            await thumbnail_generator.generate_thumbnail(
                raw_clip_path, thumbnail_path, timestamp_seconds=(end_time - start_time) / 2
            )

            subtitle_filename = None
            clip_segments = _slice_transcript_for_clip(transcript_segments, start_time, end_time)
            final_clip_filename = f"{clip.clip_id}.mp4"
            final_clip_path = storage_service.get_clip_path(final_clip_filename)

            if clip_segments:
                subtitle_filename = f"{clip.clip_id}.srt"
                subtitle_path = storage_service.get_subtitle_path(subtitle_filename)
                subtitle_generator.generate_subtitle_file(clip_segments, subtitle_path)
                await subtitle_generator.burn_subtitles(raw_clip_path, subtitle_path, final_clip_path)
                storage_service.delete_file(raw_clip_path)
            else:
                final_clip_path = raw_clip_path
                final_clip_filename = raw_clip_filename

            duration = await ffmpeg_service.get_video_duration(final_clip_path)

            await update_document(
                Collections.CLIPS,
                "clip_id",
                clip.clip_id,
                {
                    "status": ClipStatus.READY,
                    "file_path": final_clip_filename,
                    "thumbnail_path": thumbnail_filename,
                    "subtitle_path": subtitle_filename,
                    "duration_seconds": duration,
                    "updated_at": utc_now().isoformat(),
                },
            )
            logger.info("Clip %s ready for video %s", clip.clip_id, video_id)
        except Exception as exc:  # noqa: BLE001
            logger.error("Clip %s failed for video %s: %s", clip.clip_id, video_id, exc)
            await update_document(
                Collections.CLIPS,
                "clip_id",
                clip.clip_id,
                {"status": ClipStatus.FAILED, "error_message": _describe_exception(exc), "updated_at": utc_now().isoformat()},
            )


async def _generate_all_clips(video_id: str, video_path: Path, highlights: list, segments: list) -> None:
    """Generate clips for every highlight, running up to MAX_CONCURRENT_CLIPS at once."""
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_CLIPS)
    tasks = [
        _process_one_clip(video_id, video_path, highlight, segments, semaphore)
        for highlight in highlights
    ]
    await asyncio.gather(*tasks, return_exceptions=True)


# ----------------------------------------------------------------------
# Social content generation (parallel across platforms)
# ----------------------------------------------------------------------

async def _generate_platform_content(video_id: str, platform: Platform, transcript_text: str) -> None:
    content = ContentCreate(video_id=video_id, platform=platform, status=ContentStatus.GENERATING)
    await insert_document(Collections.CONTENT, content.model_dump(mode="json"))

    try:
        if platform == Platform.LINKEDIN:
            text = await _retry_with_backoff(linkedin_generator.generate_linkedin_post, transcript_text)
        elif platform == Platform.INSTAGRAM:
            text = await _retry_with_backoff(instagram_generator.generate_instagram_caption, transcript_text)
        else:
            tweets = await _retry_with_backoff(twitter_generator.generate_twitter_thread, transcript_text)
            text = "\n\n".join(tweets)

        hashtags = await _retry_with_backoff(hashtag_generator.generate_hashtags, text, platform=platform.value)

        await update_document(
            Collections.CONTENT,
            "content_id",
            content.content_id,
            {"status": ContentStatus.READY, "text": text, "hashtags": hashtags, "updated_at": utc_now().isoformat()},
        )
        logger.info("%s content ready for video %s", platform.value, video_id)
    except Exception as exc:  # noqa: BLE001
        logger.error("%s content failed for video %s: %s", platform.value, video_id, exc)
        await update_document(
            Collections.CONTENT,
            "content_id",
            content.content_id,
            {"status": ContentStatus.FAILED, "error_message": _describe_exception(exc), "updated_at": utc_now().isoformat()},
        )


async def _generate_all_platform_content(video_id: str, transcript_text: str) -> None:
    await asyncio.gather(
        *(
            _generate_platform_content(video_id, platform, transcript_text)
            for platform in (Platform.LINKEDIN, Platform.INSTAGRAM, Platform.TWITTER)
        ),
        return_exceptions=True,
    )


# ----------------------------------------------------------------------
# Main pipeline
# ----------------------------------------------------------------------

async def run_pipeline(video_id: str, stored_filename: str, max_clips: int = DEFAULT_MAX_CLIPS) -> None:
    """
    Run the full pipeline for one video:
      1. Extract audio
      2. Transcribe (Whisper via Groq)
      3. Save transcript
      4. Detect up to `max_clips` highlight moments (LLM, validated/clamped in code)
      5. Generate a clip + thumbnail + burned-subtitle version per highlight (bounded concurrency)
      6. Generate LinkedIn/Instagram/Twitter content + hashtags, in parallel
      7. Mark the video completed (or failed, with an error message)

    `max_clips` controls how many highlight clips get generated - pass a
    higher number for longer source videos with more distinct moments.
    """
    logger.info("Pipeline started for video_id=%s (max_clips=%d)", video_id, max_clips)
    await _set_video_status(video_id, VideoStatus.PROCESSING)

    video_path = storage_service.get_upload_path(stored_filename)
    audio_path = storage_service.upload_dir / f"{video_id}.mp3"

    try:
        await _set_progress(video_id, "extracting_audio", 10)
        await audio_extractor.extract_audio(video_path, audio_path)

        await _set_progress(video_id, "transcribing", 30)
        segments = await _retry_with_backoff(transcribe_audio, audio_path)
        transcript_text = " ".join(seg["text"] for seg in segments)

        storage_service.delete_file(audio_path)

        transcript_path = storage_service.get_transcript_path(f"{video_id}.json")
        transcript_path.write_text(json.dumps(segments, indent=2), encoding="utf-8")

        await _set_progress(video_id, "detecting_highlights", 45)
        highlights = await _retry_with_backoff(
            highlight_detector.detect_highlights, segments, max_highlights=max_clips
        )
        if not highlights:
            logger.warning("No highlights detected for video %s; skipping clip generation", video_id)

        await _set_progress(video_id, "generating_clips", 60)
        await _generate_all_clips(video_id, video_path, highlights, segments)

        await _set_progress(video_id, "generating_social_content", 85)
        await _generate_all_platform_content(video_id, transcript_text)

        duration = await ffmpeg_service.get_video_duration(video_path)
        await update_document(
            Collections.VIDEOS,
            "video_id",
            video_id,
            {
                "status": VideoStatus.COMPLETED,
                "duration_seconds": duration,
                "pipeline_stage": "completed",
                "pipeline_progress": 100,
                "updated_at": utc_now().isoformat(),
            },
        )
        logger.info("Pipeline completed for video_id=%s (%d clips generated)", video_id, len(highlights))

    except Exception as exc:  # noqa: BLE001
        logger.error("Pipeline failed for video_id=%s: %s\n%s", video_id, exc, traceback.format_exc())
        await _set_video_status(video_id, VideoStatus.FAILED, error_message=_describe_exception(exc))
        await update_document(Collections.VIDEOS, "video_id", video_id, {"pipeline_stage": "failed"})