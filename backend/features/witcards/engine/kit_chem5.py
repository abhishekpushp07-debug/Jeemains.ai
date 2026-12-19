"""Chemistry kit 5 (remaining Class XII chapters: kinetics, d/f block, coordination, haloalkanes). Computed by code."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}")


def _ratecurve(g: Svg, s: dict):
    """Integrated rate laws ("order" 0 | 1 | 2, [R]₀, k): [R] vs t and the straight-line plot ([R], ln[R], 1/[R]); t½ computed."""
    n, R0, k = int(s.get("order", 1)), float(s.get("R0", 1.0)), float(s.get("k", 0.1))
    half = {0: R0 / (2 * k), 1: math.log(2) / k, 2: 1 / (k * R0)}[n]
    T = half * 4 if n else R0 / k
    ts = [T * i / 200 for i in range(201)]
    conc = {0: lambda t: max(0.0, R0 - k * t), 1: lambda t: R0 * math.exp(-k * t), 2: lambda t: R0 / (1 + k * R0 * t)}[n]
    X, Y = _axes(g, 50, 50, 170, 190, (0, T), (0, R0 * 1.1), "t", "[R]")
    g.poly([(X(t), Y(conc(t))) for t in ts], close=False, c=BLUE, sw=2.2)
    if half <= T:
        g.line(X(half), Y(R0 / 2), X(half), Y(0), SOFT, 1, dash=True), g.line(50, Y(R0 / 2), X(half), Y(R0 / 2), SOFT, 1, dash=True)
        g.text(X(half), 258, "t½", 11, SOFT)
    lin = {0: (lambda c: c, "[R]"), 1: (lambda c: math.log(c), "ln[R]"), 2: (lambda c: 1 / c, "1/[R]")}[n]
    vals = [lin[0](conc(t)) for t in ts if conc(t) > 1e-9]
    lo, hi = min(vals), max(vals)
    X2, Y2 = _axes(g, 280, 50, 160, 190, (0, T), (lo - 0.1 * abs(hi - lo) - 1e-9, hi + 0.1 * abs(hi - lo) + 1e-9), "t", lin[1])
    g.poly([(X2(t), Y2(lin[0](conc(t)))) for t in ts if conc(t) > 1e-9], close=False, c=RED, sw=2.2)
    slope = {0: "−k", 1: "−k", 2: "+k"}[n]
    g.text(240, 300, f"order {n}: {lin[1]} vs t is a straight line, slope {slope}; t½ = {fmt(half)}", 12, INK, weight=700)
    _m(g).update({"t_half": half})


def _arrhenius(g: Svg, s: dict):
    """Arrhenius plot ln k vs 1/T: slope −Ea/R; Ea from two (T, k) points by code (R = 8.314 J mol⁻¹ K⁻¹)."""
    (T1, k1), (T2, k2) = s.get("points") or [[300, 1e-3], [310, 2e-3]]
    T1, k1, T2, k2 = float(T1), float(k1), float(T2), float(k2)
    Ea = 8.314 * math.log(k2 / k1) / (1 / T1 - 1 / T2)
    x1, x2, y1, y2 = 1000 / T1, 1000 / T2, math.log(k1), math.log(k2)
    pad = abs(x1 - x2) * 0.4
    X, Y = _axes(g, 60, 50, 360, 200, (min(x1, x2) - pad, max(x1, x2) + pad), (min(y1, y2) - abs(y2 - y1) * 0.6, max(y1, y2) + abs(y2 - y1) * 0.6), "1000/T (K⁻¹)", "ln k")
    m = (y2 - y1) / (x2 - x1)
    xa, xb = min(x1, x2) - pad * 0.9, max(x1, x2) + pad * 0.9
    g.line(X(xa), Y(y1 + m * (xa - x1)), X(xb), Y(y1 + m * (xb - x1)), BLUE, 2.2)
    for x, y in ((x1, y1), (x2, y2)):
        g.circle(X(x), Y(y), 5, RED, RED)
    g.text(240, 300, f"slope = −Ea/R → Ea = R·ln(k₂/k₁)/(1/T₁ − 1/T₂) = {Ea / 1000:.3g} kJ/mol", 12, RED, weight=700)
    _m(g).update({"Ea_kJ": Ea / 1000})


def _magmoment(g: Svg, s: dict):
    """Spin-only magnetic moment μ = √(n(n + 2)) BM from the d-electron count (high spin, Hund's rule boxes by code)."""
    ion, d = s.get("ion", "Fe³⁺"), max(0, min(10, int(s.get("d", 5))))
    boxes = [0] * 5
    for e in range(d):
        boxes[e % 5] += 1
    n = sum(1 for b in boxes if b == 1)
    for i, b in enumerate(boxes):
        x = 120 + i * 50
        g.add(f'<rect x="{x}" y="110" width="42" height="46" fill="none" stroke="{INK}" stroke-width="1.8"/>')
        if b >= 1:
            g.arrow(x + 14, 150, x + 14, 116, RED, 2)
        if b == 2:
            g.arrow(x + 28, 116, x + 28, 150, BLUE, 2)
    mu = math.sqrt(n * (n + 2))
    g.text(240, 70, f"{ion}: 3d{str(d).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}", 16, INK, weight=700)
    g.text(240, 200, f"unpaired electrons n = {n}", 14, BLUE, weight=700)
    g.text(240, 260, f"μ = √(n(n + 2)) = √{n * (n + 2)} = {mu:.2f} BM" + (" (diamagnetic)" if n == 0 else ""), 15, RED, weight=700)
    _m(g).update({"n": n, "mu": mu})


def _cft(g: Svg, s: dict):
    """Crystal-field splitting (octahedral: t₂g below, e_g above by Δo; tetrahedral: e below, t₂ above, Δt ≈ 4/9 Δo). dⁿ filled
    low spin when Δ > P (pair in the lower set first) or high spin when Δ < P; unpaired count and CFSE computed."""
    d, geo, strong = int(s.get("d", 6)), s.get("geometry", "octahedral"), bool(s.get("strong_field", True))
    lower, upper = (3, 2) if geo == "octahedral" else (2, 3)
    occ_l, occ_u = [0] * lower, [0] * upper
    order = []
    if geo == "octahedral" and strong:
        order = [("l", i) for i in range(lower)] * 2 + [("u", i) for i in range(upper)] * 2
    else:
        order = [("l", i) for i in range(lower)] + [("u", i) for i in range(upper)] + [("l", i) for i in range(lower)] + [("u", i) for i in range(upper)]
    for which, i in order[:d]:
        (occ_l if which == "l" else occ_u)[i] += 1
    yl, yu = 220, 110
    for occ, y, names in ((occ_l, yl, "t₂g" if geo == "octahedral" else "e"), (occ_u, yu, "e_g" if geo == "octahedral" else "t₂")):
        for i, b in enumerate(occ):
            x = 240 + (i - (len(occ) - 1) / 2) * 56
            g.line(x - 20, y, x + 20, y, INK, 2.4)
            if b >= 1:
                g.arrow(x - 6, y - 4, x - 6, y - 30, RED, 2)
            if b == 2:
                g.arrow(x + 6, y - 30, x + 6, y - 4, BLUE, 2)
        g.text(80, y + 4, names, 13, INK, "start", weight=700)
    g.arrow(400, yl, 400, yu, SOFT, 1.6), g.text(408, (yl + yu) / 2, "Δo" if geo == "octahedral" else "Δt", 13, SOFT, "start")
    unp = sum(1 for b in occ_l + occ_u if b == 1)
    lo, up = (-0.4, 0.6) if geo == "octahedral" else (-0.6, 0.4)
    cfse = sum(occ_l) * lo + sum(occ_u) * up
    spin = ("low spin (Δo > P)" if strong else "high spin (Δo < P)") if geo == "octahedral" else "always high spin (Δt small)"
    g.text(240, 40, f"d{str(d).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))} {geo}, {spin}", 14, INK, weight=700)
    sup = lambda k: str(k).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
    lo_n, up_n = ("t₂g", "e_g") if geo == "octahedral" else ("e", "t₂")
    g.text(240, 290, f"configuration {lo_n}{sup(sum(occ_l))} {up_n}{sup(sum(occ_u))}: {unp} unpaired, CFSE = {cfse:+.1f} Δ", 13, RED, weight=700)
    _m(g).update({"unpaired": unp, "cfse": cfse})


LN = [("La", 103), ("Ce", 102), ("Pr", 99), ("Nd", 98.3), ("Pm", 97), ("Sm", 95.8), ("Eu", 94.7), ("Gd", 93.8), ("Tb", 92.3), ("Dy", 91.2),
      ("Ho", 90.1), ("Er", 89), ("Tm", 88), ("Yb", 86.8), ("Lu", 86.1)]


def _lanthanoid(g: Svg, s: dict):
    """Lanthanoid contraction: Ln³⁺ ionic radii (pm) fall steadily from La to Lu (poor 4f shielding)."""
    X, Y = _axes(g, 60, 50, 370, 200, (0, len(LN)), (84, 105), "", "Ln³⁺ radius (pm)")
    g.poly([(X(i + 0.5), Y(r)) for i, (_, r) in enumerate(LN)], close=False, c=BLUE, sw=2.2)
    for i, (e, r) in enumerate(LN):
        g.circle(X(i + 0.5), Y(r), 3.5, BLUE, BLUE), g.text(X(i + 0.5), 268, e, 9, INK)
    g.text(240, 300, f"La³⁺ {LN[0][1]} pm → Lu³⁺ {LN[-1][1]} pm: lanthanoid contraction", 13, RED, weight=700)


def _snmech(g: Svg, s: dict):
    """SN1 vs SN2 energy profiles: SN2 one step through a single transition state (inversion), SN1 two steps through a carbocation
    intermediate (racemisation); 'mech': "SN1" | "SN2" | "both"."""
    mech = s.get("mech", "both")
    xs = [i / 200 for i in range(201)]
    Y = lambda e: 250 - e * 1.6
    if mech in ("SN2", "both"):
        f2 = [100 * math.exp(-((x - 0.5) / 0.13) ** 2) - 20 * x for x in xs]
        g.poly([(60 + x * 360, Y(e)) for x, e in zip(xs, f2)], close=False, c=BLUE, sw=2.2)
        g.text(240, Y(100) - 10, "SN2: one step, one transition state (inversion)", 11, BLUE, weight=700)
    if mech in ("SN1", "both"):
        f1 = [80 * math.exp(-((x - 0.3) / 0.08) ** 2) + 60 * math.exp(-((x - 0.7) / 0.08) ** 2) + 30 * math.exp(-((x - 0.5) / 0.17) ** 6) - 20 * x
              for x in xs]  # two transition states with the carbocation intermediate as the valley between them
        g.poly([(60 + x * 360, Y(e)) for x, e in zip(xs, f1)], close=False, c=RED, sw=2.2)
        g.text(240, 290 if mech == "both" else Y(100) - 10, "SN1: two steps via a carbocation (slow first step, racemisation)", 11, RED, weight=700)
    g.arrow(60, 262, 440, 262, INK, 1.4), g.text(60, 278, "reaction coordinate →", 10, SOFT, "start")


NEW = {"ratecurve": _ratecurve, "arrhenius": _arrhenius, "magmoment": _magmoment, "cft": _cft, "lanthanoid": _lanthanoid, "snmech": _snmech}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
