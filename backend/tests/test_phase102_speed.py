# Phase 102 (S1 speed/stability): art derivatives, telemetry, colleges/syllabus caching + pregzip, gangwar league
import gzip
import os
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
LOCAL = "http://localhost:8001"
ART = "/api/art/v1/ca/1024/b74c7f3c5f700157_IMG-20261223-WA0312.webp"


def raw_get(url, headers=None):
    """GET without auto-decompress so we can count gzip layers."""
    r = requests.get(url, headers=headers or {}, stream=True, timeout=60)
    body = r.raw.read(decode_content=False)
    return r, body


# --- Art derivatives
class TestArt:
    def test_art_ok(self):
        r = requests.get(BASE + ART, timeout=60)
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("image/webp")
        assert r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP"
        assert 5_000 < len(r.content) < 120_000, len(r.content)

    def test_art_widths(self):
        for w in (0, 384):
            r = requests.get(f"{BASE}/api/art/v1/ca/{w}/b74c7f3c5f700157_IMG-20261223-WA0312.webp", timeout=60)
            assert r.status_code == 200 and r.content[8:12] == b"WEBP"

    def test_art_pi_host(self):
        r = requests.get(f"{BASE}/api/art/v1/pi/0/34295d754bdd06735f135b6428ec687c717a777534d6c26f2c1fee0ccb205f81.jpeg", timeout=60)
        assert r.status_code == 200 and r.content[8:12] == b"WEBP"

    def test_art_local_cache_header(self):
        r = requests.get(LOCAL + ART, timeout=60)
        assert r.status_code == 200
        assert r.headers.get("cache-control") == "public, max-age=31536000, immutable"

    @pytest.mark.parametrize("path", [
        "/api/art/v1/xx/1024/b74c7f3c5f700157_IMG-20261223-WA0312.webp",
        "/api/art/v1/ca/512/b74c7f3c5f700157_IMG-20261223-WA0312.webp",
        "/api/art/v1/ca/1024/..%2F..%2Fetc%2Fpasswd.webp",
        "/api/art/v1/ca/1024/../b74c7f3c5f700157_IMG-20261223-WA0312.webp",
        "/api/art/v1/ca/1024/TEST_doesnotexist_12345.webp",
    ])
    def test_art_bad(self, path):
        r = requests.get(BASE + path, timeout=60)
        assert r.status_code == 404, (path, r.status_code)


# --- Telemetry
class TestTelemetry:
    def test_client_error_and_cap(self):
        sess = "pytest-" + uuid.uuid4().hex[:10]
        res = []
        for i in range(11):
            r = requests.post(f"{BASE}/api/telemetry/client-error", json={
                "screen": "/pytest", "message": f"pytest-msg {i}", "stack": "pytest-stack", "kind": "error",
                "app_version": "pytest", "device": "pytest web", "session": sess}, timeout=30)
            assert r.status_code == 200
            res.append(r.json())
        assert all(x == {"ok": True} for x in res[:10]), res
        assert res[10] == {"ok": False, "limited": True}

    def test_client_error_validation(self):
        r = requests.post(f"{BASE}/api/telemetry/client-error", json={"message": "x" * 600, "session": "pytest-v"}, timeout=30)
        assert r.status_code == 422

    def test_loop(self):
        r = requests.get(f"{BASE}/api/telemetry/loop", timeout=30)
        assert r.status_code == 200
        d = r.json()
        assert set(d) >= {"n", "max_ms", "p99_ms", "p50_ms", "since_s"}
        assert isinstance(d["n"], int)


# --- Colleges index / page
class TestColleges:
    @pytest.mark.parametrize("q", ["", "?stream=medical"])
    def test_index(self, q):
        r = requests.get(f"{BASE}/api/colleges/index{q}", timeout=60)
        assert r.status_code == 200
        d = r.json()
        assert set(d) >= {"v", "count", "colleges"}
        assert d["count"] == len(d["colleges"])
        if not q:
            assert 380 <= d["count"] <= 470, d["count"]

    def test_index_single_gzip_and_304(self):
        r, body = raw_get(f"{BASE}/api/colleges/index", {"Accept-Encoding": "gzip"})
        assert r.status_code == 200
        assert r.headers.get("content-encoding") == "gzip"
        once = gzip.decompress(body)
        assert once[:1] == b"{", once[:20]
        tag = r.headers["etag"]
        r2 = requests.get(f"{BASE}/api/colleges/index", headers={"If-None-Match": tag}, timeout=60)
        assert r2.status_code == 304

    def test_index_local_single_gzip(self):
        r, body = raw_get(f"{LOCAL}/api/colleges/index?stream=medical", {"Accept-Encoding": "gzip"})
        assert r.headers.get("content-encoding") == "gzip"
        assert gzip.decompress(body)[:1] == b"{"

    def test_college_page(self):
        r = requests.get(f"{BASE}/api/colleges/iit-bhu-varanasi", timeout=60)
        assert r.status_code == 200
        d = r.json()
        assert isinstance(d, dict) and len(d) > 3
        r2 = requests.get(f"{BASE}/api/colleges/iit-bhu-varanasi", timeout=60)
        assert r2.json() == d


# --- Syllabus
class TestSyllabus:
    @pytest.mark.parametrize("exam", ["JEE", "NEET"])
    def test_syllabus(self, exam):
        r, body = raw_get(f"{BASE}/api/content/syllabus?exam={exam}", {"Accept-Encoding": "gzip"})
        assert r.status_code == 200
        if r.headers.get("content-encoding") == "gzip":
            body = gzip.decompress(body)
        assert body[:1] == b"{"
        tag = r.headers["etag"]
        r2 = requests.get(f"{BASE}/api/content/syllabus?exam={exam}", headers={"If-None-Match": tag}, timeout=60)
        assert r2.status_code == 304

    def test_syllabus_bad(self):
        assert requests.get(f"{BASE}/api/content/syllabus?exam=XYZ", timeout=30).status_code == 400


# --- League + openapi
def test_gangwar_league():
    r = requests.get(f"{BASE}/api/rf/league/gangwar", headers={"X-Guest-Id": "pytest-gw"}, timeout=60)
    assert r.status_code == 200
    assert isinstance(r.json(), (dict, list))


def test_openapi():
    r = requests.get(f"{BASE}/api/openapi.json", timeout=60)
    assert r.status_code == 200 and "paths" in r.json()
