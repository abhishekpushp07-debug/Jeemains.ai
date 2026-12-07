# T1 (iteration 192): Stories — public read + owner auth doors. Read-only: never saves the config.
import os
import pytest
import requests


def _base():
    v = os.environ.get("EXPO_PUBLIC_BACKEND_URL") or os.environ.get("EXPO_BACKEND_URL")
    if not v:
        for line in open("/app/frontend/.env"):
            if line.startswith("EXPO_PUBLIC_BACKEND_URL="):
                v = line.split("=", 1)[1].strip().strip('"')
    return v.rstrip("/")


BASE = _base()
IDS = ["friends", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "comedk", "wb", "advanced"]


@pytest.fixture(scope="module")
def stories():
    r = requests.get(f"{BASE}/api/app/stories", timeout=20)
    assert r.status_code == 200
    return r.json()


# Public row
class TestPublicStories:
    def test_shape(self, stories):
        assert isinstance(stories["version"], str) and stories["version"]
        assert isinstance(stories["items"], list)
        for s in stories["items"]:
            assert set(["id", "name", "state"]) <= set(s)
            assert "_id" not in s

    def test_default_order_and_states(self, stories):
        items = stories["items"]
        assert [s["id"] for s in items] == IDS
        assert [s["state"] for s in items] == ["live"] * 6 + ["soon"] * 3

    def test_default_names(self, stories):
        names = [s["name"] for s in stories["items"]]
        assert names == ["Friends", "JEE PYQs", "BITSAT", "Bloodline", "Wing Fire", "Chapter-wise",
                         "COMEDK Mocks", "WB Mocks", "JEE Advanced Mock"]

    def test_version_stable(self, stories):
        r = requests.get(f"{BASE}/api/app/stories", timeout=20)
        assert r.json()["version"] == stories["version"]


# Owner doors (no session)
class TestOwnerDoors:
    def test_owner_page_shows_login(self):
        r = requests.get(f"{BASE}/api/owner/stories", timeout=20)
        assert r.status_code == 200
        assert "text/html" in r.headers.get("content-type", "")
        assert "login" in r.text.lower() or "sign in" in r.text.lower()

    def test_data_get_401(self):
        r = requests.get(f"{BASE}/api/owner/stories/data", timeout=20)
        assert r.status_code == 401

    def test_data_put_401_without_session(self, stories):
        r = requests.put(f"{BASE}/api/owner/stories/data", json={"items": stories["items"]},
                         headers={"X-Owner-Panel": "1"}, timeout=20)
        assert r.status_code in (401, 403)
        assert r.status_code == 401

    def test_data_put_rejected_without_header(self, stories):
        # Valid body, no session, no X-Owner-Panel: must be refused (401/403), never saved
        r = requests.put(f"{BASE}/api/owner/stories/data", json={"items": stories["items"]}, timeout=20)
        assert r.status_code == 403

    def test_public_unchanged_after_rejected_puts(self, stories):
        # The row (version, order, names, states) is unchanged; the clock fields (Stories 2.0) move with time by design.
        r = requests.get(f"{BASE}/api/app/stories", timeout=20)
        row = lambda b: {k: v for k, v in b.items() if k not in ("now", "edition", "next_at")}
        assert row(r.json()) == row(stories)
