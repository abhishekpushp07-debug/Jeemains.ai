"""Phase 120b public-URL regression (T1): RF replay, Match replay + review, guest trial + app config."""
import os
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"


def G():
    return {"X-Guest-Id": "TEST_p120b-" + uuid.uuid4().hex[:16]}


def rf_round(h, **extra):
    body = {"exam": "JEE", "request_id": uuid.uuid4().hex, "count": 30, "picks": [{"subject": "Physics"}], **extra}
    r = requests.post(f"{BASE}/rf/sessions", json=body, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def rf_finish(h, s, right=10):
    res = [{"card_id": c["id"], "outcome": "correct" if k < right else "incorrect", "choice": 0, "ms": 1500} for k, c in enumerate(s["cards"])]
    r = requests.post(f"{BASE}/rf/sessions/{s['id']}/complete", json={"results": res}, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


# RF replay
class TestRFReplay:
    def test_replay_same_cards_and_practice(self):
        h = G()
        s = rf_round(h)
        first = rf_finish(h, s)
        r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=h, timeout=30)
        assert r.status_code == 200, r.text
        rp = r.json()
        assert rp["card_ids"] == s["card_ids"] and rp["mode"] == s["mode"] and rp["replay_of"] == s["id"]
        assert rp["id"] != s["id"]
        done = rf_finish(h, rp)
        print("orig reward", first.get("reward"), "replay reward", done.get("reward"))
        assert not (done.get("reward") or {}).get("diamonds")
        orig = requests.get(f"{BASE}/rf/sessions/{s['id']}", headers=h, timeout=30).json()
        assert orig["status"] == "completed" and orig["card_ids"] == s["card_ids"]
        hist = requests.get(f"{BASE}/rf/history?exam=JEE", headers=h, timeout=30).json()["items"]
        ids = {i["id"]: i for i in hist}
        assert s["id"] in ids and rp["id"] in ids and ids[rp["id"]].get("replay_of") == s["id"]
        assert not ids[s["id"]].get("replay_of")

    def test_replay_other_guest_404(self):
        h = G()
        s = rf_round(h)
        rf_finish(h, s)
        r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=G(), timeout=30)
        assert r.status_code == 404

    def test_replay_unknown_id_404(self):
        r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": "nope-" + uuid.uuid4().hex[:8]}, headers=G(), timeout=30)
        assert r.status_code == 404

    def test_replay_of_open_round(self):
        # iteration 106: replay of an un-completed own session -> 404
        h = G()
        s = rf_round(h)
        r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=h, timeout=30)
        assert r.status_code == 404, r.status_code


# Match replay + review
def match_chapter():
    cat = requests.get(f"{BASE}/match/v1/catalog", timeout=30).json()
    for ex in cat.get("exams", []):
        for sub in ex.get("subjects", []):
            for ch in sub.get("chapters", []):
                if ch.get("set_count", 0) >= 6:
                    return ch["chapter_id"]
    pytest.skip("no Match chapter")


class TestMatch:
    def test_replay_and_review(self):
        from pymongo import MongoClient
        h = G()
        ch = match_chapter()
        s = requests.post(f"{BASE}/match/v1/sessions", json={"chapter_id": ch, "level": 3, "rules_version": "2.0.0"}, headers=h, timeout=30)
        assert s.status_code == 201, s.text
        s = s.json()
        # replay of an unfinished round
        un = requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": s["session_id"], "level": 1, "rules_version": "2.0.0"}, headers=h, timeout=30)
        assert un.status_code == 404, un.status_code  # iteration 106
        db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
        import datetime as dt
        db.match_sessions.update_one({"session_id": s["session_id"]}, {"$set": {"status": "finished", "finished_at": dt.datetime.now(dt.timezone.utc), "verified": {
            "score": 33, "stars": 1, "cleared": True, "time_bonus": 1, "elapsed_ms": 25000, "limit_ms": 34000, "sets_completed": s["deck_set_ids"][:2]}}})
        r = requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": s["session_id"], "level": 7, "rules_version": "2.0.0"}, headers=h, timeout=30)
        assert r.status_code == 201, r.text
        rp = r.json()
        assert rp["config"] == s["config"] and rp["seed"] == s["seed"] and rp["deck_set_ids"] == s["deck_set_ids"] and rp["round_no"] == s["round_no"]
        assert rp["config"]["level"] == s["config"]["level"] and rp["replay_note"] is None and rp["replay_of"] == s["session_id"]
        assert requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": s["session_id"], "level": 1, "rules_version": "2.0.0"}, headers=G(), timeout=30).status_code == 404
        rv = requests.get(f"{BASE}/match/v1/history/{s['session_id']}", headers=h, timeout=30)
        assert rv.status_code == 200, rv.text
        rv = rv.json()
        for k in ("score", "stars", "cleared", "elapsed_ms", "level", "sets"):
            assert k in rv, k
        assert rv["score"] == 33 and rv["stars"] == 1 and rv["elapsed_ms"] == 25000 and rv["level"] == s["config"]["level"]
        assert [x["done"] for x in rv["sets"]][:2] == [True, True]
        assert all({"set_id", "done", "anchor", "facts"} <= set(x) for x in rv["sets"])
        assert requests.get(f"{BASE}/match/v1/history/{s['session_id']}", headers=G(), timeout=30).status_code == 404
        hist = requests.get(f"{BASE}/match/v1/history?limit=50", headers=h, timeout=30).json()["rounds"]
        assert all(isinstance(x.get("replay"), bool) for x in hist) and hist[0]["replay"] is False
        # cleanup our sessions
        db.match_sessions.delete_many({"session_id": {"$in": [s["session_id"], rp["session_id"]] + ([un.json()["session_id"]] if un.status_code == 201 else [])}})


# Trial + config
class TestTrial:
    def test_config(self):
        c = requests.get(f"{BASE}/app/config", timeout=10).json()
        assert c == {"guest_trial_minutes": 10, "play_store_url": None}

    def test_counter(self):
        h = G()
        t = requests.get(f"{BASE}/guest/trial", headers=h, timeout=10).json()
        assert t == {"signed_in": False, "used_s": 0, "limit_s": 600, "over": False}
        assert requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 15}, headers=h, timeout=10).json()["used_s"] == 15
        time.sleep(2)
        b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 120}, headers=h, timeout=10).json()
        assert 15 < b["used_s"] <= 15 + 2 + 5 + 2
        u = b["used_s"]
        b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 0, "device_total": 3}, headers=h, timeout=10).json()
        assert b["used_s"] == u  # device_total cannot lower
        b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 0, "device_total": 599}, headers=h, timeout=10).json()
        assert b["used_s"] == 599 and b["over"] is False
        b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 0, "device_total": 600}, headers=h, timeout=10).json()
        assert b["over"] is True
        assert requests.get(f"{BASE}/guest/trial", headers=h, timeout=10).json()["over"] is True

    def test_errors(self):
        assert requests.get(f"{BASE}/guest/trial", timeout=10).status_code == 401
        assert requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 5}, timeout=10).status_code == 401
        assert requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 121}, headers=G(), timeout=10).status_code == 422
        assert requests.post(f"{BASE}/guest/trial/beat", json={"seconds": -1}, headers=G(), timeout=10).status_code == 422

    def test_signed_in_no_limit(self):
        import sys
        sys.path.insert(0, "/app/backend")
        from features.accounts.test_accounts import T
        r = requests.post(f"{BASE}/account/signin", json={"phone": T.phone(5), "pin": T.pin(5)}, timeout=10)
        if r.status_code != 200:
            pytest.skip("signin failed")
        a = {"Authorization": f"Bearer {r.json()['token']}"}
        t = requests.get(f"{BASE}/guest/trial", headers=a, timeout=10).json()
        assert t["signed_in"] is True and t["over"] is False and t["limit_s"] is None

    def test_seeded_guests(self):
        t = requests.get(f"{BASE}/guest/trial", headers={"X-Guest-Id": "qa120b-trial-over"}, timeout=10).json()
        print("qa120b-trial-over", t)
        assert t["over"] is True
        rf = requests.get(f"{BASE}/rf/history?exam=JEE", headers={"X-Guest-Id": "qa120b-battles-100"}, timeout=10).json()["items"]
        mr = requests.get(f"{BASE}/match/v1/history?limit=50", headers={"X-Guest-Id": "qa120b-battles-100"}, timeout=10).json()["rounds"]
        print("battles-100 rf", len(rf), "match", len(mr))
        assert len(rf) == 50 and len(mr) == 50
