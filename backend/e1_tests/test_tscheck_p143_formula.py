"""Phase 143: fact-led Formula pages, weak formulas hidden, chooser counts, thin NEET Match chapters. Read-only except guest sessions."""
import json
import re
import uuid

import httpx
import pytest

API = "http://localhost:8001/api"
WEAK = set(json.load(open("/app/backend/data/formula/weak_formulas.json"))["cards"])
FACT_LED = ["neet-bio-11-plant-kingdom", "neet-bio-11-the-living-world", "neet-bio-12-human-reproduction",
            "neet-chem-12-p-block-elements", "neet-chem-12-the-d-and-f-block-elements", "jee-chem-12-the-d-and-f-block-elements",
            "neet-chem-12-coordination-compounds"]
BIO10 = ["neet-bio-11-the-living-world", "neet-bio-11-plant-kingdom", "neet-bio-12-evolution", "neet-bio-12-organisms-and-populations",
         "neet-bio-11-biological-classification", "neet-bio-12-human-reproduction", "neet-bio-12-biotechnology-principles-and-processes",
         "neet-bio-11-photosynthesis-in-higher-plants", "neet-bio-12-molecular-basis-of-inheritance", "neet-bio-11-breathing-and-exchange-of-gases"]
THIN = ["neet-bio-11-biological-classification", "neet-bio-11-structural-organisation-in-animals", "neet-bio-12-biotechnology-and-its-applications",
        "neet-bio-12-organisms-and-populations", "neet-phy-11-mechanical-properties-of-solids", "neet-phy-11-motion-in-a-straight-line"]


def get(p):
    r = httpx.get(API + p, timeout=30)
    assert r.status_code == 200, (p, r.status_code, r.text[:200])
    return r.json()


CH = {**get("/formula/chapters?exam=JEE")["chapters"], **get("/formula/chapters?exam=NEET")["chapters"]}


@pytest.mark.parametrize("cid", FACT_LED)
def test_fact_led_pages(cid):
    assert cid in CH, cid
    d = get(f"/formula/chapter/{cid}")
    assert d["kind"] == "fact"
    f = d["facts"]
    assert 16 <= len(f) <= 50
    assert [x.get("must_know", False) for x in f].count(True) <= 10 + 0  # top 10 flagged
    assert len({x["id"] for x in f}) == len(f)
    assert not any(x["id"] in WEAK for t in d["topics"] for x in t["items"])


def test_living_world_no_weak():
    d = get("/formula/chapter/neet-bio-11-the-living-world")
    assert "t_{\\mathrm{life}}" not in json.dumps(d) and "G_plant" not in json.dumps(d)
    assert sum(len(t["items"]) for t in d["topics"]) == 0


@pytest.mark.parametrize("cid", BIO10)
def test_bio_spot_no_weak(cid):
    d = get(f"/formula/chapter/{cid}")
    shown = [x["id"] for t in d["topics"] for x in t["items"]]
    assert not set(shown) & WEAK, set(shown) & WEAK


def test_evolution_key_formulas():
    d = get("/formula/chapter/neet-bio-12-evolution")
    items = [x for t in d["topics"] for x in t["items"]]
    assert 1 <= len(items), "Evolution has no formula"
    assert all(x["svg"].lstrip().startswith("<svg") for x in items)


def test_laws_of_motion_formula_led():
    d = get("/formula/chapter/jee-phy-11-laws-of-motion")
    assert d["kind"] == "formula" and len(d["facts"]) <= 30
    assert CH["jee-phy-11-laws-of-motion"]["formulas"] == sum(len(t["items"]) for t in d["topics"]) > 0


def test_kind_counts():
    kinds = [v["kind"] for v in CH.values()]
    assert kinds.count("fact") == 46 and kinds.count("formula") == 111, (kinds.count("fact"), kinds.count("formula"))


@pytest.mark.parametrize("ch", THIN)
def test_thin_match_chapters(ch):
    cat = get("/match/v1/catalog")
    neet = next(e for e in cat["exams"] if e["exam"] == "NEET")
    c = next(c for s in neet["subjects"] for c in s["chapters"] if c["chapter_id"] == ch)
    assert c["set_count"] >= 12, c["set_count"]
    g = f"tscheck-p143-{uuid.uuid4().hex[:8]}"
    r = httpx.post(f"{API}/match/v1/sessions", headers={"X-Guest-Id": g}, timeout=30,
                   json={"chapter_ids": [ch], "level": 20, "rules_version": "2.0.0"})
    assert r.status_code == 201, (r.status_code, r.text[:200])
    assert len(r.json()["deck_set_ids"]) >= 3  # rules 3.0.0 full deck = 3 (same as healthy Evolution)
