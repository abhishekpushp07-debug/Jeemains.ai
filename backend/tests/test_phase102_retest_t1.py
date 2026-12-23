# Phase 102 re-test (T1): telemetry XFF limiting, art negative cache, colleges index ETag/304/gzip, unchanged content.
import gzip
import os
import subprocess
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
LOCAL = "http://localhost:8001"


# --- telemetry ---
def test_telemetry_ok():
    r = requests.post(f"{BASE}/api/telemetry/client-error", json={"screen": "/TEST_t1", "message": "TEST_t1 error", "kind": "error", "session": "TEST_" + uuid.uuid4().hex[:8]}, timeout=20)
    assert r.status_code == 200 and r.json() == {"ok": True}


def test_telemetry_rate_limit_keys_on_xff():
    ip = f"10.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}.7"
    other = f"10.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}.9"
    res = []
    for i in range(62):
        r = requests.post(f"{LOCAL}/api/telemetry/client-error", headers={"X-Forwarded-For": f"{ip}, 1.2.3.4"},
                          json={"message": "TEST_rl", "session": ""}, timeout=10)
        res.append(r.json())
    assert all(x.get("ok") for x in res[:60]), res[:60]
    assert res[60].get("limited") is True and res[61].get("limited") is True
    r = requests.post(f"{LOCAL}/api/telemetry/client-error", headers={"X-Forwarded-For": other}, json={"message": "TEST_rl2"}, timeout=10)
    assert r.json() == {"ok": True}


def test_telemetry_session_cap():
    s = "TEST_" + uuid.uuid4().hex[:10]
    out = [requests.post(f"{LOCAL}/api/telemetry/client-error", headers={"X-Forwarded-For": f"10.99.{i}.1"}, json={"message": "TEST_s", "session": s}, timeout=10).json() for i in range(11)]
    assert all(o.get("ok") for o in out[:10]) and out[10].get("limited") is True


def test_telemetry_validation():
    r = requests.post(f"{BASE}/api/telemetry/client-error", json={"message": "x" * 600}, timeout=20)
    assert r.status_code == 422


def test_telemetry_cli():
    p = subprocess.run(["python", "-m", "features.telemetry", "summary"], cwd="/app/backend", capture_output=True, text=True, timeout=60)
    print(p.stdout[-1500:], p.stderr[-800:])
    assert p.returncode == 0
    assert "TEST_" in p.stdout or "client" in p.stdout.lower()


# --- art ---
def test_art_unknown_404_and_negative_cache():
    f = f"TEST_missing_{uuid.uuid4().hex[:8]}.webp"
    t0 = time.time(); r1 = requests.get(f"{LOCAL}/api/art/v1/ca/384/{f}", timeout=30); d1 = time.time() - t0
    t0 = time.time(); r2 = requests.get(f"{LOCAL}/api/art/v1/ca/384/{f}", timeout=30); d2 = time.time() - t0
    print("first", d1, "second", d2)
    assert r1.status_code == 404 and r2.status_code == 404
    assert d2 < 0.1 and d2 < d1


def test_art_bad_params_404():
    assert requests.get(f"{BASE}/api/art/v1/xx/384/abcdefgh.webp", timeout=20).status_code == 404
    assert requests.get(f"{BASE}/api/art/v1/ca/500/abcdefgh.webp", timeout=20).status_code == 404


# --- colleges index ---
@pytest.fixture(scope="module")
def idx():
    r = requests.get(f"{LOCAL}/api/colleges/index", headers={"Accept-Encoding": "gzip"}, timeout=30)
    assert r.status_code == 200
    return r


def test_index_gzip_single(idx):
    assert idx.headers.get("Content-Encoding") == "gzip"
    raw = requests.get(f"{LOCAL}/api/colleges/index", headers={"Accept-Encoding": "gzip"}, timeout=30, stream=True).raw.read()
    body = gzip.decompress(raw)
    assert body.startswith(b"{")  # single gzip, not double
    plain = requests.get(f"{LOCAL}/api/colleges/index", headers={"Accept-Encoding": "identity"}, timeout=30)
    assert plain.content == body
    j = plain.json()
    assert j["count"] == len(j["colleges"]) and j["count"] > 50


@pytest.mark.parametrize("fmt", ["{t}", "W/{t}", '"zzz", {t}', 'W/"zzz", W/{t}'])
def test_index_304(idx, fmt):
    tag = idx.headers["ETag"]
    r = requests.get(f"{LOCAL}/api/colleges/index", headers={"If-None-Match": fmt.format(t=tag)}, timeout=30)
    assert r.status_code == 304 and r.headers.get("ETag") == tag and r.content == b""


def test_index_mismatch_200(idx):
    r = requests.get(f"{LOCAL}/api/colleges/index", headers={"If-None-Match": '"nope"'}, timeout=30)
    assert r.status_code == 200


def test_index_public_304(idx):
    tag = idx.headers["ETag"]
    r = requests.get(f"{BASE}/api/colleges/index", headers={"If-None-Match": tag}, timeout=30)
    assert r.status_code == 304


def test_college_detail_and_syllabus_gzip():
    j = requests.get(f"{BASE}/api/colleges/index", timeout=30).json()
    cid = j["colleges"][0]["id"]
    r = requests.get(f"{LOCAL}/api/colleges/{cid}", headers={"Accept-Encoding": "gzip"}, timeout=30)
    assert r.status_code == 200 and r.json().get("id", cid) == cid
    print("detail CE", r.headers.get("Content-Encoding"))
    s = requests.get(f"{LOCAL}/api/content/syllabus?exam=JEE", headers={"Accept-Encoding": "gzip"}, timeout=30)
    assert s.status_code == 200 and s.json()
    print("syllabus CE", s.headers.get("Content-Encoding"))


def test_stories_rings():
    r = requests.get(f"{BASE}/api/stories/rings", timeout=30)
    print(r.status_code, r.text[:600])
    assert r.status_code == 200


def test_art_known_file_webp_immutable():
    r = requests.get(f"{LOCAL}/api/art/v1/ca/384/b74c7f3c5f700157_IMG-20261223-WA0312.webp", timeout=60)
    assert r.status_code == 200 and r.headers["content-type"] == "image/webp" and len(r.content) > 1000
    assert "immutable" in r.headers.get("cache-control", "")
