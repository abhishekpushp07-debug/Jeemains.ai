"""Root (20 Dec): $0 Biology kit families - each renders its valid spec and REFUSES a wrong one (validator + card gate)."""
import sys

sys.path.insert(0, "/app/backend")
import pytest  # noqa: E402

from features.witcards.engine import kit  # noqa: E402,I001  -- kit first (figgate <-> geomgate import order)
from features.witcards.engine import figgate  # noqa: E402
from features.witcards.engine.kit_bio7 import floral_unproved, parse_formula  # noqa: E402

GOOD = {
    "floral": {"family": "floral", "formula": "⊕ ⚥ K(5) C(5) A5 G(2)", "symmetry": "actinomorphic", "sex": "bisexual", "epipetalous": True,
               "ovary": "superior", "placentation": "axile", "family_name": "Solanaceae"},
    "floral_fab": {"family": "floral", "formula": "% ⚥ K(5) C1+2+(2) A(9)+1 G1", "symmetry": "zygomorphic", "sex": "bisexual", "ovary": "superior"},
    "floral_lil": {"family": "floral", "formula": "⊕ ⚥ P(3+3) A3+3 G(3)", "ovary": "superior"},
    "inflor": {"family": "inflor", "type": "both"},
    "aestiv": {"family": "aestiv", "type": "twisted", "example": "cotton"},
    "placent": {"family": "placent", "type": "parietal", "example": "mustard"},
    "phyllo": {"family": "phyllo", "type": "whorled", "example": "Alstonia"},
    "venation": {"family": "venation", "type": "both"},
    "pollitree": {"family": "pollitree", "highlight": "xenogamy"},
    "altgen": {"family": "altgen", "pattern": "haplontic", "example": "Spirogyra"},
    "cctime": {"family": "cctime", "phases": [["G1", 11], ["S", 8], ["G2", 4], ["M", 1]]},
    "haxis": {"family": "haxis", "axis": "adrenal"},
    "ctable": {"family": "ctable", "columns": ["Feature", "Mitosis", "Meiosis"], "rows": [["Divisions", "1", "2"], ["Daughter cells", "2", "4"]]},
}

BAD = [
    ({"family": "floral", "formula": "K(5 C5 A5 G2"}, "does not parse"),
    ({"family": "floral", "formula": "P6 K5 C5 A6 G3"}, "P (perianth) replaces K and C"),
    ({"family": "floral", "formula": "K5 A5 G2"}, "give K and C, or P"),
    ({"family": "floral", "formula": "K5 C5 G(2)", "epipetalous": True}, "epipetalous needs"),
    ({"family": "floral", "formula": "K5 C5 A5 G(2)", "sex": "male"}, "unisexual flower has no G"),
    ({"family": "floral", "formula": "K5 C5 A5", "sex": "bisexual"}, "bisexual flower has both"),
    ({"family": "floral", "formula": "K5 C5 A5 G(2)", "ovary": "middle"}, "ovary must be"),
    ({"family": "floral", "formula": "K5 C5 A5 G(2)", "placentation": "spiral"}, "placentation must be"),
    ({"family": "inflor", "type": "spike"}, "inflor type"),
    ({"family": "aestiv", "type": "twisted", "example": "Calotropis"}, "is valvate"),
    ({"family": "aestiv", "type": "spiral"}, "aestiv type"),
    ({"family": "placent", "type": "axile", "example": "mustard"}, "is parietal"),
    ({"family": "phyllo", "type": "alternate", "example": "Alstonia"}, "is whorled"),
    ({"family": "venation", "type": "pinnate"}, "venation type"),
    ({"family": "pollitree", "highlight": "cleistogamy"}, "pollitree highlight"),
    ({"family": "altgen", "pattern": "diplontic", "example": "Spirogyra"}, "is haplontic"),
    ({"family": "altgen", "pattern": "triplontic"}, "altgen pattern"),
    ({"family": "cctime", "phases": [["S", 8], ["G1", 11]]}, "in that order"),
    ({"family": "cctime", "phases": [["G1", 0], ["S", 8]]}, "positive hours"),
    ({"family": "cctime", "phases": "24 h"}, "needs phases"),
    ({"family": "haxis", "axis": "pancreas"}, "haxis axis"),
    ({"family": "ctable", "columns": ["A", "B"], "rows": [["x", ""], ["y", "2"]]}, "non-empty value"),
    ({"family": "ctable", "columns": ["A", "B"], "rows": [["x", "N/A"], ["y", "2"]]}, "non-empty value"),
]


@pytest.mark.parametrize("name", list(GOOD))
def test_valid_spec_renders(name):
    spec = GOOD[name]
    assert kit.validate(spec) == [], kit.validate(spec)
    png, w, h = kit.render(spec)
    assert png[:4] in (b"\x89PNG", b"RIFF") and w > 0 and h > 0


@pytest.mark.parametrize("spec,why", BAD, ids=[b[1][:24] for b in BAD])
def test_wrong_spec_refused(spec, why):
    errs = kit.validate(spec)
    assert any(why in e for e in errs), errs


def test_formula_parse():
    assert parse_formula("% ⚥ K(5) C1+2+(2) A(9)+1 G1") == {"K": [(5, True)], "C": [(1, False), (2, False), (2, True)],
                                                              "A": [(9, True), (1, False)], "G": [(1, False)]}
    assert parse_formula("⊕ ⚥ P(3+3) A3+3 G(3)")["P"] == [(3, True), (3, True)]
    assert parse_formula("K2+2 C4 A2+4 G(2)")["A"] == [(2, False), (4, False)]
    assert parse_formula("K5 C5 A∞ G∞")["A"] == [(-1, False)]


CARD = {"title": "Solanaceae floral formula", "gist": "Floral formula: ⊕ ⚥ K(5) C(5) A5 G(2); ovary superior, bilocular, axile placentation.",
        "core": "Stamens five, epipetalous."}


def test_floral_card_gate():
    assert floral_unproved(CARD, GOOD["floral"]) == []
    wrong = dict(GOOD["floral"], formula="⊕ ⚥ K(5) C(5) A(9)+1 G(2)")
    assert any("A(9)+1" in p for p in floral_unproved(CARD, wrong)), floral_unproved(CARD, wrong)
    assert any("ovary inferior disagrees" in p for p in floral_unproved(CARD, dict(GOOD["floral"], ovary="inferior")))
    # wired into the shared number gate (the same gate every figure passes)
    assert any("not the card's formula" in p for p in figgate.number_problems(CARD, wrong))


def test_cctime_numbers_must_be_the_cards():
    card = {"title": "Cell cycle", "core": "A human cell divides once in about 24 hours; mitosis lasts only about an hour."}
    spec = {"family": "cctime", "phases": [["G1", 11], ["S", 8], ["G2", 4], ["M", 1]]}
    assert figgate.number_problems(card, spec), "11 / 8 / 4 h are not on this card - the gate must refuse them"
    ok = {"title": "Cell cycle", "core": "In a 24 h cycle G1 lasts 11 h, S 8 h, G2 4 h and M about 1 h."}
    assert figgate.number_problems(ok, spec) == [], figgate.number_problems(ok, spec)


def test_biology_families_offered():
    from features.witcards.engine import rollout as R
    for f in ("floral", "inflor", "aestiv", "placent", "phyllo", "venation", "pollitree", "altgen", "cctime", "haxis", "ctable",
              "pedigree", "embryosac", "dblfert", "cellcycle"):
        assert f in R.BIO_FAMS and f in kit.DRAW, f
