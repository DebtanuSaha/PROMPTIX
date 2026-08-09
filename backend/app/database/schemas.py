"""
Database schema definitions: collection names and index setup.

MongoDB is schema-less, so "schemas" here just means the collection
names used throughout the app plus the indexes we want enforced.
Actual document shape validation is handled by the Pydantic models in
app/models/.
"""

from app.database.mongodb import get_database
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class Collections:
    """Canonical MongoDB collection names."""

    VIDEOS = "videos"
    CLIPS = "clips"
    CONTENT = "content"


async def create_indexes() -> None:
    """Create MongoDB indexes if a database connection is available."""
    db = get_database()
    if db is None:
        logger.warning("Skipping index creation - no database connection")
        return

    try:
        await db[Collections.VIDEOS].create_index("video_id", unique=True)
        await db[Collections.VIDEOS].create_index("status")
        await db[Collections.VIDEOS].create_index("created_at")

        await db[Collections.CLIPS].create_index("clip_id", unique=True)
        await db[Collections.CLIPS].create_index("video_id")

        await db[Collections.CONTENT].create_index("content_id", unique=True)
        await db[Collections.CONTENT].create_index("video_id")
        await db[Collections.CONTENT].create_index("platform")

        logger.info("MongoDB indexes ensured")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not create MongoDB indexes: %s", exc)
