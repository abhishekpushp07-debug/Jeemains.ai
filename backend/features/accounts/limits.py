"""Pocket c: wrong-try limits, atomic. A try first *reserves* a slot with one conditional $inc (count < limit), so
however many requests arrive at once, at most `limit` can ever be counted; a right answer clears the slots.
Kinds: "pin:<phone>" (sign in, change PIN, new code, delete), "code:<phone>" (forgot PIN), "ip:<ip>" (any device)."""
from datetime import datetime, timedelta, timezone

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

WINDOW = timedelta(minutes=15)
LIMITS = {"pin": 5, "code": 5, "ip": 30,
          # Phase 37a: social actions (friend adds, room joins, gang joins / invites), the same for guests and accounts,
          # per player; and per IP for guests, so bulk-made guests from one device or network are capped together
          "social": 40, "social_ip": 150}


def _now():
    return datetime.now(timezone.utc)


async def reserve(db, kind: str, subject: str) -> int:
    """Takes one try. Returns 0 when allowed, else the seconds left until the window ends."""
    col, key, now = db["auth_limits"], f"{kind}:{subject}", _now()
    try:
        await col.update_one({"key": key}, {"$setOnInsert": {"count": 0, "since": now}}, upsert=True)
    except DuplicateKeyError:
        pass
    await col.update_one({"key": key, "since": {"$lt": now - WINDOW}}, {"$set": {"count": 0, "since": now}})
    doc = await col.find_one_and_update({"key": key, "count": {"$lt": LIMITS[kind]}}, {"$inc": {"count": 1}}, return_document=ReturnDocument.AFTER)
    if doc:
        return 0
    held = await col.find_one({"key": key}) or {"since": now}
    since = held["since"] if held["since"].tzinfo else held["since"].replace(tzinfo=timezone.utc)
    return max(1, int((since + WINDOW - now).total_seconds()))


async def used_up(db, kind: str, subject: str) -> int:
    """After a wrong try: seconds left if that try was the last one allowed (so the lock shows at once), else 0."""
    doc = await db["auth_limits"].find_one({"key": f"{kind}:{subject}"})
    if not doc or doc["count"] < LIMITS[kind]:
        return 0
    since = doc["since"] if doc["since"].tzinfo else doc["since"].replace(tzinfo=timezone.utc)
    return max(1, int((since + WINDOW - _now()).total_seconds()))


async def clear(db, kind: str, subject: str) -> None:
    await db["auth_limits"].update_one({"key": f"{kind}:{subject}"}, {"$set": {"count": 0}})


async def give_back(db, kind: str, subject: str) -> None:
    """A right answer doesn't use up the device's budget."""
    await db["auth_limits"].update_one({"key": f"{kind}:{subject}", "count": {"$gt": 0}}, {"$inc": {"count": -1}})
