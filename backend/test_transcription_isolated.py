"""
Isolated repro script - calls Groq's transcription API directly with a
tiny generated audio file, so the FULL traceback prints right here in
this terminal instead of being buried in pipeline logs.

Usage (from `backend`, with venv active):
    python test_transcription_isolated.py
"""
import subprocess
import sys
from pathlib import Path

import httpx
import groq

print("httpx:", httpx.__version__)
print("groq:", groq.__version__)

# Also directly test AsyncClient specifically, since the real error
# mentions AsyncClient, not Client.
try:
    ac = httpx.AsyncClient(proxies=None)
    print("httpx.AsyncClient(proxies=None) -> OK")
except TypeError as exc:
    print(f"httpx.AsyncClient(proxies=None) -> FAILED: {exc}")

# Generate a tiny 2-second silent-but-valid audio file with ffmpeg,
# so this test needs zero external files.
audio_path = Path("test_audio.mp3")
subprocess.run(
    ["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
     "-ar", "16000", "-ac", "1", str(audio_path)],
    check=True, capture_output=True,
)
print(f"\nGenerated test audio: {audio_path} ({audio_path.stat().st_size} bytes)")

from app.services.utils.config import settings

if not settings.groq_api_key:
    print("\nGROQ_API_KEY not set - can't test the real API call.")
    sys.exit(1)

print("\nCalling client.audio.transcriptions.create() directly...")
print("(if this crashes, the FULL traceback below will show exactly where)\n")

client = groq.Groq(api_key=settings.groq_api_key)
with open(audio_path, "rb") as f:
    response = client.audio.transcriptions.create(
        file=(audio_path.name, f.read()),
        model="whisper-large-v3",
        response_format="verbose_json",
        timestamp_granularities=["segment"],
    )

print("SUCCESS")
print("text:", response.text[:100] if hasattr(response, "text") else "(no text attr)")