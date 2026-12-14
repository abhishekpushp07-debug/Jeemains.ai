"""Phase 1 public-URL API tests (read-only; never writes/deletes Mongo)."""
import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# Health
def test_health(s):
    r = s.get(f"{BASE_URL}/api/health", timeout=15)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/json")
    b = r.json()
    assert b["status"] == "ok" and b["app"] == "Wit Cards"


# OpenAPI
def test_openapi(s):
    r = s.get(f"{BASE_URL}/api/openapi.json", timeout=15)
    assert r.status_code == 200
    assert "/api/app/home" in r.json()["paths"]


# Home config
def test_home(s):
    r = s.get(f"{BASE_URL}/api/app/home", timeout=15)
    assert r.status_code == 200
    b = r.json()
    # Phase 2: one ring per subject and class (REQ-136/137) replaced the four Phase 1 rings
    jee = b["stories"]["by_exam"]["JEE"]
    assert [i["id"] for i in jee] == ["jee-physics-11", "jee-physics-12", "jee-chemistry-11", "jee-chemistry-12", "jee-maths-11", "jee-maths-12"]
    assert all(i["state"] == "soon" for v in b["stories"]["by_exam"].values() for i in v)
    assert "_id" not in r.text
    assert ("jee" + "live") not in r.text.lower()


# Write methods are not exposed
def test_home_post_not_allowed(s):
    r = s.post(f"{BASE_URL}/api/app/home", json={}, timeout=15)
    assert r.status_code == 405


def test_unknown_api_404(s):
    r = s.get(f"{BASE_URL}/api/does-not-exist", timeout=15)
    assert r.status_code == 404
