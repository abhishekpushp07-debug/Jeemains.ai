# T1 iteration 210: fraud / edge probes for POST /api/rf/guest/move (backend/wc_guest_move.py), public URL.
# TEST-named accounts (rf_access grant inserted like test_wc_guest_move.py) and guests from POST /api/rf/guest. Nothing deleted.
import hashlib
import os
import secrets
import uuid
from concurrent.futures import ThreadPoolExecutor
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

import sys  # noqa: E402
sys.path.insert(0, "/app/backend")
from gamify import ist_day, ist_week  # noqa: E402


def account(coins=100, **extra):
    uid, token = f"TEST-wcgmf-{uuid.uuid4().hex[:8]}", secrets.token_urlsafe(24)
    DB.rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": uid, "sid": "",
                             "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15)})
    DB.rf_profiles.update_one({"uid": uid}, {"$set": {"name": "TEST wcgmf", "coins": coins, "xp": 0, **extra}}, upsert=True)
    return uid, {"Authorization": "Bearer " + token, **WC}


def guest(http, **profile):
    from _guest_maker import new_guest
    g = new_guest(http, WC)
    if profile:
        DB.rf_profiles.update_one({"uid": g["user_id"]}, {"$set": profile})
    return g


def mv(secret, h):
    return httpx.post(BASE + "/guest/move", json={"secret": secret}, headers=h, timeout=30).json()


@pytest.fixture(scope="module")
def http():
    with httpx.Client(base_url=BASE, timeout=30) as c:
        yield c


# Negative counters on a guest never take anything away from the account
def test_negative_values_ignored(http):
    uid, h = account(coins=100)
    g = guest(http, xp=10, coins=-500, diamonds={"red": -5, "blue": 3}, cards_correct=-4)
    out = mv(g["secret"], h)
    assert out["moved"] is True, out
    p = DB.rf_profiles.find_one({"uid": uid})
    assert p["coins"] == 100 and p.get("diamonds", {}).get("red", 0) >= 0 and p["diamonds"]["blue"] == 3
    assert out["gives"]["coins_kept_with_guest"] >= 0


# Shop items count against the 2000-coin cap (no laundering through owned items)
def test_shop_items_count_in_cap(http):
    uid, h = account(coins=0)
    g = guest(http, xp=10, coins=1500, owned=["entry_blackhole", "entry_galaxy", "av_einstein", "entry_phoenix"])
    out = mv(g["secret"], h)
    assert out["moved"] is True, out
    p = DB.rf_profiles.find_one({"uid": uid})
    from shop import SHOP_BY_ID, AVATAR_BY_ID
    price = lambda i: (SHOP_BY_ID.get(i) or AVATAR_BY_ID.get(i) or {}).get("price", 0)  # noqa: E731
    value = p.get("coins", 0) + sum(price(i) for i in out["gives"]["items"])
    assert value <= 2000, (out, value)


# Streak freezes (consumable, 120 coins each, unlimited buys) should also count in the cap
def test_freezes_bypass_coin_cap(http):
    uid, h = account(coins=0)
    g = guest(http, xp=10, coins=2000, freezes=50)  # a guest that converted 6000 coins into freezes
    out = mv(g["secret"], h)
    p = DB.rf_profiles.find_one({"uid": uid})
    moved_value = p.get("coins", 0) + 120 * p.get("freezes", 0)
    assert moved_value <= 2000, f"cap bypass: coins={p.get('coins')} freezes={p.get('freezes')} gives={out.get('gives')}"


# Two different guests poured into one account at the same moment: only one is credited
def test_two_guests_same_account_race(http):
    uid, h = account(coins=0)
    gs = [guest(http, xp=10, coins=300) for _ in range(4)]
    with ThreadPoolExecutor(4) as pool:
        outs = list(pool.map(lambda g: mv(g["secret"], h), gs))
    assert sum(1 for o in outs if o.get("moved")) == 1, outs
    assert DB.rf_profiles.find_one({"uid": uid})["coins"] == 300
    assert DB.wc_guest_moves.count_documents({"to": uid}) == 1


# One guest into many accounts at the same moment: only one account is credited
def test_one_guest_many_accounts_race(http):
    accs = [account(coins=0) for _ in range(4)]
    g = guest(http, xp=10, coins=300)
    with ThreadPoolExecutor(4) as pool:
        outs = list(pool.map(lambda a: mv(g["secret"], a[1]), accs))
    assert sum(1 for o in outs if o.get("moved")) == 1, outs
    assert sum(DB.rf_profiles.find_one({"uid": a[0]})["coins"] for a in accs) == 300


# A clashing daily play stays with the guest; a free one moves with moved_from
def test_daily_clash_stays_with_guest(http):
    uid, h = account(coins=0)
    g = guest(http, xp=10, coins=5)
    day = "TEST-" + uuid.uuid4().hex[:6]
    DB.rf_daily_plays.insert_one({"exam": "NEET", "day": day, "uid": uid, "status": "TEST"})
    DB.rf_daily_plays.insert_one({"exam": "NEET", "day": day, "uid": g["user_id"], "status": "TEST"})
    DB.rf_daily_plays.insert_one({"exam": "NEET", "day": day + "b", "uid": g["user_id"], "status": "TEST"})
    out = mv(g["secret"], h)
    assert out["moved"] is True
    assert DB.rf_daily_plays.count_documents({"day": day, "uid": g["user_id"]}) == 1
    assert DB.rf_daily_plays.count_documents({"day": day + "b", "uid": uid, "moved_from": g["user_id"]}) == 1
    rec = DB.wc_guest_moves.find_one({"_id": g["user_id"]})
    assert rec["records"]["rf_daily_plays"] == {"moved": 1, "kept_with_guest": 1}


# Validation: short/long/extra fields -> 422, unknown -> moved false, guest grant on other guest -> 403
def test_validation(http):
    uid, h = account()
    assert http.post("/guest/move", json={"secret": "x" * 10}, headers=h).status_code == 422
    assert http.post("/guest/move", json={"secret": "x" * 50, "uid": "y"}, headers=h).status_code == 422
    assert http.post("/guest/move", json={}, headers=h).status_code == 422
    assert http.post("/guest/move", json={"secret": "x" * 50}, headers=h).json() == {"moved": False, "why": "unknown"}


# A guest moved into an account cannot play on with its old token and its counters are zero
def test_guest_stops_after_move(http):
    uid, h = account()
    g = guest(http, xp=10, coins=50)
    assert mv(g["secret"], h)["moved"] is True
    gh = {"Authorization": "Bearer " + g["token"], **WC}
    assert http.post("/sprints", json={"subject": "Biology", "request_id": str(uuid.uuid4()), "exam": "NEET"}, headers=gh).status_code == 401
    assert http.post("/guest", json={"secret": g["secret"]}, headers=WC).status_code == 401
    gp = DB.rf_profiles.find_one({"uid": g["user_id"]})
    assert gp["coins"] == 0 and gp["moved_to"] == uid


# Old build (no X-WC-Build): fresh start, nothing moved
def test_old_build(http):
    uid, h = account(coins=7)
    g = guest(http, xp=10, coins=50)
    old = {"Authorization": h["Authorization"]}
    assert http.post("/guest/move", json={"secret": g["secret"]}, headers=old).json() == {"moved": False, "why": "old_build"}
    assert DB.rf_profiles.find_one({"uid": uid})["coins"] == 7
