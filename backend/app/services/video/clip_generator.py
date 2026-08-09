"""
Generate short clips from a list of highlight timestamps.
"""

from pathlib import Path
from typing import List, TypedDict

from app.services.video import ffmpeg_service
from app.services.utils.helpers import generate_uuid
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class GeneratedClip(TypedDict):
    start_time: float
    end_time: float
    file_path: Path


async def generate_clips(video_path: Path, timestamps: List[dict], output_dir: Path) -> List[GeneratedClip]:
    """
    Generate one short clip per {start_time, end_time, ...} entry in
    `timestamps`, saving each into `output_dir`.

    Clips that fail to generate are skipped (and logged) rather than
    aborting the whole batch, so one bad timestamp doesn't block the
    rest of the pipeline.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    results: List[GeneratedClip] = []

    for entry in timestamps:
        start_time = float(entry["start_time"])
        end_time = float(entry["end_time"])
        output_path = output_dir / f"{generate_uuid()}.mp4"

        try:
            await ffmpeg_service.extract_clip(video_path, start_time, end_time, output_path)
        except Exception as exc:  # noqa: BLE001
            logger.error(
                "Skipping clip %.2fs-%.2fs due to error: %s", start_time, end_time, exc
            )
            continue

        results.append(
            GeneratedClip(start_time=start_time, end_time=end_time, file_path=output_path)
        )

    logger.info("Generated %d/%d clips for %s", len(results), len(timestamps), video_path)
    return results
