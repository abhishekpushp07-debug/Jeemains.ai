"""Root iteration 89: coverage reads the parsed NCERT section list; sections are parsed in full; every live figure is gate-clean
and carries its family for the API; named review defects stay fixed."""
import json

from features.witcards.engine import kit
from features.witcards.engine.core import Run, db
from features.witcards.engine.text2 import ncert_sections


def _secs(ch):
    return ncert_sections(Run(ch + "-v3", cap=0, bucket="physics"), ch)


def test_sections_parse_in_full():
    assert "11.7" in _secs("jee-phy-11-thermodynamics")  # "11.7THERMODYNAMIC" (no space)
    assert "13.8" in _secs("jee-phy-11-oscillations")  # mixed-case last heading
    assert len(_secs("jee-phy-11-thermal-properties-of-matter")) >= 9  # an early "SUMMARY" box no longer cuts the chapter


def test_rotational_6_4_is_covered():
    n = db()["witcards"].count_documents({"chapter_id": "jee-phy-11-system-of-particles-and-rotational-motion", "hidden": {"$ne": True},
                                          "ncert": {"$regex": r", 6\.4 "}})
    assert n >= 3


def test_live_batch2_figures_pass_every_gate_and_show_family():
    W = db()["witcards"]
    for c in ("motion-in-a-plane", "work-energy-and-power", "system-of-particles-and-rotational-motion", "gravitation",
              "mechanical-properties-of-solids"):
        ch = "jee-phy-11-" + c
        specs = json.load(open(f"/app/memory/product/phase62/{ch}.json"))["specs"]
        for d in W.find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.key": {"$exists": True}}, {"_id": 0}):
            if d["id"] not in specs:  # iteration 100: a later top-up / depth card has no batch-2 spec; the app-wide postgate gates cover it
                continue
            if d["figure"].get("lane") != "webimg":  # 17 Dec: a web image may replace the drawn one (its drawing is kept as figure_prev)
                assert d["figure"].get("family") == specs[d["id"]]["family"], d["id"]
            assert not kit.card_figure_problems(dict(d, figure=specs[d["id"]])), d["id"]


def test_review_89_content_fixes():
    W = db()["witcards"]
    assert "3.1 × 10⁹" in W.find_one({"id": "wc-phy11-g-v3-036"})["example"]  # |U| at 2R is half the surface value
    assert "non-differentiable" not in W.find_one({"id": "wc-phy11-miasl-v3-023"})["example"]
    assert W.find_one({"id": "wc-phy11-weap-v3-027"})["hidden"] is True
    assert ", 6.1 " in W.find_one({"id": "wc-phy11-soparm-v3-001"})["ncert"]
