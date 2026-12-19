"""Chemistry kit 7 (Solutions gaps from the pre-flight): concentration units, vapour-pressure lowering, ΔTb / ΔTf on vapour-pressure
curves, van't Hoff factor, reverse osmosis, tonicity. Computed by code."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}")


def _concunits(g: Svg, s: dict):
    """One solution, every NCERT concentration unit computed: w/w %, mole fraction, molarity (needs density), molality, ppm."""
    m2, M2, m1, M1 = float(s.get("solute_g", 10)), float(s.get("solute_M", 58.5)), float(s.get("solvent_g", 90)), float(s.get("solvent_M", 18))
    d = float(s.get("density", 1.05))
    n2, n1 = m2 / M2, m1 / M1
    V = (m1 + m2) / d / 1000
    rows = [("mass %", f"{100 * m2 / (m1 + m2):.3g} %"), ("mole fraction x₂", f"{n2 / (n1 + n2):.3g}"), ("molality m", f"{n2 / (m1 / 1000):.3g} mol/kg"),
            ("molarity M", f"{n2 / V:.3g} mol/L"), ("ppm (by mass)", sci(1e6 * m2 / (m1 + m2)))]
    g.text(240, 40, f"{fmt(m2)} g solute (M = {fmt(M2)}) in {fmt(m1)} g solvent (M = {fmt(M1)}), density {fmt(d)} g/mL", 12, INK, weight=700)
    for k, (a, b) in enumerate(rows):
        y = 84 + k * 40
        g.line(70, y - 24, 410, y - 24, SOFT, 0.8)
        g.text(90, y, a, 13, INK, "start", weight=700), g.text(390, y, b, 13, RED, "end", weight=700)
    g.text(240, 300, "molality uses kg of solvent (no T dependence); molarity uses litres of solution", 11, SOFT)
    _m(g).update({"x2": n2 / (n1 + n2), "molality": n2 / (m1 / 1000), "molarity": n2 / V})


def _vplower(g: Svg, s: dict):
    """Raoult for a non-volatile solute: (p° − p)/p° = x₂; molar mass of the solute from the measured lowering (dilute: x₂ ≈ n₂/n₁)."""
    p0, x2 = float(s.get("p0", 23.8)), float(s.get("x2", 0.02))
    p = p0 * (1 - x2)
    for k, (lab, v, c) in enumerate((("pure solvent p°", p0, BLUE), ("solution p", p, RED))):
        hgt = 180 * v / p0
        g.add(f'<rect x="{130 + k * 140}" y="{250 - hgt:.1f}" width="80" height="{hgt:.1f}" fill="{c}" fill-opacity="0.75"/>')
        g.text(170 + k * 140, 242 - hgt, f"{fmt(v)}", 13, c, weight=700), g.text(170 + k * 140, 270, lab, 11, INK, weight=700)
    g.text(240, 30, f"relative lowering (p° − p)/p° = x₂ = {fmt(x2)}", 14, INK, weight=700)
    msg = f"Δp = {fmt(p0 - p)} (same units as p°)"
    if s.get("w2") and s.get("w1") and s.get("M1"):
        M2 = float(s["w2"]) * float(s["M1"]) / (x2 * float(s["w1"]))
        msg += f"; M₂ = w₂M₁/(x₂w₁) = {fmt(M2)} g/mol"
        _m(g).update({"M2": M2})
    g.text(240, 296, msg, 12, RED, weight=700)


def _vpcurves(g: Svg, s: dict):
    """Vapour pressure vs T for solvent and solution: the solution's curve lies lower, so it boils higher (ΔTb = Kb·m) and freezes lower
    (ΔTf = Kf·m) - computed for water (Kb 0.52, Kf 1.86 K kg/mol) or the card's K values and molality."""
    m, Kb, Kf = float(s.get("molality", 1.0)), float(s.get("Kb", 0.52)), float(s.get("Kf", 1.86))
    i = float(s.get("i", 1))
    dTb, dTf = i * Kb * m, i * Kf * m
    X, Y = _axes(g, 60, 40, 370, 210, (0, 10), (0, 10), "T", "vapour pressure")
    solv = lambda t: 0.5 + 0.09 * t * t
    sol = lambda t: solv(t) * 0.85
    g.poly([(X(t / 10), Y(solv(t / 10))) for t in range(5, 100)], close=False, c=BLUE, sw=2.2)
    g.poly([(X(t / 10), Y(sol(t / 10))) for t in range(5, 100)], close=False, c=RED, sw=2.2)
    p_atm = solv(7.0)
    t_sol = math.sqrt((p_atm / 0.85 - 0.5) / 0.09)
    g.line(60, Y(p_atm), 430, Y(p_atm), SOFT, 1, dash=True), g.text(66, Y(p_atm) - 6, "1 atm", 10, SOFT, "start")
    g.line(X(7.0), Y(p_atm), X(7.0), 250, BLUE, 1, dash=True), g.line(X(t_sol), Y(p_atm), X(t_sol), 250, RED, 1, dash=True)
    g.text(X(7.0) - 4, 266, "Tb°", 10, BLUE, "end"), g.text(X(t_sol) + 4, 266, "Tb", 10, RED, "start")
    g.text(250, 60, "solvent", 11, BLUE, "start", weight=700), g.text(X(4.5), Y(sol(4.5)) + 20, "solution", 11, RED, "start", weight=700)
    g.text(240, 296, f"ΔTb = i·Kb·m = {fmt(dTb)} K;  ΔTf = i·Kf·m = {fmt(dTf)} K", 13, INK, weight=700)
    _m(g).update({"dTb": dTb, "dTf": dTf})


def _vanthoff(g: Svg, s: dict):
    """van't Hoff factor: dissociation into n ions with degree α → i = 1 + α(n − 1); association of n molecules → i = 1 − α(1 − 1/n)."""
    kind, n, a = s.get("kind", "dissociation"), int(s.get("n", 2)), float(s.get("alpha", 1.0))
    i = 1 + a * (n - 1) if kind == "dissociation" else 1 - a * (1 - 1 / n)
    g.text(240, 40, f"{s.get('solute', 'NaCl' if kind == 'dissociation' else 'CH₃COOH in benzene')}: {kind}, n = {n}, α = {fmt(a)}", 13, INK, weight=700)
    base = 10 if i <= 2 else 5
    before, after = base, base * i
    for k, (lab, cnt, c) in enumerate((("before", before, BLUE), ("after", after, RED))):
        x0 = 80 + k * 200
        g.add(f'<rect x="{x0}" y="80" width="140" height="140" fill="none" stroke="{SOFT}" stroke-width="1.6"/>')
        for j in range(int(round(cnt))):
            g.circle(x0 + 18 + (j % 5) * 26, 100 + (j // 5) * 26, 8, c, c)
        g.text(x0 + 70, 240, f"{lab}: {fmt(cnt)} particles", 11, INK, weight=700)
    g.text(240, 290, f"i = {'1 + α(n − 1)' if kind == 'dissociation' else '1 − α(1 − 1/n)'} = {fmt(i)}" + (" (> 1)" if i > 1 else " (< 1)" if i < 1 else ""), 14, RED, weight=700)
    _m(g).update({"i": i})


def _tonicity(g: Svg, s: dict):
    """A cell in hypotonic / isotonic / hypertonic solution: net water flow by osmosis (in, none, out) and the cell's response."""
    k = s.get("kind")
    for j, (name, flow, r) in enumerate((("hypotonic", 1, 36), ("isotonic", 0, 30), ("hypertonic", -1, 22))):
        cx = 90 + j * 150
        sel = k == name
        g.add(f'<rect x="{cx - 60}" y="80" width="120" height="120" fill="{BLUE}" fill-opacity="0.08" stroke="{RED if sel else SOFT}" stroke-width="{3 if sel else 1.2}"/>')
        g.circle(cx, 140, r, "#F6E3E3", RED, 2)
        if flow:
            for a in (0, 90, 180, 270):
                ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
                p, q = (r + 20, r + 4) if flow > 0 else (r + 4, r + 20)
                g.arrow(cx + ux * p, 140 + uy * p, cx + ux * q, 140 + uy * q, BLUE, 1.8)
        g.text(cx, 222, name, 12, RED if sel else INK, weight=700)
        g.text(cx, 242, ["water in: swells", "no net flow", "water out: shrinks"][j], 11, SOFT)
    g.text(240, 50, "water moves from lower to higher solute concentration", 13, INK, weight=700)


def _revosmosis(g: Svg, s: dict):
    """Reverse osmosis: an applied pressure greater than π pushes water out of the solution through the membrane (desalination)."""
    pi = float(s.get("pi_bar", 25))
    P = float(s.get("P_bar", 40))
    g.add('<path d="M 120 80 L 120 240 L 360 240 L 360 80" fill="none" stroke="#1F2937" stroke-width="2.4"/>')
    g.line(240, 120, 240, 240, ORANGE, 3, dash=True), g.text(250, 126, "membrane", 11, ORANGE, "start")
    g.add(f'<rect x="122" y="140" width="116" height="98" fill="{RED}" fill-opacity="0.18"/>'), g.add(f'<rect x="242" y="160" width="116" height="78" fill="{BLUE}" fill-opacity="0.18"/>')
    g.text(180, 190, "sea water", 12, RED, weight=700), g.text(300, 200, "fresh water", 12, BLUE, weight=700)
    g.arrow(180, 70, 180, 132, INK, 3), g.text(190, 70, f"P = {fmt(P)} bar", 12, INK, "start", weight=700)
    flows = P > pi
    (g.arrow(204, 226, 276, 226, BLUE, 2.4) if flows else g.arrow(276, 226, 204, 226, BLUE, 2.4))
    g.text(240, 290, (f"P > π = {fmt(pi)} bar → water flows out of the solution (reverse osmosis)" if flows else
                      f"P < π = {fmt(pi)} bar → ordinary osmosis into the solution"), 12, RED, weight=700)


NEW = {"concunits": _concunits, "vplower": _vplower, "vpcurves": _vpcurves, "vanthoff": _vanthoff, "tonicity": _tonicity, "revosmosis": _revosmosis}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
