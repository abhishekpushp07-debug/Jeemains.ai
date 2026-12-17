"""Phase 62: mechanics / gravitation / elasticity / kinematics templates - physics computed by code, collision-free."""
import math

from features.witcards.engine import kit


def _g(spec):
    g = kit.layout(spec)
    assert kit.collisions(g) == [], kit.collisions(g)[:2]
    return g.meta


def test_torque_lever_arm_and_sense():
    assert _g({"family": "torque", "angle": 90})["lever_fraction"] == 1.0
    assert abs(_g({"family": "torque", "angle": 30})["lever_fraction"] - 0.5) < 1e-6
    assert _g({"family": "torque", "angle": 60, "dir": "up"})["sense"] == "ccw"
    assert _g({"family": "torque", "angle": 60, "dir": "down"})["sense"] == "cw"
    _g({"family": "torque", "couple": True})


def test_rolling_contact_point_at_rest():
    m = _g({"family": "rollslip"})
    assert (m["top"], m["centre"], m["contact"], m["omega"]) == (2, 1, 0, "cw")
    assert _g({"family": "rollslip", "dir": "left"})["omega"] == "ccw"


def test_moment_of_inertia_formulas():
    for shape, k in (("ring", 1), ("disc", 0.5), ("rod_centre", 1 / 12), ("rod_end", 1 / 3), ("sphere", 0.4)):
        assert abs(_g({"family": "moi", "shape": shape})["k"] - k) < 1e-9
    assert _g({"family": "moi", "shape": "disc", "parallel_d": True})["parallel"]


def test_angular_momentum_right_hand_rule():
    assert _g({"family": "angmom", "spin": "ccw"})["L"] == "up"
    assert _g({"family": "angmom", "spin": "cw"})["L"] == "down"


def test_centre_of_mass():
    assert _g({"family": "com", "masses": [{"m": 2, "x": 0}, {"m": 3, "x": 4}]})["com"] == 2.4


def test_kepler_ellipse_and_escape():
    m = _g({"family": "orbit", "e": 0.5})
    assert m["focus_x"] > 0 and abs(m["r_max"] / m["r_min"] - 3) < 1e-9  # (1 + e)/(1 - e)
    assert abs(_g({"family": "escape"})["ratio"] - math.sqrt(2)) < 1e-12


def test_projectile_range_height():
    m = _g({"family": "projectile", "u": 20, "angle": 45, "g": 10})
    assert abs(m["R"] - 40) < 1e-9 and abs(m["H"] - 10) < 1e-9


def test_rain_umbrella():
    m = _g({"family": "relvel", "v_rain": 3, "v_man": 4})
    assert abs(m["rel"] - 5) < 1e-12 and abs(m["angle"] - math.degrees(math.atan(4 / 3))) < 1e-9


def test_wire_and_deformation():
    assert _g({"family": "wire"})["load_dir"] == "down"
    assert _g({"family": "deform"})["displaced"] == "top"
    assert _g({"family": "deform", "kind": "bulk"})["volume"] == "smaller"


def test_cross_beam_and_more():
    assert _g({"family": "cross"})["z"] == "out" and _g({"family": "cross", "order": "b×a"})["z"] == "in"
    m = _g({"family": "beam", "length": 4, "pivot": 2, "forces": [{"x": 0, "F": -30}, {"x": 4, "F": -20}, {"x": 3, "F": -10}]})
    assert m["net_torque"] == 10.0  # 2·30 − 2·20 − 1·10, anticlockwise positive
    assert _g({"family": "vcircle"})["ratio_sq"] == 5
    assert _g({"family": "collision2d"})["v2_down"]
    assert _g({"family": "satellite"})["force"] == "inward"
    assert _g({"family": "shell"})["inside"] == 0


def test_leftover_templates():  # root (post-batch-2): the named leftovers, physics by code
    m = _g({"family": "moduli", "Y": 200, "nu": 0.3})
    assert abs(m["B"] - 200 / 1.2) < 1e-9 and abs(m["G"] - 200 / 2.6) < 1e-9  # Y = 3B(1 − 2ν) = 2G(1 + ν)
    assert _g({"family": "moduli"})["B"] is None
    c, s = _g({"family": "beamsag", "support": "cantilever"}), _g({"family": "beamsag"})
    assert (c["coef"], c["max_at"], s["coef"], s["max_at"]) == (3, "end", 48, "centre") and c["sag_max"] > 0 < s["sag_max"]
    ib = _g({"family": "ibeam", "b": 10, "d": 20, "t": 2, "f": 2})
    assert ib["area"] == 72 and ib["I_ibeam"] == (10 * 20 ** 3 - 8 * 16 ** 3) / 12 and ib["ratio"] > 1  # flanges beat a solid bar
    assert abs(_g({"family": "comcont"})["X_over_L"] - 2 / 3) < 1e-12
    assert abs(_g({"family": "comcont", "n": 0})["X_over_L"] - 0.5) < 1e-12
    for kind, f in (("semi_ring", 2 / math.pi), ("semi_disc", 4 / (3 * math.pi)), ("hemisphere", 3 / 8), ("hemi_shell", 0.5)):
        assert abs(_g({"family": "comcont", "kind": kind})["y_over_R"] - f) < 1e-12
    assert _g({"family": "crossgrid", "A": [1, 2, 3], "B": [4, 5, 6]})["C"] == [-3, 6, -3]
    assert _g({"family": "crossgrid", "A": [1, 0, 0], "B": [0, 1, 0]})["C"] == [0, 0, 1]  # î × ĵ = k̂
    assert _g({"family": "cavendish"})["couple"]
    t = _g({"family": "transfer", "r1": 1, "r2": 2})
    assert t["a"] == 1.5 and t["work_coef"] == 0.25 and t["ecx_offset"] < 0  # ellipse tangent to both circles
    assert _g({"family": "power"})["hp_W"] == 746
    assert _g({"family": "power", "kind": "rating", "P": 60, "hours": 5})["kWh"] == 0.3


def test_raw_shapes_inside_the_frame():  # raw <rect>/<path> shapes register their extent, so the auto-frame never cuts them
    for sp in ({"family": "comcont", "kind": "semi_disc"}, {"family": "power", "kind": "rating"}, {"family": "ibeam"}, {"family": "beamsag", "support": "cantilever"}):
        g = kit.layout(sp)
        assert g.box[0] <= 90 - 4 or sp["family"] != "comcont"
        assert g.box[0] < 70 if sp["family"] in ("power", "beamsag") else True
