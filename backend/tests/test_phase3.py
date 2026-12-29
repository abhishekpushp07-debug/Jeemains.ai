import uuid
"""Phase 3 checks (JRN-77..JRN-91 server side). Run: cd /app/backend && python -m pytest tests/test_phase3.py -q
Uses only TEST numbers (60000001xx fixed, 600002xxxx throwaway); resets them by update, never deletes."""
import asyncio
import random
import re
import statistics
import subprocess
import time

import httpx
import pytest
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL

from features.accounts.test_accounts import T, seed_env  # TEST phones/PINs: untracked file, never in code
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from phones import free_phone  # noqa: E402
API = "http://localhost:8001/api"
db = MongoClient(MONGO_URL)[DB_NAME]
T1, T2, T3 = (T.phone(1), T.pin(1), T.code(1)), (T.phone(2), T.pin(2), T.code(2)), (T.phone(3), T.pin(3), T.code(3))
SECRETS: set[str] = {T.pin(1), T.pin(2), T.pin(3), "TSTA2345", "TSTB3456", "TSTC4567"}


def seed():
    subprocess.run(["python3", "-m", "features.accounts.seed_test"], cwd="/app/backend", env=seed_env(), check=True, capture_output=True)


@pytest.fixture(autouse=True)
def fresh():
    seed()
    yield
    db.accounts.update_many({"phone": {"$regex": "^(60000002|600002)"}}, {"$set": {"is_test": True}})
    seed()


def post(path, body=None, token=None):
    return httpx.post(API + path, json=body, headers={"Authorization": f"Bearer {token}"} if token else {}, timeout=20)


def sign_in(phone, pin, **kw):
    return post("/account/signin", {"phone": phone, "pin": pin, **kw})


def throwaway():
    # Phase 34d: a free number in the wide 6001xxxxxx range (the 600002xxxx range filled up), marked is_test at exit
    return free_phone()


def test_create_and_messages():  # JRN-77, 78, 79
    phone = throwaway()
    db.accounts.update_many({"phone": phone}, {"$set": {"deleted_at": 1}, "$unset": {"phone": ""}})
    assert post("/account/create", {"name": "Test Student", "phone": "12345", "pin": "5172", "pin2": "5172"}).json()["detail"] == "Enter a valid 10-digit mobile number"
    assert post("/account/create", {"name": "Test Student", "phone": "5123456789", "pin": "5172", "pin2": "5172"}).json()["detail"] == "Enter a valid 10-digit mobile number"
    assert post("/account/create", {"name": "Test Student", "phone": phone, "pin": "5172", "pin2": "4827"}).json()["detail"] == "PINs don't match"
    assert post("/account/create", {"name": "Test Student", "phone": phone, "pin": "12", "pin2": "12"}).json()["detail"] == "PIN must be 4 digits"
    r = post("/account/create", {"name": "Test Student", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "NEET", "guest_id": f"g-test-{phone}-{time.time()}"})
    assert r.status_code == 201
    body = r.json()
    assert body.get("recovery_code") is None and body["account"]["name"] == "Test Student"  # Revision 2: no code
    assert body["account"]["phone_masked"] == f"{phone[:2]}•••••{phone[-3:]}" and body["account"]["exam"] == "NEET"
    dup = post("/account/create", {"name": "Test Student", "phone": phone, "pin": "5172", "pin2": "5172"})
    assert dup.status_code == 409 and dup.json()["detail"] == "This number already has an account. Sign in instead."


def test_wrong_pin_and_unknown_same_words():  # JRN-81
    assert sign_in(T1[0], "0000").json()["detail"] == "Wrong mobile number or PIN"
    assert sign_in("6999999999", T.pin(1)).json()["detail"] == "Wrong mobile number or PIN"


def test_lock_after_5_and_parallel_burst():  # JRN-82, Q-24
    for _ in range(4):
        assert sign_in(T1[0], "0000").status_code == 401
    fifth = sign_in(T1[0], "0000")  # the 5th wrong try already shows the lock
    assert fifth.status_code == 429 and fifth.json()["detail"] == "Please wait 15 min before trying again — or use Forgot PIN."
    r = sign_in(T1[0], T1[1])
    assert r.status_code == 429 and r.json()["detail"] == "Please wait 15 min before trying again — or use Forgot PIN."

    async def burst():
        async with httpx.AsyncClient(timeout=30) as c:
            return await asyncio.gather(*[c.post(API + "/account/signin", json={"phone": T2[0], "pin": "0000"}) for _ in range(20)])
    codes = [r.status_code for r in asyncio.run(burst())]
    assert codes.count(401) <= 4 and codes.count(401) + codes.count(429) == 20
    assert db.auth_limits.find_one({"key": f"pin:{T2[0]}"})["count"] <= 5


def test_forgot_pin_simple():  # Revision 2: JRN-111..113
    other = sign_in(T1[0], T1[1]).json()["token"]
    # P124 (root): resets are capped per network (10/day) and per number (3/day); every run reset T1 from 127.0.0.1, so a few
    # runs a day hit the cap (full-run-only 429). Own test network + a clean T1 reset count (test data only).
    net = {"X-Real-IP": f"10.103.{uuid.uuid4().int % 256}.{uuid.uuid4().int % 254 + 1}"}
    db.auth_limits.delete_one({"key": f"reset:{T1[0]}"})
    r = httpx.post(API + "/account/forgot-pin", json={"phone": T1[0], "pin": "9753", "pin2": "9753"}, headers=net, timeout=20)
    SECRETS.add("9753")
    assert r.status_code == 200 and r.json()["message"].startswith("If this number has an account")  # P117: one answer either way
    assert sign_in(T1[0], T1[1]).status_code == 401 and sign_in(T1[0], "9753").status_code == 200
    me = httpx.get(API + "/me", headers={"Authorization": f"Bearer {other}"})  # P118 REQ-11808: stays signed in, told
    assert me.status_code == 200 and me.json()["pin_reset_notice"] is True
    ghost = "69" + str(uuid.uuid4().int)[:8]  # P116 triage (env): a fixed fake number spent its 3-a-day reset budget across runs
    r = httpx.post(API + "/account/forgot-pin", json={"phone": ghost, "pin": "1111", "pin2": "1111"}, headers=net, timeout=20)
    assert r.status_code == 200 and r.json()["message"].startswith("If this number has an account")  # P117 REQ-11701: no account-exists leak
    assert post("/account/forgot-pin", {"phone": T1[0], "pin": "1111", "pin2": "1112"}).json()["detail"] == "PINs don't match"


def test_change_pin():  # JRN-85; new recovery code is switched off (JRN-114)
    a = sign_in(T2[0], T2[1]).json()["token"]
    b = sign_in(T2[0], T2[1]).json()["token"]
    assert post("/account/change-pin", {"current_pin": "0000", "pin": "8642", "pin2": "8642"}, a).json()["detail"] == "Current PIN is wrong"
    r = post("/account/change-pin", {"current_pin": T2[1], "pin": "8642", "pin2": "8642"}, a)
    SECRETS.add("8642")
    assert r.json()["message"] == "PIN changed"
    assert httpx.get(API + "/me", headers={"Authorization": f"Bearer {b}"}).status_code == 401
    assert httpx.get(API + "/me", headers={"Authorization": f"Bearer {a}"}).status_code == 200
    assert sign_in(T2[0], T2[1]).status_code == 401 and sign_in(T2[0], "8642").status_code == 200
    assert post("/account/recovery-code", {"pin": "8642"}, a).status_code == 404


def test_ip_from_ingress_hop_only():  # REQ-203: a spoofed left-most X-Forwarded-For does not move the IP bucket
    from starlette.requests import Request

    from features.accounts.router import client_ip
    # P116 triage (stale): since Phase 71 the right-most hop is the load balancer and private/edge hops are skipped
    req = Request({"type": "http", "headers": [(b"x-forwarded-for", b"1.2.3.4, 34.16.56.64, 10.0.0.9")], "client": ("10.0.0.1", 1)})
    assert client_ip(req) == "34.16.56.64"


def test_delete_then_reuse_number():  # JRN-87
    tok = sign_in(T3[0], T3[1]).json()["token"]
    assert post("/account/delete", {"pin": T3[1], "confirm": "nope"}, tok).status_code == 400
    r = post("/account/delete", {"pin": T3[1], "confirm": "DELETE"}, tok)
    assert r.json()["message"] == "Your account is deleted"
    gone = db.accounts.find_one({"test_key": "test-3"})
    assert not any(k in gone for k in ("name", "phone", "pin_hash", "code_hash")) and gone["deleted_at"]
    assert httpx.get(API + "/me", headers={"Authorization": f"Bearer {tok}"}).status_code == 401
    assert sign_in(T3[0], T3[1]).status_code == 401
    assert post("/account/create", {"name": "Test Again", "phone": T3[0], "pin": "5172", "pin2": "5172"}).status_code == 201


def test_merge_once_and_exam():  # JRN-88, Q-26
    gid = f"g-test-merge-{time.time()}"
    tok = sign_in(T3[0], T3[1], guest_id=gid, exam="NEET").json()["token"]
    acc = db.accounts.find_one({"test_key": "test-3"})
    assert acc["exam"] == "NEET"
    for _ in range(3):
        r = post("/account/merge", {"guest_id": gid, "exam": "JEE"}, tok).json()
        assert r["merged"] is False
    assert db.guest_merges.count_documents({"guest_id": gid}) == 1
    assert db.accounts.find_one({"test_key": "test-3"})["exam"] == "NEET"
    r = sign_in(T3[0], T3[1], guest_id=f"{gid}-b", exam="JEE").json()
    assert r["account"]["exam"] == "NEET"  # a saved exam wins
    assert httpx.put(API + "/me/exam", json={"exam": "JEE"}, headers={"Authorization": f"Bearer {tok}"}).json()["exam"] == "JEE"


def test_signout_and_dead_session():  # JRN-80, 89
    tok = sign_in(T1[0], T1[1]).json()["token"]
    me = httpx.get(API + "/me", headers={"Authorization": f"Bearer {tok}"}).json()
    assert me["name"] == "Test Asha" and me["phone_masked"] == "60•••••101"
    post("/account/signout", None, tok)
    assert httpx.get(API + "/me", headers={"Authorization": f"Bearer {tok}"}).status_code == 401
    assert httpx.get(API + "/me", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_no_plain_secrets_anywhere():  # JRN-91, Q-25
    dump = " ".join(str(d) for col in ("accounts", "sessions", "auth_limits", "guest_merges", "guests") for d in db[col].find())
    logs = "".join(open(f).read() for f in ("/var/log/supervisor/backend.err.log", "/var/log/supervisor/backend.out.log"))
    answers = " ".join([httpx.get(API + "/me", headers={"Authorization": f"Bearer {sign_in(T1[0], T1[1]).json()['token']}"}).text, sign_in(T1[0], T1[1]).text])
    for s in SECRETS:
        pat = re.compile(rf"(?<![0-9A-Za-z-]){re.escape(s)}(?![0-9A-Za-z-])")  # a PIN inside an id (uuid-like, with dashes) is not a leak
        assert not pat.search(dump), s
        assert not pat.search(logs), s
        assert not pat.search(answers), s
    assert all(d["pin_hash"].startswith("$2b$") for d in db.accounts.find({"pin_hash": {"$exists": True}}))


def test_speed():  # Q-27 (sign in includes one bcrypt check of ~cost 10)
    s, m = [], []
    tok = sign_in(T1[0], T1[1]).json()["token"]
    with httpx.Client(timeout=20) as c:
        for _ in range(30):
            t = time.perf_counter(); c.post(API + "/account/signin", json={"phone": T1[0], "pin": T1[1]}); s.append((time.perf_counter() - t) * 1000)
            t = time.perf_counter(); c.get(API + "/me", headers={"Authorization": f"Bearer {tok}"}); m.append((time.perf_counter() - t) * 1000)
    s.sort(); m.sort()
    print(f"\nsign in p50 {statistics.median(s):.0f} p95 {s[28]:.0f} ms; me p50 {statistics.median(m):.0f} p95 {m[28]:.0f} ms")
    assert s[28] < 600 and m[28] < 300
