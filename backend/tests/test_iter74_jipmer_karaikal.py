# Iter74 retest: JIPMER Karaikal photo leak, Puducherry/UCMS photos restored, NEET Top rail #51-75, city_alt tightening
import os, json, requests, pytest
from dotenv import load_dotenv
import pytest
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
pytestmark = pytest.mark.skipif(PHOTOS_OFF, reason="Phase 55 owner order: college photos are off; covered by test_phase55_no_photos.py")
import pytest
load_dotenv('/app/mobile/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')


def get(p):
    r = requests.get(f"{BASE}{p}", timeout=60)
    assert r.status_code == 200, (p, r.status_code, r.text[:200])
    return r.json()


def photos(cid):
    s = json.dumps(get(f"/api/colleges/{cid}/section/campus"))
    return s


@pytest.fixture(scope="module")
def index():
    d = get("/api/colleges/index?stream=medical")
    rows = d.get("colleges") or d.get("items") or d
    return {r["id"]: r for r in rows}


def test_karaikal_no_puducherry_photos(index):
    s = photos("jipmer-karaikal").lower()
    print(s[:1500])
    assert "admin block" not in s and "imch" not in s
    row = index["jipmer-karaikal"]
    assert "jipmer-puducherry" not in json.dumps(row.get("hero_thumb") or "")


def test_puducherry_photos(index):
    s = photos("jipmer-puducherry").lower()
    assert "admin" in s and "imch" in s
    d = get("/api/colleges/jipmer-puducherry/section/campus")
    assert len([t for t in d["data"].get("tabs", []) if t.get("kind") == "photo"]) == 2


def test_ucms_5_photos():
    d = get("/api/colleges/university-college-of-medical-sciences-delhi/section/campus")
    print(json.dumps(d)[:800])
    ph = [t for t in (d.get("data") or {}).get("tabs", []) if t.get("kind") == "photo"]
    assert len(ph) == 5, len(ph)


def test_city_alt(index):
    al = [r for r in index.values() if "aligarh" in (r.get("city") or "").lower()]
    assert al
    for r in al:
        ca = json.dumps(r.get("city_alt")).lower()
        assert "coel" not in ca and "ramgarh" not in ca, (r["id"], ca)
    ch = [r for r in index.values() if "chennai" in (r.get("city") or "").lower()]
    assert ch
    for r in ch:
        assert "kelambakkam" not in json.dumps(r.get("city_alt")).lower(), r["id"]
