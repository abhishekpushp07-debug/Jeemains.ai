# Phase 102 helper: inspect slow log by time bucket and clean pytest- client errors (by session prefix created by tests)
import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv('/app/backend/.env')


async def main():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    if sys.argv[1:] == ["clean"]:
        try:
            r = await db.client_errors.delete_many({"session": {"$regex": "^pytest-"}, "message": {"$regex": "^pytest-"}})
            print("deleted", r.deleted_count)
        except Exception as e:
            print("delete failed", e)
        return
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    pipe = [{"$match": {"at": {"$gte": since}}},
            {"$group": {"_id": {"r": "$route", "m": {"$dateToString": {"format": "%H:%M", "date": "$at"}}, "s": "$status"}, "n": {"$sum": 1}, "max": {"$max": "$ms"}}},
            {"$sort": {"_id.m": 1}}]
    async for d in db.app_slow_log.aggregate(pipe):
        if d["_id"]["r"] in ("/stories/svg/{name}", "/rf/league/gangwar") or d["_id"]["s"] >= 500:
            print(d["_id"]["m"], d["_id"]["r"], d["_id"]["s"], d["n"], d["max"])
    print("now", datetime.now(timezone.utc).strftime("%H:%M"))


asyncio.run(main())
