"""Phase 62 batch 3 templates: fluids, thermal, thermodynamics, kinetic theory, oscillations - physics by code, collision-free."""
import math

from features.witcards.engine import kit
from features.witcards.engine.geomgate import geometry_problems


def _g(spec):
    g = kit.layout(spec)
    assert kit.collisions(g) == [], kit.collisions(g)[:2]
    return g.meta


def test_fluids():
    assert _g({"family": "hydro", "kind": "depth", "rho": 1000, "depth": 10, "P0": 100000, "g": 9.8})["P"] == 198000
    assert _g({"family": "hydro", "kind": "hydraulic", "F1": 100, "A1": 0.01, "A2": 0.5})["F2"] == 5000
    assert _g({"family": "hydro", "kind": "venturi", "v1": 2, "A1": 4, "A2": 1})["v2"] == 8  # continuity
    assert _g({"family": "hydro", "kind": "bubble"})["factor"] == 4 and _g({"family": "hydro", "kind": "drop"})["factor"] == 2
    for k in ("manometer", "capillary"):
        _g({"family": "hydro", "kind": k})


def test_thermal():
    assert abs(_g({"family": "expansion", "alpha": 1.2e-5, "L0": 2, "dT": 50})["dL"] - 1.2e-3) < 1e-12
    assert abs(_g({"family": "conduction", "kind": "composite", "T1": 100, "T2": 0, "k1": 200, "k2": 50, "L1": 0.1, "L2": 0.1})["Tj"] - 80) < 1e-9
    assert _g({"family": "thermometer", "F": 212})["C"] == 100
    m = _g({"family": "engine", "QH": 1000, "QC": 600})
    assert m["W"] == 400 and m["eta"] == 0.4
    assert _g({"family": "engine", "kind": "fridge", "QH": 500, "QC": 400})["cop"] == 4
    assert _g({"family": "gasbox"})["wall_dp_factor"] == 2


def test_oscillations():
    assert abs(_g({"family": "pendulum", "L": 1, "g": 9.8})["T"] - 2 * math.pi * math.sqrt(1 / 9.8)) < 1e-12
    assert _g({"family": "pendulum"})["restoring"] == "toward mean"
    m = _g({"family": "shm", "m": 1, "k": 100})
    assert m["force_dir"] == "left" and abs(m["T"] - 2 * math.pi / 10) < 1e-12  # displaced right -> F = −kx points left
    assert _g({"family": "shm", "x_sign": -1})["force_dir"] == "right"
    _g({"family": "shm", "kind": "circle"})


def test_batch3_templates_take_the_cards_numbers():
    c = {"example": "A 2 m steel rod (α = 1.2 × 10⁻⁵ /°C) is heated by 50 °C: ΔL = 1.2 × 10⁻³ m."}
    assert geometry_problems(c, {"family": "expansion", "alpha": 1.2e-5, "L0": 2, "dT": 50}) == []
    assert geometry_problems(c, {"family": "expansion", "alpha": 3.6e-5, "L0": 2, "dT": 50})
    e = {"example": "An engine takes 1000 J and rejects 600 J: W = 400 J, η = 0.4."}
    assert geometry_problems(e, {"family": "engine", "QH": 1000, "QC": 600}) == []
    assert geometry_problems(e, {"family": "engine", "QH": 1000, "QC": 700})
