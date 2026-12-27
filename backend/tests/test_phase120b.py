"""Phase 120b public API checks: RF replay (same cards, same order, same mode; pays as practice), Match replay (same
chapters, level, deck and seed) + Match review, the guest trial counter and /api/app/config."""
import os
import time
import uuid

import requests

BASE = os.environ.get("WC_TEST_BASE", "http://localhost:8001/api")


def G():
    return {"X-Guest-Id": "p120b-" + uuid.uuid4().hex[:16]}


def _rf_round(h, picks=None):
    body = {"exam": "JEE", "request_id": uuid.uuid4().hex, "count": 30,
            "picks": picks or [{"subject": "Physics"}]}
    s = requests.post(f"{BASE}/rf/sessions", json=body, headers=h, timeout=30)
    assert s.status_code == 200, s.text
    return s.json()


def _rf_finish(h, s, right=10):
    res = [{"card_id": c["id"], "outcome": "correct" if k < right else "incorrect", "choice": 0, "ms": 1500} for k, c in enumerate(s["cards"])]
    r = requests.post(f"{BASE}/rf/sessions/{s['id']}/complete", json={"results": res}, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def test_rf_replay_same_cards_order_mode_and_practice_pay():
    h = G()
    s = _rf_round(h)
    _rf_finish(h, s)
    time.sleep(0.2)
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=h, timeout=30)
    assert r.status_code == 200, r.text
    rp = r.json()
    assert rp["card_ids"] == s["card_ids"] and rp["mode"] == s["mode"] and rp["replay_of"] == s["id"]
    assert [c["id"] for c in rp["cards"]] == s["card_ids"]
    done = _rf_finish(h, rp)
    assert not (done.get("reward") or {}).get("diamonds")  # practice: no diamonds
    orig = requests.get(f"{BASE}/rf/sessions/{s['id']}", headers=h, timeout=30).json()
    assert orig["status"] == "completed" and orig["card_ids"] == s["card_ids"]  # the original record is unchanged
    hist = requests.get(f"{BASE}/rf/history?exam=JEE", headers=h, timeout=30).json()["items"]
    assert {i["id"] for i in hist} >= {s["id"], rp["id"]} and any(i.get("replay_of") == s["id"] for i in hist)


def test_rf_replay_someone_elses_round_404():
    h = G()
    s = _rf_round(h)
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=G(), timeout=30)
    assert r.status_code == 404


def _match_chapter():
    cat = requests.get(f"{BASE}/match/v1/catalog", timeout=30).json()
    for ex in cat.get("exams", []):
        for sub in ex.get("subjects", []):
            for ch in sub.get("chapters", []):
                if ch.get("set_count", 0) >= 6:
                    return ch["chapter_id"]
    raise AssertionError("no Match chapter")


def test_match_replay_same_board_and_review():
    from pymongo import MongoClient
    h = G()
    ch = _match_chapter()
    s = requests.post(f"{BASE}/match/v1/sessions", json={"chapter_id": ch, "level": 5, "rules_version": "2.0.0"}, headers=h, timeout=30)
    assert s.status_code == 201, s.text
    s = s.json()
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    now = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
    db.match_sessions.update_one({"session_id": s["session_id"]}, {"$set": {"status": "finished", "finished_at": now, "verified": {
        "score": 40, "stars": 2, "cleared": True, "time_bonus": 3, "elapsed_ms": 21000, "limit_ms": 34000, "sets_completed": s["deck_set_ids"][:1]}}})
    r = requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": s["session_id"], "level": 1, "rules_version": "2.0.0"}, headers=h, timeout=30)
    assert r.status_code == 201, r.text
    rp = r.json()
    assert rp["replay_of"] == s["session_id"] and rp["replay_note"] is None
    assert rp["config"] == s["config"] and rp["deck_set_ids"] == s["deck_set_ids"]  # same chapters, level, deck and seed
    assert db.match_sessions.find_one({"session_id": rp["session_id"]})["replay_of"] == s["session_id"]
    rv = requests.get(f"{BASE}/match/v1/history/{s['session_id']}", headers=h, timeout=30)
    assert rv.status_code == 200, rv.text
    rv = rv.json()
    assert rv["score"] == 40 and rv["stars"] == 2 and rv["elapsed_ms"] == 21000 and len(rv["sets"]) == len(s["deck_set_ids"])
    assert all(x["anchor"] and x["facts"] for x in rv["sets"]) and rv["sets"][0]["done"] is True
    assert requests.get(f"{BASE}/match/v1/history/{s['session_id']}", headers=G(), timeout=30).status_code == 404
    hist = requests.get(f"{BASE}/match/v1/history?limit=50", headers=h, timeout=30).json()["rounds"]
    assert hist[0]["session_id"] == s["session_id"] and hist[0]["replay"] is False
    assert requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": s["session_id"], "level": 1, "rules_version": "2.0.0"}, headers=G(), timeout=30).status_code == 404


def test_app_config_and_trial_counter():
    c = requests.get(f"{BASE}/app/config", timeout=10).json()
    assert c["guest_trial_minutes"] == int(os.environ.get("GUEST_TRIAL_MINUTES", "10")) and "play_store_url" in c
    h = G()
    t = requests.get(f"{BASE}/guest/trial", headers=h, timeout=10).json()
    assert t["used_s"] == 0 and t["over"] is False and t["signed_in"] is False
    b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 15}, headers=h, timeout=10).json()
    assert b["used_s"] == 15
    b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 100}, headers=h, timeout=10).json()
    assert b["used_s"] <= 15 + 6  # bounded by the wall clock since the last beat
    b = requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 5, "device_total": 700}, headers=h, timeout=10).json()
    assert b["used_s"] == 700 and (b["over"] is (b["limit_s"] is not None and 700 >= b["limit_s"]))
    assert requests.get(f"{BASE}/guest/trial", headers=h, timeout=10).json()["used_s"] == 700  # a restart reads the server count
    assert requests.post(f"{BASE}/guest/trial/beat", json={"seconds": 999}, headers=h, timeout=10).status_code == 422
    assert requests.get(f"{BASE}/guest/trial", timeout=10).status_code == 401


def test_trial_zero_means_no_limit_and_signed_in_never_limited(monkeypatch):
    from features.trial import router as tr
    monkeypatch.setenv("GUEST_TRIAL_MINUTES", "0")
    assert tr._out(False, 99999) == {"signed_in": False, "used_s": 99999, "limit_s": None, "over": False}
    monkeypatch.setenv("GUEST_TRIAL_MINUTES", "10")
    assert tr._out(False, 600)["over"] is True and tr._out(False, 599)["over"] is False
    assert tr._out(True, 99999)["over"] is False and tr._out(True, 99999)["limit_s"] is None


def test_replay_only_finished_rounds():
    h = G()
    s = _rf_round(h)  # still open
    assert requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": s["id"]}, headers=h, timeout=30).status_code == 404
    m = requests.post(f"{BASE}/match/v1/sessions", json={"chapter_id": _match_chapter(), "level": 5, "rules_version": "2.0.0"}, headers=h, timeout=30).json()
    assert requests.post(f"{BASE}/match/v1/sessions", json={"replay_of": m["session_id"], "level": 1, "rules_version": "2.0.0"}, headers=h, timeout=30).status_code == 404
