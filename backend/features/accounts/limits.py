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
          "social": 40, "social_ip": 150,
          # Phase 71 (REQ-7102): new guest ids per IP per 24 h; past it the device's existing guest is reused
          "guest_ip": 5, "reset": 3, "reset_ip": 10,
          "create_ip": 20}  # P117: new accounts per network per 24 h
WINDOWS = {"guest_ip": timedelta(hours=24), "create_ip": timedelta(hours=24), "reset": timedelta(hours=24), "reset_ip": timedelta(hours=24)}  # root (Phase 71): PIN resets a day
ESCALATE = {"pin"}  # Phase 71 (REQ-7101): a repeat lock doubles (15 min, 30, 60 ...) up to 24 h; strikes fade after 24 h clean
MAX_LOCK = timedelta(hours=24)


def _now():
    return datetime.now(timezone.utc)


async def reserve(db, kind: str, subject: str) -> int:
    """Takes one try. Returns 0 when allowed, else the seconds left until the window ends."""
    col, key, now = db["auth_limits"], f"{kind}:{subject}", _now()
    try:
        await col.update_one({"key": key}, {"$setOnInsert": {"count": 0, "since": now}}, upsert=True)
    except DuplicateKeyError:
        pass
    win = WINDOWS.get(kind, WINDOW)
    await col.update_one({"key": key, "lock_s": {"$exists": False}, "since": {"$lt": now - win}}, {"$set": {"count": 0, "since": now}})
    held = await col.find_one({"key": key}, {"lock_s": 1, "since": 1}) or {}
    if held.get("lock_s") and _aware(held["since"]) + timedelta(seconds=held["lock_s"]) < now:  # the (doubled) lock has run out
        await col.update_one({"key": key}, {"$set": {"count": 0, "since": now}, "$unset": {"lock_s": ""}})
    doc = await col.find_one_and_update({"key": key, "count": {"$lt": LIMITS[kind]}}, {"$inc": {"count": 1}}, return_document=ReturnDocument.AFTER)
    if doc:
        return 0
    held = await col.find_one({"key": key}) or {"since": now}
    span = timedelta(seconds=held["lock_s"]) if held.get("lock_s") else win
    return max(1, int((_aware(held["since"]) + span - now).total_seconds()))


def _aware(t):
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


async def used_up(db, kind: str, subject: str) -> int:
    """After a wrong try: seconds left if that try was the last one allowed (so the lock shows at once), else 0."""
    col, key, now = db["auth_limits"], f"{kind}:{subject}", _now()
    doc = await col.find_one({"key": key})
    if not doc or doc["count"] < LIMITS[kind]:
        return 0
    if kind in ESCALATE and not doc.get("lock_s"):  # this wrong try filled the slots: the lock starts now, doubled on repeats
        strikes = 1 if not doc.get("struck_at") or _aware(doc["struck_at"]) < now - timedelta(hours=24) else int(doc.get("strikes") or 0) + 1
        lock = min(WINDOW * (2 ** min(strikes - 1, 16)), MAX_LOCK)  # capped exponent: many repeat strikes overflowed timedelta (500)
        await col.update_one({"key": key}, {"$set": {"lock_s": int(lock.total_seconds()), "since": now, "strikes": strikes, "struck_at": now}})
        return int(lock.total_seconds())
    span = timedelta(seconds=doc["lock_s"]) if doc.get("lock_s") else WINDOWS.get(kind, WINDOW)
    return max(1, int((_aware(doc["since"]) + span - now).total_seconds()))


async def clear(db, kind: str, subject: str) -> None:
    await db["auth_limits"].update_one({"key": f"{kind}:{subject}"}, {"$set": {"count": 0}, "$unset": {"lock_s": ""}})  # strikes stay (24 h)


async def give_back(db, kind: str, subject: str) -> None:
    """A right answer doesn't use up the device's budget."""
    await db["auth_limits"].update_one({"key": f"{kind}:{subject}", "count": {"$gt": 0}}, {"$inc": {"count": -1}})
