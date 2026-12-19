"""Root (iteration 100): sentence cuts must never break a decimal or a bracket."""
from features.witcards.engine.textsafe import sentences, strip_from
from features.witcards.engine import textgate99 as TG


def test_check_strip_keeps_decimals():
    ex = "Reading 1.44 cm, true = 1.46 cm. Check: 1.44 + 0.02 = 1.46 cm. Next 0.0003 mol stays."
    assert strip_from(ex, "Check:") == "Reading 1.44 cm, true = 1.46 cm. Next 0.0003 mol stays."


def test_sentences_decimal_and_bracket_safe():
    t = "Moles = 0.0003 mol. Diameter 3.620 cm (least count 0.001 cm. approx). Angle −0.785 rad. Done."
    s = sentences(t)
    assert s == ["Moles = 0.0003 mol.", "Diameter 3.620 cm (least count 0.001 cm. approx).", "Angle −0.785 rad.", "Done."]
    assert all(not TG.SPLIT_DEC.search(x) for x in s)


def test_gate_catches_split_decimal():
    for bad in ("x = . 0003 mol is", "1.46 cm. 44 + 0.02 = 1.46 cm", "3. 620 cm < 4"):
        c = {"example": bad}
        assert TG.check(c).get("split_decimal") or TG.check(c).get("paren") or TG.ORPHAN.search(bad), bad
