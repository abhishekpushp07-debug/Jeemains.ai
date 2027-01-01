"""Phase 144: player report + block (features/moderation). Uses test-1 / test-2 / test-3 (memory/test_credentials.md)."""
import asyncio
import os
import time
import uuid

import pytest
import requests
from bson import ObjectId
from dotenv import load_dotenv
from pymongo import MongoClient

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
from features.duels.social import make_pid
from features.moderation.router import name_is_abusive

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
API = "http://localhost:8001/api"


@pytest.fixture(scope="module")
def db():
    return MongoClient(os.environ["MONGO_URL"])[os.environ.get("DB_NAME", "test_database")]


def auth(n):
    r = requests.post(f"{API}/account/signin", json={"phone": T.phone(n), "pin": T.pin(n)}, timeout=30)
    assert r.status_code == 200, r.text
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    requests.get(f"{API}/rf/friends", headers=h, timeout=30)  # writes the rf profile + pid
    return h


@pytest.fixture(scope="module")
def who(db):
    ids = {n: "a:" + str(db.accounts.find_one({"phone": T.phone(n), "deleted_at": None})["_id"]) for n in (1, 2, 3)}
    hs = {n: auth(n) for n in (1, 2, 3)}

    def clean():
        u = list(ids.values())
        db.rf_reports.delete_many({"uid": {"$in": u}})
        db.rf_blocks.delete_many({"uid": {"$in": u}, "bid": {"$in": u}})
    clean()
    yield {"uid": ids, "h": hs, "pid": {n: make_pid(u) for n, u in ids.items()}}
    clean()


def test_name_blocklist():
    assert name_is_abusive("Chutiya") and name_is_abusive("f.u.c.k king")
    assert not name_is_abusive("Test Asha") and not name_is_abusive("Bharat")


def test_guest_must_sign_in(who):
    g = {"X-Guest-Id": "p144-" + uuid.uuid4().hex[:10]}
    for path, body in (("/moderation/report", {"pid": who["pid"][2], "reason": "Spam"}), ("/moderation/block", {"pid": who["pid"][2]})):
        r = requests.post(API + path, json=body, headers=g, timeout=30)
        assert r.status_code == 401 and "Sign in" in r.json()["detail"]


def test_report_once_and_owner_list(who):
    r = requests.post(f"{API}/moderation/report", json={"pid": who["pid"][2], "reason": "Abusive name", "note": "  rude   name "}, headers=who["h"][1], timeout=30)
    assert r.status_code == 200 and r.json()["message"] == "Report bhej di"
    again = requests.post(f"{API}/moderation/report", json={"pid": who["pid"][2], "reason": "Spam"}, headers=who["h"][1], timeout=30)
    assert again.status_code == 409 and "already reported" in again.json()["detail"]
    bad = requests.post(f"{API}/moderation/report", json={"pid": who["pid"][3], "reason": "Nope"}, headers=who["h"][1], timeout=30)
    assert bad.status_code == 422
    assert requests.get(f"{API}/moderation/reports", timeout=30).status_code == 404
    tok = os.environ.get("OWNER_ADMIN_TOKEN")
    if tok:
        rows = requests.get(f"{API}/moderation/reports", headers={"X-Owner-Token": tok}, timeout=30).json()["reports"]
        assert any(x["target_pid"] == who["pid"][2] and x["reason"] == "Abusive name" and x["note"] == "rude name" for x in rows)


def test_twenty_a_day(who, db):
    day = time.strftime("%Y-%m-%d", time.gmtime())
    fake = [{"uid": who["uid"][1], "target_uid": f"a:{ObjectId()}", "reason": "Spam", "ts": time.time(), "day": day} for _ in range(20)]
    db.rf_reports.insert_many(fake)
    try:
        r = requests.post(f"{API}/moderation/report", json={"pid": who["pid"][3], "reason": "Cheating"}, headers=who["h"][1], timeout=30)
        assert r.status_code == 429 and "20 reports" in r.json()["detail"]
    finally:
        db.rf_reports.delete_many({"_id": {"$in": [f["_id"] for f in fake]}})


def test_block_refuses_both_ways_then_unblock(who):
    h1, h2, p2 = who["h"][1], who["h"][2], who["pid"][2]
    assert requests.post(f"{API}/moderation/block", json={"pid": p2}, headers=h1, timeout=30).status_code == 200
    listed = requests.get(f"{API}/moderation/blocks", headers=h1, timeout=30).json()["blocked"]
    assert [b["pid"] for b in listed] == [p2]
    code1 = requests.get(f"{API}/rf/friends/code", headers=h1, timeout=30).json()["code"]
    code2 = requests.get(f"{API}/rf/friends/code", headers=h2, timeout=30).json()["code"]
    assert requests.post(f"{API}/rf/friends", json={"code": code1}, headers=h2, timeout=30).status_code in (403, 404)  # the blocked one (by_code already hides a blocker)
    assert requests.post(f"{API}/rf/friends", json={"code": code2}, headers=h1, timeout=30).status_code in (403, 404)  # the blocker
    assert requests.delete(f"{API}/moderation/block/{p2}", headers=h1, timeout=30).status_code == 200
    assert requests.get(f"{API}/moderation/blocks", headers=h1, timeout=30).json()["blocked"] == []
    ok = requests.post(f"{API}/rf/friends", json={"code": code1}, headers=h2, timeout=30)
    assert ok.status_code == 200
    requests.post(f"{API}/rf/friends/{who['pid'][1]}/remove", json={}, headers=h2, timeout=30)


def test_deletion_purges_blocks_and_sent_reports(db):
    from motor.motor_asyncio import AsyncIOMotorClient
    from features.accounts.purge import purge_personal
    aid = ObjectId()
    me, other = f"a:{aid}", f"a:{ObjectId()}"
    db.rf_blocks.insert_one({"uid": me, "bid": other, "ts": time.time()})
    db.rf_reports.insert_one({"uid": me, "target_uid": other, "reason": "Spam", "ts": time.time(), "day": "2027-01-01"})
    db.rf_reports.insert_one({"uid": other, "target_uid": me, "reason": "Spam", "ts": time.time(), "day": "2027-01-01"})
    adb = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ.get("DB_NAME", "test_database")]
    asyncio.run(purge_personal(adb, aid))
    assert db.rf_blocks.count_documents({"uid": me}) == 0
    assert db.rf_reports.count_documents({"uid": me}) == 0
    about = db.rf_reports.find_one({"uid": other, "target_uid": me})
    assert about is not None and set(about) <= {"_id", "uid", "target_uid", "reason", "ts", "day", "note", "target_pid"}
    db.rf_reports.delete_many({"uid": other})
