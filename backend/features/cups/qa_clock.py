"""QA only: move Cup Night's IST clock (never used by the app itself, so production stays on the real clock).

    python -m features.cups.qa_clock 19:10          # Cup Night now reads 7:10 pm IST (the clock keeps running)
    python -m features.cups.qa_clock 18:50 --fresh  # same, and a brand-new empty Cup Night for this test
    python -m features.cups.qa_clock off            # back to the real clock
"""
import asyncio
import sys
import time
from datetime import datetime

from core.db import get_db
from features.cups.clock import IST


async def main(arg: str, fresh: bool) -> None:
    from features.colleges import mode
    if mode.production():
        raise SystemExit("REFUSED: the QA clock is preview only (production mode)")
    db = get_db()
    row = await db["rf_qa"].find_one({"_id": "cup_clock"}) or {}
    if arg == "off":
        await db["rf_qa"].update_one({"_id": "cup_clock"}, {"$set": {"on": False, "offset": 0}}, upsert=True)
        print("Cup Night QA clock: off (real IST clock)")
        return
    hh, mm = (int(x) for x in arg.split(":"))
    now = time.time()
    real = datetime.fromtimestamp(now, IST)
    target = real.replace(hour=hh, minute=mm, second=0, microsecond=0).timestamp()
    epoch = int(row.get("epoch", 0)) + 1 if fresh or not row.get("epoch") else int(row["epoch"])
    await db["rf_qa"].update_one({"_id": "cup_clock"}, {"$set": {"on": True, "offset": target - now, "epoch": epoch, "set_ts": now, "is_test": True}}, upsert=True)
    print(f"Cup Night QA clock: {arg} IST now (epoch {epoch}); the backend picks it up within 1 s")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], "--fresh" in sys.argv[2:]))
