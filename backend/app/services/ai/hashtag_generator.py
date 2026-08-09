# backend/app/services/ai/hashtag_generator.py
"""
Generate relevant hashtags for generated social media content.
"""

from typing import List

from app.services.ai import llm_service, prompt_templates
from app.services.ai.response_parser import extract_json
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_hashtags(text: str, platform: str, max_hashtags: int = 10) -> List[str]:
    """
    Generate a list of relevant hashtags for the given text/platform.
    """
    prompt = prompt_templates.HASHTAG_GENERATION_PROMPT.format(
        text=text, platform=platform, max_hashtags=max_hashtags
    )
    raw = await llm_service.generate_completion(prompt)
    hashtags = extract_json(raw)

    if not isinstance(hashtags, list):
        raise llm_service.LLMServiceError("Expected a JSON array of hashtags from the LLM")

    return [str(tag).strip() for tag in hashtags][:max_hashtags]