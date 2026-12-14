"""One Mongo client for the whole server."""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from core.config import DB_NAME, MONGO_URL

_client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=2000)


def get_db() -> AsyncIOMotorDatabase:
    return _client[DB_NAME]


def close_client() -> None:
    _client.close()
