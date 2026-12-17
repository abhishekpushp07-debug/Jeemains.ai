"""Phase 62 (root): Motion in a Straight Line $0-AI figure pass - text-structured figures above the 5 % cap replaced by hand-made
Kit specs from each card's own numbers (only the per-card vision judge spends).
    cd /app/backend && python -m features.witcards.engine.fix62misl"""
from . import fix62units as U

CH = "jee-phy-11-motion-in-a-straight-line"
GR = lambda xl, x1, yl, y1, curves, **k: {"family": "graph", "x": {"label": xl, "min": 0, "max": x1}, "y": {"label": yl, "min": 0, "max": y1},
                                          "curves": curves, **k}
SPECS = {
    "021": GR("t (s)", 6, "v (m/s)", 12, [{"fn": "10+0*x", "label": "v = 10 m/s"}], shade={"fn": "10+0*x", "from": 0, "to": 5, "label": "area = 50 m"}),
    "034": GR("t (s)", 3, "v (m/s)", 16, [{"fn": "5+3*x", "label": "v = 5 + 3t"}], points=[{"x": 2, "y": 11, "label": "v = 11 m/s at 2 s"}]),
    "035": GR("t (s)", 3, "x (m)", 28, [{"fn": "2*x+2*x**2", "label": "x = 2t + 2t²"}], points=[{"x": 3, "y": 24, "label": "x = 24 m"}]),
    "044": GR("t (s)", 2.4, "v (m/s)", 22, [{"fn": "20-10*x", "label": "v = 20 − 10t"}], shade={"fn": "20-10*x", "from": 0, "to": 2, "label": "area = H = 20 m"}),
    "047": GR("", 4, "metres", 12, [], bars=[{"x": 1, "y": 10, "label": "path length 10 m"}, {"x": 3, "y": 0.15, "label": "|displacement| 0 m"}]),
    "050": GR("t (s)", 20, "v (m/s)", 70, [{"fn": "50+0*x", "label": "average 50 m/s"}],
              bars=[{"x": 5, "y": 40, "label": "40 m/s"}, {"x": 15, "y": 60, "label": "60 m/s"}]),
    "051": GR("leg of the trip", 6, "speed (km/h)", 36, [{"fn": "24+0*x", "label": "2v₁v₂/(v₁+v₂) = 24 km/h"}],
              bars=[{"x": 1.5, "y": 20, "label": "v₁ = 20 (A→B)"}, {"x": 3.8, "y": 30, "label": "v₂ = 30 (B→A)"}]),
    "056": {"family": "mechanics", "surface": {"type": "floor"},
            "bodies": [{"id": "A", "shape": "car", "label": "A", "on": "surface", "t": 0.22}, {"id": "B", "shape": "car", "label": "B", "on": "surface", "t": 0.78}],
            "forces": [{"on": "A", "dir": "right", "label": "", "kind": "velocity", "len": 0.45}, {"on": "B", "dir": "left", "label": "", "kind": "velocity", "len": 0.45}],
            "notes": [{"x": 0.5, "y": 0.1, "text": "closing speed 10 + 15 = 25 m/s"}, {"x": 0.3, "y": 0.55, "text": "v_A = 10 m/s →"},
                      {"x": 0.7, "y": 0.55, "text": "← v_B = 15 m/s"}]},
    "048": GR("origin", 5, "Δx (m)", 5, [], bars=[{"x": 1, "y": 3, "label": "origin O"}, {"x": 2.6, "y": 3, "label": "origin O′"}],
              points=[{"x": 1, "y": 3.6, "label": "5 − 2 = 3 m"}, {"x": 2.6, "y": 3.6, "label": "6 − 3 = 3 m"}]),
    "049": GR("part", 6.5, "distance (km)", 180, [], bars=[{"x": 1.2, "y": 150, "label": "3 h"},
              {"x": 3, "y": 2, "label": "1 h stop"}, {"x": 4.8, "y": 50, "label": "1 h"}],
              points=[{"x": 1.2, "y": 160, "label": "150 km"}, {"x": 4.8, "y": 62, "label": "50 km"}]),
}

if __name__ == "__main__":
    U.main(CH, "wc-phy11-miasl-v3-", SPECS, f"/app/memory/product/phase62/{CH}.json")
