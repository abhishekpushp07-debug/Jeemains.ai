# Phase 44 (engineering 1-25 import, preview): read-only public API checks
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/mobile/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')

BATCH = ["iit-delhi", "iit-madras", "iit-kharagpur", "nit-surathkal",
         "s-r-m-institute-of-science-and-technology-chennai", "siksha-o-anusandhan-bhubaneswar",
         "anna-university-chennai", "amrita-vishwa-vidyapeetham-coimbatore"]
PILOTS = ["iit-bombay", "nit-trichy", "vellore-institute-of-technology-vellore"]


@pytest.fixture(scope="module")
def s():
    return requests.Session()


@pytest.fixture(scope="module")
def eng_index(s):
    r = s.get(f"{BASE_URL}/api/colleges/index", params={"stream": "engineering"}, timeout=60)
    assert r.status_code == 200
    return r.json()


# Index: 424 engineering rows (Phase 45: + 13; Phase 46: + 8; Phase 47: + 14)
def test_index_engineering_count(eng_index):
    rows = eng_index["colleges"]
    assert len(rows) == 424, len(rows)
    assert eng_index["count"] == 424


# Index: batch ids present, Jamia (held) absent from NIRF 1-25 import
def test_index_has_batch_ids(eng_index):
    ids = {r["id"] for r in eng_index["colleges"]}
    for cid in BATCH + PILOTS:
        assert cid in ids, cid


# Health: preview mode
def test_health_preview(s):
    r = s.get(f"{BASE_URL}/api/health/colleges", timeout=30)
    assert r.status_code == 200
    assert r.json().get("mode") == "preview", r.json()


def test_openapi(s):
    r = s.get(f"{BASE_URL}/api/openapi.json", timeout=30)
    assert r.status_code == 200
    assert "paths" in r.json()


# Test fixture college still served in preview
def test_test_engineering_preview(s):
    r = s.get(f"{BASE_URL}/api/colleges/test-engineering", timeout=30)
    assert r.status_code == 200
    assert r.json().get("id", "test-engineering") == "test-engineering"


# Batch + pilot pages and covers open
@pytest.mark.parametrize("cid", BATCH + PILOTS)
def test_college_page_and_cover(s, cid):
    r = s.get(f"{BASE_URL}/api/colleges/{cid}", timeout=60)
    assert r.status_code == 200, cid
    assert '"_id"' not in r.text
    c = s.get(f"{BASE_URL}/api/colleges/{cid}", params={"cover": 1}, timeout=60)
    assert c.status_code == 200, cid


def test_unknown_college_404(s):
    r = s.get(f"{BASE_URL}/api/colleges/tscheck-nope-p44", timeout=30)
    assert r.status_code == 404
