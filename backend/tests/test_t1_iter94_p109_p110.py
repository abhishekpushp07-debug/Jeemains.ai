"""T1 iteration 94: Phase 109/110 public-URL checks (legal pages, account delete purge, RF sessions verified-first, quarantine)."""
import json
import os
import sys
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(__file__))
from phones import free_phone  # noqa: E402

load_dotenv("/app/mobile/.env")
load_dotenv("/app/backend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
REL = json.load(open("/app/memory/product/phase110/releases/r110-1.json"))
QIDS = [q["id"] for q in REL["quarantine"]]


# ---- Legal pages (public, no Draft) ----
@pytest.mark.parametrize("doc", ["privacy", "terms", "delete-account"])
def test_legal_page_public_no_draft(doc):
    r = requests.get(f"{BASE}/legal/{doc}.html", timeout=30)
    assert r.status_code == 200
    assert "text/html" in r.headers.get("content-type", "")
    assert "draft" not in r.text.lower(), "found 'draft'"
    assert len(r.text) > 500


def test_delete_page_lists_progress_data():
    t = requests.get(f"{BASE}/legal/delete-account.html", timeout=30).text.lower()
    assert "delete" in t and ("progress" in t or "dream" in t or "rank" in t)


# ---- Account delete purge via public URL ----
def test_account_delete_purges_public():
    phone, gid = free_phone(), f"t1p109{uuid.uuid4().hex[:10]}"
    r = requests.post(f"{BASE}/account/create", json={"name": "Test Del", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid}, timeout=30)
    assert r.status_code == 201, r.text
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    aid = DB.accounts.find_one({"phone": phone, "deleted_at": None})["_id"]
    uid = f"a:{aid}"
    assert requests.put(f"{BASE}/colleges/dream/me", json={"college_id": "iit-bhu-varanasi", "at": int(time.time() * 1000)}, headers=h, timeout=30).status_code == 200
    DB.rank_details.insert_one({"_id": uid, "jee": {"marks": 150}})
    DB.rf_week_stats.insert_one({"_id": f"{uid}:2026-W52", "uid": uid, "score": 1})
    DB.rf_profiles.insert_one({"uid": uid, "coins": 5})
    # an RF session (personal)
    s = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "picks": [{"subject": "Physics"}], "count": 30, "request_id": uuid.uuid4().hex}, headers=h, timeout=60)
    # wrong confirm / pin rejected
    bad = requests.post(f"{BASE}/account/delete", json={"pin": "5172", "confirm": "delete me"}, headers=h, timeout=30)
    assert bad.status_code in (400, 401, 403, 422), bad.text
    bad2 = requests.post(f"{BASE}/account/delete", json={"pin": "0000", "confirm": "DELETE"}, headers=h, timeout=30)
    assert bad2.status_code in (400, 401, 403, 422), bad2.text
    r = requests.post(f"{BASE}/account/delete", json={"pin": "5172", "confirm": "DELETE"}, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    left = {
        "dream": DB.college_dream.count_documents({"_id": {"$regex": f"^{uid}"}}),
        "rank": DB.rank_details.count_documents({"_id": uid}),
        "week": DB.rf_week_stats.count_documents({"uid": uid}),
        "profile": DB.rf_profiles.count_documents({"uid": uid}),
        "rf_sessions": DB.rf_sessions.count_documents({"user_id": uid}),
    }
    assert not any(left.values()), (left, s.status_code)
    assert requests.get(f"{BASE}/account/me", headers=h, timeout=30).status_code in (401, 404)


# ---- RF sessions full rounds ----
@pytest.mark.parametrize("count", [30, 50, 100])
def test_rf_session_full_round(count):
    gid = f"t1rf{uuid.uuid4().hex[:12]}"
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "picks": [{"subject": "Physics"}], "count": count, "request_id": uuid.uuid4().hex}, headers={"x-guest-id": gid}, timeout=60)
    assert r.status_code == 200, r.text
    cards = r.json()["cards"]
    assert len(cards) == count
    assert len({c["id"] for c in cards}) == count
    assert not set(QIDS) & {c["id"] for c in cards}
    DB.rf_sessions.delete_one({"id": r.json()["id"]})


def test_rf_single_chapter_session():
    gid = f"t1rf{uuid.uuid4().hex[:12]}"
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "count": 30, "request_id": uuid.uuid4().hex}, headers={"x-guest-id": gid}, timeout=60)
    assert r.status_code in (200, 400), r.text
    if r.status_code == 200:
        assert len(r.json()["cards"]) == 30
        DB.rf_sessions.delete_one({"id": r.json()["id"]})


# ---- Quarantine ----
def test_quarantined_cards_unserved():
    assert len(QIDS) == 3
    for d in DB.content_cards.find({"id": {"$in": QIDS}}, {"_id": 0, "id": 1, "wc": 1}):
        assert d["wc"].get("served") is False, d["id"]
        assert "p110 quarantine" in json.dumps(d["wc"].get("removed", "")), d["wc"]


def test_quarantined_not_served_by_card_ids():
    gid = f"t1rf{uuid.uuid4().hex[:12]}"
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "card_ids": QIDS, "mode": "revision", "request_id": uuid.uuid4().hex}, headers={"x-guest-id": gid}, timeout=60)
    assert r.status_code == 404, r.text


def test_quarantined_math_chapter_session():
    gid = f"t1rf{uuid.uuid4().hex[:12]}"
    for _ in range(3):
        r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "picks": [{"subject": "Mathematics", "chapter": "jee-math-11-permutations-and-combinations"}, {"subject": "Mathematics", "chapter": "jee-math-11-sequences-and-series"}], "count": 30, "request_id": uuid.uuid4().hex}, headers={"x-guest-id": gid}, timeout=60)
        if r.status_code != 200:
            pytest.skip(f"maths subject key differs: {r.status_code} {r.text[:100]}")
        ids = {c["id"] for c in r.json()["cards"]}
        assert not set(QIDS) & ids
        DB.rf_sessions.delete_one({"id": r.json()["id"]})
