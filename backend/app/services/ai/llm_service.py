# backend/app/services/ai/llm_service.py
"""
Connect with Groq/OpenAI API.

Groq is used as the primary provider (fast, cheap, generous free tier).
If no Groq key is configured but an OpenAI key is, it falls back to
OpenAI automatically. Both are optional at import time so the app can
still start without either key configured.
"""

import json
from typing import Optional

from app.services.utils.config import settings
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class LLMServiceError(Exception):
    """Raised when the LLM backend is not configured or a call fails."""


def is_configured() -> bool:
    """Return whether an LLM API key has been provided."""
    return bool(settings.groq_api_key or settings.openai_api_key)


def _get_provider() -> str:
    """Return which provider will be used: 'groq', 'openai', or 'stub'."""
    if settings.groq_api_key:
        return "groq"
    if settings.openai_api_key:
        return "openai"
    return "stub"


async def _call_stub(prompt: str, system_prompt: Optional[str]) -> str:
    """Return a deterministic stubbed response when no LLM credentials are configured."""
    logger.warning("No LLM API key configured; using stubbed response for prompt.")

    normalized_prompt = prompt.lower()

    if "return only the json array" in normalized_prompt or "return a json array" in normalized_prompt:
        if "twitter" in normalized_prompt or "twitter/x" in normalized_prompt:
            return json.dumps([
                "Sample tweet summarizing the content.",
                "A second sample tweet to form a thread.",
            ])
        if "hashtag" in normalized_prompt:
            return json.dumps(["#content", "#ai", "#socialmedia"])
        if "highlight" in normalized_prompt:
            return json.dumps([
                {
                    "start_time": 0.0,
                    "end_time": 10.0,
                    "reason": "Strong opening quote",
                    "score": 0.92,
                }
            ])

    if "linkedin" in normalized_prompt:
        return (
            "Today I want to share a quick insight from my latest work: focusing on clear communication "
            "and avoiding unnecessary meetings can dramatically increase productivity. What changes are "
            "you making this week to work smarter?"
        )

    if "instagram" in normalized_prompt:
        return (
            "This project taught me that fast iteration beats perfect planning. "
            "Keep it fun, keep it real, and don’t forget to ask your audience a question at the end!"
        )

    return "This is a stubbed LLM response because no API key is configured."


async def _call_groq(prompt: str, system_prompt: Optional[str]) -> str:
    from groq import AsyncGroq  # imported lazily so the package is optional

    client = AsyncGroq(api_key=settings.groq_api_key)
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    response = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.7,
        max_tokens=1024,
    )
    return response.choices[0].message.content or ""


# async def _call_openai(prompt: str, system_prompt: Optional[str]) -> str:
#     from openai import AsyncOpenAI  # imported lazily so the package is optional

#     client = AsyncOpenAI(api_key=settings.openai_api_key)
#     messages = []
#     if system_prompt:
#         messages.append({"role": "system", "content": system_prompt})
#     messages.append({"role": "user", "content": prompt})

#     response = await client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=messages,
#         temperature=0.7,
#         max_tokens=1024,
#     )
#     return response.choices[0].message.content or ""


async def generate_completion(prompt: str, system_prompt: Optional[str] = None) -> str:
    """
    Send a prompt to the configured LLM provider and return the completion.

    Raises LLMServiceError if no provider is configured or the call fails.
    """
    provider = _get_provider()
    logger.info("Generating completion via %s (prompt length=%d chars)", provider, len(prompt))

    try:
        if provider == "groq":
            return await _call_groq(prompt, system_prompt)
        if provider == "openai":
            return await _call_groq(prompt, system_prompt)
        return await _call_stub(prompt, system_prompt)
    except LLMServiceError:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.error("LLM call failed (%s): %s", provider, exc)
        raise LLMServiceError(f"LLM call failed via {provider}: {exc}") from exc