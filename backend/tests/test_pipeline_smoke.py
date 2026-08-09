import time
import asyncio

from fastapi.testclient import TestClient

from app.main import app
from app.services.ai import llm_service

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_llm_fallback_returns_text():
    prompt = (
        "Write an engaging Instagram caption (under 150 words) based on the transcript below.\n"
        "Transcript: This is a local fallback test."
    )
    result = asyncio.run(llm_service.generate_completion(prompt))
    assert isinstance(result, str)
    assert result.strip()


def test_upload_and_queue_processing():
    files = {"file": ("sample.mp4", b"fake video content", "video/mp4")}
    upload_response = client.post("/api/v1/upload", files=files)
    assert upload_response.status_code == 201

    data = upload_response.json()
    assert data["status"] == "uploaded"
    video_id = data["video_id"]

    process_response = client.post(f"/api/v1/process/{video_id}")
    assert process_response.status_code == 202
    assert process_response.json()["data"]["video_id"] == video_id

    # Give the background pipeline a moment to start.
    time.sleep(3)

    content_response = client.get(f"/api/v1/content/{video_id}")
    assert content_response.status_code == 200
    content_data = content_response.json()
    assert content_data["video_id"] == video_id
    assert isinstance(content_data["content"], list)

    clips_response = client.get(f"/api/v1/clips/{video_id}")
    assert clips_response.status_code == 200
    clips_data = clips_response.json()
    assert clips_data["video_id"] == video_id
    assert isinstance(clips_data["clips"], list)
