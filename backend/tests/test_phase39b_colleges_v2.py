# Phase 39b: Colleges 2.0 API (index by stream, v2 college with 12 stories)
import os
import pytest
import requests
from dotenv import load_dotenv
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


@pytest.fixture(scope="module")
def s():
    return requests.Session()


def _rows(j):
    return j if isinstance(j, list) else (j.get("colleges") or j.get("rows") or j.get("items") or [])


# Index: default engineering
def test_index_default_engineering(s):
    r = s.get(f"{BASE_URL}/api/colleges/index")
    assert r.status_code == 200
    rows = _rows(r.json())
    assert len(rows) >= 379
    assert all((x.get("stream") or "engineering") == "engineering" for x in rows)
    assert not any(x["id"] == "test-medical" for x in rows)


# Index: medical
def test_index_medical(s):
    r = s.get(f"{BASE_URL}/api/colleges/index", params={"stream": "medical"})
    assert r.status_code == 200
    rows = _rows(r.json())
    ids = {x["id"] for x in rows}
    assert {"test-medical", "aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"} <= ids  # + the 43b pilots
    assert all(x.get("stream", "medical") == "medical" and "neet" in x.get("exams", ["neet"]) for x in rows)  # Phase 48: + the medical 1-25 batch


# Index: bad stream
def test_index_bad_stream(s):
    r = s.get(f"{BASE_URL}/api/colleges/index", params={"stream": "x"})
    assert r.status_code == 422


# v2 college
def test_test_engineering_v2(s):
    r = s.get(f"{BASE_URL}/api/colleges/test-engineering")
    assert r.status_code == 200
    j = r.json()
    assert j.get("format") == "college.v2"
    assert len(j["stories"]) == (11 if PHOTOS_OFF else 12)  # Phase 55: the Campus story is hidden
    assert "_id" not in j


def test_test_medical_v2(s):
    r = s.get(f"{BASE_URL}/api/colleges/test-medical")
    assert r.status_code == 200
    j = r.json()
    assert j.get("stream") == "medical"
    keys = [x["key"] for x in j["stories"]]
    assert "clinical" in keys


def test_unknown_college_404(s):
    r = s.get(f"{BASE_URL}/api/colleges/TEST_nope_xyz")
    assert r.status_code == 404


def test_openapi(s):
    assert s.get(f"{BASE_URL}/api/openapi.json").status_code == 200
