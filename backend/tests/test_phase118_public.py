"""P118 review (public preview URL): PIN-reset mitigations, health/deep errors_15m, counts cache, indexes, no enumeration."""
import os
import random

import pymongo
import pytest
import requests
from dotenv import dotenv_values, load_dotenv

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]


def H(t):
    return {"Authorization": f"Bearer {t}"}


@pytest.fixture(scope="module")
def acct():
    # throwaway 6000003xxx account, marked is_test (never deleted by prefix); the old 60000002xx pool of 90 was used up
    for _ in range(20):
        phone = "6000003" + str(random.randint(100, 999))
        if not M.accounts.find_one({"phone": phone, "deleted_at": None}):
            break
    r = requests.post(f"{BASE}/account/create", json={"name": "TEST Reset", "phone": phone, "pin": "4826", "pin2": "4826"})
    if r.status_code == 429:
        pytest.skip("create limit for this network")
    assert r.status_code == 201, r.text
    M.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    return {"phone": phone, "old": r.json()["token"]}


# PIN reset mitigations REQ-11808
class TestPinReset:
    def test_flow(self, acct):
        # P124 (root): forgot-pin is capped at 10 a network a day; in the full run other tests' resets from the same pod IP used
        # the cap up (429 here only). This test now resets from its own test network (X-Real-IP is read on local calls only) and starts its number clean (test-only).
        net = {"X-Real-IP": f"10.124.{random.randint(0, 255)}.{random.randint(1, 254)}"}
        M.auth_limits.delete_one({"key": f"reset:{acct['phone']}"})
        old = H(acct["old"])
        me = requests.get(f"{BASE}/me", headers=old)
        assert me.status_code == 200 and me.json()["pin_reset_notice"] is False
        f = requests.post("http://localhost:8001/api/account/forgot-pin", headers=net, json={"phone": acct["phone"], "pin": "1593", "pin2": "1593"})
        assert f.status_code == 200, f.text
        known = f.json()
        u = requests.post("http://localhost:8001/api/account/forgot-pin", headers=net, json={"phone": "6000000299" if acct["phone"] != "6000000299" else "6000000298", "pin": "1593", "pin2": "1593"})
        if not M.accounts.find_one({"phone": "6000000299", "deleted_at": None}):
            assert u.status_code == 200 and u.json() == known, (u.status_code, u.text, known)
        me = requests.get(f"{BASE}/me", headers=old)
        assert me.status_code == 200 and me.json()["pin_reset_notice"] is True
        s = requests.post(f"{BASE}/account/signin", json={"phone": acct["phone"], "pin": "1593"})
        assert s.status_code == 200, s.text
        new = H(s.json()["token"])
        assert requests.get(f"{BASE}/me", headers=new).json()["pin_reset_notice"] is False
        # newer device: no current_pin -> 401
        r = requests.post(f"{BASE}/account/change-pin", headers=new, json={"pin": "7777", "pin2": "7777"})
        assert r.status_code == 401, r.text
        # delete paused
        d = requests.post(f"{BASE}/account/delete", headers=new, json={"pin": "1593", "confirm": "DELETE"})
        assert d.status_code == 403 and "paused until" in d.json()["detail"], d.text
        d = requests.post(f"{BASE}/account/delete", headers=old, json={"pin": "1593", "confirm": "DELETE"})
        assert d.status_code == 403
        acc = M.accounts.find_one({"phone": acct["phone"], "deleted_at": None})
        assert acc["rewards_hold_until"] and acc["delete_blocked_until"]
        days = (acc["delete_blocked_until"] - acc["pin_reset_at"]).total_seconds() / 86400
        hrs = (acc["rewards_hold_until"] - acc["pin_reset_at"]).total_seconds() / 3600
        assert round(days) == 7 and round(hrs) == 24
        # old device: no current_pin works
        c = requests.post(f"{BASE}/account/change-pin", headers=old, json={"pin": "2468", "pin2": "2468"})
        assert c.status_code == 200, c.text
        assert requests.get(f"{BASE}/me", headers=new).status_code == 401
        assert requests.get(f"{BASE}/me", headers=old).json()["pin_reset_notice"] is False
        # after ack, old device needs the current PIN again
        r = requests.post(f"{BASE}/account/change-pin", headers=old, json={"pin": "3579", "pin2": "3579"})
        assert r.status_code == 401
        r = requests.post(f"{BASE}/account/change-pin", headers=old, json={"current_pin": "2468", "pin": "3579", "pin2": "3579"})
        assert r.status_code == 200


# health/deep errors_15m REQ-11805
def test_health_deep_errors_15m():
    r = requests.get(f"{BASE}/health/deep")
    assert r.status_code == 200, r.text
    e = r.json().get("errors_15m")
    assert e is not None, r.json().keys()
    print(e)


# counts: same numbers, cache, 400 on bad exam
@pytest.mark.parametrize("exam", ["JEE", "NEET"])
def test_counts(exam):
    a = requests.get(f"{BASE}/witcards/counts?exam={exam}")
    assert a.status_code == 200, a.text
    b = requests.get(f"{BASE}/witcards/counts?exam={exam}")
    assert a.json() == b.json()
    print(exam, str(a.json())[:300])


def test_counts_bad_exam():
    assert requests.get(f"{BASE}/witcards/counts?exam=XYZ").status_code == 400


# indexes REQ-11802
def test_indexes():
    seen = [list(v["key"]) for v in M.match_v2_seen.index_information().values()]
    best = [list(v["key"]) for v in M.match_v2_best.index_information().values()]
    assert [("player_id", 1), ("chapter_key", 1), ("set_id", 1)] in [[tuple(x) for x in k] for k in seen] or \
        [("player_id", 1), ("chapter_key", 1), ("set_id", 1)] in seen
    assert [("player_id", 1), ("chapter_key", 1)] in [[tuple(x) for x in k] for k in best] or [("player_id", 1), ("chapter_key", 1)] in best


# overload response headers via edge: health exempt
def test_health_exempt_fast():
    assert requests.get(f"{BASE}/health").status_code == 200
