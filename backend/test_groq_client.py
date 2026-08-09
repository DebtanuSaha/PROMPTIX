import httpx
import groq

print(f"httpx version: {httpx.__version__}")
print(f"groq version: {groq.__version__}")

from app.services.utils.config import settings

print("\nTrying to create a sync Groq client...")
client = groq.Groq(api_key=settings.groq_api_key)
print("Sync client created OK")

print("\nTrying to create an AsyncGroq client...")
async_client = groq.AsyncGroq(api_key=settings.groq_api_key)
print("Async client created OK")