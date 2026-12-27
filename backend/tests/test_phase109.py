"""Phase 109 (REQ-10906): Delete account erases the student's personal data across collections."""
import sys
import os
import time

import httpx
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(__file__))
from phones import free_phone  # noqa: E402
from core.config import DB_NAME, MONGO_URL  # noqa: E402

API = "http://localhost:8001/api"


def test_delete_account_purges_personal_data():
    db = MongoClient(MONGO_URL)[DB_NAME]
    phone, gid = free_phone(), f"p109del{int(time.time() * 1000)}"
    r = httpx.post(f"{API}/account/create", json={"name": "Del Test", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid}, timeout=30)
    assert r.status_code == 201, r.text
    tok, aid = r.json()["token"], None
    acc = db.accounts.find_one({"phone": phone, "deleted_at": None})
    aid = acc["_id"]
    h = {"Authorization": f"Bearer {tok}"}
    uid = f"a:{aid}"
    # personal data written the way the app writes it, plus a guest-era record merged into the account
    assert httpx.put(f"{API}/colleges/dream/me", json={"college_id": "iit-bhu-varanasi", "at": int(time.time() * 1000)}, headers=h, timeout=30).status_code == 200
    db.rank_details.insert_one({"_id": uid, "jee": {"marks": 150}})
    db.rf_week_stats.insert_one({"_id": f"{uid}:2026-W52", "uid": uid, "score": 1})
    db.rf_profiles.insert_one({"uid": uid, "coins": 5})
    db.story_seen.insert_one({"_id": f"g:{gid}", "read": {}})
    if not db.guest_merges.find_one({"guest_id": gid}):
        db.guest_merges.insert_one({"guest_id": gid, "account_id": str(aid)})
    r = httpx.post(f"{API}/account/delete", json={"pin": "5172", "confirm": "DELETE"}, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    left = {
        "dream": db.college_dream.count_documents({"_id": {"$regex": f"^{uid}"}}),
        "rank": db.rank_details.count_documents({"_id": uid}),
        "week": db.rf_week_stats.count_documents({"uid": uid}),
        "profile": db.rf_profiles.count_documents({"uid": uid}),
        "guest_seen": db.story_seen.count_documents({"_id": f"g:{gid}"}),
        "merge": db.guest_merges.count_documents({"guest_id": gid}),
    }
    assert not any(left.values()), left
    a = db.accounts.find_one({"_id": aid})
    assert a["deleted_at"] and "phone" not in a and "name" not in a
    assert httpx.get(f"{API}/account/me", headers=h, timeout=30).status_code in (401, 404)
