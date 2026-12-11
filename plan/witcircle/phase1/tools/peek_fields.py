#!/usr/bin/env python3
"""Field names (never values) of some collections, from up to 300 records each. Read-only. Used to find where a fact lives.
    python3 tools/peek_fields.py rf_cards push_devices ..."""
import asyncio
import os
import sys
from collections import Counter

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402


def walk(doc, prefix="", out=None):
    out = out if out is not None else set()
    for k, v in doc.items():
        name = prefix + str(k)
        out.add(name)
        if isinstance(v, dict) and len(v) < 40:
            walk(v, name + ".", out)
    return out


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for name in sys.argv[1:]:
        seen = Counter()
        async for d in db[name].find({}).limit(300):
            seen.update(walk(d))
        print(f"{name}: " + ", ".join(f"{k}({c})" for k, c in sorted(seen.items())))


asyncio.run(main())
