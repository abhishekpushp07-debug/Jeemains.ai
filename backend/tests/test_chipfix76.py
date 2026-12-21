"""Root (20 Dec, Phase 76 gallery): card-face chip defects - rules, conversion, the validator gate, and the live sweep result."""
import json
import sys

sys.path.insert(0, "/app/backend")
import pytest  # noqa: E402

from features.witcards.engine import kit  # noqa: E402,F401  -- kit before figgate (import order)
from features.witcards.engine import chips101 as X  # noqa: E402
from features.witcards.engine.core import db  # noqa: E402

DEFECTS = [
    ("in 4(a/b)(πb²/4) = πab", "function word at start"),
    ("of f(x) = sin⁴x + cos⁴x", "function word at start"),
    ("v = u + at and", "function word at end"),
    ("S = CA^Z", "ASCII exponent notation"),
    ("x**2 + 1", "ASCII exponent notation"),
    ("F = (ma", "unbalanced bracket"),
    ("= 5 m", "dangling operator"),
    ("pV = nRT +", "dangling operator"),
    ("kg", "bare unit"),
    ("mol/L", "bare unit"),
]
CLEAN = ["4(a/b)(πb²/4) = πab", "a² + b² = c²", "−dR/dt = k[A]", "-(d[R])/dt = k[A]ˣ [B]ʸ", "S = CAᶻ", "F = ma", "6.022 × 10²³ mol", "pV = nRT"]


@pytest.mark.parametrize("chip,why", DEFECTS)
def test_defect_flagged_and_refused(chip, why):
    assert X.chip_defect(chip).startswith(why), X.chip_defect(chip)
    assert X.kind(chip) is None  # the validator refuses it, so a new face can never carry it


@pytest.mark.parametrize("chip", CLEAN)
def test_clean_chip_not_flagged(chip):
    assert X.chip_defect(chip) == "", X.chip_defect(chip)


def test_caret_to_superscript():
    assert X.caret_to_sup("S = CA^Z") == "S = CAᶻ"
    assert X.caret_to_sup("S = C A^Z") == "S = C Aᶻ"
    assert X.caret_to_sup("N = N₀ e^(-kt)") == "N = N₀ e⁻ᵏᵗ"
    assert X.caret_to_sup("x^2 + y^2 = r^2") == "x² + y² = r²"
    assert X.caret_to_sup("i = r = 0^°") == "i = r = 0°"
    assert X.caret_to_sup("N = 2^(pq)") is None  # q has no superscript form -> the chip is dropped
    assert X.caret_to_sup("k = A e^(-Eₐ/RT)") is None  # '/' and subscripts have none


LIVE = {"figure.family": "cardface", "figure.spec.chip": {"$nin": ["", None]}, "hidden": {"$ne": True}}


def test_no_live_chip_face_has_a_defect():
    W = db()["witcards"]
    bad = [(d["id"], d["figure"]["spec"]["chip"]) for d in W.find(LIVE, {"_id": 0, "id": 1, "figure.spec.chip": 1})
           if X.chip_defect(d["figure"]["spec"]["chip"])]
    assert bad == [], bad[:5]


def test_sweep_result_on_the_live_cards():
    r = json.load(open("/app/memory/product/phase76/chipfix76_result.json"))
    W = db()["witcards"]
    assert r["locked_skipped"] == [] and r["no_gist"] == [] and not r.get("render_failed")
    for e in r["examples"]:
        d = W.find_one({"id": e["id"]}, {"_id": 0, "figure": 1, "figure_history": 1, "gist": 1})
        sp = d["figure"]["spec"]
        assert d["figure"]["family"] == "cardface" and d["figure"].get("key"), e["id"]  # re-rendered, same family
        assert "chip sweep" in d["figure_history"][-1]["event"]
        assert any(((h.get("old") or {}).get("spec") or {}).get("chip") == e["before"] for h in d["figure_history"]), e["id"]  # old figure kept
        if e["action"] == "demoted":
            assert sp["chip"] == "" and sp.get("gist") and "chip_kind" not in sp  # the existing gist shape
        else:
            assert sp["chip"] == e["after"] and sp["chip_kind"] == X.kind(e["after"])  # the existing chip shape
            assert set(sp) == {"family", "term", "chip", "chip_kind", "subject"}
    assert {"wc-math12-aoi-v3-029", "wc-bio12-bac-v3-038", "wc-bio12-bac-v3-108"} <= {e["id"] for e in r["examples"]}
    sp = W.find_one({"id": "wc-math12-aoi-v3-029"})["figure"]["spec"]
    assert sp["chip"] == "4(a/b)(πb²/4) = πab"
    assert {W.find_one({"id": i})["figure"]["spec"]["chip"] for i in ("wc-bio12-bac-v3-038", "wc-bio12-bac-v3-108")} == {"S = C Aᶻ", "S = CAᶻ"}


def test_chip_builder_never_emits_a_defect():
    from features.witcards.engine.gold import scripts
    W = db()["witcards"]
    n = 0
    for d in W.find({"hidden": {"$ne": True}}, {"_id": 0}).limit(400):
        for _, c in X.chips(d, scripts, str(d.get("title") or "")):
            assert not X.chip_defect(c), (d["id"], c)
            n += 1
    assert n > 50
