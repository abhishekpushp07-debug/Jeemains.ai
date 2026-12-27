"""Cup Night's clock: every day at 8:00 pm IST, doors from 7:00 pm (the old app's cups.py rules).

QA only: a row {_id: "cup_clock", on: true, offset, epoch} in rf_qa, written by `python -m features.cups.qa_clock`, shifts the
IST clock Cup Night reads, so testers can stand at 6:50, 7:10, 7:55 or 8:00 pm. Nothing in the app writes that row, so a
production database never has it: the override is off by default. RF_CUP_NIGHT_AT ("HH:MM", IST) moves the daily start.
"""
import os
import time
from datetime import datetime, timedelta, timezone

from core.db import get_db
from features.colleges import mode

IST = timezone(timedelta(hours=5, minutes=30))
NIGHT_HOUR, NIGHT_MINUTE = (int(x) for x in os.environ.get("RF_CUP_NIGHT_AT", "20:00").split(":"))
DOORS_SECONDS = 3600  # seats can be taken an hour before
_cache = [-10.0, 0.0, 0]  # read at (monotonic), offset seconds, epoch


async def qa_shift() -> tuple:
    """(offset seconds, epoch). (0, 0) unless a tester switched the QA clock on."""
    if time.monotonic() - _cache[0] > 1:
        row = None if mode.production() else await get_db()["rf_qa"].find_one({"_id": "cup_clock", "on": True})  # never in production
        _cache[:] = [time.monotonic(), float(row["offset"]) if row else 0.0, int(row.get("epoch", 0)) if row else 0]
    return _cache[1], _cache[2]


def forget() -> None:
    _cache[0] = -10.0


def ist_time(ts: float) -> str:
    """"8:00 pm" in IST, for the app to show as it is."""
    d = datetime.fromtimestamp(ts, IST)
    return f"{d.hour % 12 or 12}:{d.minute:02d} {'am' if d.hour < 12 else 'pm'}"


async def tonight(now: float) -> dict:
    """Today's Cup Night in real time. With the QA clock the IST day and the 8 pm moment follow the shifted clock."""
    off, epoch = await qa_shift()
    v = datetime.fromtimestamp(now + off, IST)
    start_v = v.replace(hour=NIGHT_HOUR, minute=NIGHT_MINUTE, second=0, microsecond=0).timestamp()
    day = v.strftime("%Y-%m-%d")
    return {"day": day, "base": f"{day}-qa{epoch}" if epoch else day, "start": start_v - off, "doors": start_v - off - DOORS_SECONDS,
            "time_label": ist_time(start_v), "doors_label": ist_time(start_v - DOORS_SECONDS), "qa": bool(off or epoch)}
