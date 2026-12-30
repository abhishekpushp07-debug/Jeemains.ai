# T1 iteration_128: public-API checks for P124 stories bucket (hidden/kept slides, 14 rings, every formula SVG served) + follow-up (a)/(c)
import json
import os

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
DEC = json.load(open("/app/memory/product/phase124/work/stories_decisions.json"))
S = requests.Session()
S.headers["X-Guest-Id"] = "TEST_t1-iter128-guest"


@pytest.fixture(scope="module")
def rings():
    ids = []
    for ex in ("NEET", "JEE"):
        r = S.get(f"{BASE}/api/stories/rings", params={"exam": ex}, timeout=30)
        assert r.status_code == 200
        ids += [x["id"] for x in r.json()["rings"]]
    return {i: S.get(f"{BASE}/api/stories/ring/{i}", timeout=30).json() for i in ids}


# Stories: 14 rings, 556 slides (29 Dec: the 10 P124-hidden slides were fixed in their cards and accepted after a fact check)
def test_ring_count(rings):
    assert len(rings) == 14
    assert sum(len(r["slides"]) for r in rings.values()) == 556


# Stories: hidden slides gone, kept ones stay
def test_hide_keep(rings):
    for k in DEC["hide"]:
        ring, sid = k.split(":")
        assert sid not in {s["id"] for s in rings[ring]["slides"]}, k
    for k in DEC["keep"]:
        ring, sid = k.split(":")
        assert sid in {s["id"] for s in rings[ring]["slides"]}, k


# Stories: every formula slide has light+navy SVG urls that return 200 image/svg+xml
def test_svgs(rings):
    urls, missing = set(), []
    for r in rings.values():
        for s in r["slides"]:
            if s.get("latex") or s.get("formula") or s.get("svg"):
                sv = s.get("svg") or {}
                if not (sv.get("light") and sv.get("navy")):
                    missing.append(s["id"]); continue
                for u in (sv["light"], sv["navy"]):
                    urls.add(u if isinstance(u, str) else u.get("url"))
    assert not missing, missing
    bad = []
    for u in sorted(urls):
        full = u if u.startswith("http") else BASE + u
        r = S.get(full, timeout=30)
        if r.status_code != 200 or "svg" not in r.headers.get("content-type", "") or b"<svg" not in r.content[:2000]:
            bad.append((u, r.status_code))
    print("svg urls checked", len(urls))
    assert not bad, bad[:10]


# (a) c3bf200d quarantined, never dealt
def test_a_quarantine_not_dealt():
    c = DB.content_cards.find_one({"id": "c3bf200d-c1ca-4f4b-a2cd-d20819fa7378"}, {"_id": 0, "wc.served": 1})
    assert c and c["wc"]["served"] is False
    picks = [{"subject": "Logical Reasoning", "chapter": "bitsat-lr-verbal-reasoning"}]
    for i in range(4):
        r = S.post(f"{BASE}/api/rf/sessions", json={"exam": "JEE", "picks": picks, "count": 30, "request_id": f"TEST_t1i128a{i}xx"}, timeout=60)
        assert r.status_code == 200, r.text[:300]
        assert "c3bf200d" not in json.dumps(r.json())


# (c) 9dae9c50 formula_after true wherever it is dealt (sessions + bank part)
def test_c_formula_after():
    picks = [{"subject": "Logical Reasoning", "chapter": "bitsat-lr-verbal-reasoning"}]
    seen = []
    for i in range(6):
        r = S.post(f"{BASE}/api/rf/sessions", json={"exam": "JEE", "picks": picks, "count": 30, "request_id": f"TEST_t1i128c{i}xx"}, timeout=60)
        assert r.status_code == 200
        seen += [c for c in r.json().get("cards", []) if c["id"].startswith("9dae9c50")]
    b = S.get(f"{BASE}/api/rf/bank", params={"exam": "JEE"}, timeout=30).json()
    for p in b["parts"]:
        body = S.get(f"{BASE}/api/rf/bank/part", params={"exam": "JEE", "subject": p.get("subject") or p.get("id")}, timeout=60)
        if body.status_code == 200 and "9dae9c50" in body.text:
            seen += [c for c in body.json().get("cards", []) if c["id"].startswith("9dae9c50")]
    print("9dae9c50 occurrences", len(seen))
    assert seen and all(c["formula_after"] is True for c in seen)
