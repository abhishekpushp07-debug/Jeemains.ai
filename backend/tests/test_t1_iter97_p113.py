"""T1 iteration 97: live API checks for P113/P113b - NEET state quota (BR on), ETag/304, gzip, Match finish idempotency."""
import os
import uuid
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
CH = "jee-phy-11-laws-of-motion"


# --- NEET state quota meta + data
def test_state_meta_lists_9_states_with_mh_br_on():
    r = requests.get(f"{BASE}/rank/neet/state/meta", timeout=20)
    assert r.status_code == 200
    st = {s["code"]: s for s in r.json()["states"]}
    assert len(st) == 12, list(st)  # P126 REQ-12615: 12 plan states
    assert st["MH"]["on"] is True and st["BR"]["on"] is True
    for c in ("UP", "KA"):  # TN ON since P128, MP + PB since P129, RJ + DL since P130
        assert st[c]["on"] is False, c
        assert st[c].get("reason"), c
        assert st[c]["link"].startswith("http"), c


def test_state_br_rows():
    r = requests.get(f"{BASE}/rank/neet/state", params={"state": "BR"}, timeout=20)
    d = r.json()
    assert r.status_code == 200 and d["status"] == "ok"
    assert d["rank_label"] == "NEET AIR"
    assert d["source"]["label"] == "Official (archived capture 2025-08-28)", d["source"]
    assert len(d["colleges"]) == 24, len(d["colleges"])  # default course=MBBS: 21 MBBS colleges in R1 + 3 new private ones in later rounds (P126)
    bds = requests.get(f"{BASE}/rank/neet/state", params={"state": "BR", "course": "BDS"}, timeout=20).json()
    assert len(set(d["colleges"]) | set(bds["colleges"])) == 29  # 26 in R1 + 3 new in R2/R3/stray (P126)
    assert len(d["rows"]) > 0


def test_state_up_not_published():
    d = requests.get(f"{BASE}/rank/neet/state", params={"state": "UP"}, timeout=20).json()
    assert d["status"] == "andaza" and d["link"].startswith("http") and d["note"]  # P130/130b (JRN-13051/13052/13056 supersede): RJ ON from its board site, UP/GJ/KA = labelled andaza


# --- ETag / 304 / gzip
ETAG_URLS = ["/rank/meta", "/rank/neet/meta", "/rank/neet/state/meta", "/rank/neet/state?state=MH", "/match/v1/catalog", "/colleges/index"]


@pytest.mark.parametrize("path", ETAG_URLS)
def test_etag_304(path):
    r = requests.get(BASE + path, headers={"Accept-Encoding": "gzip"}, timeout=30)
    assert r.status_code == 200, r.status_code
    tag = r.headers.get("etag")
    assert tag, dict(r.headers)
    assert r.headers.get("content-encoding") == "gzip", dict(r.headers)
    r2 = requests.get(BASE + path, headers={"If-None-Match": tag, "Accept-Encoding": "gzip"}, timeout=30)
    assert r2.status_code == 304, (r2.status_code, dict(r2.headers))
    assert r2.content == b""


# --- Match finish duplicate idempotency (live)
@pytest.fixture
def live_db():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def test_finish_duplicate_and_conflict(live_db):
    g = {"X-Guest-Id": f"TEST_t1-iter97-{uuid.uuid4().hex[:8]}"}
    r = requests.post(f"{BASE}/match/v1/sessions", json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}, headers=g, timeout=30)
    assert r.status_code == 201, r.text
    s = r.json()
    sid = s["session_id"]
    try:
        lim = s["config"]["time_limit_s"] * 1000
        # the scripted round runs out the clock 5 times (+15 s each); backdate the start past that (P140: 300 s rounds)
        live_db["match_sessions"].update_one({"session_id": sid}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=lim / 1000 + 5 * 15 + 60)}})
        tos = [-(-(lim + k * 15_000) // 80) - 1 for k in range(5)]
        n = tos[-1] + 1
        log = {"rules_version": s["config"]["rules_version"], "config": s["config"], "moves": "Z" * n, "ms": [80] * n, "tail_ms": 0, "timeouts": tos}
        url = f"{BASE}/match/v1/sessions/{sid}/finish"
        a = requests.post(url, json={"log": log}, headers=g, timeout=30)
        assert a.status_code == 200, a.text
        b = requests.post(url, json={"log": log}, headers=g, timeout=30)
        assert b.status_code == 200, b.text
        assert b.json().get("duplicate") is True and "duplicate" not in a.json()
        assert a.json()["score"] == b.json()["score"]
        other = dict(log, moves=log["moves"][:-1] + "U")
        c = requests.post(url, json={"log": other}, headers=g, timeout=30)
        assert c.status_code == 409 and c.json()["error"]["code"] == "already_finished", c.text
    finally:
        live_db["match_sessions"].delete_one({"session_id": sid})


# --- regression: the daily deck dealer must accept the P110 3-field pool rows (id, fingerprint, verified)
@pytest.mark.parametrize("exam", ["JEE", "NEET"])
def test_rf_daily_status_ok(exam):
    r = requests.get(f"{BASE}/rf/daily", params={"exam": exam}, headers={"X-Guest-Id": "TEST_t1_iter97"}, timeout=60)
    assert r.status_code == 200, r.text[:200]
    assert r.json()["total"] > 0
