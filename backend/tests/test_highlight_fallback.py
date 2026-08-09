import json

import pytest

from app.services.ai import highlight_detector


@pytest.mark.asyncio
async def test_detect_highlights_falls_back_when_llm_returns_short_window(monkeypatch):
    async def fake_generate_completion(prompt: str, system_prompt=None) -> str:
        return json.dumps([
            {
                "start_time": 0.0,
                "end_time": 10.0,
                "reason": "Short opening moment",
                "score": 0.95,
            }
        ])

    monkeypatch.setattr(highlight_detector.llm_service, "generate_completion", fake_generate_completion)

    transcript = [
        {"start": 0.0, "end": 8.0, "text": "Opening line"},
        {"start": 8.0, "end": 20.0, "text": "Second line"},
    ]

    highlights = await highlight_detector.detect_highlights(
        transcript,
        max_highlights=3,
        min_clip_duration=15.0,
        max_clip_duration=90.0,
    )

    assert len(highlights) == 1
    assert highlights[0]["start_time"] == 0.0
    assert highlights[0]["end_time"] >= 15.0
    assert highlights[0]["reason"]
