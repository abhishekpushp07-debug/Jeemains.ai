# Phase 42a (T1): light cover, one-section API, full page, picture cache headers (public URL + localhost for headers)
import gzip
import os

import pytest
import requests
from dotenv import load_dotenv
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
LOCAL = "http://localhost:8001"
IDS = ["iit-bombay", "test-max", "test-v3", "test-medical", "test-engineering"]


@pytest.fixture(scope="module")
def s():
    return requests.Session()


# Light cover: no sections, lazy stubs, <= 8 KB gzip
@pytest.mark.parametrize("cid", IDS)
def test_cover_light(s, cid):
    r = s.get(f"{BASE}/api/colleges/{cid}?cover=1")
    assert r.status_code == 200
    d = r.json()
    assert "sections" not in d
    # Phase 49 (REQ-1155): the first published section comes whole with the cover; every other story is a lazy stub
    whole = [st for st in d["stories"] if not st.get("lazy")]
    assert d["stories"] and len(whole) <= 1 and (not whole or whole[0]["status"] == "published")
    size = len(gzip.compress(r.content))
    print(cid, "raw", len(r.content), "gzip", size)
    assert size <= 16384  # Phase 49: 8 KB + the first section
    for st in d["stories"]:
        assert len(st.get("pictures", [])) <= (99 if st in whole else 1)  # the whole first section carries its own photos


@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_v3_tab_counts(s):
    d = s.get(f"{BASE}/api/colleges/test-v3?cover=1").json()
    counts = {st["key"]: st.get("tabs") for st in d["stories"] if st["status"] == "published"}
    print(counts)
    for k, v in counts.items():
        assert v == (5 if k == "contact" else 6), (k, v)


@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_v3_campus_section(s):
    r = s.get(f"{BASE}/api/colleges/test-v3/section/campus")
    assert r.status_code == 200
    d = r.json()
    assert d["data"]["format"] == "college.v3"
    photos = [t for t in d["data"]["tabs"] if t.get("kind") == "photo"]
    assert len(photos) == 6
    for t in photos:
        assert all(t["pic"].get(k) for k in ("mid", "thumb", "full"))
        assert "credit" in t["pic"]
    assert "lazy" not in d


def test_iitb_admission_rank_rows(s):
    r = s.get(f"{BASE}/api/colleges/iit-bombay/section/admission")
    assert r.status_code == 200
    d = r.json()
    assert isinstance(d.get("rank_rows"), list) and len(d["rank_rows"]) > 0


def test_unknown_section_404(s):
    assert s.get(f"{BASE}/api/colleges/iit-bombay/section/nope").status_code == 404
    assert s.get(f"{BASE}/api/colleges/no-such-college/section/about").status_code == 404
    assert s.get(f"{BASE}/api/colleges/no-such-college").status_code == 404


def test_full_page(s):
    d = s.get(f"{BASE}/api/colleges/iit-bombay").json()
    assert "sections" in d and isinstance(d["sections"], dict)
    assert all("lazy" not in st for st in d["stories"])
    assert s.get(f"{BASE}/api/colleges/iit-bombay?cover=2").status_code == 422


# Every section of each college returns 200 and the section matches its cover stub
@pytest.mark.parametrize("cid", IDS)
def test_all_sections(s, cid):
    cov = s.get(f"{BASE}/api/colleges/{cid}?cover=1").json()
    full = {st["key"]: st for st in s.get(f"{BASE}/api/colleges/{cid}").json()["stories"]}
    for st in cov["stories"]:
        r = s.get(f"{BASE}/api/colleges/{cid}/section/{st['key']}")
        assert r.status_code == 200, st["key"]
        sec = r.json()
        assert sec["status"] == st["status"]
        assert sec.get("tabs") == st.get("tabs")
        f = {k: v for k, v in full[st["key"]].items()}
        assert sec["data"] == f["data"], st["key"]


@pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
def test_picture_cache_headers(s):
    d = s.get(f"{BASE}/api/colleges/test-v3/section/campus").json()
    url = d["data"]["tabs"][0]["pic"]["mid"]
    r = s.get(f"{LOCAL}{url}")
    assert r.status_code == 200
    assert r.headers["Cache-Control"] == "public, max-age=31536000, immutable"
    assert r.headers["content-type"] == "image/webp"
    pub = s.get(f"{BASE}{url}")
    print("public cache-control:", pub.headers.get("Cache-Control"))
    assert pub.status_code == 200
