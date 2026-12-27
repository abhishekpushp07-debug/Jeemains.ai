"""Phase 34d: a free test phone for a new tester account: a random number in the wide 6001xxxxxx range that no live
account has (the old narrow ranges such as 60000002xx ran out). Tester accounts are then marked `is_test` by the tests,
and `python -m features.accounts.cleanup_tests --apply` clears those older than a day."""
import atexit
import os
import random

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
_db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


_issued: list[str] = []


def free_phone(prefix: str = "6001") -> str:
    for _ in range(500):
        p = f"{prefix}{random.randint(0, 10 ** (10 - len(prefix)) - 1):0{10 - len(prefix)}d}"
        if not _db.accounts.find_one({"phone": p, "deleted_at": None}, {"_id": 1}):
            _issued.append(p)
            return p
    raise RuntimeError("no free test phone")


@atexit.register
def _mark_issued():
    """Every account a test made on an issued number is a tester account: marked `is_test` (so cleanup can clear it)."""
    if _issued:
        _db.accounts.update_many({"phone": {"$in": _issued}}, {"$set": {"is_test": True}})


def aged(session_id: str, seconds: int = 120) -> None:
    """P116 triage (stale tests): Phase 71's wall-clock check refuses answers faster than 0.5 s each since the round began. Tests
    that complete a scripted round at once move its start back instead of sleeping (the test's own round only)."""
    from datetime import datetime, timedelta, timezone

    from pymongo import MongoClient
    from core.config import DB_NAME, MONGO_URL
    MongoClient(MONGO_URL)[DB_NAME]["rf_sessions"].update_one(
        {"id": session_id}, {"$set": {"created_at": (datetime.now(timezone.utc) - timedelta(seconds=seconds)).isoformat()}})
