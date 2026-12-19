"""Chemistry kit 9 (Chemical Kinetics gaps from the pre-flight): rate in terms of every species, order from initial-rate data, units of
k, integrated rate plots with t½, average vs instantaneous rate (true tangent), Maxwell–Boltzmann fraction above Ea, collision
orientation. Every number is computed by code."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
SUP = str.maketrans("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")
g3 = lambda x: f"{x:.3g}"  # noqa: E731


def _ratelaw(g: Svg, s: dict):
    """aA + bB → cC + dD: rate = −(1/a)Δ[A]/Δt = −(1/b)Δ[B]/Δt = (1/c)Δ[C]/Δt …; from one species' rate every other is computed."""
    sp = s.get("species") or [["HI", 2, "r"], ["H₂", 1, "p"], ["I₂", 1, "p"]]
    known, val = s.get("known", sp[0][0]), float(s.get("value", 1.0e-3))
    coef = {n: float(c) for n, c, _ in sp}
    r = val / coef[known]
    lhs = " + ".join(f"{int(c) if c != 1 else ''}{n}" for n, c, k in sp if k == "r")
    rhs = " + ".join(f"{int(c) if c != 1 else ''}{n}" for n, c, k in sp if k == "p")
    g.text(240, 40, f"{lhs} → {rhs}", 18, INK, weight=700)
    g.text(240, 74, "rate = " + " = ".join(f"{'−' if k == 'r' else ''}{'' if c == 1 else f'(1/{int(c)})'}d[{n}]/dt" for n, c, k in sp), 12, INK)
    for j, (n, c, k) in enumerate(sp):
        y = 120 + j * 34
        g.text(110, y, f"{'−' if k == 'r' else '+'}d[{n}]/dt", 13, INK, "start", weight=700)
        g.text(370, y, f"{g3(r * c)} mol L⁻¹ s⁻¹", 13, RED if n == known else BLUE, "end", weight=700)
    g.text(240, 140 + len(sp) * 34, f"rate of reaction = {g3(r)} mol L⁻¹ s⁻¹ (each species ÷ its coefficient)", 12, RED, weight=700)
    _m(g).update({"rate": r})


def _initrates(g: Svg, s: dict):
    """Initial-rate method: vary one concentration at a time; order in each reactant = log(r₂/r₁)/log(c₂/c₁), then k and its units."""
    rows = s.get("rows") or [[0.1, 0.1, 2.0e-3], [0.2, 0.1, 4.0e-3], [0.1, 0.2, 8.0e-3]]
    A, B = s.get("a", "A"), s.get("b", "B")
    x = round(math.log(rows[1][2] / rows[0][2]) / math.log(rows[1][0] / rows[0][0]), 2)
    y = round(math.log(rows[2][2] / rows[0][2]) / math.log(rows[2][1] / rows[0][1]), 2)
    k = rows[0][2] / (rows[0][0] ** x * rows[0][1] ** y)
    n = x + y
    for j, h in enumerate(("exp", f"[{A}]₀", f"[{B}]₀", "initial rate")):
        g.text(70 + j * 105, 50, h, 12, INK, weight=700)
    for i, (a, b, r) in enumerate(rows):
        yy = 82 + i * 30
        for j, v in enumerate((str(i + 1), g3(a), g3(b), f"{r:.2e}")):
            g.text(70 + j * 105, yy, v, 12, INK)
    g.line(30, 60, 450, 60, SOFT, 1)
    g.text(240, 196, f"order in {A}: log({g3(rows[1][2] / rows[0][2])})/log({g3(rows[1][0] / rows[0][0])}) = {x:g};  order in {B}: {y:g}", 12, BLUE, weight=700)
    unit = {0: "mol L⁻¹ s⁻¹", 1: "s⁻¹", 2: "L mol⁻¹ s⁻¹", 3: "L² mol⁻² s⁻¹"}.get(n, f"(mol L⁻¹)^({1 - n:g}) s⁻¹")
    e = lambda v: "" if v == 1 else f"{v:g}".translate(SUP) if float(v).is_integer() else f"^{v:g}"  # noqa: E731
    g.text(240, 232, f"rate = k[{A}]{e(x)}[{B}]{e(y)} · overall order {n:g}", 13, RED, weight=700)
    g.text(240, 262, f"k = {k:.3g} {unit}", 13, RED, weight=700)
    _m(g).update({"x": x, "y": y, "k": k})


def _kunits(g: Svg, s: dict):
    """Units of k for order n: (mol L⁻¹)^(1−n) s⁻¹; the card's order highlighted."""
    mine = float(s.get("order", 1))
    rows = [(0, "mol L⁻¹ s⁻¹"), (1, "s⁻¹"), (2, "L mol⁻¹ s⁻¹"), (3, "L² mol⁻² s⁻¹"), (0.5, "mol^(1/2) L^(−1/2) s⁻¹")]
    g.text(240, 40, "units of k = (mol L⁻¹)¹⁻ⁿ s⁻¹", 16, INK, weight=700)
    for j, (n, u) in enumerate(rows):
        y = 84 + j * 40
        on = abs(n - mine) < 1e-9
        g.text(150, y, f"order {n:g}", 14, RED if on else INK, "end", weight=700)
        g.text(190, y, u, 14, RED if on else BLUE, "start", weight=700)
    g.text(240, 300, "zero order: same units as the rate; first order: no concentration unit", 11, SOFT)
    _m(g).update({"order": mine})


def _intrate(g: Svg, s: dict):
    """Integrated rate law plots: zero order [R] = [R]₀ − kt (straight, slope −k), first order ln[R] = ln[R]₀ − kt (slope −k);
    t½ = [R]₀/2k (zero) or 0.693/k (first), computed; the time to any fraction too."""
    n, k, R0 = int(s.get("order", 1)), float(s.get("k", 0.05)), float(s.get("R0", 1.0))
    if n == 0:
        tend = R0 / k
        X, Y = _axes(g, 70, 40, 340, 180, (0, tend * 1.05), (0, R0 * 1.1), "t (s)", "[R]")
        g.line(X(0), Y(R0), X(tend), Y(0), BLUE, 2.4)
        half = R0 / (2 * k)
        g.text(240, 266, f"zero order: [R] = [R]₀ − kt, slope = −k = −{g3(k)}", 12, INK, weight=700)
    else:
        half = math.log(2) / k
        tend = 4 * half
        X, Y = _axes(g, 70, 40, 340, 180, (0, tend), (math.log(R0) - k * tend - 0.2, math.log(R0) + 0.2), "t (s)", "ln[R]")
        g.line(X(0), Y(math.log(R0)), X(tend), Y(math.log(R0) - k * tend), BLUE, 2.4)
        g.text(240, 266, f"first order: ln[R] = ln[R]₀ − kt, slope = −k = −{g3(k)}", 12, INK, weight=700)
    g.line(X(half), Y(0 if n == 0 else math.log(R0) - k * tend - 0.2), X(half), Y((R0 / 2) if n == 0 else math.log(R0 / 2)), RED, 1.6, dash=True)
    g.text(240, 292, f"t½ = {'[R]₀/2k' if n == 0 else '0.693/k'} = {g3(half)} s" + ("" if n == 0 else " (independent of [R]₀)"), 13, RED, weight=700)
    _m(g).update({"t_half": half})


def _tangent(g: Svg, s: dict):
    """[R] = [R]₀e^(−kt): the average rate over t₁…t₂ is the secant's slope; the instantaneous rate at t is the tangent's slope, −d[R]/dt
    = k[R], drawn touching the curve. Both computed."""
    k, R0, t, t1, t2 = float(s.get("k", 0.02)), float(s.get("R0", 1.0)), float(s.get("t", 40)), float(s.get("t1", 20)), float(s.get("t2", 80))
    T = max(t2, t) * 1.6
    f = lambda x: R0 * math.exp(-k * x)  # noqa: E731
    X, Y = _axes(g, 70, 40, 340, 180, (0, T), (0, R0 * 1.05), "t (s)", "[R] (mol/L)")
    g.poly([(X(T * i / 100), Y(f(T * i / 100))) for i in range(101)], close=False, c=BLUE, sw=2.4)
    sl = -k * f(t)
    a, b = max(0, t - 0.25 * T), min(T, t + 0.25 * T)
    g.line(X(a), Y(f(t) + sl * (a - t)), X(b), Y(max(0, f(t) + sl * (b - t))), RED, 2)
    g.circle(X(t), Y(f(t)), 4, RED, RED, 1)
    avg = (f(t1) - f(t2)) / (t2 - t1)
    g.line(X(t1), Y(f(t1)), X(t2), Y(f(t2)), GREEN, 2, dash=True)
    g.text(240, 266, f"instantaneous rate at {g3(t)} s = {g3(-sl)} mol L⁻¹ s⁻¹ (tangent)", 12, RED, weight=700)
    g.text(240, 292, f"average rate {g3(t1)}–{g3(t2)} s = {g3(avg)} mol L⁻¹ s⁻¹ (secant)", 12, GREEN, weight=700)
    _m(g).update({"inst": -sl, "avg": avg})


def _mbdist(g: Svg, s: dict):
    """Maxwell–Boltzmann energy distribution at T and T + ΔT: the area beyond Ea (fraction ≈ e^(−Ea/RT)) grows sharply; ratio computed."""
    Ea, T1, T2 = float(s.get("Ea_kJ", 50)) * 1000, float(s.get("T1", 298)), float(s.get("T2", 308))
    f1, f2 = math.exp(-Ea / (8.314 * T1)), math.exp(-Ea / (8.314 * T2))
    X, Y = _axes(g, 60, 40, 360, 200, (0, 10), (0, 1.1), "kinetic energy", "fraction of molecules")
    for T, c in ((1.0, BLUE), (1.35, RED)):
        pts = [(X(e / 10), Y(1.05 * (e / 10 / T) * math.exp(1 - e / 10 / T) / 1.0 / (1 + 0.15 * (T - 1)))) for e in range(0, 101)]
        g.poly(pts, close=False, c=c, sw=2.2)
    g.line(X(6.5), Y(0), X(6.5), Y(1.0), ORANGE, 2, dash=True), g.text(X(6.5), Y(1.0) - 8, "Ea", 12, ORANGE, weight=700)
    g.text(X(2.2), Y(1.0) - 6, f"T = {T1:g} K", 11, BLUE, weight=700), g.text(X(4.6), Y(0.72), f"T = {T2:g} K", 11, RED, weight=700)
    g.text(240, 290, f"fraction ≥ Ea ∝ e^(−Ea/RT): rises {f2 / f1:.2f}× from {T1:g} K to {T2:g} K", 12, INK, weight=700)
    _m(g).update({"ratio": f2 / f1})


def _orient(g: Svg, s: dict):
    """Collision theory: enough energy AND proper orientation. OH⁻ hitting CH₃Br from the back (opposite Br) reacts; hitting the Br end
    bounces off. Rate = P·Z_AB·e^(−Ea/RT)."""
    for j, (ok, lab) in enumerate(((True, "proper orientation → CH₃OH + Br⁻"), (False, "improper orientation → no reaction"))):
        y = 90 + j * 110
        g.circle(250, y, 16, "#FFFFFF", INK, 2), g.text(250, y + 1, "C", 12, INK, weight=700)
        g.line(266, y, 304, y, INK, 2), g.circle(318, y, 14, "#FFFFFF", RED, 2), g.text(318, y + 1, "Br", 10, RED, weight=700)
        ox = 150 if ok else 400
        g.circle(ox, y, 16, "#FFFFFF", BLUE, 2), g.text(ox, y + 1, "OH⁻", 10, BLUE, weight=700)
        (g.arrow(170, y, 226, y, BLUE, 2.2) if ok else g.arrow(382, y, 340, y, BLUE, 2.2))
        g.text(240, y + 42, lab, 12, GREEN if ok else RED, weight=700)
    g.text(240, 290, "rate = P · Z_AB · e^(−Ea/RT) (P = steric / orientation factor)", 12, INK, weight=700)


NEW = {"ratelaw": _ratelaw, "initrates": _initrates, "kunits": _kunits, "intrate": _intrate, "ratetangent": _tangent, "mbdist": _mbdist, "orient": _orient}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
