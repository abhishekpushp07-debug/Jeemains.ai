"""Phase 56: engineering v2 pilot (REQ-1219..1231): the verifier, the 5 pilot pages, nothing else changed."""
import json
from pathlib import Path

import pytest
import requests

from features.colleges import eng_v2, v2
from features.colleges.research import site_facts as sf

API = "http://localhost:8001/api/colleges"
PILOTS = eng_v2.C()["pilots"]  # the Phase 56 pilot (Phase 57 rollout: test_phase57_rollout.py)
S = requests.Session()
DATA = Path(__file__).resolve().parents[1] / "data" / "colleges"


def get(u):
    r = S.get(API + u, timeout=60)
    assert r.status_code == 200, (u, r.status_code)
    return r.json()


# ---------- the verifier (REQ-1221) ----------
PAGE = "The campus has 21 hostels for 9,000 students. A state-of-the-art gymnasium is open 24x7. Contact the dean."


@pytest.mark.parametrize("fact,why", [
    ({"key": "hostels_count", "value": "21 hostels", "quote": "The campus has 21 hostels for 9,000 students."}, None),
    ({"key": "hostels_count", "value": "22 hostels", "quote": "The campus has 22 hostels for 9,000 students."}, "quote not in page text"),
    ({"key": "hostels_count", "value": "25", "quote": "The campus has 21 hostels for 9,000 students."}, "value not inside its quote"),
    ({"key": "sports_facility", "value": "state-of-the-art gymnasium", "quote": "A state-of-the-art gymnasium is open 24x7."}, "adjective in value"),
    ({"key": "nonsense", "value": "x", "quote": "Contact the dean."}, "key not in schema"),
    ({"key": "library_hours", "value": "The campus has 21 hostels for 9,000 students", "quote": "The campus has 21 hostels for 9,000 students."}, "value empty or > 40 characters"),
    ({"key": "students_count", "value": "the dean", "quote": "Contact the dean."}, "no number in a numeric fact"),
])
def test_verifier_keeps_only_quoted_facts(fact, why):
    assert sf.verify(fact, PAGE) == why


@pytest.mark.parametrize("cid", PILOTS)
def test_every_kept_fact_reverifies_from_the_cached_page(cid):
    r = sf.reverify(cid)
    assert r["facts"] > 0 and r["failing"] == [], r["failing"][:3]


@pytest.mark.parametrize("cid", PILOTS)
def test_sources_rules_and_cost(cid):
    rec = json.loads((DATA / "eng_v2" / f"{cid}.json").read_text())
    assert rec["official_requests"] <= sf.MAX_PAGES and rec["searches"] <= sf.MAX_SEARCHES
    assert all(not sf.BANNED_HOSTS.search(p["url"]) or p["topic"] == "wikipedia" for p in rec["pages"])
    assert all(len(f["value"]) <= 40 for f in rec["facts"])
    assert rec["cost"]["usd"] <= sf.CAP_USD
    assert all(f["claim"] == (f["key"] in sf.CLAIMS) for f in rec["facts"])


# ---------- the pilot pages (REQ-1222..1228) ----------
@pytest.mark.parametrize("cid", PILOTS)
def test_pilot_is_v2(cid):
    c = get(f"/{cid}?cover=1")
    assert c["eng"]["type_chip"] and len(c["eng"]["chips"]) == 3
    pub = [s for s in c["stories"] if s["status"] == "published"]
    assert len(pub) >= 9 and "campus" not in [s["key"] for s in pub]
    assert [s["key"] for s in pub][:2] == ["about", "rankings"]
    words = set(json.dumps(eng_v2.C(), ensure_ascii=False).split('"'))
    for s in pub:
        d = get(f"/{cid}/section/{s['key']}")["data"]
        assert d["v2e"] and s["title"] == eng_v2.C()["sections"][s["key"]]
        for t in d["tabs"]:
            assert t["kind"] in ("segments", "grid", "list", "links"), t["kind"]
            for g in t.get("segments", []):
                assert 1 <= len(g["chips"]) <= 4 and g["sources"] and g["icon"]
                assert g["title"] in words or any(g["title"].startswith(w.split("{")[0]) for w in words if "{" in w), g["title"]
                if g.get("claim"):
                    assert g["claim_label"] == "As stated by the college"
            if s["key"] == "admission" and t["kind"] == "list":
                assert all(r["link"]["college"] and r["link"]["branch"] == r["label"] and r["link"]["close"] == r["value"] for r in t["rows"])


@pytest.mark.parametrize("cid", PILOTS)
def test_facilities_grid_and_segments(cid):
    d = get(f"/{cid}/section/hostel_life")["data"]
    grid = d["tabs"][0]
    assert grid["kind"] == "grid" and [g["key"] for g in grid["grid"]] == eng_v2.C()["facility_order"]
    segs = [g for t in d["tabs"][1:] for g in t["segments"]]
    assert len(segs) >= 3  # IIT Bombay: 3 (its library / hospital sites fail TLS, its pages are script-built); Q-535 is the median


def test_admission_rows_are_ranks_own_numbers():
    from features.colleges import cutoffs as co
    d = get("/nit-trichy/section/admission")["data"]
    rows = {(r["branch"], r["category"]): r["closing_rank"] for r in co._exam_rows("jee", "25")}
    for t in d["tabs"]:
        for r in t.get("rows", []):
            assert rows[(r["link"]["branch"], r["link"]["category"])] == r["value"]


def test_non_pilots_unchanged():
    """REQ-1230: only the pilots have v2 sections, a hero or the new section order."""
    idx = get("/index?stream=engineering")["colleges"]
    V2 = eng_v2.pilots()  # Phase 57: pilots + rollout
    others = [r["id"] for r in idx if r.get("has_content") and r["id"] not in V2][:12]
    for cid in others:
        c = get(f"/{cid}?cover=1")
        assert "eng" not in c
        assert all(not (s.get("data") or {}).get("v2e") for s in c["stories"])
        keys = [s["key"] for s in c["stories"]]
        assert keys == [k for k in v2.ORDER["engineering"] if k in keys]  # the v2 order is pilot-only
    assert all(r["id"] in V2 for r in idx if r.get("v2e"))


# ---------- iteration_77 fixes ----------
@pytest.mark.parametrize("fact,key", [
    ({"key": "department", "value": "CECASE", "quote": "CECASE."}, "lab_facility"),
    ({"key": "department", "value": "Centre for Sustainability", "quote": "Centre for Sustainability"}, "lab_facility"),
    ({"key": "department", "value": "MB", "quote": "seven academic blocks in VIT: MB, GDN"}, None),
    ({"key": "department", "value": "Civil Engineering", "quote": "Department of Civil Engineering"}, "department"),
    ({"key": "sports_facility", "value": "yoga", "quote": "yoga and swimming"}, "health_service"),
    ({"key": "sports_facility", "value": "swimming pool", "quote": "a swimming pool"}, "sports_facility"),
])
def test_schema_rules_refile(fact, key):
    got = sf.refile(fact)
    assert (got or {}).get("key") == key


def test_no_centre_in_departments_no_wellness_in_sports():
    for cid in PILOTS:
        rec = json.loads((DATA / "eng_v2" / f"{cid}.json").read_text())
        assert not [f["value"] for f in rec["facts"] if f["key"] == "department" and (sf.CENTRE.search(f["value"]) or not any(ch.islower() for ch in f["value"]))]
        assert not [f["value"] for f in rec["facts"] if f["key"] == "sports_facility" and sf.WELLNESS.search(f["value"])]


@pytest.mark.parametrize("cid", PILOTS)
def test_compare_quick_facts_kept(cid):
    """Compare reads v2 sections through `quick`: NIRF items, Established, median (iteration_77 regression)."""
    d = {s["key"]: s.get("data") or {} for s in get(f"/{cid}")["stories"]}
    assert any(i["type"] == "NIRF Engineering" for i in d["rankings"]["quick"]["items"])
    if cid != "bits-pilani":  # BITS: its pre-v2 About (Wikidata / NIRF) never had a founding year, so Compare showed "—" before too
        assert d["about"]["quick"]["cards"][0]["facts"]["Established"]
    assert isinstance(d["placements"]["quick"].get("median_lpa"), float)


def test_rerun_costs_nothing():
    """Page fetches (research/net.py) and model answers (by url + page-text hash) are cached: a re-run makes 0 AI calls."""
    for cid in PILOTS:
        rec = json.loads((DATA / "eng_v2" / f"{cid}.json").read_text())
        assert rec["cost"]["calls"] == 0 and rec["cost"]["usd"] == 0.0
