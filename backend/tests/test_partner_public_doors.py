# Partner feed / student sharing / owner partner panel: public-door checks against the preview (read-only, no DB writes).
# While the feed and sharing are switched off every partner door answers 503; owner routes refuse without the owner cookie.
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE_URL = os.environ.get("EXPO_PUBLIC_BACKEND_URL").rstrip("/") + "/api"
FAKE_KEY = "Bearer " + "a" * 40


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# Feed doors: switched off -> 503 (with or without a key)
@pytest.mark.parametrize("path", ["partner/v1/feed/versions", "partner/v1/feed/rf_cards/changes?since=0",
                                  "partner/v1/feed/assets/file?id=x", "partner/v1/feed/log"])
def test_feed_get_off(s, path):
    for headers in ({}, {"Authorization": FAKE_KEY}):
        r = s.get(f"{BASE_URL}/{path}", headers=headers, timeout=20)
        assert r.status_code == 503, r.text
        assert "switched off" in r.json()["detail"]
        assert "no-store" in r.headers.get("cache-control", "")


def test_feed_applied_off(s):
    r = s.post(f"{BASE_URL}/partner/v1/feed/applied", json={"dataset": "rf_cards", "version": 1}, timeout=20)
    assert r.status_code == 503


# Student sharing door: switched off -> 503 before any key or PIN check
def test_students_verify_off(s):
    r = s.post(f"{BASE_URL}/partner/v1/students/verify", json={"phone": "1000000001", "pin": "0000", "timestamp": 1},
               headers={"Authorization": FAKE_KEY}, timeout=20)
    assert r.status_code == 503
    assert r.json()["detail"] == "Student sharing is switched off."


# Owner partner page: HTML with a strict CSP and no framing
def test_owner_page_headers(s):
    r = s.get(f"{BASE_URL}/owner/partner", timeout=20)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    assert "frame-ancestors 'none'" in r.headers.get("content-security-policy", "")
    assert r.headers.get("x-frame-options") == "DENY"
    assert 'data-testid="partner-page"' in r.text


def test_owner_data_needs_cookie(s):
    r = s.get(f"{BASE_URL}/owner/partner/data", timeout=20)
    assert r.status_code == 401


@pytest.mark.parametrize("path", ["settings", "key", "secret", "send-now", "package", "share", "share/key"])
def test_owner_writes_refused(s, path):
    r = s.post(f"{BASE_URL}/owner/partner/{path}", json={}, timeout=20)
    assert r.status_code == 403
    r = s.post(f"{BASE_URL}/owner/partner/{path}", json={}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 401


def test_owner_link_refused(s):
    r = s.post(f"{BASE_URL}/owner/partner/link", json={"what": "package"}, timeout=20)
    assert r.status_code == 403
    r = s.post(f"{BASE_URL}/owner/partner/link", json={"what": "package"}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 401
