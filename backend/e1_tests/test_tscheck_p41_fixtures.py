"""Phase 41: the three viewer fixtures are served with all 12 sections (read-only)."""
import httpx

API = "http://localhost:8001/api"


def _get(cid):
    r = httpx.get(f"{API}/colleges/{cid}", timeout=20)
    assert r.status_code == 200, r.text[:200]
    return r.json()


def test_max_length_fixture_has_12_published_sections():
    d = _get("test-max")
    keys = [s["key"] for s in d["stories"]]
    assert len(keys) == 12, keys
    assert all(s["status"] == "published" for s in d["stories"])
    assert len(d["stories"][0]["data"]["summary"]) >= 250


def test_medical_fixture_has_clinical_and_engineering_has_placements():
    med = [s["key"] for s in _get("test-medical")["stories"]]
    eng = [s["key"] for s in _get("test-engineering")["stories"]]
    assert "clinical" in med and "placements" not in med
    assert "placements" in eng and "clinical" not in eng
