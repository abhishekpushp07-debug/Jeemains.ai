"""All India Rapid's clock: the IST day and midnight (Phase 19).

QA only: a row {_id: "daily_clock", on: true, offset} in rf_qa, written by `python -m features.daily.qa_clock`, shifts the
clock All India Rapid reads (the day's deck, the card timer, the board day), so testers can stand at 23:59:30 IST or jump
days. Nothing in the app writes that row, so a production database never has it: the override is off by default."""
import time
from datetime import datetime, timedelta, timezone

from core.db import get_db
from features.colleges import mode

IST = timezone(timedelta(hours=5, minutes=30))
_cache = [-10.0, 0.0]  # read at (monotonic), offset seconds


async def qa_on() -> bool:
    await now()
    return bool(_cache[1])


async def now() -> float:
    if time.monotonic() - _cache[0] > 1:
        row = None if mode.production() else await get_db()["rf_qa"].find_one({"_id": "daily_clock", "on": True})  # never in production
        _cache[:] = [time.monotonic(), float(row["offset"]) if row else 0.0]
    return time.time() + _cache[1]


def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts, IST).strftime("%Y-%m-%d")


def day_ends(day: str) -> float:
    return (datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=IST) + timedelta(days=1)).timestamp()


def day_before(day: str) -> str:
    return (datetime.strptime(day, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
