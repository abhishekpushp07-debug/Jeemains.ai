# Witcircle v6 Part 3 pocket 16: a guest's play moves to the account at sign-in (backend/wc_guest_move.py), against the
# running server. TEST-named accounts; guests made through POST /api/rf/guest like a phone. Nothing is deleted.
import hashlib
import os
import secrets
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
from gamify import ist_day, ist_week  # noqa: E402

BASE = "http://localhost:8001/api/rf"
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}


_DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def run(value):  # the tests read the database directly (pymongo, no event loop)
    return value


def db():
    return _DB


def _account():
    uid, token = f"TEST-wcgm-{uuid.uuid4().hex[:8]}", secrets.token_urlsafe(24)
    db().rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": uid, "sid": "",
                                     "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15)})
    db().rf_profiles.update_one({"uid": uid}, {"$set": {"name": "TEST wcgm", "coins": 100, "xp": 50, "exam_stats": {"JEE": {"xp": 50}}}}, upsert=True)
    return uid, {"Authorization": "Bearer " + token}


def account():
    return run(_account())


def guest(http, played=True):
    from _guest_maker import new_guest
    g = new_guest(http, WC)
    if played:  # what the server itself would have paid for real rounds (sprints.finish / daily / duels)
        def play():
            today, week = ist_day(), ist_week()
            db().rf_profiles.update_one({"uid": g["user_id"]}, {"$set": {
                "xp": 500, "coins": 3500, "cards_correct": 40, "sessions": 2, "diamonds": {"red": 25, "blue": 2}, "badges": ["first_sprint"],
                "exam_stats": {"NEET": {"xp": 500, "cards_correct": 40, "wins": 0}}, "league_weeks": {"NEET": {week: {"xp": 500, "wins": 0}}},
                "week_stats": {"week": week, "xp": 500, "wins": 0, "correct": 40, "matches": 0},
                "day_stats": {"day": today, "sprints": 2, "correct": 40, "wins": 0, "claimed": ["q_sprints"], "gems": 0, "rush": []},
                "streak": 1, "last_day": today, "best_streak": 1}})
            db().rf_learning_events.insert_one({"uid": g["user_id"], "ref": f"solo:{uuid.uuid4()}", "exam": "NEET", "results": [],
                                                       "completed_at": datetime.now(timezone.utc)})
        play()
    return g


@pytest.fixture(scope="module")
def http():
    with httpx.Client(base_url=BASE, timeout=30) as c:
        yield c


def test_old_build_keeps_fresh_start(http):
    uid, h = account()
    g = guest(http)
    r = http.post("/guest/move", json={"secret": g["secret"]}, headers=h)
    assert r.status_code == 200 and r.json() == {"moved": False, "why": "old_build"}
    assert run(db().rf_profiles.find_one({"uid": uid}))["coins"] == 100


def test_empty_guest_takes_no_slot(http):
    uid, h = account()
    empty = guest(http, played=False)
    assert http.post("/guest/move", json={"secret": empty["secret"]}, headers={**h, **WC}).json()["why"] == "nothing_to_move"
    full = guest(http)
    assert http.post("/guest/move", json={"secret": full["secret"]}, headers={**h, **WC}).json()["moved"] is True


def test_play_moves_once_within_caps(http):
    uid, h = account()
    g = guest(http)
    gid = g["user_id"]
    with ThreadPoolExecutor(3) as pool:  # three at the same moment (a double tap, a retry): paid once
        outs = list(pool.map(lambda _: httpx.post(BASE + "/guest/move", json={"secret": g["secret"]}, headers={**h, **WC}, timeout=30).json(), range(3)))
    assert all(o["moved"] is True for o in outs), outs
    p = run(db().rf_profiles.find_one({"uid": uid}))
    assert p["coins"] == 100 + 2000  # capped
    assert p["diamonds"]["red"] == 20 and p["diamonds"]["blue"] == 2
    assert p["xp"] == 550 and p["exam_stats"]["NEET"]["xp"] == 500 and p["exam_stats"]["JEE"]["xp"] == 50
    assert "q_sprints" in p["day_stats"]["claimed"] and p["day_stats"]["sprints"] == 2  # a claimed quest never pays twice
    assert p["week_stats"]["xp"] == 500 and p["league_weeks"]["NEET"][ist_week()]["xp"] == 500
    assert "first_sprint" in p["badges"] and p["streak"] == 1
    gp = run(db().rf_profiles.find_one({"uid": gid}))
    assert gp["moved_to"] == uid and gp["xp"] == 0 and gp["coins"] == 0 and gp["exam_stats"] == {}  # never counted twice on a board
    rec = run(db().wc_guest_moves.find_one({"_id": gid}))
    assert rec["state"] == "done" and rec["before"]["guest"]["coins"] == 3500 and rec["gives"]["coins_kept_with_guest"] == 1500  # kept as it was
    assert run(db().rf_learning_events.count_documents({"uid": uid, "moved_from": gid})) == 1  # revision cards came along
    assert run(db().rf_learning_events.count_documents({"uid": gid})) == 0
    again = http.post("/guest/move", json={"secret": g["secret"]}, headers={**h, **WC}).json()
    assert again["moved"] is True and again["already"] is True
    assert run(db().rf_profiles.find_one({"uid": uid}))["coins"] == 2100
    # The guest itself is over: its secret brings it back no more (the phone gets a new guest), its grant has ended.
    assert http.post("/guest", json={"secret": g["secret"]}, headers=WC).status_code == 401
    assert http.get("/profile", headers={"Authorization": "Bearer " + g["token"], **WC}).status_code == 401


def test_one_guest_per_account_and_one_account_per_guest(http):
    uid, h = account()
    first, second = guest(http), guest(http)
    assert http.post("/guest/move", json={"secret": first["secret"]}, headers={**h, **WC}).json()["moved"] is True
    no = http.post("/guest/move", json={"secret": second["secret"]}, headers={**h, **WC}).json()
    assert no == {"moved": False, "why": "account_has_one"}  # many guests can never be poured into one account
    assert run(db().rf_profiles.find_one({"uid": second["user_id"]}))["coins"] == 3500  # left with its guest, untouched
    other, h2 = account()
    assert http.post("/guest/move", json={"secret": first["secret"]}, headers={**h2, **WC}).json()["why"] == "moved_elsewhere"
    assert run(db().rf_profiles.find_one({"uid": other}))["coins"] == 100


def test_guest_cannot_take_a_guest_and_bad_secret_is_nothing(http):
    g, other = guest(http), guest(http)
    r = http.post("/guest/move", json={"secret": other["secret"]}, headers={"Authorization": "Bearer " + g["token"], **WC})
    assert r.status_code == 403
    uid, h = account()
    assert http.post("/guest/move", json={"secret": "x" * 43}, headers={**h, **WC}).json() == {"moved": False, "why": "unknown"}
    assert http.post("/guest/move", json={"secret": g["secret"]}).status_code == 401  # no grant


def test_past_league_weeks_and_freezes_stay_inside_the_rules(http):
    """Iteration 210: a finished league week is never re-ranked with the guest's play, and streak freezes count inside
    the coin cap (120 coins each)."""
    uid, h = account()
    g = guest(http)
    db().rf_profiles.update_one({"uid": g["user_id"]}, {"$set": {"coins": 1800, "freezes": 5, "league_weeks.NEET.2026-W01": {"xp": 900, "wins": 3}}})
    out = http.post("/guest/move", json={"secret": g["secret"]}, headers={**h, **WC}).json()
    assert out["moved"] is True and out["gives"]["freezes"] == 5 and out["gives"]["coins"] == 2000 - 5 * 120  # 5 freezes + 1,400 coins
    assert out["gives"]["coins_kept_with_guest"] == 400
    p = db().rf_profiles.find_one({"uid": uid})
    assert "2026-W01" not in (p.get("league_weeks") or {}).get("NEET", {})
    assert p.get("freezes", 0) == 5 and p["coins"] == 100 + 1400
