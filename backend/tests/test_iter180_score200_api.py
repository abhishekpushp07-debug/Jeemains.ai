# Score 200 (WingFire / Bloodline) public API checks: student door (rapid bearer), owner page + owner-only data/check.
# READ-ONLY for the QA learner: sign-in + GETs only (and the rapid access exchange). Nothing on the website is written.
import os
import sys
import uuid

import pytest
import requests

BASE_URL = (os.environ.get("EXPO_BACKEND_URL") or os.environ.get("EXPO_PUBLIC_BACKEND_URL") or
            [l.split("=", 1)[1].strip().strip('"') for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]).rstrip("/")
sys.path.insert(0, "/app/tests")
from shine_helpers import PHONE, PIN  # noqa: E402


@pytest.fixture(scope="module")
def bearer():
    sid = str(uuid.uuid4())
    s = requests.Session()
    s.headers.update({"Accept": "application/json", "Content-Type": "application/json", "X-JL-Sid": sid})
    r = s.post(f"{BASE_URL}/api/jl/auth/phone", json={"phone": PHONE, "pin": PIN}, timeout=60)
    if r.status_code != 200:
        pytest.skip(f"QA sign-in failed {r.status_code}")
    a = s.post(f"{BASE_URL}/api/rf/access", data="{}", timeout=60)
    if a.status_code != 200 or not a.json().get("token"):
        pytest.skip(f"rapid access failed {a.status_code} {a.text[:200]}")
    return a.json()["token"]


# Student door: auth
class TestStudentDoorAuth:
    def test_no_bearer_401(self):
        r = requests.get(f"{BASE_URL}/api/score200/wingfire", timeout=30)
        assert r.status_code == 401

    def test_bad_bearer_401(self):
        r = requests.get(f"{BASE_URL}/api/score200/bloodline", headers={"Authorization": "Bearer nope"}, timeout=30)
        assert r.status_code == 401

    def test_bad_track_422(self):
        r = requests.get(f"{BASE_URL}/api/score200/xyz", headers={"Authorization": "Bearer nope"}, timeout=30)
        assert r.status_code == 422


# Student door: signed-in QA learner, website has no door -> all soon
@pytest.mark.parametrize("track", ["wingfire", "bloodline"])
def test_track_all_soon(bearer, track):
    r = requests.get(f"{BASE_URL}/api/score200/{track}", headers={"Authorization": f"Bearer {bearer}"}, timeout=60)
    assert r.status_code == 200, r.text[:300]
    assert "no-store" in r.headers.get("cache-control", "")
    d = r.json()
    assert d["ready"] is False
    assert d["fresh_open"] is False and d["fresh"] == []
    assert [m["n"] for m in d["mocks"]] == list(range(1, 25))
    assert all(m == {"n": m["n"], "state": "soon"} for m in d["mocks"])


# Owner page
class TestOwner:
    def test_page_html(self):
        r = requests.get(f"{BASE_URL}/api/owner/score200", timeout=30)
        assert r.status_code == 200
        assert "text/html" in r.headers.get("content-type", "")
        assert 'data-testid="s200-page"' in r.text and "__NONCE__" not in r.text
        assert "nonce-" in r.headers.get("content-security-policy", "")
        assert r.headers.get("x-frame-options") == "DENY"

    def test_data_401(self):
        r = requests.get(f"{BASE_URL}/api/owner/score200/data", timeout=30)
        assert r.status_code == 401

    def test_check_401(self):
        r = requests.post(f"{BASE_URL}/api/owner/score200/check", json={"track": "wingfire", "ids": ["WF-01-01"]},
                          headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code in (401, 422)
        if r.status_code == 422:
            pytest.fail("validation ran before owner auth (422 instead of 401)")
