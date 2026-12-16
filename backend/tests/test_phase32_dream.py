# Phase 32 (REQ-822): the one primary Dream college, on the account (a guest's merged once on sign-up). Public URL.
import os
import random
import time
import uuid

import requests
from dotenv import load_dotenv
from pymongo import MongoClient
import pytest
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
import pytest

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
URL = f"{BASE}/colleges/dream/me"


def guest():
    g = "t32d" + uuid.uuid4().hex[:12]
    assert requests.get(f"{BASE}/rf/shop", headers={"X-Guest-Id": g}, timeout=30).status_code == 200
    return {"X-Guest-Id": g}, g


def sign_up(g):
    phone = next(p for p in (f"600000{random.randint(2000, 9999):04d}" for _ in range(200)) if not DB.accounts.find_one({"phone": p, "deleted_at": None}))
    r = requests.post(f"{BASE}/account/create", headers={"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"},
                      json={"name": "Tscheck Dreamcollege", "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g}, timeout=30)
    assert r.status_code == 201, r.text
    DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def put(H, cid, at):
    return requests.put(URL, headers=H, json={"college_id": cid, "at": at}, timeout=30)


def test_one_dream_set_change_clear_and_newest_wins():
    H, _ = guest()
    assert requests.get(URL, headers=H, timeout=30).json() == {"college_id": None, "at": 0, "college": None}
    t = int(time.time() * 1000)
    d = put(H, "iit-bombay", t).json()
    assert d["college_id"] == "iit-bombay" and d["college"]["short"] == "IIT Bombay" and (not d["college"].get("hero") if PHOTOS_OFF else d["college"]["hero"]["thumb"].startswith("/api/colleges/img/"))
    assert put(H, "nit-trichy", t + 5).json()["college_id"] == "nit-trichy"  # one dream: replaced, not added
    assert put(H, "iit-bombay", t + 1).json()["college_id"] == "nit-trichy"  # an older change from another phone loses
    assert put(H, None, t + 9).json() == {"college_id": None, "at": t + 9, "college": None}
    assert put(H, "no-such-college", t + 10).status_code == 404
    assert put(H, "iit-bombay", int((time.time() + 3 * 86400) * 1000)).status_code == 422
    assert requests.get(URL, timeout=30).status_code in (400, 401)


def test_guest_dream_moves_to_the_account_once():
    H, g = guest()
    t = int(time.time() * 1000)
    put(H, "r-v-college-of-engineering", t)
    A = sign_up(g)
    assert requests.get(URL, headers=A, timeout=30).json()["college_id"] == "r-v-college-of-engineering"
    put(A, "iit-bombay", t + 50)  # chosen on the account later
    requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"}, timeout=30)
    assert requests.get(URL, headers=A, timeout=30).json()["college_id"] == "iit-bombay"  # merged once; the newer account choice stays
