"""Phase 76: chapter payload carries cardface figure specs the live KeyFactFace renders from."""
import httpx

BASE = "http://localhost:8001/api"


def test_srfp_cardface_specs_present_and_well_formed():
    r = httpx.get(f"{BASE}/witcards/chapter/neet-bio-12-sexual-reproduction-in-flowering-plants", timeout=30)
    assert r.status_code == 200
    cards = r.json()["cards"]
    faces = [c for c in cards if (c.get("figure") or {}).get("family") == "cardface"]
    assert len(faces) >= 50
    for c in faces:
        sp = c["figure"]["spec"]
        assert sp.get("term") and sp.get("subject") == "bio"
        assert sp.get("chip") or sp.get("gist"), c["id"]
        assert c["figure"].get("credit") == "Drawn by Wit Cards from the card"


def test_seed_examples_shapes():
    srfp = httpx.get(f"{BASE}/witcards/chapter/neet-bio-12-sexual-reproduction-in-flowering-plants", timeout=30).json()["cards"]
    by = {c["id"]: c for c in srfp}
    assert by["wc-bio12-srifp-v3-001"]["figure"]["spec"]["chip"] == ""  # gist face
    assert by["wc-bio12-srifp-v3-084"]["figure"]["spec"]["chip_kind"] == "formula"
    tlw = httpx.get(f"{BASE}/witcards/chapter/neet-bio-11-the-living-world", timeout=30).json()["cards"]
    sci = next(c for c in tlw if c["id"] == "wc-bio11-tlw-v3-006")
    assert sci["figure"]["spec"]["chip"] == "1.7-1.8 million"
