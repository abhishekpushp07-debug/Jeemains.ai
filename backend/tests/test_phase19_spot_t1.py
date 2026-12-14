# Phase 19 All India Rapid: real-day API rule spot checks with throwaway t19 guests (test board only)
import os
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rf/daily"


def guest(prefix="t19"):
    s = requests.Session()
    s.headers.update({"X-Guest-Id": f"{prefix}{uuid.uuid4().hex[:16]}"})
    return s


@pytest.fixture(scope="module")
def run():
    s = guest()
    a = s.post(f"{BASE}/start", json={"exam": "JEE"}, timeout=30)
    assert a.status_code == 200, a.text
    b = s.post(f"{BASE}/start", json={"exam": "JEE"}, timeout=30)
    assert b.status_code == 200
    return s, a.json(), b.json()


# start twice -> same deck / same card, no leaks
def test_start_twice_same_card_and_masked(run):
    s, a, b = run
    assert a["status"] == "playing" and a["i"] == 0 and a["total"] == 45
    assert a["card"]["prompt"] == b["card"]["prompt"]
    for k in ("answer", "explain", "id", "card_id"):
        assert k not in a["card"], k
    assert set(a["card"]) == {"i", "subject", "chapter", "topic", "prompt", "options", "formula"}
    assert a["show_in_ms"] > 0


# answer before show_in_ms ignored; out-of-order refused
def test_early_answer_ignored_and_out_of_order(run):
    s, a, _ = run
    r = s.post(f"{BASE}/answer", json={"exam": "JEE", "i": 0, "choice": 0}, timeout=30).json()
    assert "outcome" not in r and r["i"] == 0
    bad = s.post(f"{BASE}/answer", json={"exam": "JEE", "i": 3, "choice": 0}, timeout=30)
    assert bad.status_code == 409 and bad.json()["detail"] == "Answer the card on screen first."
    m = s.get(f"{BASE}/misses", params={"exam": "JEE"}, timeout=30)
    assert m.status_code == 404 and m.json()["detail"] == "Finish this All India Rapid round first."


# answer card 0, replay safe, skip card 1, finish early -> rest sealed
def test_answer_replay_finish_sealed(run):
    s, a, _ = run
    time.sleep(a["show_in_ms"] / 1000 + 0.3)
    r = s.post(f"{BASE}/answer", json={"exam": "JEE", "i": 0, "choice": 0}, timeout=30).json()
    assert r["outcome"] in ("correct", "incorrect") and r["i"] == 1 and "answer" in r
    rep = s.post(f"{BASE}/answer", json={"exam": "JEE", "i": 0, "choice": 1}, timeout=30).json()
    assert "outcome" not in rep and rep["i"] == 1
    time.sleep(r["show_in_ms"] / 1000 + 0.3)
    sk = s.post(f"{BASE}/answer", json={"exam": "JEE", "i": 1, "skip": True}, timeout=30).json()
    assert sk["outcome"] == "skipped" and sk["i"] == 2
    f = s.post(f"{BASE}/finish", json={"exam": "JEE"}, timeout=30).json()
    assert f["status"] == "done" and f["result"]["total"] == 45 and f["result"]["rank"] >= 1
    m = s.get(f"{BASE}/misses", params={"exam": "JEE"}, timeout=30).json()
    assert m["total"] == 45
    wrong = 1 - m["correct"]
    assert len(m["items"]) == wrong + 1  # wrong (if any) + manual skip
    assert m["sealed"] == 43
    assert all("answer" in x and "explain" in x for x in m["items"])
    again = s.post(f"{BASE}/start", json={"exam": "JEE"}, timeout=30).json()
    assert again["status"] == "done"
    b = s.get(f"{BASE}/board", params={"exam": "JEE"}, timeout=30).json()
    assert b["you"]["status"] == "done" and any(x["you"] for x in b["items"]) or b["you"]["rank"] > 100


# real guest board never shows t19 rows (cannot see uids; compare counts with test board)
def test_real_board_separate():
    real = guest("realcheck").get(f"{BASE}", params={"exam": "JEE"}, timeout=30).json()
    test = guest().get(f"{BASE}", params={"exam": "JEE"}, timeout=30).json()
    rb = guest("realcheck").get(f"{BASE}/board", params={"exam": "JEE"}, timeout=30).json()
    tb = guest().get(f"{BASE}/board", params={"exam": "JEE"}, timeout=30).json()
    print("real players", real["players"], "test players", test["players"])
    assert test["players"] >= 1
    assert rb["players"] != tb["players"] or rb["items"] != tb["items"]
