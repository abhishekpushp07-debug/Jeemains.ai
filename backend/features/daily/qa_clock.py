"""QA only: move All India Rapid's IST clock (never used by the app itself, so production stays on the real clock).

    python -m features.daily.qa_clock 23:59:30             # today, 23:59:30 IST (the clock keeps running)
    python -m features.daily.qa_clock 2026-12-20T10:00:00  # any IST day and time
    python -m features.daily.qa_clock +1d                  # one day later than the QA clock reads now
    python -m features.daily.qa_clock monday               # next Monday 00:00:00 IST (the league week turns; Phase 21)
    python -m features.daily.qa_clock off                  # back to the real clock
"""
import asyncio
import sys
import time
from datetime import datetime, timedelta

from core.db import get_db
from features.daily.clock import IST


async def main(arg: str) -> None:
    from features.colleges import mode
    if mode.production():
        raise SystemExit("REFUSED: the QA clock is preview only (production mode)")
    db = get_db()
    row = await db["rf_qa"].find_one({"_id": "daily_clock", "on": True}) or {}
    real = time.time()
    if arg == "off":
        await db["rf_qa"].update_one({"_id": "daily_clock"}, {"$set": {"on": False, "offset": 0}}, upsert=True)
        print("All India QA clock: off (real IST clock)")
        return
    if arg == "monday":
        base = datetime.fromtimestamp(real + float(row.get("offset", 0)), IST)
        target = (base + timedelta(days=7 - base.weekday())).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    elif arg.startswith("+") and arg.endswith("d"):
        target = real + float(row.get("offset", 0)) + 86400 * int(arg[1:-1])
    elif "T" in arg:
        target = datetime.strptime(arg, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=IST).timestamp()
    else:
        hh, mm, ss = (int(x) for x in (arg.split(":") + ["0"])[:3])
        base = datetime.fromtimestamp(real + float(row.get("offset", 0)), IST)
        target = base.replace(hour=hh, minute=mm, second=ss, microsecond=0).timestamp()
    await db["rf_qa"].update_one({"_id": "daily_clock"}, {"$set": {"on": True, "offset": target - real, "set_ts": real, "is_test": True}}, upsert=True)
    print("All India QA clock:", datetime.fromtimestamp(target, IST).strftime("%Y-%m-%d %H:%M:%S IST"), "(picked up within 1 s)")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
