# Read-only: src key shapes and open<=close per newest build of every authority (no writes).
import asyncio
import os
import sys
from collections import Counter

from dotenv import dotenv_values
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wc_college  # noqa: E402

ENV = dotenv_values("/app/backend/.env")


async def main():
    db = AsyncIOMotorClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
    for a in sorted(await db.wc_college_builds.distinct("authority", {"ok": True})):
        b = await wc_college.active_build(db, a)
        shapes, bad_order, non_num = Counter(), 0, 0
        async for r in db.wc_college_cutoffs.find({"build": b["_id"]}, {"open": 1, "close": 1, "src": 1}):
            shapes[tuple(sorted((r.get("src") or {}).keys()))] += 1
            o, c = r.get("open"), r.get("close")
            if not (isinstance(o, (int, float)) and isinstance(c, (int, float))):
                non_num += 1
            elif o > c:
                bad_order += 1
        print(f"{b['_id']:26s} open>close={bad_order} non_numeric={non_num} src_shapes={dict(shapes)}")


asyncio.run(main())
