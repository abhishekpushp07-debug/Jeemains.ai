# Partner app live data feed (partner_feed.py) on its own test database, with a stand-in partner server on this machine.
import asyncio
import hashlib
import hmac
import json
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

import os  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import partner_feed as pf

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_partner_feed"
assert NAME.endswith("_t_partner_feed") and NAME != ENV["DB_NAME"]  # this file only ever touches its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
KEY = "jlp_test_key_abcdefghijklmnopqrstuvwxyz"
SECRET = "whsec_test_secret_123456"


def run(coro_fn):
    async def go():
        client = AsyncMongoClient(ENV["MONGO_URL"])
        try:
            return await coro_fn(client[NAME])
        finally:
            await client.close()
    return asyncio.run(go())


def card(i, **kw):
    return {"id": f"c{i}", "exam": "JEE", "subject": "Physics", "chapter": "Gravitation", "prompt": f"Q{i}", "options": ["a", "b", "c", "d"],
            "answer": 1, "explain": "", "retired": False, **kw}


class Partner(BaseHTTPRequestHandler):
    got, answer = [], 200

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        Partner.got.append((dict(self.headers), body))
        self.send_response(Partner.answer)
        self.end_headers()

    def log_message(self, *a):
        pass


@pytest.fixture(scope="module", autouse=True)
def fresh():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.rf_cards.insert_many([card(1), card(2), card(3)])
    sync.rf_daily.insert_one({"exam": "JEE", "day": "2026-12-10", "card_ids": ["c1", "c2"]})
    server = HTTPServer(("127.0.0.1", 0), Partner)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    sync.partner_settings.insert_one({"_id": "feed", "on": True, "key_sha256": hashlib.sha256(KEY.encode()).hexdigest(),
                                      "secret": SECRET, "webhook_url": f"http://127.0.0.1:{server.server_port}/hook"})
    run(pf.ensure_indexes)
    yield
    server.shutdown()
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def test_versions_rise_only_on_change_and_nothing_is_deleted():
    r = run(lambda db: pf.scan(db, "rf_cards"))
    assert (r["version"], r["added"], r["changed"], r["retired"]) == (1, 3, 0, 0)
    assert run(lambda db: pf.scan(db, "rf_cards")) is None  # same data: same version
    sync.rf_cards.update_one({"id": "c2"}, {"$set": {"prompt": "Q2 edited"}})
    r = run(lambda db: pf.scan(db, "rf_cards"))
    assert (r["version"], r["added"], r["changed"], r["retired"]) == (2, 0, 1, 0)
    sync.rf_cards.update_one({"id": "c3"}, {"$set": {"retired": True}})
    r = run(lambda db: pf.scan(db, "rf_cards"))
    assert (r["version"], r["retired"]) == (3, 1)
    sync.rf_cards.delete_one({"id": "c1"})  # gone at the source: stays in the feed as retired
    r = run(lambda db: pf.scan(db, "rf_cards"))
    assert (r["version"], r["retired"]) == (4, 1)
    rows = {d["id"]: d for d in sync.partner_feed_items.find({"dataset": "rf_cards"})}
    assert set(rows) == {"c1", "c2", "c3"} and rows["c1"]["state"] == rows["c3"]["state"] == "retired" and rows["c2"]["data"]["prompt"] == "Q2 edited"
    assert sync.partner_feed_log.count_documents({"dataset": "rf_cards"}) == 4
    # only the newest message waits; the older ones were replaced
    assert sync.partner_feed_deliveries.count_documents({"dataset": "rf_cards", "state": "pending"}) == 1
    assert sync.partner_feed_deliveries.count_documents({"dataset": "rf_cards", "state": "superseded"}) == 3


def test_every_dataset_scans_without_student_data():
    out = run(pf.scan_all)
    names = {r["dataset"] for r in out}
    assert {"rf_daily", "rf_chapters", "rf_rules", "rank_tables", "assets"} <= names
    rules = sync.partner_feed_items.find_one({"dataset": "rf_rules", "id": "avatars"})["data"]
    assert rules and all("prompt" not in a for a in rules)
    assert sync.partner_feed_items.count_documents({"dataset": "assets"}) > 100
    assert sync.partner_feed_items.count_documents({"dataset": "rank_tables", "id": "rank_data/comedk_2026.json"}) == 1
    blob = json.dumps(list(sync.partner_feed_items.find({"kind": "json"}, {"_id": 0, "data": 1})), default=str).lower()
    for word in ("phone", "pin_hash", "password", "contacts"):
        assert f'"{word}"' not in blob


def test_signed_message_reaches_the_partner_and_failures_retry():
    Partner.got.clear()
    Partner.answer = 200
    sent = run(pf.deliver)
    assert sent >= 1 and Partner.got
    headers, body = Partner.got[0]
    t, v1 = (p.split("=", 1)[1] for p in headers["X-JEELIVE-Signature"].split(","))
    assert hmac.compare_digest(v1, hmac.new(SECRET.encode(), t.encode() + b"." + body, hashlib.sha256).hexdigest())
    msg = json.loads(body)
    assert msg["event"] == "data.changed" and msg["contract_version"] == pf.CONTRACT and msg["version"] >= 1
    assert sync.partner_feed_deliveries.count_documents({"state": "confirmed"}) == sent
    # a partner that answers 500 is asked again later; the message stays pending with a later time
    sync.rf_cards.insert_one(card(9))
    run(lambda db: pf.scan(db, "rf_cards"))
    Partner.answer = 500
    run(pf.deliver)
    d = sync.partner_feed_deliveries.find_one({"dataset": "rf_cards", "state": "pending"})
    assert d["attempts"] == 1 and d["last"] == 500 and d["next_at"].replace(tzinfo=timezone.utc) > datetime.now(timezone.utc)
    assert sync.partner_feed_errors.count_documents({"side": "message"}) >= 1
    Partner.answer = 200


def test_routes_key_paging_files_and_reports():
    app = FastAPI()
    client = AsyncMongoClient(ENV["MONGO_URL"])
    app.include_router(pf.make_router(client[NAME]), prefix="/api")
    with TestClient(app) as c:  # one event loop for every request (the Mongo client is bound to it)
        routes(c)


def routes(c):
    auth = {"Authorization": f"Bearer {KEY}"}
    assert c.get("/api/partner/v1/feed/versions").status_code == 401
    assert c.get("/api/partner/v1/feed/versions", headers={"Authorization": "Bearer jlp_wrong_key_wrong_key_wrong"}).status_code == 401
    v = c.get("/api/partner/v1/feed/versions", headers=auth)
    assert v.status_code == 200 and v.headers["cache-control"] == "no-store"
    heads = {d["dataset"]: d for d in v.json()["datasets"]}
    assert heads["rf_cards"]["version"] == 5 and set(heads) == set(pf.DATASETS)
    # pages of 2 carry the same version; once it moves on, a client paging with &version gets 409
    p1 = c.get("/api/partner/v1/feed/rf_cards/changes", params={"since": 0, "limit": 2}, headers=auth).json()
    assert len(p1["items"]) == 2 and p1["next_after"] and p1["version"] == 5 and "data" in p1["items"][0]
    p2 = c.get("/api/partner/v1/feed/rf_cards/changes", params={"since": 0, "limit": 2, "after": p1["next_after"], "version": 5}, headers=auth).json()
    assert len(p1["items"]) + len(p2["items"]) == 4 and p2["next_after"] is None
    since4 = c.get("/api/partner/v1/feed/rf_cards/changes", params={"since": 4}, headers=auth).json()
    assert [i["id"] for i in since4["items"]] == ["c9"]
    assert c.get("/api/partner/v1/feed/rf_cards/changes", params={"since": 0, "version": 3}, headers=auth).status_code == 409
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"scanning": True}})
    busy = c.get("/api/partner/v1/feed/rf_cards/changes", headers=auth)
    assert busy.status_code == 503 and busy.headers["retry-after"] == "30"
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"scanning": False}})
    # a file item comes with its checksum
    f = c.get("/api/partner/v1/feed/rank_tables/file", params={"id": "rank_data/bitsat_cutoffs.json"}, headers=auth)
    assert f.status_code == 200 and hashlib.sha256(f.content).hexdigest() == f.headers["x-content-sha256"]
    assert c.get("/api/partner/v1/feed/nope/changes", headers=auth).status_code == 404
    assert c.post("/api/partner/v1/feed/applied", json={"dataset": "rf_cards", "version": 5}, headers=auth).status_code == 200
    assert sync.partner_feed_applied.find_one({"_id": "rf_cards"})["version"] == 5
    assert c.post("/api/partner/v1/feed/applied", json={"dataset": "rf_cards", "version": 6}, headers=auth).status_code == 409  # not made yet
    assert c.post("/api/partner/v1/feed/failed", json={"dataset": "rf_cards", "version": 5, "message": "disk full"}, headers=auth).status_code == 200
    assert c.get("/api/partner/v1/feed/log", headers=auth).json()["entries"][0]["dataset"]
    # switched off: everything answers 503
    sync.partner_settings.update_one({"_id": "feed"}, {"$set": {"on": False}})
    assert c.get("/api/partner/v1/feed/versions", headers=auth).status_code == 503
    sync.partner_settings.update_one({"_id": "feed"}, {"$set": {"on": True}})


def test_one_scan_at_a_time_and_a_half_written_version_is_carried():
    async def two(db):
        sync.rf_cards.insert_one(card(20))
        return await asyncio.gather(pf.scan(db, "rf_cards"), pf.scan(db, "rf_cards"))
    done = [r for r in run(two) if r]
    assert len(done) == 1 and done[0]["added"] == 1  # the other found the dataset busy and left it to the next round
    head = sync.partner_feed_versions.find_one({"_id": "rf_cards"})
    assert head["lock_by"] is None and head["scanning"] is False and sync.partner_feed_log.count_documents({"dataset": "rf_cards", "version": head["version"]}) == 1
    # a lock another scan holds: skipped; one left by a stopped server copy: taken over
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"lock_by": "other", "lock_at": time.time()}})
    sync.rf_cards.insert_one(card(21))
    assert run(lambda db: pf.scan(db, "rf_cards")) is None
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"lock_at": time.time() - pf.LOCK_STALE - 1}})
    r = run(lambda db: pf.scan(db, "rf_cards"))
    assert r["added"] == 1 and r["version"] == head["version"] + 1
    # an item written for a version that never came out (a scan stopped half-way) goes out with the next version
    sync.partner_feed_items.update_one({"dataset": "rf_cards", "id": "c21"}, {"$set": {"v": r["version"] + 1}})
    again = run(lambda db: pf.scan(db, "rf_cards"))
    assert again and again["version"] == r["version"] + 1 and again["changed"] == 1
    assert run(lambda db: pf.scan(db, "rf_cards")) is None


def test_a_stuck_flag_clears_and_an_older_message_never_replaces_a_newer_one():
    sync.partner_feed_versions.update_one({"_id": "rf_cards"}, {"$set": {"scanning": True}})  # a server stopped half-way
    assert run(lambda db: pf.scan(db, "rf_cards")) is None
    assert sync.partner_feed_versions.find_one({"_id": "rf_cards"})["scanning"] is False
    head = sync.partner_feed_versions.find_one({"_id": "rf_cards"})["version"]
    run(lambda db: pf.queue(db, "rf_cards", head + 1))
    run(lambda db: pf.queue(db, "rf_cards", head))  # Send now late with the older one: the newer one stays
    assert [d["version"] for d in sync.partner_feed_deliveries.find({"dataset": "rf_cards", "state": "pending"})] == [head + 1]
    assert run(lambda db: pf.requeue(db, "rf_cards")) is True
    assert [d["version"] for d in sync.partner_feed_deliveries.find({"dataset": "rf_cards", "state": "pending"})] == [head + 1]
    # two senders at once (the loop and Send now): every message goes out once
    Partner.got.clear()
    Partner.answer = 200

    async def two(db):
        return await asyncio.gather(pf.deliver(db), pf.deliver(db))
    sent = run(two)
    ids = [h["X-JEELIVE-Delivery"] for h, _ in Partner.got]
    assert sum(sent) == len(ids) >= 1 and len(set(ids)) == len(ids)


def test_webhook_address_rules():
    assert pf.webhook_ok("https://partner.example/hook") and pf.webhook_ok("http://127.0.0.1:9000/x")
    assert not pf.webhook_ok("http://partner.example/hook") and not pf.webhook_ok("ftp://x") and not pf.webhook_ok("")
