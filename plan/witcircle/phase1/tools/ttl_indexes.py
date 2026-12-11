#!/usr/bin/env python3
"""Which collections empty themselves by design: every TTL (expiry) index in the database, read-only.
    python3 tools/ttl_indexes.py"""
import asyncio
import os
import sys

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402


async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for name in sorted(await db.list_collection_names()):
        if name.startswith("system."):
            continue
        for idx, info in (await db[name].index_information()).items():
            if "expireAfterSeconds" in info:
                print(f"{name}\t{idx}\t{info['key']}\texpireAfterSeconds={info['expireAfterSeconds']}")


asyncio.run(main())
