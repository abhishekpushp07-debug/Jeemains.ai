"""Phase 111/112: NEET state quota API (official 2025 data only; OFF states and missing rounds say "not published")."""
import gzip
import json

import httpx

B = "http://localhost:8001/api/rank/neet/state"
D = "/app/backend/data/rank/neet_state"


def test_meta_lists_nine_states_with_links_and_flags():
    m = httpx.get(f"{B}/meta", timeout=30).json()
    assert [s["code"] for s in m["states"]] == ["UP", "MH", "KA", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "GJ", "WB"]  # P126 REQ-12615
    assert all(s["link"].startswith("https://") for s in m["states"]) and m["other_link"].startswith("https://")
    for s in m["states"]:
        assert s["on"] or s["reason"]  # every OFF state says why


def test_on_states_passed_validation_and_spot_check():
    ix = json.load(open(f"{D}/index.json"))
    for s in ix["states"]:
        if not s["on"]:
            continue
        d = json.loads(gzip.open(f"{D}/{s['code']}.json.gz", "rt").read())
        assert d["spot_check"]["passed"] == d["spot_check"]["cells"] == 20
        assert d["validation"]["bad_count"] == 0 and d["validation"]["sr_gap_count"] == 0
        assert len(d["source"]["sha256"]) == 64 and d["source"]["url"].startswith("https://")
        assert d["rank_label"] in ("AIR", "NEET AIR", "State merit rank")
        assert all(r[0] in d["colleges"] for r in d["rows"])  # no unmatched row: every row names a college (ours or official)
        for r in d["rows"]:
            assert r[6] <= r[5] and r[7] >= 1  # opening <= closing, at least one allotment


def test_mh_view_and_not_published_paths():
    v = httpx.get(B, params={"state": "MH", "course": "MBBS", "category": "OPEN"}, timeout=30).json()
    assert v["status"] == "ok" and v["rank_label"] == "AIR" and v["label"] == "State quota 85 % · State CET Cell · 2025"
    assert v["rows"] and all(r[3] == "OPEN" and r[1] == "MBBS" for r in v["rows"])
    assert len(json.dumps(v)) < 60_000
    assert httpx.get(B, params={"state": "MH", "round": "R9"}, timeout=30).json()["status"] == "not_published"
    up = httpx.get(B, params={"state": "UP"}, timeout=30).json()
    assert up["status"] in ("not_published", "andaza") and up["link"].startswith("https://")  # P130b: UP shows the owner's labelled andaza ranges
    assert httpx.get(B, params={"state": "XX"}, timeout=30).json()["status"] == "not_published"


def test_college_rows_use_matched_ids_only():
    r = httpx.get(f"{B}/college/seth-gs-medical-college-and-kem-hospital-mumbai", timeout=30).json()
    assert r["states"] and r["states"][0]["state"] == "MH" and r["states"][0]["official_name"] == "GSMC MUMBAI"
    assert httpx.get(f"{B}/college/no-such-college", timeout=30).json()["states"] == []
