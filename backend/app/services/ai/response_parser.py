# backend/app/services/ai/response_parser.py
"""
Helpers for parsing structured (JSON) data out of raw LLM text responses.
"""

import json
import re
from typing import Any

from app.services.ai.llm_service import LLMServiceError


def extract_json(raw_text: str) -> Any:
    """
    Parse a JSON array/object out of an LLM response, tolerating
    markdown code fences (```json ... ```) around the payload.

    Raises LLMServiceError if no valid JSON could be found.
    """
    text = raw_text.strip()

    # Strip ```json ... ``` or ``` ... ``` fences if present.
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise LLMServiceError(
            f"Could not parse JSON from LLM response: {exc}. Raw response: {raw_text[:300]}"
        ) from exc