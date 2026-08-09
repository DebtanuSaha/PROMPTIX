"""
Environment configuration.

Loads and validates all environment variables using pydantic-settings so
the rest of the application can rely on a single, typed `settings` object.
"""

from functools import lru_cache
from typing import List
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ---- App ----
    app_name: str = "AI Content Repurposing Platform"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # ---- Server ----
    host: str = "0.0.0.0"
    port: int = 8000

    # ---- CORS ----
    
    cors_origins = [
    "http://localhost:5173",
    "https://frontend-d9aq.onrender.com",
    "http://localhost:3000",
]

    # ---- Storage ----
    upload_dir: str = "uploads"
    output_dir: str = "outputs"
    max_upload_size_mb: int = 500
    allowed_video_extensions: str = ".mp4,.mov,.avi,.mkv,.webm"

    # ---- Database ----
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "content_repurposing"

    # ---- AI / LLM keys (reserved for future use) ----
    groq_api_key: str = ""
    openai_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a clean list of strings."""
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_video_extensions_list(self) -> List[str]:
        """Return allowed video file extensions as a clean list."""
        return [
            ext.strip().lower()
            for ext in self.allowed_video_extensions.split(",")
            if ext.strip()
        ]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()


settings = get_settings()
