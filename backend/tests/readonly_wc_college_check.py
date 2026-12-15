# Read-only sanity of the real preview DB for the college tools gate and the newest builds (no writes of any kind).
import asyncio
import os
import sys

from dotenv import dotenv_values
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wc_college  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
CHECK = ["jk-20261214-191337", "tr-20261214-195427", "od-20261214-194422", "cg-20261215-211808", "jh-20261215-212305", "as-20261215-215725"]


async def main():
    db = AsyncIOMotorClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
    cov = await wc_college.coverage(db)
    print("complete:", cov["complete"], "covered:", cov["covered"], "/", cov["of"], "mcc:", cov["mcc"], "gaps:", cov["gaps"])
    print("tools_open:", await wc_college.tools_open(db))
    sw = await db.wc_settings.find_one({"_id": "college_tools"})
    print("college_tools switch doc:", None if sw is None else {k: sw.get(k) for k in ("on", "at")})
    auths = await db.wc_college_builds.distinct("authority", {"ok": True})
    bad = []
    for a in sorted(auths):
        b = await wc_college.active_build(db, a)
        n = await db.wc_college_cutoffs.count_documents({"build": b["_id"]})
        print(f"  {a:45s} {b['_id']:28s} rows={n}")
        if n == 0:
            bad.append((a, b["_id"]))
    print("authorities with ok builds:", len(auths), "zero-row newest builds:", bad)
    for bid in CHECK:
        b = await db.wc_college_builds.find_one({"_id": bid}, {"authority": 1, "ok": 1})
        act = await wc_college.active_build(db, b["authority"]) if b else None
        rows = probs = 0
        samples = []
        async for r in db.wc_college_cutoffs.find({"build": bid}, {"open": 1, "close": 1, "src": 1}):
            rows += 1
            o, c, s = r.get("open"), r.get("close"), r.get("src") or {}
            ok = isinstance(o, (int, float)) and isinstance(c, (int, float)) and not isinstance(o, bool) and not isinstance(c, bool) and o <= c
            ok = ok and bool(s.get("doc")) and s.get("page") not in (None, "")
            if not ok:
                probs += 1
                if len(samples) < 3:
                    samples.append({"_id": r["_id"], "open": o, "close": c, "src": s})
        print(f"{bid}: exists={bool(b)} ok={b and b.get('ok')} active={act and act['_id'] == bid} rows={rows} problems={probs} {samples}")


asyncio.run(main())
