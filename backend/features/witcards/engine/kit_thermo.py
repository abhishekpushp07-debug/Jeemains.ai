"""Figure Kit: fluids, thermal properties, thermodynamics, kinetic theory, oscillations (Phase 62 batch 3).
Every printed number is computed by code from the spec's numbers (the card's own, enforced by the geometry gate)."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _box, _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
WATER = "#1F5FAD"


def _g3(v: float) -> str:
    if v == 0 or 1e-3 <= abs(v) < 1e5:
        return f"{v:.4g}"
    e = int(math.floor(math.log10(abs(v))))
    return f"{v / 10 ** e:.3g} × 10^{e}"


def _water(g: Svg, x, y, w, h):
    g.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{WATER}" fill-opacity="0.13"/>')
    g.line(x, y, x + w, y, BLUE, 1.6)
    g.see(x, y, x + w, y + h)


def _hydro(g: Svg, s: dict):
    """kind depth: P = P₀ + ρgh at depth h · manometer: U-tube level difference h, ΔP = ρgh · hydraulic: F₂ = F₁ A₂/A₁ ·
    venturi: A₁v₁ = A₂v₂, faster and lower pressure in the throat · capillary: rise h = 2T cos θ / (rρg) · drop: excess pressure
    2T/r (drop) or 4T/r (soap bubble)."""
    kind = s.get("kind", "depth")
    meta = {"kind": kind}
    if kind == "depth":
        g.poly([(120, 50), (120, 270), (360, 270), (360, 50)], "none", INK, 2.2, close=False)
        _water(g, 122, 80, 236, 188)
        g.circle(260, 200, 6, RED, RED)
        g.line(300, 80, 300, 200, ORANGE, 1.6)
        g.text(318, 145, s.get("h", "h"), 14, ORANGE, italic=True, avoid=True)
        rho, h, P0 = s.get("rho"), s.get("depth"), s.get("P0")
        lab = "P = P₀ + ρgh"
        if rho is not None and h is not None:
            gg = float(s.get("g", 9.8))
            P = float(P0 or 0) + float(rho) * gg * float(h)
            meta["P"] = P
            lab = f"P = {_g3(P)} Pa"
        g.text(240, 300, s.get("label", lab), 14, INK, weight=700, avoid=True)
        g.text(240, 36, s.get("note", "pressure depends only on depth"), 12, SOFT, avoid=True)
    elif kind == "manometer":
        g.path("M150,60 L150,250 Q150,280 180,280 L300,280 Q330,280 330,250 L330,60", INK, 2.2)
        g.see(150, 60, 330, 285)
        _water(g, 152, 170, 26, 108)
        _water(g, 302, 110, 26, 168)
        g.add(f'<rect x="178" y="250" width="124" height="28" fill="{WATER}" fill-opacity="0.13"/>')
        g.line(340, 110, 340, 170, ORANGE, 1.6)
        g.text(356, 142, s.get("h", "h"), 14, ORANGE, italic=True, avoid=True)
        g.arrow(165, 30, 165, 64, RED, 2.4)
        g.text(120, 30, s.get("gas", "gas P"), 13, RED, avoid=True)
        g.text(240, 312, s.get("note", "P − P₀ = ρgh"), 14, INK, weight=700, avoid=True)
    elif kind == "hydraulic":
        F1, A1, A2 = (s.get(k) for k in ("F1", "A1", "A2"))
        _water(g, 80, 180, 320, 90)
        g.add(f'<rect x="80" y="170" width="60" height="10" fill="{SOFT}"/><rect x="280" y="150" width="120" height="12" fill="{SOFT}"/>')
        g.see(80, 150, 400, 270)
        g.arrow(110, 110, 110, 166, RED, 3)
        g.arrow(340, 146, 340, 80, BLUE, 3.4)
        f2 = None if None in (F1, A1, A2) else float(F1) * float(A2) / float(A1)
        g.text(110, 96, s.get("F1_label", f"F₁ = {_g3(float(F1))} N" if F1 is not None else "F₁"), 13, RED, avoid=True)
        g.text(340, 66, s.get("F2_label", f"F₂ = {_g3(f2)} N" if f2 is not None else "F₂"), 13, BLUE, avoid=True)
        g.text(110, 296, "A₁", 13, SOFT)
        g.text(340, 296, "A₂", 13, SOFT)
        g.text(240, 30, s.get("note", "Pascal: F₁/A₁ = F₂/A₂"), 14, INK, weight=700, avoid=True)
        meta["F2"] = f2
    elif kind == "venturi":
        g.path("M60,110 L180,110 L240,140 L300,110 L420,110", INK, 2.2)
        g.path("M60,230 L180,230 L240,200 L300,230 L420,230", INK, 2.2)
        g.see(60, 110, 420, 230)
        g.arrow(80, 170, 150, 170, GREEN, 2.4)
        g.text(115, 154, "v₁", 13, GREEN)
        g.arrow(205, 170, 285, 170, GREEN, 3.4)
        g.text(245, 154, "v₂ > v₁", 13, GREEN, avoid=True)
        g.text(115, 260, "P₁", 13, RED)
        g.text(245, 260, "P₂ < P₁", 13, RED, avoid=True)
        v1, A1, A2 = (s.get(k) for k in ("v1", "A1", "A2"))
        if None not in (v1, A1, A2):
            meta["v2"] = float(v1) * float(A1) / float(A2)
            g.text(360, 290, f"v₂ = {_g3(meta['v2'])} m/s", 13, GREEN, avoid=True)
        g.text(240, 40, s.get("note", "A₁v₁ = A₂v₂;  P + ½ρv² = constant"), 14, INK, weight=700, avoid=True)
    elif kind == "capillary":
        _water(g, 80, 200, 320, 80)
        g.add(f'<rect x="226" y="80" width="28" height="200" fill="none" stroke="{INK}" stroke-width="2"/>')
        g.see(80, 80, 400, 280)
        g.add(f'<rect x="228" y="120" width="24" height="80" fill="{WATER}" fill-opacity="0.13"/>')
        g.path("M228,124 Q240,112 252,124", BLUE, 1.6)
        g.line(270, 120, 270, 200, ORANGE, 1.6)
        g.text(286, 162, s.get("h", "h"), 14, ORANGE, italic=True, avoid=True)
        g.text(240, 40, s.get("note", "h = 2T cos θ / (r ρ g)"), 14, INK, weight=700, avoid=True)
    else:  # drop / bubble
        bub = kind == "bubble"
        g.circle(240, 160, 90, "#E5ECF4" if not bub else "none", INK, 2.4)
        if bub:
            g.circle(240, 160, 84, "none", INK, 1.2)
        for a in range(0, 360, 45):
            r = math.radians(a)
            g.arrow(240 + 40 * math.cos(r), 160 + 40 * math.sin(r), 240 + 76 * math.cos(r), 160 + 76 * math.sin(r), RED, 1.6)
        g.text(240, 166, "P_in", 13, RED)
        g.text(240, 286, s.get("note", "excess pressure 4T/r (two surfaces)" if bub else "excess pressure 2T/r"), 14, INK, weight=700, avoid=True)
        meta["factor"] = 4 if bub else 2
    _m(g).update(meta)


def _expansion(g: Svg, s: dict):
    """Thermal expansion of a rod: L₀ at T₁ and L₀ + ΔL at T₂, ΔL = α L₀ ΔT (computed when alpha, L0, dT are given)."""
    g.add(f'<rect x="70" y="90" width="260" height="22" fill="#E5ECF4" stroke="{INK}" stroke-width="1.6"/>')
    g.add(f'<rect x="70" y="170" width="320" height="22" fill="#F6DED3" stroke="{INK}" stroke-width="1.6"/>')
    g.see(70, 90, 390, 192)
    g.text(200, 80, s.get("t1", "T₁"), 13, BLUE, avoid=True)
    g.text(230, 160, s.get("t2", "T₂ > T₁"), 13, RED, avoid=True)
    g.line(330, 112, 330, 200, SOFT, 1.2, dash=True)
    g.arrow(332, 210, 388, 210, ORANGE, 2)
    a, L0, dT = (s.get(k) for k in ("alpha", "L0", "dT"))
    dL = None if None in (a, L0, dT) else float(a) * float(L0) * float(dT)
    g.text(360, 232, s.get("dL", f"ΔL = {_g3(dL)} m" if dL is not None else "ΔL"), 13, ORANGE, avoid=True)
    g.text(240, 280, s.get("note", "ΔL = α L₀ ΔT"), 14, INK, weight=700, avoid=True)
    _m(g).update({"dL": dL})


def _conduction(g: Svg, s: dict):
    """Steady conduction through a slab (H = kAΔT/L) or a two-layer wall: junction temperature by code,
    T = (k₁T₁/L₁ + k₂T₂/L₂) / (k₁/L₁ + k₂/L₂) when T1, T2, k1, k2, L1, L2 are given."""
    two = s.get("kind", "slab") == "composite"
    g.add(f'<rect x="150" y="70" width="{90 if two else 180}" height="190" fill="#F6DED3" stroke="{INK}" stroke-width="1.6"/>')
    if two:
        g.add(f'<rect x="240" y="70" width="90" height="190" fill="#E5ECF4" stroke="{INK}" stroke-width="1.6"/>')
    g.see(150, 70, 330, 260)
    g.text(110, 160, s.get("hot", "T₁ (hot)"), 13, RED, avoid=True)
    g.text(376, 160, s.get("cold", "T₂ (cold)"), 13, BLUE, avoid=True)
    g.arrow(170, 290, 310, 290, ORANGE, 3)
    g.text(240, 312, s.get("H", "heat current H"), 13, ORANGE, avoid=True)
    meta = {}
    if two:
        vals = [s.get(k) for k in ("T1", "T2", "k1", "k2", "L1", "L2")]
        if None not in vals:
            T1, T2, k1, k2, L1, L2 = map(float, vals)
            Tj = (k1 * T1 / L1 + k2 * T2 / L2) / (k1 / L1 + k2 / L2)
            meta["Tj"] = Tj
            g.text(240, 56, f"junction {_g3(Tj)} °C", 13, INK, weight=700, avoid=True)
        g.text(195, 166, "k₁", 14, INK, italic=True)
        g.text(285, 166, "k₂", 14, INK, italic=True)
    g.text(240, 36, s.get("note", "H = k A (T₁ − T₂) / L" if not two else "same H through both layers (series)"), 13, SOFT, avoid=True)
    _m(g).update(meta)


def _thermometer(g: Svg, s: dict):
    """Celsius, Fahrenheit and Kelvin columns with one reading converted by code: F = 9C/5 + 32, K = C + 273.15."""
    C = s.get("C")
    if C is None and s.get("F") is not None:
        C = (float(s["F"]) - 32) * 5 / 9
    for k, (name, lo, hi) in enumerate((("°C", 0, 100), ("°F", 32, 212), ("K", 273.15, 373.15))):
        x = 110 + k * 130
        g.add(f'<rect x="{x - 12}" y="60" width="24" height="200" rx="12" fill="none" stroke="{INK}" stroke-width="1.8"/>')
        g.see(x - 12, 60, x + 12, 260)
        g.text(x, 46, name, 14, INK, weight=700)
        g.text(x + 44, 92, s.get(f"hi{k}", f"{hi:g}"), 11, SOFT)
        g.text(x + 44, 236, s.get(f"lo{k}", f"{lo:g}"), 11, SOFT)
        if C is not None:
            v = [float(C), float(C) * 9 / 5 + 32, float(C) + 273.15][k]
            frac = (v - lo) / (hi - lo)
            y = 230 - 140 * max(-0.1, min(1.1, frac))
            g.add(f'<rect x="{x - 6}" y="{y:.1f}" width="12" height="{254 - y:.1f}" rx="6" fill="{RED}" fill-opacity="0.75"/>')
            g.text(x, 290, f"{v:.4g}", 14, RED, weight=700)
    g.text(240, 318, s.get("note", "F = 9C/5 + 32,  K = C + 273.15"), 12, SOFT, avoid=True)
    _m(g).update({"C": None if C is None else float(C)})


def _engine(g: Svg, s: dict):
    """Heat engine (Q_H in from the hot reservoir, W out, Q_C to the cold one) or refrigerator (W in, heat pumped cold -> hot);
    efficiency η = W/Q_H = 1 − Q_C/Q_H, COP = Q_C/W, computed when QH and QC are given."""
    fridge = s.get("kind", "engine") == "fridge"
    _box(g, 150, 30, 180, 44, "#F6DED3")
    g.text(240, 58, s.get("hot", "hot reservoir T_H"), 13, RED, weight=700)
    _box(g, 150, 246, 180, 44, "#E5ECF4")
    g.text(240, 274, s.get("cold", "cold reservoir T_C"), 13, BLUE, weight=700)
    g.circle(240, 160, 38, "#FFF6E8", INK, 2)
    g.text(240, 165, "fridge" if fridge else "engine", 12, INK, weight=700)
    QH, QC = s.get("QH"), s.get("QC")
    num = None not in (QH, QC)
    if fridge:
        g.arrow(240, 244, 240, 200, BLUE, 3)
        g.arrow(240, 120, 240, 76, RED, 3)
        g.arrow(360, 160, 280, 160, ORANGE, 3)
    else:
        g.arrow(240, 76, 240, 120, RED, 3)
        g.arrow(240, 200, 240, 244, BLUE, 3)
        g.arrow(280, 160, 360, 160, ORANGE, 3)
    g.text(290, 102, s.get("QH_label", f"Q_H = {_g3(float(QH))} J" if num else "Q_H"), 13, RED, avoid=True)
    g.text(290, 226, s.get("QC_label", f"Q_C = {_g3(float(QC))} J" if num else "Q_C"), 13, BLUE, avoid=True)
    W = float(QH) - float(QC) if num else None
    g.text(400, 146, s.get("W_label", f"W = {_g3(W)} J" if num else "W"), 13, ORANGE, avoid=True)
    meta = {"W": W}
    if num:
        if fridge:
            meta["cop"] = float(QC) / W
            g.text(240, 316, f"COP = Q_C / W = {_g3(meta['cop'])}", 13, INK, weight=700, avoid=True)
        else:
            meta["eta"] = W / float(QH)
            g.text(240, 316, f"η = W / Q_H = {_g3(meta['eta'])}", 13, INK, weight=700, avoid=True)
    _m(g).update(meta)


def _gasbox(g: Svg, s: dict):
    """Kinetic theory: molecules with random velocities in a box; one molecule hits the wall: Δp = 2mvₓ (into the wall),
    P = ⅓ nm v̄²; molecule positions are a fixed pseudo-random layout."""
    g.add(f'<rect x="90" y="50" width="300" height="220" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    g.see(90, 50, 390, 270)
    rnd = [(0.12, 0.2, 30), (0.3, 0.7, 200), (0.5, 0.35, 120), (0.7, 0.8, 300), (0.25, 0.45, 75), (0.62, 0.15, 250), (0.42, 0.85, 20),
           (0.82, 0.45, 160)]
    for fx, fy, a in rnd:
        x, y = 100 + fx * 260, 60 + fy * 190
        g.circle(x, y, 6, BLUE, BLUE)
        r = math.radians(a)
        g.arrow(x, y, x + 26 * math.cos(r), y - 26 * math.sin(r), GREEN, 1.6)
    g.circle(370, 160, 7, RED, RED)
    g.arrow(366, 172, 330, 196, GREEN, 2)
    g.text(320, 214, "rebounds", 11, SOFT)
    g.text(436, 150, s.get("dp", "Δp = 2mvₓ"), 13, RED, avoid=True)
    g.text(240, 300, s.get("note", "P = ⅓ n m v̄² (from wall collisions)"), 14, INK, weight=700, avoid=True)
    _m(g).update({"wall_dp_factor": 2})


def _pendulum(g: Svg, s: dict):
    """Simple pendulum: length L, displaced by θ; weight mg, tension T, restoring component mg sin θ toward the mean position;
    T = 2π√(L/g) computed when L and g are given."""
    th = math.radians(float(s.get("angle", 20)))
    px, py, L = 240, 40, 200
    bx, by = px + L * math.sin(th), py + L * math.cos(th)
    g.line(160, py, 320, py, INK, 3)
    g.line(px, py, px, py + L + 20, SOFT, 1.2, dash=True)
    g.line(px, py, bx, by, INK, 1.8)
    g.circle(bx, by, 14, "#E5ECF4", INK, 2)
    g.arrow(bx, by + 14, bx, by + 70, RED, 2.6)
    g.text(bx + 22, by + 64, "mg", 13, RED, italic=True, avoid=True)
    g.arrow(bx - 6, by - 12, bx - 0.35 * L * math.sin(th) - 6, by - 0.35 * L * math.cos(th) - 12, BLUE, 2.4)
    g.text(bx - 40, by - 60, "T", 13, BLUE, italic=True, avoid=True)
    g.arrow(bx - 16, by + 4, bx - 16 - 50 * math.cos(th), by + 4 + 50 * math.sin(th), ORANGE, 2.4)
    g.text(bx - 80, by + 40, "mg sin θ", 12, ORANGE, avoid=True)
    g.text(px + 14, py + 60, "θ", 14, ORANGE, italic=True)
    g.text(px - 30, py + L / 2, s.get("L_label", "L"), 14, INK, italic=True, avoid=True)
    meta = {"restoring": "toward mean"}
    if s.get("L") is not None:
        T = 2 * math.pi * math.sqrt(float(s["L"]) / float(s.get("g", 9.8)))
        meta["T"] = T
        g.text(400, 280, f"T = {T:.3g} s", 14, INK, weight=700, avoid=True)
    else:
        g.text(400, 280, s.get("note", "T = 2π√(L/g)"), 14, INK, weight=700, avoid=True)
    _m(g).update(meta)


def _shm(g: Svg, s: dict):
    """kind spring: block on a spring displaced by x; the spring force F = −kx points back toward x = 0 (meaning: restoring);
    T = 2π√(m/k) computed when m and k are given. kind circle: SHM as the projection of uniform circular motion, x = A cos ωt."""
    if s.get("kind", "spring") == "circle":
        cx, cy, A = 200, 160, 100
        g.circle(cx, cy, A, "none", SOFT, 1.6, dash=True)
        t = math.radians(float(s.get("phase", 50)))
        px, py = cx + A * math.cos(t), cy - A * math.sin(t)
        g.line(cx, cy, px, py, INK, 1.6)
        g.circle(px, py, 7, BLUE, BLUE)
        g.line(px, py, px, cy + A + 30, SOFT, 1.2, dash=True)
        g.line(cx - A - 20, cy + A + 30, cx + A + 20, cy + A + 30, INK, 2)
        g.circle(px, cy + A + 30, 7, RED, RED)
        g.text(px, cy + A + 54, "x = A cos ωt", 13, RED, avoid=True)
        g.text(cx + 30, cy - 10, "ωt", 13, ORANGE, italic=True)
        g.text(cx + A + 60, cy, "A", 13, INK, italic=True, avoid=True)
        _m(g).update({"kind": "circle"})
        return
    xd = float(s.get("x_sign", 1))
    wall, x0 = 60, 260
    g.line(wall, 80, wall, 240, INK, 4)
    g.line(wall, 240, 420, 240, INK, 2)
    bx = x0 + 50 * (1 if xd > 0 else -1)
    pts = [(wall, 200)] + [(wall + (bx - wall - 30) * k / 12, 200 + (12 if k % 2 else -12) * (0 < k < 12)) for k in range(1, 13)]
    g.poly(pts, close=False, c=SOFT, sw=2)
    g.add(f'<rect x="{bx - 30}" y="170" width="60" height="60" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    g.see(bx - 30, 170, bx + 30, 230)
    g.line(x0, 150, x0, 250, SOFT, 1.2, dash=True)
    g.text(x0, 140, "x = 0", 12, SOFT)
    g.arrow(x0, 262, bx, 262, BLUE, 1.8)
    g.text((x0 + bx) / 2, 282, "x", 13, BLUE, italic=True)
    g.arrow(bx, 110, bx - 70 * (1 if xd > 0 else -1), 110, RED, 3)
    g.text(bx - 36 * (1 if xd > 0 else -1), 90, "F = −kx", 13, RED, avoid=True)
    meta = {"force_dir": "left" if xd > 0 else "right"}
    if s.get("m") is not None and s.get("k") is not None:
        meta["T"] = 2 * math.pi * math.sqrt(float(s["m"]) / float(s["k"]))
        g.text(240, 40, f"T = 2π√(m/k) = {meta['T']:.3g} s", 14, INK, weight=700, avoid=True)
    else:
        g.text(240, 40, s.get("note", "restoring force: toward x = 0"), 13, SOFT, avoid=True)
    _m(g).update(meta)


NEW = {"hydro": _hydro, "expansion": _expansion, "conduction": _conduction, "thermometer": _thermometer, "engine": _engine,
       "gasbox": _gasbox, "pendulum": _pendulum, "shm": _shm}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
