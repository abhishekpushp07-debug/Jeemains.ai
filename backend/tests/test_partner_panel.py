# Owner "Partner app" panel (partner_panel.py) + data package (partner_package.py), on their own test database.
import hashlib
import json
import zipfile
from datetime import datetime, timedelta, timezone

import pytest
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

import os  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import owner_downloads
import partner_feed as pf
import partner_package
import partner_panel

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_partner_panel"
assert NAME.endswith("_t_partner_panel") and NAME != ENV["DB_NAME"]  # only its own test database
sync = MongoClient(ENV["MONGO_URL"])[NAME]
TOKEN = "owner-test-session-token-0123456789abcdef"
WRITE = {"X-Owner-Panel": "1"}


@pytest.fixture(scope="module")
def c(tmp_path_factory):
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(TOKEN.encode()).hexdigest(), "who": "ow***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    sync.rf_cards.insert_many([{"id": f"c{i}", "exam": "NEET" if i % 2 else "JEE", "subject": "Biology" if i % 2 else "Physics", "chapter": "X",
                                "prompt": f"Q{i}", "options": ["a", "b"], "answer": 0, "retired": i == 3} for i in range(1, 6)])
    out = tmp_path_factory.mktemp("pkg")
    old = (partner_package.OUT, partner_package.ZIP, owner_downloads.ARTIFACTS[owner_downloads.PARTNER_PACKAGE_TYPE])
    partner_package.OUT, partner_package.ZIP = out, out / partner_package.ZIP_NAME
    owner_downloads.ARTIFACTS[owner_downloads.PARTNER_PACKAGE_TYPE] = (out / partner_package.ZIP_NAME, partner_package.ZIP_NAME, 168)
    client = AsyncMongoClient(ENV["MONGO_URL"])
    app = FastAPI()
    db = client[NAME]
    for r in (partner_panel.make_router(db), pf.make_router(db), owner_downloads.make_router(db)):
        app.include_router(r, prefix="/api")
    with TestClient(app, base_url="https://testserver") as tc:
        tc.headers["Cookie"] = f"jl_owner={TOKEN}"  # the panel's 8-hour owner cookie
        yield tc
    partner_package.OUT, partner_package.ZIP, owner_downloads.ARTIFACTS[owner_downloads.PARTNER_PACKAGE_TYPE] = old
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def test_page_and_sign_in_rules(c):
    p = c.get("/api/owner/partner")
    assert p.status_code == 200 and "nonce-" in p.headers["content-security-policy"] and 'data-testid="partner-page"' in p.text
    assert c.get("/api/owner/partner/data", headers={"Cookie": "jl_owner=" + "x" * 30}).status_code == 401
    d = c.get("/api/owner/partner/data").json()
    assert d["who"] == "ow***@test" and d["feed"]["on"] is False and len(d["datasets"]) == len(pf.DATASETS) and d["package"]["state"] == "never"
    assert c.post("/api/owner/partner/settings", json={"on": True}).status_code == 403  # no X-Owner-Panel: not from the page


def test_address_key_and_secret_shown_once(c):
    assert c.post("/api/owner/partner/settings", json={"webhook_url": "http://partner.example/x"}, headers=WRITE).status_code == 422
    assert c.post("/api/owner/partner/settings", json={"webhook_url": "https://partner.example/x", "on": True}, headers=WRITE).status_code == 200
    k1 = c.post("/api/owner/partner/key", headers=WRITE).json()["key"]
    s = sync.partner_settings.find_one({"_id": "feed"})
    assert s["key_sha256"] == hashlib.sha256(k1.encode()).hexdigest() and k1 not in json.dumps(s, default=str)
    assert c.get("/api/partner/v1/feed/versions", headers={"Authorization": f"Bearer {k1}"}).status_code == 200
    k2 = c.post("/api/owner/partner/key", headers=WRITE).json()["key"]
    for k in (k1, k2):  # the old key keeps working for 24 hours
        assert c.get("/api/partner/v1/feed/versions", headers={"Authorization": f"Bearer {k}"}).status_code == 200
    sec = c.post("/api/owner/partner/secret", headers=WRITE).json()["secret"]
    assert sec.startswith("whsec_")
    d = c.get("/api/owner/partner/data").json()["feed"]
    assert d["on"] and d["key_set"] and d["secret_set"] and d["old_key_until"] and k2 not in json.dumps(d) and sec not in json.dumps(d)


def test_package_is_the_feed_snapshot_and_checks_itself(c):
    import asyncio
    asyncio.run(_build())
    st = c.get("/api/owner/partner/data").json()["package"]
    assert st["state"] == "ready" and st["bytes"] > 1_000_000
    z = zipfile.ZipFile(partner_package.ZIP)
    names = set(z.namelist())
    assert {"manifest.json", "SHA256SUMS", "README.md", "data/rf_cards.json", "data/rf_cards.csv", "data/rf_rules/store.json",
            "data/rank/bitsat_cutoffs.json"} <= names
    assert any(n.startswith("assets/app/") for n in names) and any(n.startswith("data/rank/jee_main_2026__") for n in names)
    for line in z.read("SHA256SUMS").decode().splitlines():  # every file matches its checksum
        sha, path = line.split("  ", 1)
        assert hashlib.sha256(z.read(path)).hexdigest() == sha, path
    m = json.loads(z.read("manifest.json"))
    heads = {d["_id"]: d.get("version", 0) for d in sync.partner_feed_versions.find()}  # a dataset only ever locked has no version yet
    assert all(m["datasets"][n]["feed_version"] == heads[n] for n in heads) and m["datasets"]["rf_cards"]["items"] == 4
    cards = json.loads(z.read("data/rf_cards.json"))
    assert {x["id"]: x["state"] for x in cards}["c3"] == "retired" and len(cards) == 5
    blob = z.read("data/rf_cards.json") + z.read("data/rf_rules/avatars.json")
    assert b'"prompt": "a cheerful' not in blob and b"phone" not in blob.lower()


async def _build():
    client = AsyncMongoClient(ENV["MONGO_URL"])
    try:
        await partner_package.build(client[NAME], "test")
    finally:
        await client.close()


def test_seven_day_link_downloads_the_exact_package(c):
    r = c.post("/api/owner/partner/link", json={"what": "package"}, headers=WRITE).json()
    exp = datetime.fromisoformat(r["expires_at"])
    assert timedelta(days=6, hours=23) < exp - datetime.now(timezone.utc) <= timedelta(days=7)
    g = c.get(r["path"])
    assert g.status_code == 200 and g.content == partner_package.ZIP.read_bytes() and "no-store" in g.headers["cache-control"]
    token = r["path"].rsplit("/", 1)[1]
    assert sync.owner_download_grants.count_documents({"token_sha256": hashlib.sha256(bytes.fromhex(token)).hexdigest()}) == 1
    assert not sync.owner_download_grants.find_one({"token_sha256": token})  # never the token itself
    assert c.post("/api/owner/partner/link", json={"what": "nope"}, headers=WRITE).status_code == 404


def test_send_now_queues_every_dataset(c):
    d = c.post("/api/owner/partner/send-now", headers=WRITE).json()
    assert "sent" in d
    with_version = sync.partner_feed_versions.count_documents({"version": {"$gte": 1}})  # a dataset with no item has nothing to send
    assert with_version == len(pf.DATASETS) - 1  # no daily sets in this test database
    assert sync.partner_feed_deliveries.count_documents({"state": {"$in": ["pending", "confirmed"]}}) >= with_version


def test_behind_counts_from_the_oldest_version_not_applied(c):
    now = datetime.now(timezone.utc)
    sync.partner_feed_versions.update_one({"_id": "rf_daily"}, {"$set": {"version": 9, "changed_at": now - timedelta(minutes=10)}}, upsert=True)
    sync.partner_feed_log.insert_many([{"dataset": "rf_daily", "version": v, "at": now - timedelta(hours=10 - v)} for v in range(1, 10)])
    sync.partner_feed_applied.update_one({"_id": "rf_daily"}, {"$set": {"version": 1, "at": now - timedelta(hours=8)}}, upsert=True)

    def row():
        return {r["dataset"]: r for r in c.get("/api/owner/partner/data").json()["datasets"]}["rf_daily"]
    assert row()["state"] == "behind"  # v2 waits since 8 hours, though v9 came 10 minutes ago
    sync.partner_feed_applied.update_one({"_id": "rf_daily"}, {"$set": {"version": 9}})
    assert row()["state"] == "up_to_date"
