# T1 iteration: Phase 102 part 2 regression via the public preview URL
import os
import gzip
import hashlib
import json

import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# health + openapi
def test_health(s):
    r = s.get(f"{BASE_URL}/api/health", timeout=30)
    assert r.status_code == 200


def test_openapi(s):
    r = s.get(f"{BASE_URL}/api/openapi.json", timeout=30)
    assert r.status_code == 200 and "paths" in r.json()


# telemetry stalls off in preview
def test_telemetry_stalls_off(s):
    r = s.get(f"{BASE_URL}/api/telemetry/stalls", timeout=30)
    assert r.status_code == 200
    assert r.json().get("on") is False


# stories rings counted in Mongo
def test_stories_rings(s):
    r = s.get(f"{BASE_URL}/api/stories/rings", timeout=30)
    assert r.status_code == 200
    d = r.json()
    rings = d.get("rings", d) if isinstance(d, dict) else d
    assert isinstance(rings, list) and len(rings) > 0
    print("ring keys", sorted(rings[0].keys()), "n", len(rings))


# match catalog
def test_match_catalog(s):
    r = s.get(f"{BASE_URL}/api/match/v1/catalog", timeout=30)
    assert r.status_code == 200
    assert r.json()


# rank meta
def test_rank_meta(s):
    r = s.get(f"{BASE_URL}/api/rank/meta", timeout=30)
    assert r.status_code == 200
    assert r.json()


# rapid bank stable across calls
def test_rapid_bank_stable(s):
    a = s.get(f"{BASE_URL}/api/rf/bank", params={"exam": "JEE"}, timeout=60)
    b = s.get(f"{BASE_URL}/api/rf/bank", params={"exam": "JEE"}, timeout=60)
    assert a.status_code == 200 and b.status_code == 200
    ha = [p["hash"] for p in a.json()["parts"]]
    assert ha and ha == [p["hash"] for p in b.json()["parts"]]
    part = a.json()["parts"][0]
    subj = part.get("subject") or part.get("key")
    r = s.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": "JEE", "subject": subj}, timeout=60)
    assert r.status_code == 200 and r.headers.get("etag") == f'"{part["hash"]}"'
    r2 = s.get(f"{BASE_URL}/api/rf/bank/part", params={"exam": "JEE", "subject": subj}, headers={"If-None-Match": r.headers["etag"]}, timeout=60)
    assert r2.status_code == 304


# rank x seats meta (adv, wb)
@pytest.mark.parametrize("exam", ["adv", "wb"])
def test_x_seats_meta(s, exam):
    r = s.get(f"{BASE_URL}/api/rank/x/{exam}/meta", timeout=30)
    if r.status_code == 404:
        r = s.get(f"{BASE_URL}/api/x/{exam}/meta", timeout=30)
    assert r.status_code == 200, r.text[:200]
    assert r.json()


# gzip on big JSON once (decoded body is valid JSON, not double gzipped)
def test_gzip_json_once(s):
    r = requests.get(f"{BASE_URL}/api/openapi.json", headers={"Accept-Encoding": "gzip"}, stream=True, timeout=30)
    assert r.headers.get("content-encoding") == "gzip"
    raw = r.raw.read()
    body = gzip.decompress(raw)
    json.loads(body)  # would fail if double-gzipped


# art unknown file 404
def test_art_unknown_404(s):
    r = s.get(f"{BASE_URL}/api/art/v1/ca/400/TEST_nope_zzz.png", timeout=30, allow_redirects=False)
    assert r.status_code == 404
