# Iteration 178: Phase 2 notifications (app side) LIVE through the preview server. TEST account B (9000004282) only.
# Registers fake android tokens for that TEST account and turns EVERY one of them off at the end. Deletes nothing.
import os
import random
import re
import string
import uuid
from pathlib import Path

import pytest
import requests

# Opt-in only (it signs in on LIVE jeelive.ai with the TEST account and into the owner panel):
#   RUN_LIVE_PUSH=1 python3 -m pytest tests/test_iter178_push_live.py -n 0 -q -p no:cacheprovider
pytestmark = pytest.mark.skipif(os.environ.get("RUN_LIVE_PUSH") != "1", reason="live notification checks run only with RUN_LIVE_PUSH=1")


def _env(path, key):
    for line in Path(path).read_text().splitlines():
        if line.startswith(key + "="):
            return line.split("=", 1)[1].strip().strip('"')
    return None


BASE_URL = (os.environ.get("EXPO_PUBLIC_BACKEND_URL") or _env("/app/frontend/.env", "EXPO_PUBLIC_BACKEND_URL")).rstrip("/")
PHONE, PIN = "9000004282", "4282"
FAKE_TOKENS = []


def fake_token():
    t = "pushqa-fake-" + "".join(random.choice(string.ascii_letters) for _ in range(40))
    FAKE_TOKENS.append(t)
    return t


@pytest.fixture(scope="module")
def grant():
    sid = "pushqa-" + uuid.uuid4().hex
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/jl/auth/phone", json={"phone": PHONE, "pin": PIN}, headers={"X-JL-Sid": sid}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f"TEST sign-in failed {r.status_code} {r.text[:200]}")
    r = s.post(f"{BASE_URL}/api/rf/access", json={}, headers={"X-JL-Sid": sid}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    body = r.json()
    assert body.get("token") and body.get("user_id")
    g = {"token": body["token"], "uid": body["user_id"], "s": s}
    yield g
    # Teardown: every fake token registered here goes off.
    for t in FAKE_TOKENS:
        rr = requests.post(f"{BASE_URL}/api/rf/push/device/off", json={"token": t},
                           headers={"Authorization": "Bearer " + g["token"]}, timeout=30)
        print("teardown off", t[:18], rr.status_code)


def auth(g):
    return {"Authorization": "Bearer " + g["token"]}


# ---- /api/rf/push/device ----
class TestDevice:
    def test_uid_is_test_account(self, grant):
        assert grant["uid"] == "39c79881-3614-4042-b283-eab4418c1a35"

    def test_register_ok(self, grant):
        r = requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "android", "token": fake_token(), "app": "1.0.0"}, headers=auth(grant), timeout=30)
        assert r.status_code == 200 and r.json() == {"ok": True}, r.text

    def test_register_without_auth_401(self):
        r = requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "android", "token": "pushqa-fake-" + "x" * 40, "app": "1.0.0"}, timeout=30)
        assert r.status_code == 401, r.text

    def test_forged_x_rf_user_ignored(self):
        r = requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "android", "token": "pushqa-fake-" + "y" * 40},
                          headers={"X-RF-User": "39c79881-3614-4042-b283-eab4418c1a35"}, timeout=30)
        assert r.status_code == 401, r.text

    def test_ios_non_hex_400(self, grant):
        r = requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "ios", "token": "pushqa-not-hex-" + "z" * 50}, headers=auth(grant), timeout=30)
        assert r.status_code == 400, r.text

    def test_bad_platform_422(self, grant):
        r = requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "web", "token": "pushqa-fake-" + "w" * 40}, headers=auth(grant), timeout=30)
        assert r.status_code == 422, r.text

    def test_off_ok(self, grant):
        t = fake_token()
        assert requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "android", "token": t}, headers=auth(grant), timeout=30).status_code == 200
        r = requests.post(f"{BASE_URL}/api/rf/push/device/off", json={"token": t}, headers=auth(grant), timeout=30)
        assert r.status_code == 200 and r.json() == {"ok": True}

    def test_off_without_auth_401(self):
        r = requests.post(f"{BASE_URL}/api/rf/push/device/off", json={"token": "pushqa-fake-" + "x" * 40}, timeout=30)
        assert r.status_code == 401


# ---- /api/owner/notify ----
@pytest.fixture(scope="module")
def owner():
    email = os.environ.get("JEELIVE_OWNER_EMAIL") or _env("/app/backend/.env", "JEELIVE_OWNER_EMAIL")
    pw = os.environ.get("JEELIVE_OWNER_PASSWORD") or _env("/app/backend/.env", "JEELIVE_OWNER_PASSWORD")
    if not email or not pw:
        pytest.skip("owner credentials not available")
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/owner/session", json={"email": email, "password": pw}, headers={"X-Owner-Panel": "1"}, timeout=40)
    if r.status_code != 200:
        pytest.skip(f"owner sign-in {r.status_code} {r.text[:200]}")
    yield s
    s.post(f"{BASE_URL}/api/owner/logout", json={}, headers={"X-Owner-Panel": "1"}, timeout=30)


NOTE = {"title": "TEST_ push QA", "body": "TEST_ message from the testing agent", "screen": "series"}


class TestOwnerNotify:
    def test_page_html_csp(self):
        r = requests.get(f"{BASE_URL}/api/owner/notify", timeout=30)
        assert r.status_code == 200 and "text/html" in r.headers["content-type"]
        csp = r.headers.get("content-security-policy", "")
        m = re.search(r"'nonce-([^']+)'", csp)
        assert m and f'nonce="{m.group(1)}"' in r.text
        assert 'data-testid="notify-page"' in r.text

    def test_data_without_cookie_401(self):
        assert requests.get(f"{BASE_URL}/api/owner/notify/data", timeout=30).status_code == 401

    def test_test_without_cookie_refused(self):
        r = requests.post(f"{BASE_URL}/api/owner/notify/test", json={**NOTE, "mobile": PHONE}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code in (401, 403)
        r = requests.post(f"{BASE_URL}/api/owner/notify/send", json={**NOTE, "audience": "all", "confirm": "SEND"}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code in (401, 403)

    def test_write_without_panel_header_403(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/check", json={}, timeout=30)
        assert r.status_code == 403

    def test_data_signed_in(self, owner):
        r = owner.get(f"{BASE_URL}/api/owner/notify/data", timeout=30)
        assert r.status_code == 200, r.text
        b = r.json()
        assert b["keys"] == {"android": False, "ios": False}
        assert {"total", "android", "ios", "by_exam"} <= set(b["phones"])
        assert len(b["screens"]) == 15
        assert isinstance(b["sends"], list)
        assert all("digest" not in x and "_id" not in x for x in b["sends"])

    def test_check_not_set(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/check", json={}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 200
        assert r.json() == {"android": {"state": "not_set"}, "ios": {"state": "not_set"}}

    def test_send_test_firebase_key_missing(self, owner, grant):
        t = fake_token()
        assert requests.post(f"{BASE_URL}/api/rf/push/device", json={"platform": "android", "token": t, "app": "1.0.0"}, headers=auth(grant), timeout=30).status_code == 200
        r = owner.post(f"{BASE_URL}/api/owner/notify/test", json={**NOTE, "mobile": PHONE}, headers={"X-Owner-Panel": "1"}, timeout=60)
        assert r.status_code == 200, r.text
        b = r.json()
        print("test send:", b)
        assert b["phones"] >= 1 and b["ok"] == 0
        assert {"platform": "android", "result": "failed", "reason": "firebase_key_missing"} in b["results"]
        # history row written, number masked
        d = owner.get(f"{BASE_URL}/api/owner/notify/data", timeout=30).json()
        row = next(x for x in d["sends"] if x["id"] == b["id"])
        assert row["audience"] == "number ending 4282" and row["kind"] == "test" and row["failed"] >= 1
        assert PHONE not in str(d)
        # token still on after a failed (not dead) send
        assert d["phones"]["android"] >= 1

    def test_unknown_screen_400(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/test", json={**NOTE, "screen": "nope", "mobile": PHONE}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 400

    def test_unknown_mobile_404(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/test", json={**NOTE, "mobile": "9000000001"}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 404, r.text

    def test_send_all_refused_409(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/send", json={**NOTE, "audience": "all", "confirm": "SEND"}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 409, r.text
        assert "First send this same message as a test" in r.json()["detail"]

    def test_send_without_confirm_400(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/send", json={**NOTE, "audience": "all", "confirm": ""}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 400

    def test_title_too_long_422(self, owner):
        r = owner.post(f"{BASE_URL}/api/owner/notify/test", json={**NOTE, "title": "x" * 66, "mobile": PHONE}, headers={"X-Owner-Panel": "1"}, timeout=30)
        assert r.status_code == 422
