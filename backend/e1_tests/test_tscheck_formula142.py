"""Phase 142: Formula API completeness/accuracy (JRN-14202/14208) and Zaroori facts (JRN-14204). Read-only."""
import re

import httpx
import pytest
from pymongo import MongoClient

API = "http://localhost:8001/api"
db = MongoClient("mongodb://localhost:27017")["test_database"]
norm = lambda f: re.sub(r"\\[,;:!]|\s+|\\left|\\right", "", f or "")  # noqa: E731
SAMPLE = [
    "jee-phy-11-laws-of-motion", "jee-math-12-application-of-derivatives", "jee-phy-11-gravitation",
    "jee-phy-12-current-electricity", "jee-phy-11-waves", "neet-phy-12-experimental-skills",
    "neet-bio-11-the-living-world", "neet-bio-12-molecular-basis-of-inheritance",
]


def get(p):
    r = httpx.get(API + p, timeout=30)
    assert r.status_code == 200, (p, r.status_code, r.text[:200])
    return r.json()


def chapters():
    out = {}
    for e in ("JEE", "NEET"):
        out.update({k: (e, v) for k, v in get(f"/formula/chapters?exam={e}")["chapters"].items()})
    return out


ALL = chapters()
# add other chapters for a wider sample (12+ in total)
EXTRA = [c for c in ALL if c not in SAMPLE][::15][:8]


def live_cards(cid, exam):
    cs = list(db.witcards.find({"links": cid, "exams": exam}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "formula_svg": 1, "hidden": 1, "alias_of": 1, "not_in_neet": 1, "asked_in": 1}))
    return {c["id"]: c for c in cs if not c.get("hidden") and "alias_of" not in c and not (exam == "NEET" and c.get("not_in_neet"))}


@pytest.mark.parametrize("cid", [c for c in SAMPLE if c in ALL] + EXTRA)
def test_formula_chapter_complete_accurate(cid):
    exam, cnt = ALL[cid]
    page = get(f"/formula/chapter/{cid}")
    items = [x for t in page["topics"] for x in t["items"]]
    live = live_cards(cid, exam)
    want = {norm(c["formula"]) for c in live.values() if str(c.get("formula") or "").strip() and c.get("formula_svg")}
    got = [norm(live[x["id"]]["formula"]) for x in items if x["id"] in live]
    assert len(got) == len(items), "item not a live card (hidden/alias/not_in_neet)"
    assert len(set(got)) == len(got), "duplicate formulas"
    # hide-listed cards may remove some; every shown must be wanted, and shown >= want minus hide-list
    assert set(got) <= want
    held = db.story_hide.count_documents({"card_id": {"$in": list(live)}})
    assert len(want) - len(set(got)) <= held, (len(want), len(got))
    assert cnt["formulas"] == len(items) and cnt["facts"] == len(page["facts"])
    for x in items:
        c = live[x["id"]]
        assert x["title"] == (c.get("title") or "") and x["gist"] == (c.get("gist") or "")
        assert x["svg"] == c["formula_svg"] and x["svg"].lstrip().startswith("<svg")
        assert "\\frac" not in x["title"] + x["gist"]
    secs = [tuple(int(p) for p in t["section"].split(".")) for t in page["topics"] if t.get("section")]
    assert secs == sorted(secs), "topics not in section order"


def test_laws_of_motion_far_more_than_3():
    page = get("/formula/chapter/jee-phy-11-laws-of-motion")
    assert sum(len(t["items"]) for t in page["topics"]) > 3


def test_largest_is_137():
    assert ALL["jee-math-12-application-of-derivatives"][1]["formulas"] == 137


@pytest.mark.parametrize("cid", SAMPLE[:6] + ["neet-bio-12-molecular-basis-of-inheritance", "neet-bio-11-plant-kingdom"])
def test_facts_rules(cid):
    exam, _ = ALL[cid]
    page = get(f"/formula/chapter/{cid}")
    live = live_cards(cid, exam)
    facts = page["facts"]
    assert len(facts) <= 20
    for f in facts:
        assert f["id"] in live and not str(live[f["id"]].get("formula") or "").strip(), f["id"]
    asked_pool = [c for c in live.values() if c.get("asked_in") and c.get("gist") and not str(c.get("formula") or "").strip()]
    asked_shown = [f for f in facts if live[f["id"]].get("asked_in")]
    # 'Asked in' picked first: all asked cards (up to 20, minus hide-listed) must be in
    held = db.story_hide.count_documents({"card_id": {"$in": [c["id"] for c in asked_pool]}})
    assert len(asked_shown) >= min(20, len(asked_pool)) - held, (len(asked_shown), len(asked_pool))
