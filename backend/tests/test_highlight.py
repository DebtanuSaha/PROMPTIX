# backend/test_highlights.py
import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.ai.highlight_detector import detect_highlights

# Fake transcript segments for testing (in the real pipeline these
# will come from whisper_service.transcribe_audio())
FAKE_TRANSCRIPT = [
    {"start": 0.0, "end": 8.0, "text": "So today I want to talk about a mistake most startups make early on."},
    {"start": 8.0, "end": 20.0, "text": "They hire too fast, before they even know what roles they actually need."},
    {"start": 20.0, "end": 35.0, "text": "The single biggest unlock for us was replacing status meetings with async updates."},
    {"start": 35.0, "end": 50.0, "text": "That one change saved us about ten hours a week across the team."},
]

async def main():
    highlights = await detect_highlights(FAKE_TRANSCRIPT)
    print("\n--- Highlights ---\n")
    for h in highlights:
        print(f"[{h['start_time']}-{h['end_time']}] score={h['score']} - {h['reason']}")

if __name__ == "__main__":
    asyncio.run(main())