"""
MongoDB connection management using Motor (async MongoDB driver).

The connection is established on application startup and closed on
shutdown (see app/main.py lifespan handler).
"""

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.services.utils.config import settings
from app.services.utils.logger import get_logger

logger = get_logger(__name__)


class MongoDB:
    """Thin wrapper around the Motor client/database instances."""

    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None


mongodb = MongoDB()


async def connect_to_mongo() -> None:
    """Create the MongoDB client and verify connectivity."""
    try:
        mongodb.client = AsyncIOMotorClient(
            settings.mongodb_uri,
            serverSelectionTimeoutMS=2000,
            connectTimeoutMS=2000,
        )
        mongodb.database = mongodb.client[settings.mongodb_db_name]
        # The ismaster command is cheap and does not require auth.
        await mongodb.client.admin.command("ismaster")
        logger.info(
            "Connected to MongoDB at %s (db=%s)",
            settings.mongodb_uri,
            settings.mongodb_db_name,
        )
    except Exception as exc:  # noqa: BLE001
        # We don't want a missing/unreachable database to prevent the API
        # (health, docs, etc.) from starting up during development.
        logger.warning("Could not connect to MongoDB: %s", exc)
        mongodb.client = None
        mongodb.database = None


async def close_mongo_connection() -> None:
    """Close the MongoDB client connection."""
    if mongodb.client is not None:
        mongodb.client.close()
        logger.info("MongoDB connection closed")


def get_database() -> Optional[AsyncIOMotorDatabase]:
    """Return the active database instance (or None if not connected)."""
    return mongodb.database


def is_connected() -> bool:
    """Return whether the MongoDB client is currently connected."""
    return mongodb.client is not None and mongodb.database is not None
