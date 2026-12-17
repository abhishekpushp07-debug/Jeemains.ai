"""Phase 62: circuit layouts for Current Electricity - parallel branches, junction rule, two-mesh (loop rule) networks.
Current directions follow the cells' + terminals; every layout is collision-free."""
from features.witcards.engine import kit


def _g(spec):
    g = kit.layout(dict(spec, family="circuit"))
    assert kit.collisions(g) == [], kit.collisions(g)[:2]
    return g.meta


def test_parallel_cells_with_load():
    m = _g({"layout": "parallel", "branches": [[{"type": "cell", "label": "ε₁, r₁"}], [{"type": "cell", "label": "ε₂, r₂", "reverse": True}]],
            "external": [{"type": "resistor", "label": "R"}]})
    c1, c2 = m["cells"]
    assert c1["plus"][0] > c1["minus"][0]  # + faces B: the assumed branch current runs A -> B
    assert c2["plus"][0] < c2["minus"][0]  # a reversed cell opposes it
    assert m["branch_dirs"] == [1, 1] and m["external_dir"] == -1


def test_parallel_resistors_fed_by_external_cell():
    m = _g({"layout": "parallel", "branches": [[{"type": "resistor", "label": f"R{i}"}] for i in "₁₂₃"], "external": [{"type": "cell", "label": "ε"}]})
    (c,) = m["cells"]
    assert c["plus"][0] < c["minus"][0]  # current leaves + toward A, through the branches A -> B, back B -> A outside
    assert m["external_dir"] == -1 and len(m["branch_dirs"]) == 3


def test_junction_in_and_out():
    m = _g({"layout": "junction", "currents": [{"label": "I₁", "dir": "in", "angle": 180}, {"label": "I₂", "dir": "out", "angle": 90},
                                               {"label": "I₃", "dir": "out", "angle": 0}]})
    assert m["in"] == ["I₁"] and m["out"] == ["I₂", "I₃"]
    for (ax, ay, ux, uy), want in zip(m["arrows"], (-1, 1, 1)):  # in: against the wire's outward direction
        assert round(ax * ux + ay * uy) == want


def test_two_loop_directions():
    m = _g({"layout": "two_loop"})
    assert m["branch_dirs"] == ["up", "down", "up"] and m["loops"] == "clockwise"
    for c in m["cells"]:
        assert c["plus"][1] < c["minus"][1]  # + faces up, the branch current leaves it upward


def test_drift_against_the_field():
    for f in ("right", "left"):
        g = kit.layout({"family": "drift", "field": f})
        assert kit.collisions(g) == [], kit.collisions(g)[:2]
        assert g.meta["drift"] == -g.meta["field"] and g.meta["current"] == g.meta["field"]


def test_meter_bridge_balance():
    g = kit.layout({"family": "circuit", "layout": "meter_bridge", "R": "R = 2 Ω", "S": "S", "l": 40})
    assert kit.collisions(g) == [], kit.collisions(g)[:2]
    assert abs(g.meta["ratio"] - 40 / 60) < 1e-9
