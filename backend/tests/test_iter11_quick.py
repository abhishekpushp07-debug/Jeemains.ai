# Iteration 11 quick checks: Wit Cards API (ETag/gzip, counts, favourites, seen) + Revision 2 forgot-pin
import os
import random
import subprocess
import pytest
import requests
from dotenv import load_dotenv

from features.accounts.test_accounts import T, seed_env  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'
CH = "jee-phy-11-laws-of-motion"


@pytest.fixture(scope="module")
def token():
    r = requests.post(f"{BASE}/account/signin", json={"phone": T.phone(3), "pin": T.pin(3)})
    if r.status_code != 200:
        pytest.skip(f"signin failed {r.status_code} {r.text}")
    return r.json()["token"]


# Wit Cards chapter: ETag + 304 + gzip
def test_chapter_etag_gzip():
    r = requests.get(f"{BASE}/witcards/chapter/{CH}", headers={"Accept-Encoding": "gzip"})
    assert r.status_code == 200
    d = r.json()
    assert d["chapter_id"] == CH and len(d["cards"]) >= 100  # P116 triage (stale): iteration 99/100 dedup retired 13 duplicate cards (hidden + aliased, nothing deleted): 104 live
    c = d["cards"][0]
    for k in ("id", "title", "shortcut", "insight", "ncert", "subtopic_key"):
        assert c.get(k), k
    assert r.headers.get("Content-Encoding") == "gzip"
    et = r.headers.get("ETag")
    assert et
    r2 = requests.get(f"{BASE}/witcards/chapter/{CH}", headers={"If-None-Match": et})
    assert r2.status_code == 304


def test_chapter_unknown():
    r = requests.get(f"{BASE}/witcards/chapter/nope-xyz")
    print(r.status_code, r.text[:200])
    assert r.status_code in (200, 404)


# counts
def test_counts():
    j = requests.get(f"{BASE}/witcards/counts?exam=JEE").json()
    assert j.get(CH) >= 100 and j.get("jee-math-12-integrals") >= 60  # phase 62: rebuilt, 60-card floor
    n = requests.get(f"{BASE}/witcards/counts?exam=NEET").json()
    assert n.get("neet-bio-11-cell-the-unit-of-life") >= 70  # Phase 62: Cell drafted (v3), was the 10-card seed
    assert n.get("neet-bio-11-plant-kingdom", 0) >= 60  # P116 triage (stale): Plant Kingdom was drafted later (103 live cards on 27 Dec)
    bad = requests.get(f"{BASE}/witcards/counts?exam=XYZ")
    print("bad exam", bad.status_code)
    assert bad.status_code in (400, 422)


# favourites PUT + seen POST + GET /me/witcards
def test_favourites_and_seen(token):
    h = {"Authorization": f"Bearer {token}"}
    before = requests.get(f"{BASE}/me/witcards", headers=h).json()
    cid = requests.get(f"{BASE}/witcards/chapter/{CH}").json()["cards"][1]["id"]
    r = requests.put(f"{BASE}/me/favourites", headers=h, json={"cards": before["fav_cards"] + [cid], "chapters": before["fav_chapters"]})
    assert r.status_code == 200
    after = requests.get(f"{BASE}/me/witcards", headers=h).json()
    assert cid in after["fav_cards"]
    s = requests.post(f"{BASE}/me/seen", headers=h, json={"ids": [cid]})
    assert s.status_code == 200
    assert cid in requests.get(f"{BASE}/me/witcards", headers=h).json()["seen"]
    # restore favourites
    requests.put(f"{BASE}/me/favourites", headers=h, json={"cards": before["fav_cards"], "chapters": before["fav_chapters"]})
    assert requests.put(f"{BASE}/me/favourites", json={"cards": [], "chapters": []}).status_code == 401


# Revision 2 forgot-pin
def test_forgot_pin():
    # a fresh test phone with no account at all, picked each run (a fixed number can be taken by another test's account)
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    free = next(p for p in (f"600000{random.randint(1000, 9999)}" for _ in range(500)) if not db.accounts.find_one({"phone": p}))
    # P124 (root): resets are capped per network (10/day) and per number (3/day); through the pod's shared address other tests
    # used the cap up -> full-run-only 429. Reset from an own test network (X-Real-IP is read on local calls only), clean numbers.
    net = {"X-Real-IP": f"10.111.{random.randint(0, 255)}.{random.randint(1, 254)}"}
    db.auth_limits.delete_many({"key": {"$in": [f"reset:{free}", f"reset:{T.phone(3)}"]}})
    LOC = "http://localhost:8001/api"
    r = requests.post(f"{LOC}/account/forgot-pin", headers=net, json={"phone": free, "pin": "1111", "pin2": "1111"})
    assert r.status_code == 200 and r.json()["message"].startswith("If this number has an account")  # P117 REQ-11701: no account-exists leak
    r = requests.post(f"{LOC}/account/forgot-pin", headers=net, json={"phone": T.phone(3), "pin": "1111", "pin2": "2222"})
    assert r.status_code == 400
    r = requests.post(f"{LOC}/account/forgot-pin", headers=net, json={"phone": T.phone(3), "pin": "4321", "pin2": "4321"})
    assert r.status_code == 200 and r.json()["message"].startswith("If this number has an account")  # P117: one answer either way
    assert requests.post(f"{BASE}/account/signin", json={"phone": T.phone(3), "pin": "4321"}).status_code == 200
    subprocess.run(["python3", "-m", "features.accounts.seed_test"], cwd="/app/backend", env=seed_env(), check=True, capture_output=True)
    assert requests.post(f"{BASE}/account/signin", json={"phone": T.phone(3), "pin": T.pin(3)}).status_code == 200
