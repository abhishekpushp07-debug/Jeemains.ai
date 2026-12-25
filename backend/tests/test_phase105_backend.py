# Phase 105 (S2): startup changes (route warm, logs off the loop), first-screen endpoints, portal flags memo (read-only)
import os
import time
import subprocess

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/mobile/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
H = {"X-Guest-Id": "e1test-p105-t1"}

FIRST_SCREEN = [
    "/api/app/home", "/api/colleges/index", "/api/content/syllabus?exam=JEE", "/api/stories/rings?exam=JEE",
    "/api/rank/meta", "/api/rf/catalog?exam=JEE", "/api/match/v1/catalog", "/api/health",
]


def _get(path, **kw):
    for _ in range(3):
        r = requests.get(f"{BASE_URL}{path}", headers=H, timeout=30, **kw)
        if r.status_code != 429:
            return r
        time.sleep(2)
    return r


# OpenAPI served on public URL
def test_openapi():
    r = _get("/api/openapi.json")
    assert r.status_code == 200
    d = r.json()
    assert d["info"]["title"] == "Wit Cards API"
    assert len(d["paths"]) > 50


# first-screen endpoints respond 200 with JSON bodies
@pytest.mark.parametrize("path", FIRST_SCREEN)
def test_first_screen(path):
    r = _get(path)
    assert r.status_code == 200, r.text[:200]
    assert r.json() is not None


# portal flags: JEE on, NEET off, stable across repeated reads (memo)
def test_portal_flags():
    for _ in range(3):
        r = _get("/api/match/v1/catalog")
        assert r.status_code == 200
        assert r.json()["features"]["portal"] == {"JEE": True, "NEET": False}


# the warm 404 path: unknown route returns 404 JSON
def test_unknown_route_404():
    r = _get("/api/__warm_routes__")
    assert r.status_code == 404


# access log lines still written to supervisor out log through the QueueListener
def test_access_log_written():
    marker = f"/api/health?p105probe={int(time.time())}"
    assert _get(marker).status_code == 200
    time.sleep(1.5)
    out = subprocess.run(["tail", "-n", "400", "/var/log/supervisor/backend.out.log"], capture_output=True, text=True).stdout
    assert "p105probe" in out
