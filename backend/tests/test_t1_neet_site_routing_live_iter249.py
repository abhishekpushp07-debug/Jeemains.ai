# Live routing checks (iteration 249): which website (jeelive / neetlive) a phone's session is relayed to.
# Read-only on NeetLive (no sign-in / sign-up there with real credentials); JEE TEST account 9000004282 only.
import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
JEE_PHONE, JEE_PIN = "9000004282", "4282"
JEE_UID = "39c79881-3614-4042-b283-eab4418c1a35"


def sid():
    return f"TEST-t1-{uuid.uuid4().hex}"


def get_session(s, neet):
    h = {"X-JL-Sid": s}
    if neet:
        h["X-JL-Site"] = "neetlive"
    return requests.get(f"{BASE_URL}/api/jl/auth/session", headers=h, timeout=60)


def sign_in(s, neet):
    h = {"X-JL-Sid": s, "Content-Type": "application/json"}
    if neet:
        h["X-JL-Site"] = "neetlive"
    return requests.post(f"{BASE_URL}/api/jl/auth/phone", json={"phone": JEE_PHONE, "pin": JEE_PIN}, headers=h, timeout=60)


def user_id(r):
    body = r.json()
    inner = body.get("data", body)
    return (inner.get("user") or inner).get("id") if isinstance(inner, dict) else None


# Fresh session asking for NeetLive is relayed to neetlive.ai
def test_fresh_session_neet_goes_to_neetlive():
    r = get_session(sid(), True)
    print(r.status_code, r.headers.get("x-jl-site"), r.text[:200])
    assert r.status_code == 200
    assert r.headers.get("x-jl-site") == "neetlive"


# Fresh session without the header stays on jeelive.ai
def test_fresh_session_default_goes_to_jeelive():
    r = get_session(sid(), False)
    print(r.status_code, r.headers.get("x-jl-site"), r.text[:200])
    assert r.status_code == 200
    assert r.headers.get("x-jl-site") == "jeelive"


# Existing JEE sign-in (no X-JL-Site) is unchanged
def test_jee_login_default():
    s = sid()
    r = sign_in(s, False)
    print(r.status_code, r.headers.get("x-jl-site"), r.text[:300])
    assert r.status_code == 200
    assert r.headers.get("x-jl-site") == "jeelive"
    assert user_id(r) == JEE_UID
    me = get_session(s, False)
    assert me.status_code == 200 and me.headers.get("x-jl-site") == "jeelive"


# JEE credentials from a NEET run: NeetLive 401 -> fallback to jeelive.ai, and the session stays jeelive
def test_jee_login_from_neet_falls_back_and_sticks():
    s = sid()
    r = sign_in(s, True)
    print(r.status_code, r.headers.get("x-jl-site"), r.text[:300])
    assert r.status_code == 200
    assert r.headers.get("x-jl-site") == "jeelive"
    assert user_id(r) == JEE_UID
    assert not str(user_id(r)).startswith("nl-")
    me = get_session(s, True)
    print("session", me.status_code, me.headers.get("x-jl-site"), me.text[:300])
    assert me.status_code == 200
    assert me.headers.get("x-jl-site") == "jeelive"
    assert JEE_UID in me.text
    # a read on the same session (my tests) also stays on jeelive
    t = requests.get(f"{BASE_URL}/api/jl/auth/me", headers={"X-JL-Sid": s, "X-JL-Site": "neetlive"}, timeout=60)
    print("me", t.status_code, t.headers.get("x-jl-site"))
    assert t.headers.get("x-jl-site") == "jeelive"
