# backend/app/services/ai/twitter_generator.py
"""
Generate Twitter/X threads from video transcripts.
"""

from typing import List

from app.services.ai import llm_service, prompt_templates
from app.services.ai.response_parser import extract_json
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_twitter_thread(transcript_text: str) -> List[str]:
    """
    Generate a Twitter/X thread (list of tweet-length strings)
    summarizing the video content.
    """
    prompt = prompt_templates.TWITTER_THREAD_PROMPT.format(transcript=transcript_text)
    raw = await llm_service.generate_completion(prompt)
    tweets = extract_json(raw)

    if not isinstance(tweets, list):
        raise llm_service.LLMServiceError("Expected a JSON array of tweets from the LLM")

    return [str(tweet).strip() for tweet in tweets]