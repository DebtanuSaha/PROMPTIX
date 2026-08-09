"""
Temporary diagnostic script - run this INSIDE the same process context
uvicorn uses, to definitively confirm which httpx/groq versions and
which Python interpreter are actually active at runtime.

Usage (from the `backend` directory, in whatever terminal/venv you
normally launch uvicorn from):
    python check_env.py
"""
import sys
import httpx
import groq

print("=" * 60)
print("Python executable:", sys.executable)
print("Python version:", sys.version)
print("httpx version:", httpx.__version__)
print("httpx location:", httpx.__file__)
print("groq version:", groq.__version__)
print("groq location:", groq.__file__)
print("=" * 60)

# The actual moment of truth: try constructing exactly what groq's SDK
# constructs internally for a sync client with a proxies-style config,
# mirroring what audio.transcriptions.create() does under the hood.
try:
    client = httpx.Client(proxies=None)
    print("httpx.Client(proxies=None) -> OK (this httpx version supports 'proxies')")
except TypeError as exc:
    print(f"httpx.Client(proxies=None) -> FAILED: {exc}")
    print("This CONFIRMS the active httpx version does NOT support 'proxies' - "
          "meaning it is NOT actually 0.27.2, regardless of what `pip show` reported elsewhere.")