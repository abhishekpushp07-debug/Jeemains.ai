# Phase 114: RF JEE verification - serving (verified-first), quarantine never dealt, bank v:1 marks, daily endpoint
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME'].strip('"')]
Q = "p114-rf-jee quarantine"
GUEST = "TEST_p114_" + uuid.uuid4().hex[:12]
H = {"X-Guest-Id": GUEST}


def jee_chapters():
    r = requests.get(f"{BASE_URL}/api/rf/catalog", params={"exam": "JEE"}, timeout=30)
    assert r.status_code == 200
    out = {}
    for t in r.json()["tabs"]:
        for s in t["subjects"]:
            for b in s["blocks"]:
                for c in b["chapters"]:
                    out[c["id"]] = s["name"]
    return out


CHS = jee_chapters()
QUAR = {d["id"] for d in DB.content_cards.find({"wc.removed.reason": {"$regex": "^" + Q}}, {"_id": 0, "id": 1})}


def verified_count(ch):
    return DB.content_cards.count_documents({"wc.served": True, "wc.links": ch, "verified": 1})


# daily
@pytest.mark.parametrize("exam", ["JEE", "NEET"])
def test_daily(exam):
    r = requests.get(f"{BASE_URL}/api/rf/daily", params={"exam": exam}, headers=H, timeout=30)
    assert r.status_code == 200, r.text[:300]
    assert isinstance(r.json(), dict)


# quarantine data shape
def test_quarantine_count_and_unserved():
    assert len(QUAR) == 101
    assert DB.content_cards.count_documents({"wc.removed.reason": {"$regex": "^" + Q}, "wc.served": True}) == 0


# every JEE PCM chapter >= 20 verified served
def test_every_jee_chapter_has_20_verified():
    short = {c: verified_count(c) for c, s in CHS.items() if c.startswith("jee-") and verified_count(c) < 20}
    print("short:", short)
    assert not short
    for c in ("jee-math-12-three-dimensional-geometry", "jee-math-11-introduction-to-three-dimensional-geometry"):
        assert verified_count(c) >= 20, c


# sessions: verified-first and no quarantined
SAMPLE = ["jee-math-12-three-dimensional-geometry", "jee-math-11-introduction-to-three-dimensional-geometry",
          "jee-math-11-sequences-and-series", "jee-chem-11-equilibrium", "jee-phy-12-atoms", "jee-math-12-integrals"]


@pytest.mark.parametrize("ch", SAMPLE)
def test_session_verified_first(ch):
    assert ch in CHS, ch
    body = {"exam": "JEE", "picks": [{"subject": CHS[ch], "chapter": ch}], "count": 30 if verified_count(ch) >= 30 else 30, "request_id": uuid.uuid4().hex}
    r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers=H, timeout=60)
    assert r.status_code == 200, r.text[:300]
    ids = [c["id"] for c in r.json()["cards"]]
    assert ids and not (set(ids) & QUAR)
    docs = {d["id"]: d for d in DB.content_cards.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "verified": 1, "wc.served": 1})}
    vc = verified_count(ch)
    unverified = [i for i in ids if docs[i].get("verified") != 1]
    print(ch, "verified in chapter:", vc, "dealt:", len(ids), "unverified dealt:", len(unverified))
    assert all(docs[i]["wc"]["served"] for i in ids)
    if vc >= len(ids):
        assert not unverified


def test_whole_subject_session_no_quarantine():
    body = {"exam": "JEE", "picks": [{"subject": "Mathematics"}, {"subject": "Physics"}, {"subject": "Chemistry"}], "count": 100, "request_id": uuid.uuid4().hex}
    r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers=H, timeout=60)
    assert r.status_code == 200
    ids = [c["id"] for c in r.json()["cards"]]
    assert len(ids) == 100 and not (set(ids) & QUAR)
    nv = DB.content_cards.count_documents({"id": {"$in": ids}, "verified": {"$ne": 1}})
    print("mixed 100 unverified:", nv)


# bank parts
@pytest.mark.parametrize("exam", ["JEE", "NEET"])
def test_bank_parts_v_marks_and_no_quarantine(exam):
    r = requests.get(f"{BASE_URL}/api/rf/bank", params={"exam": exam}, headers=H, timeout=60)
    assert r.status_code == 200
    parts = r.json()["parts"]
    assert parts
    for p in parts:
        pr = requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": exam, "subject": p["subject"]}, headers=H, timeout=120)
        assert pr.status_code == 200
        cards = pr.json()["cards"]
        assert len(cards) == p["cards"]
        ids = [c["id"] for c in cards]
        assert not (set(ids) & QUAR), p["subject"]
        ver = {d["id"] for d in DB.content_cards.find({"id": {"$in": ids}, "verified": 1}, {"_id": 0, "id": 1})}
        marked = {c["id"] for c in cards if c.get("v") == 1}
        print(exam, p["subject"], len(cards), "verified", len(ver), "marked", len(marked))
        assert marked == ver
        assert all(c.get("v") in (None, 1) for c in cards)
        etag = pr.headers.get("ETag")
        assert etag
        assert requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": exam, "subject": p["subject"]},
                            headers={**H, "If-None-Match": etag}, timeout=60).status_code == 304


def teardown_module(module):
    DB.rf_sessions.delete_many({"user_id": f"g:{GUEST}"})
