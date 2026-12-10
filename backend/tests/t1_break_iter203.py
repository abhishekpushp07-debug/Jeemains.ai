# T1 iteration 203: try to break the new deliver() claim, requeue() under the lock, and the one-query verify count.
# Own test database *_t_t1b203, dropped at the end. Stand-in partner on 127.0.0.1; nothing reaches the real website.
import asyncio
import os
import random
import sys

import pytest
from aiohttp import web
from dotenv import dotenv_values
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partner_feed as pf
import test_partner_share as tps

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_t1b203"
assert NAME.endswith("_t_t1b203") and NAME != ENV["DB_NAME"]
tps.NAME = NAME
DS = list(pf.DATASETS)


@pytest.fixture(autouse=True)
def fresh():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    yield
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


async def partner_server(delay):
    got = []

    async def hook(req):
        got.append(req.headers.get("X-JEELIVE-Delivery"))
        await asyncio.sleep(delay)
        return web.Response(text="ok")
    app = web.Application()
    app.router.add_post("/hook", hook)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    return got, f"http://127.0.0.1:{port}/hook", runner


async def with_db(fn):
    c = AsyncMongoClient(ENV["MONGO_URL"])
    try:
        db = c[NAME]
        await pf.ensure_indexes(db)
        return await fn(db)
    finally:
        await c.close()


async def feed_on(db, url):
    await db.partner_settings.update_one({"_id": "feed"}, {"$set": {"on": True, "webhook_url": url, "secret": "whsec_TEST"}}, upsert=True)


# Claim: 6 deliver() at once (loop + many Send now) send each pending message exactly once
def test_parallel_delivers_send_each_message_once():
    async def go(db):
        got, url, runner = await partner_server(0.2)
        try:
            await feed_on(db, url)
            for i, n in enumerate(DS[:4]):
                await pf.queue(db, n, 1)
            sent = await asyncio.gather(*[pf.deliver(db) for _ in range(6)])
            return got, sent, await db.partner_feed_deliveries.count_documents({"state": "confirmed"})
        finally:
            await runner.cleanup()
    got, sent, confirmed = asyncio.run(with_db(go))
    print("got", got, "sent", sent)
    assert len(got) == 4 and len(set(got)) == 4 and sum(sent) == 4 and confirmed == 4


# Claim lease: deliver() computes the lease from its START time; after slow sends the lease of a later message is
# already over when it is taken, so a second deliver() can take and send it too. (Lease scaled to 1 s for the test.)
def test_lease_is_from_claim_time_not_from_start(monkeypatch):
    monkeypatch.setattr(pf, "SEND_LEASE", 1)

    async def go(db):
        got, url, runner = await partner_server(1.5)
        try:
            await feed_on(db, url)
            await pf.queue(db, DS[0], 1)
            await pf.queue(db, DS[1], 1)
            a = asyncio.create_task(pf.deliver(db))
            await asyncio.sleep(1.7)  # A is now sending the 2nd message under a lease that ended at start+1 s
            b = await pf.deliver(db)
            await a
            return got, b
        finally:
            await runner.cleanup()
    got, b = asyncio.run(with_db(go))
    print("got", got, "second deliver sent", b)
    assert len(got) == len(set(got)), f"same delivery sent twice: {got}"


# requeue vs scans: whatever the interleaving, the one pending message is the newest version
def test_requeue_never_replaces_newer_scan_message():
    async def go(db):
        res = []
        for round_ in range(8):
            await db.rf_cards.insert_one({"id": f"T1r{round_}", "subject": "Physics", "chapter": "Kinematics", "prompt": f"TEST_{round_}",
                                          "options": ["a", "b"], "answer": 0})
            calls = [pf.requeue(db, "rf_cards"), pf.scan(db, "rf_cards"), pf.requeue(db, "rf_cards")] if round_ % 2 else [pf.scan(db, "rf_cards"), pf.requeue(db, "rf_cards"), pf.requeue(db, "rf_cards")]
            out = await asyncio.gather(*calls)
            head = await db.partner_feed_versions.find_one({"_id": "rf_cards"})
            pend = await db.partner_feed_deliveries.find({"dataset": "rf_cards", "state": "pending"}, {"_id": 0, "version": 1}).to_list(None)
            res.append((out, head.get("version", 0), [p["version"] for p in pend], head.get("lock_by")))
        return res
    res = asyncio.run(with_db(go))
    for out, v, pend, lock in res:
        print(out, v, pend, lock)
        assert lock is None
        assert len(pend) <= 1 and (not pend or pend[0] == v), (v, pend)
    assert res[-1][1] >= 1


# Verify count with random website delays, 4 rounds of 12 wrong PINs at once: never more than 5 reach the website
@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_random_latency_wrong_pins_stop_at_five(seed):
    rnd = random.Random(seed)

    class Jitter(tps.Site):
        async def sign_in(self, req):
            await asyncio.sleep(rnd.random() * 0.4)
            return await super().sign_in(req)

    async def go():
        old = tps.Site
        tps.Site = Jitter
        try:
            site, partner, db, session, http, _, close = await tps.world()
        finally:
            tps.Site = old
        try:
            await db.partner_settings.update_one({"_id": "share"}, {"$set": {"inbound_on": True, "inbound_key_sha256": tps.ps._hash(tps.KEY)}}, upsert=True)
            rs = await asyncio.gather(*[tps.call(http, "9000000002", "9999") for _ in range(12)])
            asked = len([c for c in site.calls if c[0] == "sign_in"])
            kept = await db.partner_share_fails.count_documents({"cleared": {"$ne": True}})
            pending = await db.partner_share_fails.count_documents({"pending": True})
            ra = [r.headers.get("retry-after") for r in rs if r.status_code == 429]
            total = await db.partner_share_fails.count_documents({})
            return asked, kept, pending, ra, total
        finally:
            await close()
    asked, kept, pending, ra, total = asyncio.run(go())
    print("asked", asked, "kept", kept, "pending", pending, "retry-after", ra, "rows", total)
    assert asked <= 5 and kept == asked and pending == 0 and total == 12
