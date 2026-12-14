"""Pocket l: guest → account merge, exactly once per guest id. Each feature plugs in one merger:
    register("favourites", merge_favourites)   # async (db, account, guest_id, payload) -> dict summary
The first merge of a guest id claims it with a unique insert; any later merge of the same id adds nothing."""
from datetime import datetime, timezone
from typing import Awaitable, Callable

from pymongo.errors import DuplicateKeyError

Merger = Callable[..., Awaitable[dict]]
MERGERS: dict[str, Merger] = {}


def register(name: str, fn: Merger) -> None:
    MERGERS[name] = fn


async def merge_exam(db, account: dict, guest_id: str, payload: dict) -> dict:
    """The guest's exam becomes the account's only if the account has none yet (a saved choice always wins)."""
    exam = payload.get("exam")
    if exam not in ("JEE", "NEET"):
        return {"exam": "skipped"}
    res = await db["accounts"].update_one({"_id": account["_id"], "exam": None}, {"$set": {"exam": exam}})
    return {"exam": "set" if res.modified_count else "kept"}


register("exam", merge_exam)


async def merge_guest(db, account: dict, guest_id: str, payload: dict) -> dict:
    if not guest_id:
        return {"merged": False, "reason": "no guest"}
    try:
        await db["guest_merges"].insert_one({"guest_id": guest_id, "account_id": account["_id"], "at": datetime.now(timezone.utc)})
    except DuplicateKeyError:
        return {"merged": False, "reason": "already merged"}
    results = {name: await fn(db, account, guest_id, payload) for name, fn in MERGERS.items()}
    await db["guest_merges"].update_one({"guest_id": guest_id}, {"$set": {"results": results}})
    await db["guests"].update_one({"guest_id": guest_id}, {"$set": {"merged_into": account["_id"]}})
    return {"merged": True, "results": results}
