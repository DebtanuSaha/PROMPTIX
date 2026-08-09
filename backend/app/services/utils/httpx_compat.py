"""Compatibility helpers for newer httpx versions used by the Groq SDK.

This module is intentionally left as a no-op now that the project pins a
compatible httpx range. The previous monkeypatch caused incompatible
``super()`` behavior with the Groq SDK and was removed.
"""

from __future__ import annotations


def ensure_httpx_compat() -> None:
    """No-op compatibility hook retained for import stability."""
    return
