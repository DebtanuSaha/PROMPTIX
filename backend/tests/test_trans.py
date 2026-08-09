# backend/test_transcription.py
import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.transcription.whisper_service import transcribe_audio

async def main():
    if len(sys.argv) < 2:
        print("Usage: python test_transcription.py <path-to-audio-file>")
        print("(needs a real audio file, e.g. .mp3/.wav/.m4a - not a video)")
        return

    audio_path = Path(sys.argv[1])
    segments = await transcribe_audio(audio_path)
    print("\n--- Transcript ---\n")
    for seg in segments:
        print(f"[{seg['start']:.1f}-{seg['end']:.1f}] {seg['text']}")

if __name__ == "__main__":
    asyncio.run(main())