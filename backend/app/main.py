"""
FastAPI application entry point.

AI Content Repurposing Platform - Backend API.

Run with:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

import sys
import asyncio

# if sys.platform == "win32":
#     asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import shutil
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import clips, content, health, process, transcript, upload, videos
from app.database.mongodb import close_mongo_connection, connect_to_mongo
from app.database.schemas import create_indexes
from app.services.utils.config import settings, cors_origins
from app.services.utils.helpers import ensure_directory
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


def _check_ffmpeg_available() -> None:
    """Log a clear warning at startup if ffmpeg/ffprobe aren't on PATH."""
    missing = [binary for binary in ("ffmpeg", "ffprobe") if shutil.which(binary) is None]
    if missing:
        logger.warning(
            "%s not found on PATH - video processing will fail until installed.",
            " and ".join(missing),
        )
    else:
        logger.info("ffmpeg and ffprobe found on PATH - video processing is available.")


def _log_dependency_versions() -> None:
    """
    Log the exact interpreter and key dependency versions this specific
    running process is using, and where they're loaded from. This is
    printed on EVERY startup so there is never ambiguity again about
    whether a code/dependency fix is actually being served - if the
    numbers here don't match what you expect from `pip show`, this
    process is running from a different environment (a stale local
    process, a Docker container, a different venv, etc.) than the one
    you just changed.
    """
    logger.info("Python executable: %s", sys.executable)
    try:
        import httpx
        logger.info("httpx version: %s (%s)", httpx.__version__, httpx.__file__)
    except ImportError:
        logger.warning("httpx is not installed")

    try:
        import groq
        logger.info("groq version: %s (%s)", groq.__version__, groq.__file__)
    except ImportError:
        logger.warning("groq is not installed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)

    ensure_directory(settings.upload_dir)
    ensure_directory(settings.output_dir)

    _check_ffmpeg_available()
    _log_dependency_versions()

    await connect_to_mongo()
    await create_indexes()

    yield

    logger.info("Shutting down %s", settings.app_name)
    await close_mongo_connection()


app = FastAPI(
    title=settings.app_name,
    description="Backend API for an AI-powered content repurposing platform "
    "(video -> transcript -> clips -> social media content).",
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ensure_directory(settings.output_dir)
app.mount("/outputs", StaticFiles(directory=settings.output_dir), name="outputs")

app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(upload.router, prefix=settings.api_v1_prefix)
app.include_router(process.router, prefix=settings.api_v1_prefix)
app.include_router(videos.router, prefix=settings.api_v1_prefix)
app.include_router(clips.router, prefix=settings.api_v1_prefix)
app.include_router(transcript.router, prefix=settings.api_v1_prefix)
app.include_router(content.router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["Root"], summary="API root")
async def root() -> dict:
    """Basic root endpoint with links to docs and health check."""
    return {
        "name": settings.app_name,
        "environment": settings.app_env,
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
