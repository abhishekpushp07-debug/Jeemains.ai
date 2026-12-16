"""Phase 55/56: photos gone, engineering v2 pilots shape. Read-only, real server."""
import json
import re

import httpx

B = "http://localhost:8001/api"
PILOTS = ["iit-bombay", "iit-delhi", "nit-trichy", "bits-pilani", "vellore-institute-of-technology-vellore"]
ADJ = re.compile(r"state-of-the-art|world-class|best-in-class|excellent|premier|renowned", re.I)


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()


def segs(d, key):
    st = next((s for s in d["stories"] if s["key"] == key), None)
    if not st:
        return [], []
    tabs = (st.get("data") or {}).get("tabs", [])
    return [g for t in tabs for g in t.get("segments", [])], [t for t in tabs if t.get("kind") == "grid"]


def test_photo_route_404():
    r = httpx.get(f"{B}/colleges/img/iit-delhi/hero.jpg", timeout=15)
    assert r.status_code == 404


def test_no_photo_refs_in_pilots_and_medical():
    for cid in PILOTS + ["aiims-delhi-new-delhi", "iit-madras"]:
        txt = json.dumps(get(cid))
        assert "/colleges/img/" not in txt, cid
        assert "Representative image" not in txt, cid


def test_iitb_hero_chips():
    e = get("iit-bombay")["eng"]
    keys = [c["key"] for c in e["chips"]]
    assert e["type_chip"] == "IIT"
    assert keys == ["nirf", "cutoff", "median"], keys
    assert e["chips"][0]["source"].startswith("https://www.nirfindia.org")
    assert e["chips"][1]["link"]["college"]


def test_facilities_segments_ge6_with_sources_icons():
    for cid in ["iit-delhi", "nit-trichy", "bits-pilani"]:
        s, grid = segs(get(cid), "hostel_life")
        fac = [g for g in s if "NIRF" not in g["title"]]
        assert len(fac) >= 6, (cid, len(fac))
        assert grid and len(grid[0]["grid"]) == 10
        for g in fac:
            assert g.get("icon") and g.get("sources"), (cid, g["title"])
            assert 1 <= len(g["chips"]) <= 4, (cid, g["title"], g["chips"])
            assert not ADJ.search(" ".join(g["chips"])), (cid, g["chips"])


def test_placements_claims_labelled():
    for cid in ["vellore-institute-of-technology-vellore", "nit-trichy"]:
        s, _ = segs(get(cid), "placements")
        titles = [g["title"] for g in s]
        assert any(t.startswith("Placed (NIRF 20") for t in titles), titles
        assert any(t.startswith("Median salary (NIRF 20") for t in titles), titles
        for g in s:
            if re.search(r"Highest|Average|Recruiter|Package", g["title"] + " ".join(g["chips"]), re.I):
                assert g.get("claim") is True, (cid, g)
