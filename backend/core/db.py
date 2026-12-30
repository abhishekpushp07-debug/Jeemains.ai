"""One Mongo client for the whole server."""
import os

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from core.config import DB_NAME, MONGO_URL
from core.perf135 import listeners as _perf135  # Phase 135: DEV-only command counter (empty list in production)

# P118 REQ-11803: explicit sizing per worker. A full pool waits at most 5 s, a stuck socket at most 30 s (= the route timeout),
# and both surface as a fast 503 + Retry-After from core.overload instead of a hung request.
_client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=2000, connectTimeoutMS=3000, socketTimeoutMS=30000,
                             maxPoolSize=int(os.environ.get("WC_MONGO_POOL", "100")), waitQueueTimeoutMS=5000, event_listeners=_perf135())


def get_db() -> AsyncIOMotorDatabase:
    return _client[DB_NAME]


def close_client() -> None:
    _client.close()
