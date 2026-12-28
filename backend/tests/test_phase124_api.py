# Phase 124 (neet-rf-gap) API regression: thin-chapter NEET RF deals fill with new p124 cards; quarantine never dealt; offline bank parts
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/mobile/.env')
load_dotenv('/app/backend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME'].strip('"')]
H = {"X-Guest-Id": "TEST_p124_" + uuid.uuid4().hex[:12]}
THIN = [("Chemistry", "neet-chem-12-biomolecules"), ("Physics", "neet-phy-12-electric-charges-and-fields"), ("Physics", "neet-phy-12-experimental-skills")]


@pytest.fixture(scope="module")
def quarantined():
    return {d["id"] for d in DB.content_cards.find({"wc.source": "p124-witcards", "wc.removed.reason": {"$regex": "^p124 quarantine"}}, {"_id": 0, "id": 1})}


# Quarantine: 194 docs kept, none served
def test_quarantine_count_and_unserved(quarantined):
    assert len(quarantined) == 194
    assert DB.content_cards.count_documents({"id": {"$in": list(quarantined)}, "wc.served": {"$ne": False}}) == 0


# Sessions: each previously-empty chapter deals 30 unique served cards of that chapter, none quarantined;
# p124 cards are mixed in proportionally (~30 of 150-355 per chapter), so they must appear across 5 deals
@pytest.mark.parametrize("subject,chapter", THIN)
def test_thin_chapter_session(subject, chapter, quarantined):
    p124_seen = 0
    for _ in range(5):
        body = {"exam": "NEET", "picks": [{"subject": subject, "chapter": chapter}], "count": 30, "request_id": str(uuid.uuid4())}
        r = requests.post(f"{BASE_URL}/api/rf/sessions", json=body, headers=H, timeout=60)
        assert r.status_code == 200, r.text[:300]
        ids = [c["id"] for c in r.json()["cards"]]
        assert len(ids) == 30 and len(set(ids)) == 30
        assert not (set(ids) & quarantined)
        p124_seen += sum(i.startswith("neet-p124-") for i in ids)
        docs = list(DB.content_cards.find({"id": {"$in": ids}}, {"_id": 0, "id": 1, "wc.served": 1, "wc.links": 1}))
        assert len(docs) == 30 and all(d["wc"]["served"] and chapter in d["wc"]["links"] for d in docs)
    assert p124_seen > 0


# Bank: index 200 with NEET subjects
def test_bank_index():
    r = requests.get(f"{BASE_URL}/api/rf/bank", params={"exam": "NEET"}, timeout=60)
    assert r.status_code == 200
    subs = {p.get("subject") for p in r.json()["parts"]}
    assert {"Chemistry", "Physics"} <= subs, subs


# Bank part: 200, has p124 ids, no quarantined ids, ETag 304
@pytest.mark.parametrize("subject", ["Chemistry", "Physics"])
def test_bank_part(subject, quarantined):
    r = requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": "NEET", "subject": subject}, timeout=120)
    assert r.status_code == 200
    txt = r.text
    assert "neet-p124-" in txt
    hits = [q for q in quarantined if f'"{q}"' in txt]
    assert not hits, hits[:5]
    etag = r.headers.get("ETag")
    assert etag
    r2 = requests.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": "NEET", "subject": subject}, headers={"If-None-Match": etag}, timeout=60)
    assert r2.status_code == 304
