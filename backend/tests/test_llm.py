import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.services.ai.linkedin_generator import generate_linkedin_post

async def main():
    text = (
        "Today we talked about how small teams can move faster by "
        "cutting meetings and trusting async updates."
    )
    result = await generate_linkedin_post(text)
    print("\n--- LinkedIn Post ---\n")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())