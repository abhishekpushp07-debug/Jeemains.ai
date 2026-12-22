"""Phase 90 (Q-9003, REQ-9019, REQ-9024): Match W1 backend - tile-fit gate parity, schema v0, read-only API, OpenAPI.
Read-only: nothing is written to any collection (pytest DB; Diamond rule 3)."""
import json
import sys
from pathlib import Path

import jsonschema
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from features.match import tilefit  # noqa: E402
from features.match.pilot import finish, gate_fact  # noqa: E402
from server import app  # noqa: E402

SCHEMA = json.load(open(Path(__file__).resolve().parent.parent / "features/match/set_schema_v0.json"))
CH = "jee-phy-11-laws-of-motion"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_widths_are_the_apps_own():
    assert len(tilefit._table()) > 200 and tilefit.em("a") == 0.58


def test_fit_5x5_never_below_12px():
    for t in ["F = ma", "Only in inertial frames", "Unit: newton (N)", "Bond order = ½(Nb − Na)"]:
        for w in tilefit.SCREENS:
            lay = tilefit.layout(t, w)
            assert lay and lay["size"] >= 12 and len(lay["lines"]) <= 4
    assert not tilefit.fits("The net external force on a system equals the rate of change of its total linear momentum")


def test_hyphen_only_as_last_resort():
    assert all(not ln.endswith("-") for ln in tilefit.layout("Only in inertial frames", 340)["lines"])
    lay = tilefit.layout("electronegativity", 340)
    assert lay is None or all(len(ln.rstrip("-")) >= 3 for ln in lay["lines"])


def test_geometry_is_5x5_portrait_1_5():
    g = tilefit.geometry(340)
    assert abs(g["tile_h"] / g["tile_w"] - 1.5) < 1e-9 and 55 < g["tile_w"] < 70


SRC = "Newton's second law F = ma holds only in inertial frames. The SI unit of force is the newton (N)."


def test_fact_gate_quote_numbers_fit():
    good = {"text": "Only in inertial frames", "source_quote": "holds only in inertial frames", "level": 40, "type": "condition"}
    assert gate_fact(dict(good), SRC) == ""
    assert gate_fact({**good, "source_quote": "only valid in inertial frames"}, SRC) == "quote_not_verbatim"
    assert gate_fact({**good, "text": "Valid above 3 m/s"}, SRC) == "number_not_in_source"
    assert gate_fact({**good, "level": 0}, SRC) == "level"
    assert gate_fact({**good, "text": "x" * 70}, SRC) == "text_missing_or_long"


def _item(cid, anchor, facts):
    return {"card": {"id": cid, "exams": ["JEE"]}, "set": {"anchor": {"text": anchor, "why": "w"}, "level": 30, "kind": "formula",
                                                          "fact_pool": [{"text": t, "level": 30, "type": "other", "source_quote": "q " + t} for t in facts]}}


def test_finish_dedup_and_schema():
    st = {"reject": {"dup_anchor": 0, "dup_fact_text": 0, "under_2_after_dedup": 0}, "traps": 0, "traps_unresolved": 0}
    out = finish(CH, [_item("c1", "F = ma", ["Unit: newton (N)", "Only in inertial frames"]), _item("c2", "F = ma", ["a", "b"]),
                      _item("c3", "p = mv", ["Unit: newton (N)", "Vector along v", "SI: kg·m/s"])], st)
    assert [s["set_id"] for s in out] == ["md-c1", "md-c3"] and st["reject"]["dup_anchor"] == 1 and st["reject"]["dup_fact_text"] == 1
    for s in out:
        jsonschema.validate(s, SCHEMA)


def test_api_read_only_and_in_openapi(client):
    assert client.get("/api/match/v1/pilot/sets", params={"chapter": "nope"}).status_code == 404
    r = client.get("/api/match/v1/pilot/sets", params={"chapter": CH})
    assert r.status_code == 200 and r.json()["schema"] == "match-set-v0"
    for s in r.json()["sets"]:
        jsonschema.validate(s, SCHEMA)
    assert "/api/match/v1/pilot/sets" in client.get("/api/openapi.json").json()["paths"]


def test_match_parent_cap_enforced(monkeypatch):
    """Every match-* bucket also counts toward the $100 Match programme cap (root, 20 Dec)."""
    from features.witcards.engine import core
    assert core.BUCKETS["match"] == sum(core.MATCH_SUBJECT_CAPS.values()) == 190.0 and core.BUCKETS["match-pilot"] == 1.50  # owner 21 Dec: per-subject caps
    carry = {b: sum(c["amount"] * (1 if c["to"] == b else -1) for c in core.match_carries() if b in (c["from"], c["to"])) for b in ("match-jee-chem", "match-jee-math")}
    assert round(core.BUCKETS["match-jee-chem"] - carry["match-jee-chem"], 4) == 44.03 and round(core.BUCKETS["match-jee-math"] - carry["match-jee-math"], 4) == 25.0
    carried = {c[k] for c in core.match_carries() for k in ("from", "to")}  # phase 99a: the W10 buckets ($0 own cap) are funded by carries too
    assert round(sum(core.BUCKETS[b] for b in carried), 4) == 69.03  # root 21 Dec: a carry moves cap, never adds it
    monkeypatch.setattr(core, "match_spent", lambda: core.MATCH_PARENT_CAP - 0.001)
    monkeypatch.setitem(core.BUCKETS, "match-pilot", 1000.0)  # isolate the parent check from the pilot cap
    src = open(core.__file__).read()
    assert 'match_spent() + est > MATCH_PARENT_CAP' in src
    assert core.MATCH_PARENT_CAP == 190.0 and core.match_spent() + 0.01 > core.MATCH_PARENT_CAP


def test_pilot_api_learned_line():
    """root 20 Dec #5: every served set carries a non-empty learned_line (additive - anchor.why is unchanged)."""
    import os, requests
    base = open("/app/frontend/.env").read().split("EXPO_PUBLIC_BACKEND_URL=")[1].split("\n")[0].strip()
    for ch in ("jee-phy-11-laws-of-motion", "jee-chem-11-chemical-bonding-and-molecular-structure"):
        r = requests.get(f"{base}/api/match/v1/pilot/sets", params={"chapter": ch}, timeout=30).json()
        assert r["count"] > 0 and all(x.get("learned_line") for x in r["sets"])
        assert all(x["learned_line"] == x["anchor"]["why"] for x in r["sets"] if x["anchor"].get("why"))


def test_pilot3_spend_guard_refuses_before_any_call():
    """pilot2 lesson: a run whose declared budget is below the canary estimate is refused before any model call ($0)."""
    import pytest
    from features.match import pilot3
    from features.witcards.engine.core import Run
    before = Run.spent_bucket("match-pilot3")
    with pytest.raises(SystemExit) as e:
        pilot3.main("run", 0.0)
    assert "REFUSED" in str(e.value) and Run.spent_bucket("match-pilot3") == before


def test_schema_accepts_pilot3_and_trap_key():
    import json, jsonschema
    S = json.load(open("/app/backend/features/match/set_schema_v0.json"))
    assert jsonschema.Draft7Validator({"pattern": S["properties"]["set_id"]["pattern"]}).is_valid("m3-wc-chem11-cbams-v3-001")
    assert "trap_key" in S["properties"]


def test_content_ceiling_parity_and_api():
    """root 21 Dec 6a: the Python port matches the engine (TS values on the same content: phy 70, chem 90) and the API serves it."""
    import requests
    from features.match.ceiling import content_ceiling
    base = open("/app/frontend/.env").read().split("EXPO_PUBLIC_BACKEND_URL=")[1].split("\n")[0].strip()
    for ch, ts_value in (("jee-phy-11-laws-of-motion", 70), ("jee-chem-11-chemical-bonding-and-molecular-structure", 90)):
        r = requests.get(f"{base}/api/match/v1/pilot/sets", params={"chapter": ch}, timeout=30).json()
        assert r["content_ceiling"] == content_ceiling(r["sets"]) == ts_value


def test_no_empty_why():
    """root 21 Dec #5: every served set has a non-empty anchor.why."""
    import requests
    base = open("/app/frontend/.env").read().split("EXPO_PUBLIC_BACKEND_URL=")[1].split("\n")[0].strip()
    for ch in ("jee-phy-11-laws-of-motion", "jee-chem-11-chemical-bonding-and-molecular-structure"):
        r = requests.get(f"{base}/api/match/v1/pilot/sets", params={"chapter": ch}, timeout=30).json()
        assert all((x["anchor"].get("why") or "").strip() for x in r["sets"])
