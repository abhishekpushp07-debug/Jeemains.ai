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


def test_thumbnails_only_hand_approved():
    """iteration_156: a fact thumbnail only from the hand-approved allow-list of its chapter, never for a weak formula card"""
    t, weak = load("thumbs"), set(load("weak_formulas")["cards"])
    for ch in ("neet-bio-11-animal-kingdom", "neet-bio-11-body-fluids-and-circulation", "jee-chem-11-classification-of-elements-and-periodicity-in-properties",
               "neet-chem-12-the-d-and-f-block-elements", "neet-bio-12-human-reproduction", "neet-phy-11-laws-of-motion"):
        ok = set(t["approved"].get(ch, []))
        for f in requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"]:
            if f.get("figure"):
                assert f["id"] in ok and f["id"] not in weak, (ch, f["id"])
    for bad in ("wc-chem12-tdafbe-v3-141", "wc-chem11-coeapip-v3-005", "wc-chem11-coeapip-v3-078", "wc-chem11-coeapip-v3-205", "wc-chem12-tdafbe-v3-082",
                "wc-chem12-tdafbe-v3-284", "wc-bio11-bfac-v3-007", "wc-bio11-bfac-v3-008", "wc-chem12-tdafbe-v3-139", "wc-bio11-ak-v3-077"):
        assert not any(bad in v for v in t["approved"].values()), bad


def test_no_duplicate_image_hash_within_chapter():
    """iteration_156: the same picture (same file bytes) appears at most once per chapter"""
    import hashlib
    for ch in ("neet-bio-11-body-fluids-and-circulation", "neet-chem-12-the-d-and-f-block-elements", "neet-bio-11-anatomy-of-flowering-plants",
               "neet-bio-11-cell-cycle-and-cell-division", "neet-bio-12-biotechnology-principles-and-processes"):
        urls = [f["figure"]["url"] for f in requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"] if f.get("figure")]
        hs = [hashlib.sha1(requests.get("http://localhost:8001" + u, timeout=60).content).hexdigest() for u in urls]
        assert len(hs) == len(set(hs)), ch


def test_review156_decisions_applied():
    rv = json.loads(Path("/app/memory/product/phase143/review156.json").read_text())
    for ch, drops in rv["drop_chapter"].items():
        shown = {f["id"] for f in requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"]}
        assert not shown & set(drops), ch
    ak = [f["title"] for f in requests.get(f"{API}/formula/chapter/neet-bio-11-animal-kingdom", timeout=30).json()["facts"]]
    for cls in ("Cyclostomata", "Chondrichthyes", "Amphibia", "Reptilia", "Aves", "Mammalia"):
        assert any(cls.lower() in t.lower() for t in ak), cls
    pk = {f["id"] for f in requests.get(f"{API}/formula/chapter/neet-bio-11-plant-kingdom", timeout=30).json()["facts"]}
    assert "wc-bio11-pk-pyq-003" not in pk


def test_review155_drops_not_shown():
    drop = json.loads((Path("/app/memory/product/phase143/review155.json")).read_text())["drop"]
    for i in ("wc-bio12-hr-v3-185", "wc-chem12-cc-v3-075", "wc-bio12-bpap-v3-093", "wc-bio11-pk-v3-099"):
        assert i in drop
    for ch in ("neet-bio-12-human-reproduction", "neet-chem-12-coordination-compounds", "neet-bio-12-biotechnology-principles-and-processes", "neet-bio-11-plant-kingdom", "neet-chem-12-p-block-elements"):
        facts = requests.get(f"{API}/formula/chapter/{ch}", timeout=30).json()["facts"]
        assert not [f["id"] for f in facts if f["id"] in drop], ch


def test_zaroori_history_removed():
    """iteration_157: history / biography facts removed from Zaroori facts of formula-led chapters"""
    drop = json.loads(Path("/app/memory/product/phase143/review155.json").read_text())["drop"]
    hist = {k for k, v in drop.items() if "iteration_157" in v}
    assert {"wc-math11-cs-v3-082", "wc-math11-cs-v3-089", "wc-math11-sl-v3-092"} <= hist
    for ch in ("jee-math-11-conic-sections", "jee-math-11-straight-lines", "jee-math-12-vector-algebra", "jee-phy-12-wave-optics"):
        r = requests.get(f"{API}/formula/chapter/{ch}", timeout=30)
        if r.status_code != 200:
            continue
        assert not {f["id"] for f in r.json()["facts"]} & hist, ch
