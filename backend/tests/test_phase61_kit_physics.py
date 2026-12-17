"""Phase 61 (root): Figure Kit physics families - the geometry is checked, not just that it renders."""
import math
import re

from features.witcards.engine import kit
from features.witcards.engine.kit_physics import decay_step, pv_problems

RED = "#C0392B"


def _m(spec):
    g = kit.layout(spec)
    kit.render(spec)  # every spec also rasterises
    assert not kit.validate(spec), kit.validate(spec)
    return g, g.meta


def _on_line(p, q, r, tol=1.0):
    (x1, y1), (x2, y2), (x3, y3) = p, q, r
    return abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)) / (math.hypot(x2 - x1, y2 - y1) or 1) < tol


def test_circuit_current_leaves_the_plus_terminal():
    els = [{"type": "cell", "label": "E", "side": "top"}, {"type": "resistor", "label": "R"}, {"type": "ammeter"}, {"type": "switch", "closed": True}]
    _, m = _m({"family": "circuit", "elements": els})
    top = [c for c in m["current"] if abs(c[1] - 70) < 1][0]
    assert top[2] == 1 and m["cells"][0]["plus"][0] > m["cells"][0]["minus"][0]  # + faces forward, current clockwise
    _, m2 = _m({"family": "circuit", "elements": [dict(els[0], reverse=True)] + els[1:]})
    top2 = [c for c in m2["current"] if abs(c[1] - 70) < 1][0]
    assert top2[2] == -1 and m2["cells"][0]["plus"][0] < m2["cells"][0]["minus"][0]  # reversed cell: current anticlockwise


def test_circuit_meters_bridges_and_unknown_parts():
    g, _ = _m({"family": "circuit", "elements": [{"type": "battery"}, {"type": "resistor", "label": "R"}, {"type": "capacitor", "label": "C"},
                                                  {"type": "inductor", "label": "L"}, {"type": "bulb"}], "meters": [{"type": "voltmeter", "across": 1}]})
    assert ">V<" in g.svg()
    g, _ = _m({"family": "circuit", "layout": "wheatstone"})
    assert all(f">{a}<" in g.svg() for a in "PQRS") and ">G<" in g.svg()
    _, m = _m({"family": "circuit", "layout": "potentiometer", "l": 0.62})
    assert abs(m["jockey"] - 0.62) < 1e-6
    assert kit.validate({"family": "circuit", "elements": [{"type": "flux capacitor"}]})


def test_convex_lens_rays_and_image():
    _, m = _m({"family": "optics", "element": "convex_lens", "u": 3})
    F, u = m["f"], m["u"]
    v = 1 / (1 / F - 1 / u)
    assert abs(m["image"][0] - v) < 1e-6 and m["image"][1] < 0 and m["real"]  # real, inverted, beyond F'
    r1, r2, r3 = m["rays"][:3]
    assert _on_line(*r1["out"], (F, 0))  # parallel ray -> through F'
    assert _on_line(r2["in"][0], r2["in"][1], r2["out"][1])  # centre ray undeviated
    assert abs(r3["out"][0][1] - r3["out"][1][1]) < 1e-6  # ray through F leaves parallel
    for r in (r1, r2, r3):  # all three meet at the image
        assert _on_line(*r["out"], m["image"], tol=1.5)


def test_lens_and_mirror_image_types():
    _, m = _m({"family": "optics", "element": "convex_lens", "u": 0.6})
    assert not m["real"] and m["image"][0] < 0 and m["image"][1] > 46  # inside F: virtual, upright, magnified
    _, m = _m({"family": "optics", "element": "concave_lens", "u": 2})
    assert not m["real"] and -m["f"] < m["image"][0] < 0 and 0 < m["image"][1] < 46  # virtual, upright, diminished, inside F
    _, m = _m({"family": "optics", "element": "concave_mirror", "u": 3})
    assert m["real"] and -2 * m["f"] < m["image"][0] < -m["f"] and m["image"][1] < 0  # between F and C, inverted
    r1 = m["rays"][0]
    assert _on_line(*r1["out"], (-m["f"], 0))  # parallel ray reflects through F
    _, m = _m({"family": "optics", "element": "convex_mirror", "u": 2})
    assert not m["real"] and 0 < m["image"][0] < m["f"] and 0 < m["image"][1] < 46  # behind, upright, diminished
    _, m = _m({"family": "optics", "element": "plane_mirror", "u": 2})
    assert m["image"][0] == m["u"] and m["image"][1] == 46


def test_prism_bends_toward_the_base():
    _, m = _m({"family": "optics", "element": "prism", "i": 45})
    assert m["d_out"][1] > m["d_in"][1]  # emergent ray turned down, toward the base
    assert 25 < m["deviation"] < 50


def test_waves():
    _, m = _m({"family": "wave", "kind": "standing", "harmonic": 3})
    nd = m["nodes"]
    assert len(nd) == 4 and all(abs((b - a) - (nd[1] - nd[0])) < 1e-6 for a, b in zip(nd, nd[1:]))  # ends are nodes, λ/2 apart
    assert all(abs(a - (x + y) / 2) < 1e-6 for a, x, y in zip(m["antinodes"], nd, nd[1:]))
    g, m = _m({"family": "wave", "kind": "superposition", "ratio": 1.5})
    red = [p for p in re.findall(r'<polyline points="([^"]+)" fill="none" stroke="#C0392B"', g.svg())][0].split()
    for pt, x in zip(red[::7], m["x"][::7]):
        px, py = map(float, pt.split(","))
        assert abs((m["y0"] - py) - (m["f1"](x) + m["f2"](x))) < 0.2  # resultant = y1 + y2
    _, m = _m({"family": "wave", "kind": "sine", "cycles": 2, "travel": "right"})
    assert abs(m["crests"][1] - m["crests"][0] - m["lambda"]) < 1e-6
    _, m = _m({"family": "wave", "kind": "wavefront"})
    assert all(a[1] == b[1] for a, b in m["rays"])  # rays perpendicular to the vertical fronts
    _, m = _m({"family": "wave", "kind": "wavefront", "shape": "spherical"})
    sx, sy = m["source"]
    assert all(_on_line((sx, sy), b, a) for a, b in m["rays"])  # radial rays


def test_field_lines_run_from_plus_to_minus():
    from features.witcards.engine.kit_physics import _E
    for charges in ([{"q": 1, "x": 0.35}, {"q": -1, "x": 0.65}], [{"q": 1, "x": 0.5}], [{"q": -1, "x": 0.5}]):
        _, m = _m({"family": "field", "charges": charges, "equipotentials": len(charges) > 1})
        assert m["arrows"]
        for x, y, ux, uy in m["arrows"]:
            ex, ey = _E(m["charges"], x, y)
            assert ex * ux + ey * uy > 0  # every arrow points along E
    _, m = _m({"family": "field", "charges": [{"q": -1, "x": 0.5}], "equipotentials": False})
    x, y, ux, uy = m["arrows"][0]
    assert ux * (240 - x) + uy * (160 - y) > 0  # toward a lone negative charge


def test_magnetic_field_right_hand_rule():
    _, m = _m({"family": "field", "kind": "wire", "current": "out"})
    assert all(a[2] == -1 for a in m["arrows"])  # out of the page: anticlockwise (leftward at the top)
    _, m = _m({"family": "field", "kind": "wire", "current": "in"})
    assert all(a[2] == 1 for a in m["arrows"])
    _, m = _m({"family": "field", "kind": "solenoid", "front": "up"})
    assert m["b_inside"] == -1 and m["north_x"] < 240  # front current up -> B to the left, N at the left end
    _, m = _m({"family": "field", "kind": "solenoid", "front": "down"})
    assert m["b_inside"] == 1 and m["north_x"] > 240


CYCLE = {"family": "pv", "states": [{"label": "A", "V": 1, "P": 4}, {"label": "B", "V": 2, "P": 2}, {"label": "C", "V": 2, "P": 1}, {"label": "D", "V": 1, "P": 1}],
         "processes": ["isothermal", "isochoric", "isobaric", "isochoric"]}


def test_pv_laws_and_the_sign_of_the_work():
    _, m = _m(CYCLE)
    iso = m["curves"][0]["pts"]
    assert all(abs(p * v - 4) < 1e-9 for v, p in iso)  # PV = const on the isotherm
    assert m["closed"] and m["work"] > 0  # clockwise -> work by the gas > 0
    rev = dict(CYCLE, states=CYCLE["states"][::-1], processes=["isobaric", "isochoric", "isothermal", "isochoric"])  # D→C→B→A→D
    _, m = _m(rev)
    assert m["work"] < 0
    assert pv_problems(dict(CYCLE, states=[dict(CYCLE["states"][0]), {"label": "B", "V": 2, "P": 3}] + CYCLE["states"][2:]))  # not an isotherm
    _, m = _m({"family": "pv", "states": [{"label": "A", "V": 1, "P": 4}, {"label": "B", "V": 2, "P": 4 * 0.5 ** 1.4}], "processes": ["adiabatic"]})
    assert all(abs(p * v ** 1.4 - 4) < 1e-9 for v, p in m["curves"][0]["pts"])


def test_modern_physics():
    _, m = _m({"family": "modern", "kind": "decay"})
    assert [round(r, 3) for _, r in m["marks"]] == [0.5, 0.25, 0.125]
    _, m = _m({"family": "modern", "kind": "decay_chain", "start": {"A": 238, "Z": 92}, "steps": ["alpha", "beta-", "beta-"]})
    assert m["chain"] == [(238, 92), (234, 90), (234, 91), (234, 92)]
    assert decay_step(14, 6, "beta-") == (14, 7) and decay_step(22, 11, "beta+") == (22, 10)
    _, m = _m({"family": "modern", "kind": "photoelectric_iv"})
    assert m["saturation"][0] > m["saturation"][1] > 0  # higher intensity, higher saturation; one stopping potential
    _, m = _m({"family": "modern", "kind": "photoelectric_ke"})
    assert m["threshold_x"] > 80 and m["slope"] > 0
