"""Iteration 94 gates ($0): whole-clause box steps, label-fits-its-box, the minor family, the probability Venn, the takedown."""
from features.witcards.engine import kit
from features.witcards.engine.gold import _balanced, _dangling


def test_dangling_steps_fail():
    for t in ["Calculus quantifies how a function's", "Secretion maintains the body's", "Parturition results in the baby's",
              "Capital letters represent dominant", "For three events", "In the human respiratory control system",
              "Even though oxygen is vital for survival", "followed shortly by the expulsion of the placenta",
              "The logarithm logb a = x is the exponent to", "Calculus quantifies how"]:
        assert _dangling(t), t
    assert not _balanced("the event 'A and B")


def test_whole_steps_pass():
    for t in ["Heart cells stay in G0", "During systole the ventricles contract", "At equilibrium, rates are equal",
              "Set Difference for Complement: A' = S - A", "Estimating instantaneous velocity at a point t = a",
              "Mirror Symmetry of eˣ and ln x", "Kidneys filter blood", "Probability of 'Only A, B but not C' in 3 Sets"]:
        assert not _dangling(t) and _balanced(t), t


def test_label_wider_than_its_box_fails():
    g = kit.Svg()
    g.add('<rect x="10" y="10" width="60" height="40" rx="6" fill="#FFFFFF" stroke="#1F2A37" stroke-width="1.6"/>')
    g.text(40, 30, "EcoRI: G↓AATTC restriction site", 11)
    assert any("wider than its box" in p for p in kit.collisions(g))
    for fam in ("rdna", "calvin", "crossbridge", "kidney"):
        assert kit.collisions(kit.layout({"family": fam})) == [], fam


def test_minor_and_probability_venn():
    L = kit.layout({"family": "minor", "M": [[1, 2], [3, 4]], "i": 1, "j": 1})
    assert L.meta["minor"] == 4 and kit.collisions(L) == []
    assert kit.layout({"family": "minor", "M": [[1, 2, 3], [4, 5, 6], [7, 8, 10]], "i": 2, "j": 3}).meta["minor"] == -6
    V = kit.layout({"family": "venn2", "op": "difference", "pA": 0.4, "pAB": 0.1, "a": "A (Math)", "b": "B (Biology)"})
    assert abs(V.meta["P(A-B)"] - 0.3) < 1e-9 and kit.collisions(V) == []


def test_wrong_venn_image_is_blocked():
    from features.witcards.engine.core import db
    assert db()["webimg_block"].find_one({"_id": "https://commons.wikimedia.org/wiki/File:Independent_and_Non-independent_Probability_Events.jpg",
                                          "active": True})
    c = db()["witcards"].find_one({"id": "wc-math11-p-v3-040"}, {"figure": 1})["figure"]
    assert c["kind"] == "kit" and c["spec"]["family"] == "venn2" and c["spec"]["op"] == "difference"
