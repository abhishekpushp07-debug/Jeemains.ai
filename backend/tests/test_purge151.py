"""iteration_151 (privacy): account deletion leaves nothing personal in ANY per-user collection.

The test puts one row keyed to the student into every collection the purge covers (each owner-field shape plus a
uid-prefixed string _id), deletes the account through the API and asserts 0 seeded rows are left. It also checks the
startup orphan sweep: an rf_profiles row of a deleted or missing account is purged, and guest rows and live accounts are
never touched."""
import asyncio
import os
import uuid
from datetime import datetime, timezone

import sys

import httpx
from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import PyMongoError

sys.path.insert(0, os.path.dirname(__file__))
from phones import free_phone  # noqa: E402
from core.config import DB_NAME, MONGO_URL  # noqa: E402

API = "http://localhost:8001/api"


def _unique_fill(coll, keep: str = "") -> dict:
    """random values for the other fields of every unique index, so a seed row never collides on a missing (null) key;
    the owner field being seeded (`keep`) is never overwritten"""
    out = {}
    for ix in coll.index_information().values():
        if ix.get("unique"):
            for k, _ in ix["key"]:
                if k not in ("_id", keep):
                    out[k] = "seed151-" + uuid.uuid4().hex
    return out


def test_every_per_user_collection_is_empty_after_delete():
    from features.accounts.purge import FIELDS, SKIP
    db = MongoClient(MONGO_URL)[DB_NAME]
    phone, gid, tag = free_phone(), "t151del" + uuid.uuid4().hex[:10], "seed151-" + uuid.uuid4().hex[:8]
    c = httpx.Client(base_url=API, timeout=30, headers={"X-Real-IP": f"203.2.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}"})
    r = c.post("/account/create", json={"name": "Purge Seed", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid})
    assert r.status_code == 201, r.text
    tok = r.json()["token"]
    aid = str(db.accounts.find_one({"phone": phone, "deleted_at": None})["_id"])
    uid = f"a:{aid}"
    seeded, skipped = [], []
    for name in sorted(db.list_collection_names()):
        if name in SKIP or name.startswith("system."):
            continue
        coll = db[name]
        try:
            for i, f in enumerate(FIELDS):  # one row per owner-field shape the purge knows
                val = gid if f == "guest_id" else (aid if f == "account_id" else uid)
                coll.insert_one({**_unique_fill(coll, f), f: val, "seed151": tag})
            coll.insert_one({**_unique_fill(coll), "_id": f"{uid}:seed151", "seed151": tag})  # per-day / per-week key shape
            seeded.append(name)
        except PyMongoError as e:  # a collection whose unique uid row already exists: mark that row instead
            if coll.update_many({"uid": uid}, {"$set": {"seed151": tag}}).matched_count:
                seeded.append(name)
            else:
                skipped.append((name, type(e).__name__))
    assert len(seeded) >= 50, (len(seeded), skipped[:5])
    assert c.post("/account/delete", headers={"Authorization": f"Bearer {tok}"}, json={"pin": "5172", "confirm": "DELETE"}).status_code == 200
    left = {n: k for n in seeded if (k := db[n].count_documents({"seed151": tag}))}
    assert left == {}, f"seeded personal rows left after deletion: {left}"
    assert not skipped, skipped


def test_startup_orphan_sweep_purges_only_dead_accounts():
    from motor.motor_asyncio import AsyncIOMotorClient
    from features.accounts.purge import purge_orphans
    db = MongoClient(MONGO_URL)[DB_NAME]
    dead, live, ghost = ObjectId(), ObjectId(), ObjectId()
    db.accounts.insert_many([{"_id": dead, "deleted_at": datetime.now(timezone.utc), "is_test": True},
                             {"_id": live, "deleted_at": None, "is_test": True}])
    g = "g:t151orphan" + uuid.uuid4().hex[:8]
    db.rf_profiles.insert_many([{"uid": f"a:{dead}", "xp": 5}, {"uid": f"a:{ghost}", "xp": 6}, {"uid": f"a:{live}", "xp": 7}, {"uid": g, "xp": 8}])
    db.rf_week_stats.insert_one({"_id": f"a:{dead}:2026-W53", "xp": 5})
    try:
        async def run():
            return await purge_orphans(AsyncIOMotorClient(MONGO_URL)[DB_NAME])
        n = asyncio.run(run())
        assert n >= 2
        assert db.rf_profiles.count_documents({"uid": {"$in": [f"a:{dead}", f"a:{ghost}"]}}) == 0
        assert db.rf_week_stats.count_documents({"_id": f"a:{dead}:2026-W53"}) == 0  # the full purge, not only the profile
        assert db.rf_profiles.count_documents({"uid": {"$in": [f"a:{live}", g]}}) == 2  # live account + guest untouched
        assert asyncio.run(run()) == 0  # idempotent
    finally:
        db.accounts.delete_many({"_id": {"$in": [dead, live]}})
        db.rf_profiles.delete_many({"uid": {"$in": [f"a:{live}", g]}})
