# T1 iteration 211: retest of iteration-210 fixes in backend/wc_guest_move.py over the PUBLIC URL.
# Freezes inside COIN_CAP, only the current league week moves, credited marker, guest grants end. TEST accounts only, nothing deleted.
import hashlib
import os
import secrets
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/frontend/.env")
load_dotenv("/app/backend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rf"
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
sys.path.insert(0, "/app/backend")
sys.path.insert(0, os.path.dirname(__file__))
from gamify import ist_week  # noqa: E402
from _guest_maker import new_guest  # noqa: E402


def account(coins=0, **extra):
    uid, token = f"TEST-wc211-{uuid.uuid4().hex[:8]}", secrets.token_urlsafe(24)
    DB.rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": uid, "sid": "",
                             "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15)})
    DB.rf_profiles.update_one({"uid": uid}, {"$set": {"name": "TEST wc211", "coins": coins, "xp": 0, **extra}}, upsert=True)
    return uid, {"Authorization": "Bearer " + token, **WC}


def guest(http, **profile):
    g = new_guest(http, WC)
    DB.rf_profiles.update_one({"uid": g["user_id"]}, {"$set": profile})
    return g


def mv(secret, h):
    return httpx.post(BASE + "/guest/move", json={"secret": secret}, headers=h, timeout=30).json()


@pytest.fixture(scope="module")
def http():
    with httpx.Client(base_url=BASE, timeout=30) as c:
        yield c


# Fraud case from iteration 210: 2000 coins + 50 freezes -> 16 freezes (1920) + 80 coins = 2000 worth exactly
def test_freezes_and_coins_exact_split(http):
    uid, h = account(coins=0)
    g = guest(http, xp=10, coins=2000, freezes=50)
    out = mv(g["secret"], h)
    assert out["moved"] is True, out
    assert out["gives"]["freezes"] == 16 and out["gives"]["coins"] == 80, out["gives"]
    p = DB.rf_profiles.find_one({"uid": uid})
    assert p["freezes"] == 16 and p["coins"] == 80
    assert p["freezes"] * 120 + p["coins"] <= 2000


# Shop items take the cap first, then freezes, then coins; existing account freezes are added to
def test_items_then_freezes_then_coins(http):
    uid, h = account(coins=10, freezes=2)
    g = guest(http, xp=10, coins=1000, freezes=10, owned=["frame_diamond", "frame_gold"])  # 1450 in items
    out = mv(g["secret"], h)
    gv = out["gives"]
    assert sorted(gv["items"]) == ["frame_diamond", "frame_gold"], gv
    assert gv["freezes"] == 4 and gv["coins"] == 70, gv  # 2000-1450=550 -> 4 freezes (480) -> 70 coins
    p = DB.rf_profiles.find_one({"uid": uid})
    assert p["freezes"] == 6 and p["coins"] == 80
    assert 1450 + gv["freezes"] * 120 + gv["coins"] <= 2000


# Only this IST week's league play moves; the account's own past week is untouched
def test_only_current_league_week(http):
    week, last = ist_week(), ist_week(time.time() - 7 * 86400)
    uid, h = account(league_weeks={"NEET": {last: {"xp": 5, "wins": 1}, week: {"xp": 7}}})
    g = guest(http, xp=300, league_weeks={"NEET": {last: {"xp": 900, "wins": 9}, week: {"xp": 300, "wins": 2}},
                                          "JEE": {"2026-W10": {"xp": 50}}})
    assert mv(g["secret"], h)["moved"] is True
    lw = DB.rf_profiles.find_one({"uid": uid})["league_weeks"]
    assert lw["NEET"][last] == {"xp": 5, "wins": 1}
    assert lw["NEET"][week]["xp"] == 307 and lw["NEET"][week]["wins"] == 2
    assert "JEE" not in lw or "2026-W10" not in lw["JEE"]


# The record keeps credited:true, gives lists freezes + badges, guest grant ended; a replay of a half-done move pays nothing more
def test_credited_marker_and_replay(http):
    uid, h = account(coins=0)
    g = guest(http, xp=40, coins=150, freezes=1, badges=["first_sprint", "streak_3"])
    out = mv(g["secret"], h)
    assert out["gives"]["badges"] == 2 and out["gives"]["freezes"] == 1, out
    rec = DB.wc_guest_moves.find_one({"_id": g["user_id"]})
    assert rec["credited"] is True and rec["state"] == "done" and rec["to"] == uid
    assert DB.rf_access.count_documents({"uid": g["user_id"], "expires_at": {"$gt": datetime.now(timezone.utc)}}) == 0
    assert http.get("/profile", headers={"Authorization": "Bearer " + g["token"], **WC}).status_code == 401
    # simulate a crash after crediting (state back to moving on OUR test record) -> second call must not pay again
    DB.wc_guest_moves.update_one({"_id": g["user_id"]}, {"$set": {"state": "moving"}})
    again = mv(g["secret"], h)
    assert again["moved"] is True, again
    p = DB.rf_profiles.find_one({"uid": uid})
    assert p["coins"] == 150 and p["freezes"] == 1 and p["xp"] == 40, p  # paid once, not twice


# Old JEELIVE build (no X-WC-Build) keeps old behaviour
def test_old_build_untouched(http):
    uid, h = account(coins=5)
    g = guest(http, xp=10, coins=50)
    h_old = {k: v for k, v in h.items() if k not in WC}
    assert mv(g["secret"], h_old) == {"moved": False, "why": "old_build"}
    assert DB.rf_profiles.find_one({"uid": uid})["coins"] == 5
