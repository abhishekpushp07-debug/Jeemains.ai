"""Phase 62 (root, iteration 88) code gates: inline LaTeX -> Unicode, the text-leak gate, figure numbers from the card, points on
the curve, no LaTeX in figure labels, near-duplicates by code."""
from features.witcards.engine import figgate, kit
from features.witcards.engine import verify as V
from features.witcards.engine.texfix import leaks, tex_to_unicode


def test_tex_to_unicode():
    assert tex_to_unicode("current $I = q/t$ in $dt$") == "current I = q/t in dt"
    assert tex_to_unicode("$q_{+}$") == "q₊"
    assert tex_to_unicode(r"$\frac{dv}{dt}$") == "dv/dt"
    assert tex_to_unicode(r"$\sqrt{2gh}$") == "√(2gh)"
    assert tex_to_unicode(r"$\mu_s N$, $\theta = 30^\circ$") == "μₛ N, θ = 30°"
    assert tex_to_unicode(r"$1.28 \times 10^7$") == "1.28 × 10⁷"
    assert tex_to_unicode("a fraction of a second") == "a fraction of a second"


def test_leak_gate():
    assert leaks({"core": "v = $at$"}) and leaks({"trap": r"\frac"}) and leaks({"gist": "x_{0}"}) and leaks({"example": "10^{3}"})
    assert not leaks({"core": "a fraction; v₀ + at; 10⁻³"})


def test_figure_numbers_come_from_the_card():
    card = {"title": "Sig figs", "example": "A mass is 40.07 g: 4 significant figures.", "core": ""}
    assert figgate.number_problems(card, {"family": "sigfig", "value": "2.307"})
    assert not figgate.number_problems(card, {"family": "sigfig", "value": "40.07"})
    card = {"example": "A vernier reads 2.45 cm."}
    assert not figgate.number_problems(card, {"family": "vernier", "reading_mm": 24.5})
    assert figgate.number_problems(card, {"family": "vernier", "reading_mm": 23.4})
    assert not figgate.number_problems({"example": "Earth: 1.28 × 10⁷ m"}, {"family": "magnitude", "a": 1.28, "b": 7})


def test_points_on_curve_and_label_leaks():
    g = {"family": "graph", "x": {"min": 0, "max": 5}, "y": {"min": 0, "max": 12}, "curves": [{"fn": "2+2*x"}], "points": [{"x": 4, "y": 10}]}
    assert not figgate.curve_problems(g)
    assert figgate.curve_problems(dict(g, points=[{"x": 3, "y": 4.5}]))
    assert figgate.leak_problems({"family": "flow", "steps": ["v = frac2v₁v₂"]})


def test_strict_curves_for_kinematics():
    card = {"example": "v rises from 2 m/s to 10 m/s in 4 s: slope 2 m/s²."}
    spec = {"family": "graph", "x": {"min": 0, "max": 4}, "y": {"min": 0, "max": 10}, "curves": [{"fn": "0.5*x**2"}]}
    figgate.STRICT_CURVES = True
    try:
        assert figgate.number_problems(card, spec)
        assert not figgate.number_problems(card, dict(spec, curves=[{"fn": "2+2*x"}]))
    finally:
        figgate.STRICT_CURVES = False


def test_sure_duplicates_by_code():
    a = {"title": "Dimensionless Arguments of Special Functions", "gist": "Arguments of trigonometric, logarithmic, and exponential functions must be dimensionless.", "core": "x " * 93}
    b = {"title": "Arguments of Special Functions must be Dimensionless", "gist": "The inputs to trigonometric, logarithmic, and exponential functions must have no units.", "core": "x " * 92}
    assert V.dupe_sure([a, b]) == {1}
    e1 = {"title": "First Kinematic Equation: v = v₀ + at", "gist": "Relates final velocity to initial velocity, constant acceleration, and elapsed time."}
    e2 = {"title": "Second Kinematic Equation: x = v₀t + ½at²", "gist": "Relates displacement to initial velocity, time, and constant acceleration."}
    assert V.dupe_sure([e1, e2]) == set()
