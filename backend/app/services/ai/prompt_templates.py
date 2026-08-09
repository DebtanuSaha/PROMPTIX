"""
Store reusable AI prompts.
"""

HIGHLIGHT_DETECTION_PROMPT = """\
You are analyzing a video transcript to find the most engaging, quotable, \
or high-value moments for short-form social clips ({min_duration}-{max_duration} seconds each).

Transcript (with timestamps):
{transcript}

Return a JSON array of up to {max_highlights} highlights, covering DIFFERENT \
moments spread across the transcript rather than clustering around one spot. \
Each item must have:
- "start_time": number (seconds)
- "end_time": number (seconds)
- "reason": short string explaining why this moment is engaging
- "score": number from 0-1 indicating how strong this highlight is

If the transcript is too short or repetitive to support {max_highlights} distinct \
highlights, return fewer rather than padding with weak or overlapping ones.

Return ONLY the JSON array, no extra text.
"""

LINKEDIN_POST_PROMPT = """\
Write a professional LinkedIn post (150-250 words) based on the video \
transcript below. Use a confident, insight-driven tone. Include a hook \
in the first line and end with a question to invite engagement. Do not \
include hashtags in the body text.

Transcript:
{transcript}
"""

INSTAGRAM_CAPTION_PROMPT = """\
Write an engaging Instagram caption (under 150 words) based on the video \
transcript below. Use a casual, relatable tone with 1-2 emojis. End with \
a call to action. Do not include hashtags in the body text.

Transcript:
{transcript}
"""

TWITTER_THREAD_PROMPT = """\
Turn the video transcript below into a Twitter/X thread of 4-7 tweets. \
Each tweet must be under 280 characters. The first tweet should hook the \
reader. Return a JSON array of strings, one per tweet, in order.

Transcript:
{transcript}

Return ONLY the JSON array, no extra text.
"""

HASHTAG_GENERATION_PROMPT = """\
Suggest {max_hashtags} relevant hashtags for the following {platform} post. \
Mix broad and niche tags. Return a JSON array of strings, each starting \
with '#', no spaces.

Post text:
{text}

Return ONLY the JSON array, no extra text.
"""
