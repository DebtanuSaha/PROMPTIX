# backend/test_instagram.py
import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.ai.instagram_generator import generate_instagram_caption

async def main():
    text = "We shipped a feature in 2 days by skipping the design doc and pairing live instead."
    result=await generate_instagram_caption(text)
    print("\n--- Instagram Caption ---\n")
    print(result)

    
if __name__ == "__main__":
    asyncio.run(main())