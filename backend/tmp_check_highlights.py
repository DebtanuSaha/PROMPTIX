import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.abspath('.'))

from app.services.ai import highlight_detector
import app.services.ai.llm_service as llm_service


async def fake_generate_completion(prompt: str, system_prompt=None) -> str:
    return json.dumps([
        {
            "start_time": 0.0,
            "end_time": 10.0,
            "reason": "Short opening moment",
            "score": 0.95,
        }
    ])


async def main() -> None:
    llm_service.generate_completion = fake_generate_completion
    transcript = [
        {"start": 0.0, "end": 8.0, "text": "Opening line"},
        {"start": 8.0, "end": 20.0, "text": "Second line"},
    ]
    highlights = await highlight_detector.detect_highlights(transcript, max_highlights=3)
    print(highlights)


asyncio.run(main())
