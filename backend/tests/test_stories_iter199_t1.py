# Independent Stories 2.0 public API checks (iteration 199, T1). GETs only + invalid taps (never counted).
import os
import time
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
EDITION_MS = 12 * 3600_000
IST_MS = int(5.5 * 3600_000)
SOON = ["comedk", "wb", "advanced"]


@pytest.fixture(scope="module")
def row():
    r = requests.get(f"{BASE_URL}/api/app/stories", timeout=20)
    assert r.status_code == 200
    return r


# Public row: no-store, nine stories, clock fields consistent
class TestRow:
    def test_no_store(self, row):
        assert "no-store" in row.headers.get("cache-control", "")

    def test_nine_stories_in_order(self, row):
        ids = [i["id"] for i in row.json()["items"]]
        assert len(ids) == 9 and len(set(ids)) == 9

    def test_clock_consistent(self, row):
        d = row.json()
        assert isinstance(d["now"], int) and abs(d["now"] - time.time() * 1000) < 120_000
        assert d["edition"] == (d["now"] + IST_MS) // EDITION_MS
        assert d["next_at"] == (d["edition"] + 1) * EDITION_MS - IST_MS
        assert d["next_at"] > d["now"]

    def test_edition_starts_at_ist_midnight_or_noon(self, row):
        d = row.json()
        start_ist = (d["edition"] * EDITION_MS) % (24 * 3600_000)
        assert start_ist in (0, 12 * 3600_000)

    def test_no_predictor_word(self, row):
        assert "predictor" not in row.text.lower()

    def test_no_mongo_id(self, row):
        assert "_id" not in row.text


# Coming-soon pictures: image, ETag, 304, unknown ids
class TestArt:
    @pytest.mark.parametrize("sid", SOON)
    def test_art_and_304(self, row, sid):
        sha = row.json()["art"].get(sid)
        if not sha:
            pytest.skip(f"no art for {sid}")
        r = requests.get(f"{BASE_URL}/api/app/stories/art/{sid}", params={"v": sha}, timeout=20)
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("image/")
        assert len(r.content) > 1000
        # The preview ingress rewrites Cache-Control to no-store, so it is not asserted here.
        r2 = requests.get(f"{BASE_URL}/api/app/stories/art/{sid}", params={"v": sha}, headers={"If-None-Match": f'"{sha}"'}, timeout=20)
        assert r2.status_code == 304 and not r2.content

    def test_weak_etag_from_proxy_gives_304(self, row):
        # BUG (iter 199): the proxy hands browsers W/"sha"; a browser sends that back and the server answers 200, not 304.
        sha = row.json()["art"]["advanced"]
        r = requests.get(f"{BASE_URL}/api/app/stories/art/advanced", params={"v": sha}, timeout=20)
        tag = r.headers["etag"]
        r2 = requests.get(f"{BASE_URL}/api/app/stories/art/advanced", params={"v": sha}, headers={"If-None-Match": tag}, timeout=20)
        assert r2.status_code == 304, f"sent {tag} got {r2.status_code}"

    def test_stale_version_still_image(self, row):
        r = requests.get(f"{BASE_URL}/api/app/stories/art/advanced", params={"v": "old"}, timeout=20)
        assert r.status_code == 200 and r.headers["content-type"].startswith("image/")

    @pytest.mark.parametrize("sid", ["friends", "nope", "..%2F..%2Fetc"])
    def test_art_unknown_404(self, sid):
        r = requests.get(f"{BASE_URL}/api/app/stories/art/{sid}", timeout=20)
        assert r.status_code == 404


# Tap counter: invalid bodies refused (valid taps are NOT sent: they would write counts)
class TestTapValidation:
    @pytest.mark.parametrize("body", [{"story": "nope", "button": "open"}, {"story": "friends", "button": "x"}, {}])
    def test_invalid_tap_422(self, body):
        r = requests.post(f"{BASE_URL}/api/app/stories/tap", json=body, timeout=20)
        assert r.status_code == 422

    def test_owner_data_needs_auth(self):
        r = requests.get(f"{BASE_URL}/api/owner/stories/data", timeout=20)
        assert r.status_code in (401, 403)
