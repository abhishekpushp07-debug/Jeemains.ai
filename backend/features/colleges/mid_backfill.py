"""Phase 39b (Q-388): add the 720 px WebP ("mid") to every picture already stored, made from our own stored 1080 px
copy (object storage), so nothing is downloaded from Commons again. Safe to re-run: pictures that have one are skipped.

    cd /app/backend && python -m features.colleges.mid_backfill
"""
import asyncio
import io
import sys

from PIL import Image

from features.colleges import pictures as pp
from features.colleges import storage

COLLS = ("college_images", "college_story_images", "college_drawings")


async def backfill(db, get=None) -> dict:
    get = get or storage.get
    done = {}
    for coll in COLLS:
        n = 0
        async for r in db[coll].find({"key_mid": {"$exists": False}, "key_full": {"$exists": True}}, {"_id": 1, "key_full": 1}):
            img = Image.open(io.BytesIO(get(r["key_full"]))).convert("RGB")
            mid = pp._webp(img, pp.MID_W, pp.MID_MAX)
            key = storage.put(r["key_full"].removesuffix("-full.webp") + "-mid.webp", mid)
            await db[coll].update_one({"_id": r["_id"]}, {"$set": {"key_mid": key, "bytes_mid": len(mid)}})
            n += 1
        done[coll] = n
    return done


async def main() -> int:
    from core.db import get_db
    print(await backfill(get_db()))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
