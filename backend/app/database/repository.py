"""
Lightweight repository layer for CRUD operations.

Uses MongoDB when a connection is available. If MongoDB is not reachable
(e.g. during local development without a running Mongo instance), it
falls back to a simple in-memory store so the API remains usable end to
end. This keeps the Upload/Result APIs functional out of the box.
"""


from typing import Any, Dict, List, Optional

from app.database.mongodb import get_database
from app.database.schemas import Collections
from app.services.utils.logger import get_logger

logger = get_logger(__name__)

_memory_store: Dict[str, Dict[str, dict]] = {
    Collections.VIDEOS: {},
    Collections.CLIPS: {},
    Collections.CONTENT: {},
}

_ID_FIELD = {
    Collections.VIDEOS: "video_id",
    Collections.CLIPS: "clip_id",
    Collections.CONTENT: "content_id",
}


async def insert_document(collection: str, document: dict) -> dict:
    """Insert a document into a collection and return it."""
    db = get_database()
    if db is not None:
        await db[collection].insert_one(dict(document))
    else:
        id_field = _ID_FIELD[collection]
        _memory_store[collection][document[id_field]] = dict(document)
        logger.debug("Stored document in-memory (no DB connection): %s", collection)
    return document


async def find_one(collection: str, id_field: str, id_value: str) -> Optional[dict]:
    """Find a single document by its identifier field."""
    db = get_database()
    if db is not None:
        doc = await db[collection].find_one({id_field: id_value}, {"_id": 0})
        return doc
    return _memory_store[collection].get(id_value)


async def find_many(collection: str, query_field: str, query_value: str) -> List[dict]:
    """Find all documents matching a given field/value."""
    db = get_database()
    if db is not None:
        cursor = db[collection].find({query_field: query_value}, {"_id": 0})
        return [doc async for doc in cursor]

    return [
        doc
        for doc in _memory_store[collection].values()
        if doc.get(query_field) == query_value
    ]


async def find_all(
    collection: str,
    sort_field: Optional[str] = None,
    descending: bool = True,
    limit: Optional[int] = None,
) -> List[dict]:
    """
    Return every document in a collection, optionally sorted and capped.

    This is the general-purpose "list everything" query - used for
    things like a sidebar history of all uploaded videos, newest first.
    Any future "show me all X" feature should reuse this rather than
    writing a new bespoke query.
    """
    db = get_database()
    if db is not None:
        cursor = db[collection].find({}, {"_id": 0})
        if sort_field:
            cursor = cursor.sort(sort_field, -1 if descending else 1)
        if limit:
            cursor = cursor.limit(limit)
        return [doc async for doc in cursor]

    docs = list(_memory_store[collection].values())
    if sort_field:
        docs.sort(key=lambda d: d.get(sort_field, ""), reverse=descending)
    if limit:
        docs = docs[:limit]
    return docs


async def update_document(collection: str, id_field: str, id_value: str, updates: dict) -> Optional[dict]:
    """Apply partial updates to a document and return the updated version."""
    db = get_database()
    if db is not None:
        await db[collection].update_one({id_field: id_value}, {"$set": updates})
        return await find_one(collection, id_field, id_value)

    existing = _memory_store[collection].get(id_value)
    if existing is None:
        return None
    existing.update(updates)
    return existing


async def delete_document(collection: str, id_field: str, id_value: str) -> bool:
    """Delete a document by its identifier field. Returns True if deleted."""
    db = get_database()
    if db is not None:
        result = await db[collection].delete_one({id_field: id_value})
        return result.deleted_count > 0

    return _memory_store[collection].pop(id_value, None) is not None

