"""Phase 57: engineering v2 rollout, positions 1-50 (REQ-1232..1235)."""
import json
from pathlib import Path

import pytest
import requests

from features.colleges import eng_v2
from features.colleges.research import site_facts as sf

API = "http://localhost:8001/api/colleges"
DATA = Path(__file__).resolve().parents[1] / "data" / "colleges"
ROLL = eng_v2.C().get("rollout", [])
S = requests.Session()


def get(u):
    r = S.get(API + u, timeout=60)
    assert r.status_code == 200, (u, r.status_code)
    return r.json()


def test_rollout_is_positions_1_to_100():
    """Phase 57: 1-50; Phase 58: 51-100."""
    b = {**json.loads((DATA / "eng_v2" / "_batch57.json").read_text()), **json.loads((DATA / "eng_v2" / "_batch58.json").read_text())}
    assert ROLL and set(ROLL) <= set(b) and all(b[c]["pos"] <= 100 for c in ROLL)
    assert {c for c in b if b[c]["pos"] > 50} <= set(ROLL)
    assert not set(ROLL) & set(eng_v2.C()["pilots"])


@pytest.mark.parametrize("cid", ROLL)
def test_kept_facts_reverify(cid):
    r = sf.reverify(cid)
    assert r["failing"] == [], r["failing"][:3]


@pytest.mark.parametrize("cid", ROLL)
def test_rollout_page_is_v2(cid):
    c = get(f"/{cid}?cover=1")
    assert c["eng"]["type_chip"] and 1 <= len(c["eng"]["chips"]) <= 3
    pub = [s for s in c["stories"] if s["status"] == "published"]
    assert pub[0]["key"] == "about" and "campus" not in [s["key"] for s in pub]
    for s in pub:
        d = get(f"/{cid}/section/{s['key']}")["data"]
        if not d.get("v2e"):
            continue
        for t in d["tabs"]:
            assert t["kind"] in ("segments", "grid", "list", "links")
            for g in t.get("segments", []):
                assert g["chips"] and len(g["chips"]) <= 4 and g["sources"] and g["icon"]
                assert all(ch.strip().lower() not in g["title"].lower() for ch in g["chips"]), (g["title"], g["chips"])  # iteration_78 rule
                if g.get("claim"):
                    assert g["claim_label"] == "As stated by the college"


@pytest.mark.parametrize("cid", ROLL)
def test_compare_reads_v2(cid):
    """REQ-1234: Compare / quick facts read the v2 sections' quick facts."""
    d = {s["key"]: s.get("data") or {} for s in get(f"/{cid}")["stories"]}
    rk = d.get("rankings", {})
    if rk.get("v2e"):
        assert rk["quick"].get("items")


def test_search_index_still_lists_rollout():
    idx = {r["id"]: r for r in get("/index?stream=engineering")["colleges"]}
    assert all(idx[c]["has_content"] for c in ROLL)


def test_refusals_are_recorded_not_guessed():
    for cid in ROLL:
        rec = json.loads((DATA / "eng_v2" / f"{cid}.json").read_text())
        if rec["official_pages"] == 0:
            assert rec["problems"] and all(f["from"] == "wikipedia" for f in rec["facts"])


def test_index_keeps_nirf_for_v2_colleges():
    """The list / search index reads a v2 Rankings' quick NIRF rows (it had read only the old layout: IIT Delhi lost its NIRF)."""
    idx = {r["id"]: r for r in get("/index?stream=engineering")["colleges"]}
    for cid in eng_v2.pilots():
        d = {s["key"]: s.get("data") or {} for s in get(f"/{cid}")["stories"]}
        items = [i for i in d.get("rankings", {}).get("quick", {}).get("items", []) if i["type"] == "NIRF Engineering" and isinstance(i.get("rank"), int)]
        if items:
            assert idx[cid]["nirf"] == max(items, key=lambda i: i.get("year") or 0)["rank"], cid


def test_segment_sources_are_the_chips_own_pages():
    """Phase 58 (iteration_79): a segment cites the exact page of each of its chips, never just the host's home page."""
    d = get("/iit-kanpur/section/hostel_life")["data"]
    h = next(g for t in d["tabs"] for g in t.get("segments", []) if g["key"] == "health")
    assert "https://iitk.ac.in/cmhw/" in [s["url"] for s in h["sources"]]
    for cid in eng_v2.pilots():
        urls = {f["url"] for f in json.loads((DATA / "eng_v2" / f"{cid}.json").read_text())["facts"]}
        sec = get(f"/{cid}/section/hostel_life")["data"]
        for t in sec["tabs"]:
            for g in t.get("segments", []):
                assert g["sources"] and all(s["url"] in urls for s in g["sources"]), (cid, g["title"])


def test_every_fact_cites_its_own_page():
    """Phase 58 (iteration_79 trust rule): every kept fact's quote is on ITS cited page's cached text (reattribute: 0 moved / 0 dropped)."""
    for cid in eng_v2.pilots():
        r = sf.reverify(cid)  # read-only: each fact against its own cited page's cached text
        assert r["failing"] == [], (cid, r["failing"][:2])


def test_medical_untouched_by_v2():
    idx = get("/index?stream=medical")["colleges"]
    for r in idx[:10]:
        c = get(f"/{r['id']}?cover=1")
        assert "eng" not in c and not any((s.get("data") or {}).get("v2e") for s in c.get("stories", []))
