# Phase 42c pockets 16-18 (REQ-1022..1024, Q-408): the two 200-college lists and their validator.
import copy
import json
from pathlib import Path

from features.colleges import lists as L

LISTS = Path(L.__file__).resolve().parents[2] / "data" / "colleges" / "lists"
BASE = [{"id": "nit-trichy", "name": "National Institute of Technology Tiruchirappalli", "short": "NIT Trichy", "city": "Tiruchirappalli", "state": "Tamil Nadu"},
        {"id": "iit-bombay", "name": "Indian Institute of Technology Bombay", "short": "IIT Bombay", "city": "Mumbai", "state": "Maharashtra"},
        {"id": "nit-a", "name": "National Institute of Technology Andhra Pradesh", "short": "NIT Andhra", "city": "Tadepalligudem", "state": "Andhra Pradesh"}]


def test_same_institute_across_sources():
    aiims = {"name": "All India Institute of Medical Sciences, Delhi", "city": "New Delhi"}
    assert L.same(aiims, {"name": "All India Institute of Medical Sciences, New Delhi", "city": "New Delhi"})
    assert L.same({"name": "Jawaharlal Institute of Post Graduate Medical Education & Research", "city": "Puducherry"},
                  {"name": "Jawaharlal Institute of Postgraduate Medical Education and Research, Puducherry", "city": "Puducherry"})
    assert not L.same({"name": "JIPMER, Karaikal", "city": "Karaikal"}, {"name": "JIPMER, Puducherry", "city": "Puducherry"})
    assert L.likely({"name": "SETH G.S. MEDICAL COLLEGE", "city": "Mumbai"}, {"name": "Seth GS Medical College & KEM Hospital", "city": "Mumbai"})
    assert not L.likely({"name": "Bangalore Medical College & Research Institute", "city": "Bengaluru"},
                        {"name": "National Institute of Mental Health & Neuro Sciences, Bangalore", "city": "Bengaluru"})  # a city word is not a name match
    assert not L.likely({"name": "Government Medical College", "city": "Nagpur"}, {"name": "Indira Gandhi Government Medical College", "city": "Nagpur"})


def test_match_is_certain_or_needs_match_never_merged():
    assert L.match({"name": "Indian Institute of Technology Bombay", "city": "Mumbai", "state": "Maharashtra"}, BASE) == {"id": "iit-bombay", "match": "matched"}
    r = L.match({"name": "National Institute of Technology Tiruchirappalli", "city": "Tiruchirappalli", "state": "Tamil Nadu"}, BASE)
    assert r["match"] in ("matched", "needs match") and (r["match"] == "matched") == (r.get("id") == "nit-trichy")
    other = L.match({"name": "Indian Institute of Technology Bombay", "city": "Mumbai", "state": "Goa"}, BASE)  # same keys, other state
    assert other["match"] == "needs match" and other["id"] is None and other["candidates"] == ["iit-bombay"]
    assert L.match({"name": "Vellore Institute of Technology", "city": "Vellore", "state": "Tamil Nadu"}, BASE)["match"] == "new"


def test_validator_catches_count_duplicates_sources_and_order():
    good = {"colleges": [{"pos": i + 1, "name": f"College {i}", "city": f"City {i}", "rule": "r", "sources": ["https://www.nirfindia.org/x"], "id": f"c{i}", "match": "new"}
                         for i in range(200)]}
    assert L.validate(good) == []
    bad = copy.deepcopy(good)
    bad["colleges"][5]["sources"] = []
    bad["colleges"][9].update(name="College 3", city="City 3")
    bad["colleges"][11].update(match="needs match")  # needs match must not carry an id
    msgs = " | ".join(L.validate(bad))
    assert "#6 College 5: rule / source nahi" in msgs and "#10 College 3 = #4 College 3" in msgs and "#12 College 11: match" in msgs
    assert "199 colleges" in " ".join(L.validate({"colleges": good["colleges"][:199]}))


def test_built_lists_pass_and_follow_their_rules():
    for k in ("engineering", "medical"):
        doc = json.loads((LISTS / f"{k}_top200.json").read_text())
        assert L.validate(doc) == [], k
        cs = doc["colleges"]
        assert len(cs) == 200 and all(c["sources"] and c["rule"] for c in cs)
    eng = json.loads((LISTS / "engineering_top200.json").read_text())["colleges"]
    ranks = [c["nirf_rank"] for c in eng[:100]]
    assert all(ranks) and ranks == sorted(ranks) and ranks[0] == 1 and eng[2]["id"] == "iit-bombay"  # NIRF has ties (two at 67)
    assert {c["nirf_band"] for c in eng[100:150]} == {"101-150"} and {c["nirf_band"] for c in eng[150:]} == {"151-200"}
    med = json.loads((LISTS / "medical_top200.json").read_text())
    tiers = [c["rule"].split("-rank")[0] if not c["rule"].startswith("mcc") else c["rule"] for c in med["colleges"]]
    order = ["nirf-2025-medical", "aiims-jipmer-by-year-established", "india-today-2025", "mcc-2025-r1-aiq-open-mbbs-closing-rank"]
    assert [t for i, t in enumerate(tiers) if i == 0 or t != tiers[i - 1]] == order  # the four tiers, in order, once each
    est = [c["established"]["value"] for c in med["colleges"] if c["rule"].startswith("aiims") and c.get("established")]
    assert est == sorted(est)
    mccr = [c["mcc_open_closing_rank"] for c in med["colleges"] if c["rule"].startswith("mcc")]
    assert mccr == sorted(mccr) and all(c["match"] == "new" for c in med["colleges"])
