# backend/test_twitter.py
import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.ai.twitter_generator import generate_twitter_thread

async def main():
    text = "We shipped a feature in 2 days by skipping the design doc and pairing live instead. Here's what we learned about speed vs process."
    tweets = await generate_twitter_thread(text)
    print("\n--- Twitter Thread ---\n")
    for i, tweet in enumerate(tweets, 1):
        print(f"{i}. {tweet}\n")

if __name__ == "__main__":
    asyncio.run(main())