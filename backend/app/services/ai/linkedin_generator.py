# backend/app/services/ai/linkedin_generator.py
"""
Generate LinkedIn posts from video transcripts.
"""

from app.services.ai import llm_service, prompt_templates
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_linkedin_post(transcript_text: str) -> str:
    """
    Generate a professional LinkedIn post summarizing the video content.
    """
    prompt = prompt_templates.LINKEDIN_POST_PROMPT.format(transcript=transcript_text)
    post = await llm_service.generate_completion(prompt)
    return post.strip()