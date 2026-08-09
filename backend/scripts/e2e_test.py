"""
End-to-end test script for the AI Content Repurposing Platform.

Uploads a real video through the running FastAPI backend, triggers the
processing pipeline, polls until it finishes, and downloads/prints the
results (clips, transcript, LinkedIn/Instagram/Twitter content).

Usage:
    python scripts/e2e_test.py path/to/video.mp4
    python scripts/e2e_test.py path/to/video.mp4 --base-url http://localhost:8000
    python scripts/e2e_test.py path/to/video.mp4 --timeout 900
    python scripts/e2e_test.py path/to/video.mp4 --max-clips 8

Requires the `requests` package (see scripts/requirements-dev.txt):
    pip install -r scripts/requirements-dev.txt
"""

import argparse
import sys
import time
from pathlib import Path

import requests

API_PREFIX = "/api/v1"
POLL_INTERVAL_SECONDS = 5
DEFAULT_TIMEOUT_SECONDS = 600  # 10 minutes - long videos with many highlights take a while
DEFAULT_MAX_CLIPS = 5


def _fail(message: str) -> None:
    print(f"\n[FAILED] {message}")
    sys.exit(1)


def check_health(base_url: str) -> None:
    print("== Step 1: Health check ==")
    resp = requests.get(f"{base_url}{API_PREFIX}/health", timeout=10)
    resp.raise_for_status()
    data = resp.json()
    print(f"  status={data['status']} database_connected={data['database_connected']}")
    if not data["database_connected"]:
        print("  [WARNING] MongoDB is not connected - the API will still run using an "
              "in-memory fallback, but data won't persist across restarts.")


def upload_video(base_url: str, video_path: Path) -> str:
    print("\n== Step 2: Uploading video ==")
    print(f"  file: {video_path} ({video_path.stat().st_size / (1024 * 1024):.1f} MB)")

    with open(video_path, "rb") as f:
        files = {"file": (video_path.name, f, "video/mp4")}
        resp = requests.post(f"{base_url}{API_PREFIX}/upload", files=files, timeout=300)

    if resp.status_code != 201:
        _fail(f"Upload failed ({resp.status_code}): {resp.text}")

    data = resp.json()
    video_id = data["video_id"]
    print(f"  video_id={video_id} status={data['status']}")
    return video_id


def start_processing(base_url: str, video_id: str, max_clips: int) -> None:
    print("\n== Step 3: Starting processing pipeline ==")
    print(f"  max_clips={max_clips}")
    resp = requests.post(
        f"{base_url}{API_PREFIX}/process/{video_id}",
        params={"max_clips": max_clips},
        timeout=30,
    )
    if resp.status_code != 202:
        _fail(f"Failed to start processing ({resp.status_code}): {resp.text}")
    print(f"  {resp.json()['message']}")


def poll_until_done(base_url: str, video_id: str, timeout_seconds: int) -> dict:
    print("\n== Step 4: Polling for completion ==")
    start_time = time.time()
    last_stage = None

    while True:
        elapsed = time.time() - start_time
        if elapsed > timeout_seconds:
            _fail(
                f"Timed out after {timeout_seconds}s waiting for the pipeline to finish. "
                f"Check `docker compose logs -f backend` (or your uvicorn terminal) for details."
            )

        resp = requests.get(f"{base_url}{API_PREFIX}/videos/{video_id}", timeout=10)
        resp.raise_for_status()
        video = resp.json()

        stage = video.get("pipeline_stage")
        progress = video.get("pipeline_progress")
        status = video["status"]

        if stage != last_stage:
            progress_str = f"{progress}%" if progress is not None else "?"
            print(f"  [{elapsed:5.0f}s] status={status} stage={stage} progress={progress_str}")
            last_stage = stage

        if status == "completed":
            print(f"  Done in {elapsed:.0f}s")
            return video
        if status == "failed":
            _fail(f"Pipeline failed: {video.get('error_message', 'no error message recorded')}")

        time.sleep(POLL_INTERVAL_SECONDS)


def fetch_transcript(base_url: str, video_id: str) -> None:
    print("\n== Step 5: Transcript ==")
    resp = requests.get(f"{base_url}{API_PREFIX}/transcript/{video_id}", timeout=30)
    resp.raise_for_status()
    data = resp.json()
    segments = data.get("segments", [])
    print(f"  {len(segments)} segments")
    if segments:
        preview = " ".join(seg["text"] for seg in segments[:3])
        print(f"  preview: {preview[:200]}{'...' if len(preview) > 200 else ''}")


def fetch_and_download_clips(base_url: str, video_id: str, output_dir: Path) -> None:
    print("\n== Step 6: Clips ==")
    resp = requests.get(f"{base_url}{API_PREFIX}/clips/{video_id}", timeout=30)
    resp.raise_for_status()
    data = resp.json()
    clips = data.get("clips", [])
    print(f"  {data['total']} clip(s)")

    clips_dir = output_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    ready_count = 0
    failed_count = 0

    for clip in clips:
        status_label = clip["status"]
        window = f"{clip['start_time']:.1f}s-{clip['end_time']:.1f}s"
        print(f"  - clip_id={clip['clip_id']} status={status_label} window={window} "
              f"title={clip.get('title')!r}")

        if status_label != "ready":
            if status_label == "failed":
                failed_count += 1
                print(f"      [WARNING] this clip failed - check backend logs for clip_id={clip['clip_id']}")
            continue

        ready_count += 1
        for label, url_key, subdir in (
            ("video", "file_url", "video"),
            ("thumbnail", "thumbnail_url", "thumbnail"),
            ("subtitles", "subtitle_url", "subtitle"),
        ):
            url = clip.get(url_key)
            if not url:
                continue
            local_path = clips_dir / f"{clip['clip_id']}_{subdir}{Path(url).suffix}"
            _download_file(base_url, url, local_path)
            print(f"      downloaded {label} -> {local_path}")

    print(f"\n  summary: {ready_count} ready, {failed_count} failed, {len(clips)} total")


def fetch_content(base_url: str, video_id: str, output_dir: Path) -> None:
    print("\n== Step 7: Social content ==")
    resp = requests.get(f"{base_url}{API_PREFIX}/content/{video_id}", timeout=30)
    resp.raise_for_status()
    data = resp.json()
    items = data.get("content", [])
    print(f"  {data['total']} content item(s)")

    content_dir = output_dir / "content"
    content_dir.mkdir(parents=True, exist_ok=True)

    for item in items:
        platform = item["platform"]
        status_label = item["status"]
        print(f"\n  --- {platform} ({status_label}) ---")

        if status_label == "failed":
            print(f"  [WARNING] generation failed: {item.get('error_message')}")
            continue
        if status_label != "ready":
            continue

        text = item.get("text", "")
        hashtags = item.get("hashtags", [])
        print(f"  {text[:300]}{'...' if len(text) > 300 else ''}")
        print(f"  hashtags: {' '.join(hashtags)}")

        out_file = content_dir / f"{platform}.txt"
        out_file.write_text(f"{text}\n\n{' '.join(hashtags)}\n", encoding="utf-8")
        print(f"  saved -> {out_file}")


def _download_file(base_url: str, relative_url: str, local_path: Path) -> None:
    resp = requests.get(f"{base_url}{relative_url}", timeout=60)
    resp.raise_for_status()
    local_path.write_bytes(resp.content)


def main() -> None:
    parser = argparse.ArgumentParser(description="End-to-end test for the content repurposing pipeline")
    parser.add_argument("video_path", type=Path, help="Path to a real long-form video file to test with")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Backend base URL")
    parser.add_argument(
        "--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS,
        help="Max seconds to wait for the pipeline to finish (default: 600)",
    )
    parser.add_argument(
        "--max-clips", type=int, default=DEFAULT_MAX_CLIPS,
        help=f"Max number of highlight clips to generate, 1-15 (default: {DEFAULT_MAX_CLIPS})",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("e2e_output"),
        help="Local directory to save downloaded clips/content into (default: ./e2e_output)",
    )
    args = parser.parse_args()

    if not args.video_path.is_file():
        _fail(f"Video file not found: {args.video_path}")

    if not (1 <= args.max_clips <= 15):
        _fail(f"--max-clips must be between 1 and 15, got {args.max_clips}")

    base_url = args.base_url.rstrip("/")

    try:
        check_health(base_url)
        video_id = upload_video(base_url, args.video_path)
        start_processing(base_url, video_id, args.max_clips)
        poll_until_done(base_url, video_id, args.timeout)

        output_dir = args.output_dir / video_id
        fetch_transcript(base_url, video_id)
        fetch_and_download_clips(base_url, video_id, output_dir)
        fetch_content(base_url, video_id, output_dir)

        print(f"\n[SUCCESS] Full pipeline completed. Results saved under: {output_dir}")

    except requests.exceptions.ConnectionError:
        _fail(
            f"Could not connect to {base_url}. Is the backend running? "
            f"(docker compose ps, or check your uvicorn terminal)"
        )
    except requests.exceptions.HTTPError as exc:
        _fail(f"Unexpected HTTP error: {exc}")


if __name__ == "__main__":
    main()