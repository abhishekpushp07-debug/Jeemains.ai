# T1 iteration 202: try to break the partner scan lock (concurrent scans + package build) and the verify count
# (concurrent wrong PINs). Own test database *_t_t1break, dropped at the end. Nothing reaches the real website.
import asyncio
import os
import sys
import tempfile
import time
import uuid
from pathlib import Path

import pytest
from aiohttp import web
from dotenv import dotenv_values
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partner_feed as pf
import partner_package as pp
import test_partner_share as tps

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_t1break"
assert NAME.endswith("_t_t1break") and NAME != ENV["DB_NAME"]
tps.NAME = NAME  # the shared-students world() opens this database


def card(i):
    return {"id": f"T1c{i}", "subject": "Physics", "chapter": "Kinematics", "prompt": f"TEST_{i}", "options": ["a", "b"], "answer": 0}


@pytest.fixture(autouse=True)
def fresh():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    yield
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def run(fn):
    async def go():
        c = AsyncMongoClient(ENV["MONGO_URL"])
        try:
            await pf.ensure_indexes(c[NAME])
            return await fn(c[NAME])
        finally:
            await c.close()
    return asyncio.run(go())


# Lock: 12 scans of the same dataset at once make exactly one version
def test_many_concurrent_scans_one_version():
    sync = MongoClient(ENV["MONGO_URL"])[NAME]
    sync.rf_cards.insert_many([card(i) for i in range(50)])
    res = run(lambda db: asyncio.gather(*[pf.scan(db, "rf_cards") for _ in range(12)]))
    done = [r for r in res if r]
    assert len(done) == 1, res
    head = sync.partner_feed_versions.find_one({"_id": "rf_cards"})
    assert head["version"] == 1 and head["lock_by"] is None and head["scanning"] is False
    assert sync.partner_feed_log.count_documents({"dataset": "rf_cards"}) == 1


# Lock: a package build and scans at the same moment; the ZIP's versions equal the heads and no duplicate versions
def test_package_build_vs_concurrent_scans(monkeypatch):
    sync = MongoClient(ENV["MONGO_URL"])[NAME]
    tmp = Path(tempfile.mkdtemp())
    monkeypatch.setattr(pp, "OUT", tmp)
    monkeypatch.setattr(pp, "ZIP", tmp / pp.ZIP_NAME)

    sync.rf_cards.insert_many([card(i) for i in range(30)])

    async def go(db):
        async def adder():
            for i in range(30, 40):
                await db.rf_cards.insert_one(card(i))
                await pf.scan(db, "rf_cards")
                await asyncio.sleep(0.05)
        b, _ = await asyncio.gather(pp.build(db, "t1"), adder())
        return b
    out = run(go)
    assert out["bytes"] > 0
    pkg = sync.partner_package.find_one({"_id": "package"})
    log = list(sync.partner_feed_log.find({"dataset": "rf_cards"}, {"_id": 0, "version": 1}))
    vs = [r["version"] for r in log]
    assert len(vs) == len(set(vs)), vs  # no version written twice
    assert pkg["state"] == "ready" and pkg["versions"]["rf_cards"] <= max(vs)
    heads = {d["_id"]: d for d in sync.partner_feed_versions.find({})}
    assert all(h.get("lock_by") is None for h in heads.values()) and all(not h.get("scanning") for h in heads.values())


# Lock: if the version update landed but the 'scanning' flag stayed up (server copy stopped), does the next scan clear it?
def test_scanning_flag_left_up_is_cleared_by_next_scan():
    sync = MongoClient(ENV["MONGO_URL"])[NAME]
    sync.rf_cards.insert_one(card(1))
    run(lambda db: pf.scan(db, "rf_cards"))
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"scanning": True}})
    run(lambda db: pf.scan(db, "rf_cards"))  # no data change
    assert sync.partner_feed_versions.find_one({"_id": "rf_cards"})["scanning"] is False, "/changes stays 503 until the next data change"


# Verify count: 20 wrong PINs at once for one number reach the website at most 5 times
def test_concurrent_wrong_verifies_never_pass_five():
    class Slow(tps.Site):
        async def sign_in(self, req):
            await asyncio.sleep(0.3)
            return await super().sign_in(req)

    async def go():
        old = tps.Site
        tps.Site = Slow
        try:
            site, partner, db, session, http, _, close = await tps.world()
        finally:
            tps.Site = old
        try:
            await db.partner_settings.update_one({"_id": "share"}, {"$set": {"inbound_on": True, "inbound_key_sha256": tps.ps._hash(tps.KEY)}}, upsert=True)
            rs = await asyncio.gather(*[tps.call(http, "9000000001", "9999") for _ in range(20)])
            codes = [r.status_code for r in rs]
            asked = [c for c in site.calls if c[0] == "sign_in"]
            kept = await db.partner_share_fails.count_documents({"cleared": {"$ne": True}})
            pending = await db.partner_share_fails.count_documents({"pending": True})
            rs2 = await asyncio.gather(*[tps.call(http, "9000000001", "9999") for _ in range(5)])
            asked2 = [c for c in site.calls if c[0] == "sign_in"]
            right = await tps.call(http, "9000000001", "1111")
            return codes, len(asked), kept, pending, [r.status_code for r in rs2], len(asked2), right.status_code
        finally:
            await close()
    codes, asked, kept, pending, codes2, asked2, right = asyncio.run(go())
    print("codes", codes, "asked", asked, "kept", kept, "pending", pending, "codes2", codes2, "asked2", asked2, "right", right)
    assert asked <= 5 and kept <= 5 and pending == 0
    assert asked2 <= 5 and right == (429 if asked2 >= 5 else 200)  # 5 kept wrongs pause even the right PIN; fewer let it pass
