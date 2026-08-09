# backend/app/services/ai/instagram_generator.py
"""
Generate Instagram captions from video transcripts.
"""

from app.services.ai import llm_service, prompt_templates
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_instagram_caption(transcript_text: str) -> str:
    """
    Generate an engaging Instagram caption summarizing the video content.
    """
    prompt = prompt_templates.INSTAGRAM_CAPTION_PROMPT.format(transcript=transcript_text)
    caption = await llm_service.generate_completion(prompt)
    return caption.strip()