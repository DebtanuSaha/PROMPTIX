# backend/test_hashtags.py
import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.ai.hashtag_generator import generate_hashtags

async def main():
    text = "We shipped a feature in 2 days by skipping the design doc and pairing live instead."
    tags = await generate_hashtags(text, platform="instagram", max_hashtags=8)
    print("\n--- Hashtags ---\n")
    print(" ".join(tags))

if __name__ == "__main__":
    asyncio.run(main())