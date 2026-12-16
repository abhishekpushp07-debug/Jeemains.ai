"""Phase 49 (Q-482): byte size p95 of every stored picture variant, as stored vs as served (lean), and warms the
lean disk cache. Read-only on storage.   cd /app/backend && nice -n 15 python3 /app/memory/product/phase49/proof/img_p95_49.py"""
import asyncio, json, os, sys
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402
load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from features.colleges import router as R  # noqa: E402


def p95(xs):
    xs = sorted(xs)
    return xs[max(0, int(len(xs) * 0.95) - 1)] if xs else 0


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    keys = set()
    for coll in ("college_images", "college_story_images", "college_drawings"):
        async for d in db[coll].find({}, {"_id": 0, "key_thumb": 1, "key_mid": 1, "key_full": 1}):
            keys |= {d[k] for k in ("key_thumb", "key_mid", "key_full") if d.get(k)}
    out = {k: {"stored": [], "served": []} for k in R.LEAN_BUDGET}
    for key in sorted(keys):
        kind = next((k for k in R.LEAN_BUDGET if key.endswith(f"-{k}.webp")), None)
        if not kind:
            continue
        try:
            raw = R.storage.get(key)
            out[kind]["stored"].append(len(raw)); out[kind]["served"].append(len(R.lean(key)))
        except Exception:
            pass
    res = {k: {"n": len(v["stored"]), "stored_p95": p95(v["stored"]), "served_p95": p95(v["served"]), "budget": R.LEAN_BUDGET[k]} for k, v in out.items()}
    json.dump(res, open("/app/memory/product/phase49/proof/img_p95_49.json", "w"), indent=1)
    print(res)

asyncio.run(main())
