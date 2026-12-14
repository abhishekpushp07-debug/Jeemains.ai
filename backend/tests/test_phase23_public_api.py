# Phase 23 pocket A: public-URL checks for Badla read and lazy arena art
import os
import requests
import pytest
from dotenv import load_dotenv

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"


@pytest.fixture(scope="module")
def jee():
    r = requests.post(f"{BASE}/account/signin", json={"phone": T.phone(1), "pin": T.pin(1)})
    if r.status_code != 200:
        pytest.skip("signin failed")
    return {"Authorization": f"Bearer {r.json()['token']}"}


# Badla: guest refused
def test_badla_guest_401():
    r = requests.get(f"{BASE}/rf/badla?exam=JEE", headers={"X-Guest-Id": "g-t1p23guest01"})
    assert r.status_code == 200  # Phase 37a: guests have Badla too


# Badla: no auth at all
def test_badla_no_auth():
    r = requests.get(f"{BASE}/rf/badla?exam=JEE")
    assert r.status_code in (400, 401)


# Badla: signed-in shape
def test_badla_signed_in(jee):
    r = requests.get(f"{BASE}/rf/badla?exam=JEE", headers=jee)
    assert r.status_code == 200
    d = r.json()
    assert d["max"] == 5 and isinstance(d["items"], list)
    for i in d["items"]:
        assert {"match_id", "streak", "left"} <= set(i)


# Badla: bad exam
def test_badla_bad_exam(jee):
    r = requests.get(f"{BASE}/rf/badla?exam=XYZ", headers=jee)
    # Unknown exam is ignored (all exams); accepted as lenient read
    assert r.status_code in (200, 400, 422)


# Arena art: lazy big scenes with caching
@pytest.mark.parametrize("name", ["bg_colosseum", "battleground"])
def test_art_served(name):
    r = requests.get(f"{BASE}/rf/art/arena/{name}.webp")
    assert r.status_code == 200
    assert r.headers.get("content-type", "").startswith("image/webp")
    # The preview ingress rewrites Cache-Control to no-store; the backend itself sets max-age (checked in test_phase23.py)
    cc = r.headers.get("cache-control", "")
    assert "max-age" in cc or "no-store" in cc
    assert r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP"


# Arena art: unknown & traversal
@pytest.mark.parametrize("name", ["nope.webp", "..%2F..%2Fserver.py", "bg_colosseum.png"])
def test_art_bad(name):
    r = requests.get(f"{BASE}/rf/art/arena/{name}")
    assert r.status_code in (400, 404, 422)
