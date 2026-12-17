"""Root iteration 89: the geometry gate ties every figure number to the card; vectors are drawn to scale."""
from features.witcards.engine import kit
from features.witcards.engine.geomgate import geometry_problems, scale_vectors

CARD = {"title": "Law of cosines", "example": "Two forces of 3 N and 4 N act at an angle of 60°. R = √37 ≈ 6.08 N. Check: 6.08 N."}


def test_vectors_need_card_magnitudes_and_angles():
    bad = {"family": "vectors", "vectors": [{"deg": 0, "len": 1.5, "label": "A"}, {"deg": 45, "len": 1.2, "label": "B"}]}
    p = geometry_problems(CARD, bad)
    assert any("mag" in x for x in p) and any("45" in x for x in p)
    good = {"family": "vectors", "vectors": [{"deg": 0, "mag": 3, "label": "A"}, {"deg": 60, "mag": 4, "label": "B"}]}
    assert geometry_problems(CARD, good) == []
    assert any("magnitude 11" in x for x in geometry_problems(CARD, {"family": "vectors", "vectors": [{"deg": 0, "mag": 11, "label": "A"}]}))


def test_vectors_are_drawn_to_scale():
    s = scale_vectors({"family": "vectors", "vectors": [{"deg": 0, "mag": 3}, {"deg": 60, "mag": 4}]})
    assert abs(s["vectors"][0]["len"] / s["vectors"][1]["len"] - 0.75) < 1e-9


def test_graph_tied_to_card():
    c = {"example": "On a v-t graph, velocity increases from 2 m/s to 10 m/s over 4 seconds as a straight line. Slope = 2 m/s²."}
    bad = {"family": "graph", "x": {"min": 0, "max": 5}, "y": {"min": 0, "max": 10}, "curves": [{"fn": "0.4*x**2"}]}
    assert len(geometry_problems(c, bad)) == 2  # not straight, and not 2 -> 10 over 4 s
    good = dict(bad, y={"min": 0, "max": 12}, curves=[{"fn": "2 + 2*x"}])
    assert geometry_problems(c, good) == []
    spring = {"example": "F(x) = −kx with k = 100 N/m; W = −0.5 J."}
    g = {"family": "graph", "x": {"min": 0, "max": 0.1}, "y": {"label": "F", "min": -10, "max": 10}, "curves": [{"fn": "100*x", "label": "F"}]}
    assert geometry_problems(spring, g) and not geometry_problems(spring, dict(g, curves=[{"fn": "-100*x", "label": "F"}]))


def test_state_symbols_and_topic():
    c = {"example": "A 0.01 kg bullet at 200 m/s hits a stationary 0.99 kg block; v = 2 m/s."}
    mov = {"family": "collision", "before": [{"label": "m₁", "v": "v₁", "dir": "right"}, {"label": "m₂", "v": "v₂", "dir": "right"}], "after": []}
    assert geometry_problems(c, mov)
    rest = dict(mov, before=[mov["before"][0], {"label": "m₂", "v": "0", "dir": "none"}])
    assert not geometry_problems(c, rest)
    rot = {"family": "mechanics", "bodies": [{"id": "F"}], "forces": [{"on": "F", "dir": 45, "label": "τ"}]}
    assert geometry_problems({"example": "τ = 100 N m, α = 5 rad/s²"}, rot)
    ell = {"title": "Energy in an elliptical orbit", "example": "perigee 1.2 RE, apogee 1.8 RE"}
    assert geometry_problems(ell, {"family": "pair"}) and not geometry_problems(ell, {"family": "transfer"})


def test_template_numbers_are_the_cards():
    c = {"example": "A ball is thrown at 20 m/s at 45°; R = u² sin 2θ / g = 40 m, H = 10 m."}
    assert geometry_problems(c, {"family": "projectile", "u": 20, "angle": 45, "g": 10}) == []
    assert geometry_problems(c, {"family": "projectile", "u": 30, "angle": 45, "g": 10})
    assert geometry_problems(c, {"family": "projectile"})  # the defaults are not the card's data
    assert kit.card_figure_problems(dict(c, figure={"family": "projectile", "u": 20, "angle": 45, "g": 10})) == []


def test_resultants_computed_from_the_card_are_allowed():
    c = {"example": "A displacement of 3 m east and 4 m north: |s| = 5 m at tan θ = 4/3 above east."}
    ok = {"family": "vectors", "vectors": [{"deg": 0, "mag": 3}, {"deg": 90, "mag": 4}, {"deg": 53.13, "mag": 5}]}
    assert geometry_problems(c, ok) == []
