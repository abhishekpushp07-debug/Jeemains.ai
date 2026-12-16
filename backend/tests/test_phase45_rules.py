"""Phase 45 (CTO): city <-> district through Wikidata P131; tall campus photos allowed when sharp (>= 1080 px tall)."""
from features.colleges import pictures as pp
from features.colleges.research import commons, wikidata as W


def test_noida_is_in_gautam_budh_nagar():  # cached in research_cache/wikidata_places.json
    assert W.same_place("Noida", "Gautam Budh Nagar")
    assert W.same_place("Gautam Budh Nagar", "Noida")
    assert not W.same_place("Patna", "Gautam Budh Nagar")


def test_portrait_allowed_only_when_sharp(monkeypatch):
    def fake(c, reject, min_width=800):
        base = {"license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0", "author": "A", "score": 1,
                "found_in": "category", "in_category": "Category:X", "categories": "", "preview": "", "sha": "s", "url": "https://upload/x.jpg"}
        return [{**base, "page": "https://commons.wikimedia.org/wiki/File:A.jpg", "caption": "A", "title": "File:Main building tall.jpg", "width": 3000, "height": 4000},
                {**base, "page": "https://commons.wikimedia.org/wiki/File:B.jpg", "caption": "B", "title": "File:Library small tall.jpg", "width": 760, "height": 1000}]  # 1000 px tall
    monkeypatch.setattr(pp, "_candidates", fake)
    got = commons.candidates({"name": "X College", "short": "X", "city": "Y"})
    assert [c["title"] for c in got["candidates"]] == ["File:Main building tall.jpg"]
    assert got["dropped_by_research_rules"]["portrait_shape"] == 1


def test_positive_rule_phase46():  # CTO: kept only with a named campus subject; plants / people / boards / events out
    col = {"name": "Indian Institute of Technology Delhi", "short": "IIT Delhi", "city": "New Delhi"}
    w = lambda t, cat="Category:Indian Institute of Technology Delhi": commons.weak({"title": f"File:{t}.jpg", "in_category": cat}, t, col, [])
    assert w("CYI IIT Delhi") == "people_award_event"
    assert w("Azadirachta indica, plants @IITD") == "plant_tree_garden"
    assert w("Trees Along a Campus Road") == "plant_tree_garden"
    assert w("Notice board near library") == "notice_board"
    assert w("A well maintaned but rarely used path") == "no_campus_subject"
    assert w("Cloudy day main building") is None and w("Central library reading area shot") is None
    assert w("Staircase faculty building iitk") is None
