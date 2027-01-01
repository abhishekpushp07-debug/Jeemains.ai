"""Phase 143 guards: reviewed Formula data files + the fact-led / formula-led API + the six thin NEET Match chapters."""
import json
from pathlib import Path

import pytest
import requests
from pymongo import MongoClient

API = "http://localhost:8001/api"
D = Path(__file__).resolve().parents[1] / "data" / "formula"
THIN = ["neet-bio-11-biological-classification", "neet-bio-11-structural-organisation-in-animals",
        "neet-bio-12-biotechnology-and-its-applications", "neet-bio-12-organisms-and-populations",
        "neet-phy-11-mechanical-properties-of-solids", "neet-phy-11-motion-in-a-straight-line"]


def load(n):
    return json.loads((D / f"{n}.json").read_text())


@pytest.fixture(scope="module")
def db():
    return MongoClient("mongodb://localhost:27017")["test_database"]


def test_reviewed_files_complete():
    weak, kind, top = load("weak_formulas"), load("chapter_kind")["chapters"], load("top_facts")["chapters"]
    assert weak["cards"] and all(v.get("reason") for v in weak["cards"].values())
    assert set(kind) == set(top) and len(kind) >= 157
    assert all(v["kind"] == "fact" for k, v in kind.items() if "-bio-" in k)
    assert all(v.get("reason") for k, v in kind.items() if v["kind"] == "fact" and "-bio-" not in k)
    for k, v in top.items():
        cap = 50 if kind[k]["kind"] == "fact" else 30
        assert len(v["facts"]) <= cap and len(set(v["facts"])) == len(v["facts"])
        assert len(v.get("must_know") or []) <= 10 and set(v.get("must_know") or []) <= set(v["facts"])


def test_api_fact_and_formula_led():
    weak = set(load("weak_formulas")["cards"])
    p = requests.get(f"{API}/formula/chapter/neet-bio-12-evolution", timeout=30).json()
    assert p["kind"] == "fact" and 0 < len(p["facts"]) <= 50
    assert not [x for t in p["topics"] for x in t["items"] if x["id"] in weak]
    assert sum(1 for f in p["facts"] if f.get("must_know")) <= 10
    q = requests.get(f"{API}/formula/chapter/jee-phy-11-laws-of-motion", timeout=30).json()
    assert q["kind"] == "formula" and len(q["facts"]) <= 30 and not any(f.get("must_know") for f in q["facts"])
    lst = requests.get(f"{API}/formula/chapters?exam=NEET", timeout=30).json()["chapters"]
    assert all(v["kind"] == "fact" for k, v in lst.items() if "-bio-" in k)


def test_thin_neet_match_chapters_at_12(db):
    for ch in THIN:
        assert db.match_v1_sets.count_documents({"chapter_id": ch, "status": "published"}) >= 12, ch


def test_thumbnails_only_real_figures(db):
    """iteration_155: no text-only card face, formula / value chip, box flowchart or weak-formula card as a fact thumbnail"""
    t, weak = load("thumbs"), set(load("weak_formulas")["cards"])
    deny = set(t["deny_families"])
    assert {"cardface", "flow", "ctable", "compare", "tree"} <= deny
    for ch in ("neet-bio-11-plant-kingdom", "neet-bio-12-human-reproduction", "neet-chem-12-coordination-compounds", "neet-bio-12-biotechnology-principles-and-processes"):
        facts = requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"]
        figs = {c["id"]: c.get("figure") or {} for c in db.witcards.find({"id": {"$in": [f["id"] for f in facts]}}, {"_id": 0, "id": 1, "figure": 1})}
        for f in facts:
            if f.get("figure"):
                g = figs[f["id"]]
                assert f["id"] not in weak and g.get("source") not in t["deny_sources"], f["id"]
                assert g.get("kind") != "kit" or str(g.get("family")) not in deny, (f["id"], g.get("family"))
    hr = requests.get(f"{API}/formula/chapter/neet-bio-12-human-reproduction", timeout=30).json()["facts"]
    assert not [f for f in hr if f["id"] == "wc-bio12-hr-v3-167" and f.get("figure")]


def test_review155_drops_not_shown():
    drop = json.loads((Path("/app/memory/product/phase143/review155.json")).read_text())["drop"]
    for i in ("wc-bio12-hr-v3-185", "wc-chem12-cc-v3-075", "wc-bio12-bpap-v3-093", "wc-bio11-pk-v3-099"):
        assert i in drop
    for ch in ("neet-bio-12-human-reproduction", "neet-chem-12-coordination-compounds", "neet-bio-12-biotechnology-principles-and-processes", "neet-bio-11-plant-kingdom", "neet-chem-12-p-block-elements"):
        facts = requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"]
        assert not [f["id"] for f in facts if f["id"] in drop], ch
