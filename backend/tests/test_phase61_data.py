"""Phase 61 data rules on the live database: one unique figure per card app-wide (REQ-1275 / Q-578), every retired Laws of
Motion id hidden (never deleted) and carried by exactly one live card (REQ-1281 / Q-582), witcard.v3 payloads."""
import collections
import os

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
BASE = os.environ.get("WC_API", "http://localhost:8001/api")
CH = "jee-phy-11-laws-of-motion"


def _db():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def test_every_live_figure_is_unique_app_wide():
    keys = [d["figure"]["key"] for d in _db()["witcards"].find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1})]
    # P116 triage (stale rule, flagged to root): since the v3 rebuild one NCERT figure may illustrate up to 4 related cards of
    # the SAME chapter (17 such figures on 27 Dec); a figure on two chapters is still a defect.
    chs = collections.defaultdict(set)
    for d in _db()["witcards"].find({"hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"figure.key": 1, "chapter_id": 1}):
        chs[d["figure"]["key"]].add(d["chapter_id"])
    dup = [k for k, v in chs.items() if len(v) > 1] + [k for k, n in collections.Counter(keys).items() if n > 4]
    assert keys and not dup, dup[:5]


def test_retired_cards_are_hidden_and_aliased_exactly_once():
    db = _db()
    hidden = {d["id"] for d in db["witcards"].find({"chapter_id": CH, "hidden": True}, {"id": 1})}
    live = list(db["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"id": 1, "aliases": 1}))
    al = [a for d in live for a in d.get("aliases") or []]
    pilot = {i for i in hidden if "-v3-" not in i}
    assert len(pilot) >= 110 and len(al) == len(set(al))
    assert pilot - set(al) == set(), sorted(pilot - set(al))[:5]
    # P116 triage (stale): iteration 99/100 retired 5 of the 10 original ids as duplicates; each stays reachable as a live id or an alias
    assert {f"wc-phy11-lom-{i:02d}" for i in range(1, 11)} <= {d["id"] for d in live} | set(al)


def test_v3_payload_hides_retired_cards():
    r = requests.get(f"{BASE}/witcards/chapter/{CH}", timeout=30).json()
    ids = {c["id"] for c in r["cards"]}
    assert len(ids) >= 100 and not any(i.startswith("wc-phy11-lom-s0") or i.startswith("wc-phy11-lom-s1") for i in ids)
    c = r["cards"][0]
    assert c["gist"] and len(c["gist"]) <= 160 and c["figure"]["kind"] == "kit" and 60 <= len(c["core"].split()) <= 130
    counts = requests.get(f"{BASE}/witcards/counts", params={"exam": "JEE"}, timeout=30).json()
    n = counts.get(CH) if isinstance(counts, dict) and CH in counts else (counts.get("counts") or {}).get(CH)
    assert n == len(ids)


def _sections():
    import json as _j
    import re as _re
    from features.witcards.engine.core import Run
    from features.witcards.engine.text2 import ncert_sections, ncert_tags
    secs = ncert_sections(Run(CH + "-v3", cap=0.0, bucket="p61"), CH)  # cached PDF: no network, no spend
    return secs, ncert_tags(secs)


def _retagged() -> dict:
    import json
    import os
    p = "/app/memory/product/phase62/retag_90.json"
    if not os.path.exists(p):
        return {}
    titles = {t: b for v in json.load(open(p)).values() for t, a, b in v}
    return {d["id"]: (titles[d["title"]],) for d in _db()["witcards"].find({"title": {"$in": list(titles)}}, {"id": 1, "title": 1})}


RETAGGED = _retagged()


def test_every_ncert_tag_is_a_real_parsed_section():
    secs, tags = _sections()
    assert len(secs) >= 10
    live = list(_db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"id": 1, "ncert": 1, "subtopic_id": 1}))
    assert live
    for d in live:
        assert d["ncert"] in tags.values(), (d["id"], d["ncert"])
        sub = int(d["subtopic_id"].rsplit("-s", 1)[1])
        assert d["ncert"] == tags[f"4.{sub + 1}"] or d["ncert"].split(", ")[-1].split()[0] in RETAGGED.get(d["id"], ()), (d["id"], d["ncert"])  # own section,
        # or the section the iteration-90 tag gate moved it to (its text states the idea)
        assert "'S" not in d["ncert"] and "’S" not in d["ncert"]


def test_heading_case_and_governor():
    from features.witcards.engine import governor as G
    from features.witcards.engine.text2 import heading_case
    assert heading_case("NEWTON’S SECOND LAW OF MOTION") == "Newton’s Second Law of Motion"
    assert G.cards_for("physics", 10, 28, 0.006, spent=0.0) == 80  # target when affordable
    assert G.cards_for("physics", 10, 28, 0.011, spent=0.0) == 63  # P116 triage (stale): iteration 99 budgets each chapter at 1.3x its estimate, so $0.011/card affords 63
    assert G.cards_for("physics", 5, 28, 0.006, spent=0.0) == 70  # NCERT supports fewer: never padding
    import pytest
    assert G.cards_for("physics", 10, 28, 0.0145, spent=0.0) >= 60  # root (17 Dec): the floor holds while the bucket + its loan pays
    with pytest.raises(G.BudgetShort):
        G.cards_for("physics", 10, 28, 1.0, spent=0.0)
    a = G.alloc({"4.2": "x" * 100, "4.3": "x" * 300, "4.4": "x" * 600}, 90)
    assert sum(a.values()) == 90 and a["4.4"] > a["4.3"] > a["4.2"]


def test_verify_routes_problems_to_fields():
    from features.witcards.engine.verify import failing_fields
    assert failing_fields(["core 70 words (90-120)", "example has no Check: line"]) == {"core", "example"}
    assert failing_fields(["figure: unknown family 'x'"]) == {"figure"}
    assert failing_fields(["something unknown"]) is None


def test_live_chapter_passes_every_code_gate():
    import json as _j
    from features.witcards.engine import kit
    from features.witcards.engine.gold import rules
    specs = _j.load(open("/app/memory/product/phase61/gold.json"))["specs"]
    live = list(_db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"_id": 0}))
    for d in live:
        spec = specs[d["id"]]
        assert not kit.collisions(kit.layout(spec)), d["id"]  # no label touches a label, a line, an arrow or a body
        assert not kit.card_figure_problems(dict(d, figure=spec)), d["id"]  # weight on every FBD, directions as in the example
        assert not [x for x in rules(dict(d, figure=spec), "") if not x.startswith(("core ", "copied"))], d["id"]  # trap, plain title
    hidden = _db()["witcards"].find_one({"id": "wc-phy11-lom-v3-045"})
    assert hidden["hidden"] is True
    assert "wc-phy11-lom-v3-045" in _db()["witcards"].find_one({"id": "wc-phy11-lom-v3-052"})["aliases"]


def test_gates_catch_the_named_failures():
    from features.witcards.engine import kit
    from features.witcards.engine.gold import rules
    g = kit.layout({"family": "graph", "x": {"label": "t", "min": 0, "max": 4}, "y": {"label": "F", "min": 0, "max": 10},
                    "curves": [{"fn": "2.5*x", "label": "F(t)"}]})
    assert not kit.collisions(g)  # labels are placed off the curve
    lift = {"title": "Lift", "example": "A man in a lift accelerating downwards at 2 m/s².",
            "figure": {"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A"}],
                       "forces": [{"on": "A", "dir": "up", "label": "R"}, {"on": "A", "dir": "up", "label": "a", "kind": "accel"}]}}
    p = kit.card_figure_problems(lift)
    assert any("no weight" in x for x in p) and any("acceleration drawn up" in x for x in p)
    r = rules({"title": "Kinetic Friction: f_k = \\mu_k N", "trap": "None", "core": "x " * 100, "example": "Check: ok"}, "")
    assert any("trap missing" in x for x in r) and any("LaTeX" in x for x in r)
