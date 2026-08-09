import pytest

from app.database import repository
from app.database.schemas import Collections


class BrokenCollection:
    async def insert_one(self, document):
        raise RuntimeError("database unavailable")


class BrokenDatabase:
    def __getitem__(self, name):
        return BrokenCollection()


@pytest.mark.asyncio
async def test_insert_document_falls_back_to_memory_when_db_write_fails(monkeypatch):
    monkeypatch.setattr(repository, "get_database", lambda: BrokenDatabase())
    repository._memory_store[Collections.VIDEOS] = {}

    document = {
        "video_id": "video-123",
        "original_filename": "demo.mp4",
        "status": "uploaded",
    }

    result = await repository.insert_document(Collections.VIDEOS, document)

    assert result == document
    assert repository._memory_store[Collections.VIDEOS]["video-123"] == document
