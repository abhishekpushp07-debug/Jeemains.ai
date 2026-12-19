"""Maths kit 3 (root, 18 Dec: the families holding back Vector Algebra, Straight Lines, Application of Derivatives and 3D Geometry).
Direction angles / cosines from direction ratios (with the reversed line), the segment PQ in space with its direction ratios, vector
algebra by components (add, subtract, scale, equality, collinearity, zero vector, closed triangle loop), a line's inclination and
slope (incl. vertical / horizontal / perpendicular pairs), shift of origin, centroid of a triangle, related rates for circle / square /
cube / sphere / rectangle. Every number is computed by code."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_math import _frame, fmt
from .kit_math2 import _p3
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _axes3(g: Svg, o=(200, 190), sc=34):
    for (dx, dy, dz), lab in (((5, 0, 0), "x"), ((0, 5, 0), "y"), ((0, 0, 4), "z")):
        x1, y1 = _p3(0, 0, 0, o, sc)
        x2, y2 = _p3(dx, dy, dz, o, sc)
        g.arrow(x1, y1, x2, y2, INK, 1.4), g.text(x2 + (8 if lab != "z" else 0), y2 - (8 if lab == "z" else -4), lab, 12, SOFT, weight=700)


def _dirangles(g: Svg, s: dict):
    """Direction cosines of a line with direction ratios (a, b, c): k = 1/√(a² + b² + c²), l = ka, m = kb, n = kc, l² + m² + n² = 1,
    α = cos⁻¹ l, β = cos⁻¹ m, γ = cos⁻¹ n. "reverse": the opposite direction has supplementary angles and every DC changes sign."""
    a, b, c = [float(v) for v in (s.get("dr") or [2, 3, 6])][:3]
    rev = bool(s.get("reverse"))
    _axes3(g)
    n = math.sqrt(a * a + b * b + c * c)
    sg = -1 if rev else 1
    l, m, nn = sg * a / n, sg * b / n, sg * c / n
    sc = 3.6 / max(abs(a), abs(b), abs(c))
    tip = (sg * a * sc, sg * b * sc, sg * c * sc)
    if _p3(*tip)[1] > 250:  # a tip low on the page would sit on the result lines: draw it shorter
        tip = tuple(v * 0.6 for v in tip)
    g.arrow(*_p3(0, 0, 0), *_p3(*tip), BLUE, 2.8)
    px, py = _p3(*tip)
    g.text(px + 8, py - 8, f"DRs ({fmt(sg * a)}, {fmt(sg * b)}, {fmt(sg * c)})", 12, BLUE, "start", weight=700, avoid=True)
    ang = [math.degrees(math.acos(max(-1, min(1, v)))) for v in (l, m, nn)]
    g.text(420, 60, f"α = {ang[0]:.1f}°", 12, RED, "end", weight=700)
    g.text(420, 80, f"β = {ang[1]:.1f}°", 12, RED, "end", weight=700)
    g.text(420, 100, f"γ = {ang[2]:.1f}°", 12, RED, "end", weight=700)
    g.text(470, 124, f"√(a² + b² + c²) = {fmt(n)}", 12, INK, "end", weight=700)
    g.text(240, 290, f"l, m, n = {fmt(l)}, {fmt(m)}, {fmt(nn)}  (l² + m² + n² = {fmt(l * l + m * m + nn * nn)})", 12, RED, weight=700)
    if rev:
        g.text(240, 310, "reversed line: angles 180° − α, 180° − β, 180° − γ; every DC changes sign", 11, SOFT, weight=700)
    else:
        g.text(240, 310, "l/a = m/b = n/c = k = ±1/√(a² + b² + c²)", 11, SOFT, weight=700)
    _m(g).update({"dc": (l, m, nn), "angles": ang})


def _dr2pt(g: Svg, s: dict):
    """The segment PQ in space: direction ratios (x₂ − x₁, y₂ − y₁, z₂ − z₁), length PQ and direction cosines (x₂ − x₁)/PQ … by code."""
    P = [float(v) for v in (s.get("P") or [1, 0, 1])][:3]
    Q = [float(v) for v in (s.get("Q") or [3, 4, 3])][:3]
    _axes3(g)
    big = max(abs(v) for v in P + Q) or 1
    sc = 3.6 / big
    p, q = [v * sc for v in P], [v * sc for v in Q]
    g.line(*_p3(*p), *_p3(*q), BLUE, 2.8)
    g.circle(*_p3(*p), 4, BLUE, BLUE), g.circle(*_p3(*q), 4, RED, RED)
    a, b = _p3(*p), _p3(*q)
    g.text(a[0] - 8, a[1] + 16, f"P({fmt(P[0])}, {fmt(P[1])}, {fmt(P[2])})", 11, BLUE, "end", weight=700, avoid=True)
    g.text(b[0] + 8, b[1] - 8, f"Q({fmt(Q[0])}, {fmt(Q[1])}, {fmt(Q[2])})", 11, RED, "start", weight=700, avoid=True)
    dr = [Q[i] - P[i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in dr))
    g.text(240, 270, f"DRs = ({fmt(dr[0])}, {fmt(dr[1])}, {fmt(dr[2])})", 12, INK, weight=700)
    sq = lambda v: f"({fmt(v)})²" if v < 0 else f"{fmt(v)}²"  # noqa: E731
    g.text(240, 290, f"PQ = √({sq(dr[0])} + {sq(dr[1])} + {sq(dr[2])}) = {fmt(L)}", 12, INK, weight=700)
    g.text(240, 310, f"DCs = ({fmt(dr[0] / L)}, {fmt(dr[1] / L)}, {fmt(dr[2] / L)})" if L else "P = Q: no direction", 12, RED, weight=700)
    _m(g).update({"dr": dr, "PQ": L})


def _vecalg(g: Svg, s: dict):
    """Vector algebra by components (î, ĵ, k̂ rows): kind add / sub / scale (λa) / equal / collinear (b = λa?) / zero / loop (AB + BC + CA
    for three points = 0) / magnitude. The component table and the result are computed; nothing is typed in by hand."""
    kind = s.get("kind", "add")
    a = [float(v) for v in (s.get("a") or [2, -1, 3])][:3]
    b = [float(v) for v in (s.get("b") or [1, 4, -2])][:3]
    lam = float(s.get("lambda", 2))
    rows, verdict = [], ""
    vec = lambda v: f"{fmt(v[0])}î {'+' if v[1] >= 0 else '−'} {fmt(abs(v[1]))}ĵ {'+' if v[2] >= 0 else '−'} {fmt(abs(v[2]))}k̂"  # noqa: E731
    mag = lambda v: math.sqrt(sum(x * x for x in v))  # noqa: E731
    if kind == "loop":
        A, B, C = ([float(v) for v in (s.get(k) or d)][:3] for k, d in (("A", [0, 0, 0]), ("B", [3, 1, 2]), ("C", [1, 4, -1])))
        ab, bc, ca = [B[i] - A[i] for i in range(3)], [C[i] - B[i] for i in range(3)], [A[i] - C[i] for i in range(3)]
        rows = [("AB", ab), ("BC", bc), ("CA", ca), ("AB + BC + CA", [ab[i] + bc[i] + ca[i] for i in range(3)])]
        verdict = "sides taken in order: the sum is the zero vector"
    elif kind == "zero":
        rows = [("a", a), ("0", [0, 0, 0]), ("a + 0", a)]
        verdict = "0 has magnitude 0 and no direction; a + 0 = a (additive identity)"
    elif kind == "magnitude":
        rows = [("a", a)]
        sq = lambda v: f"({fmt(v)})²" if v < 0 else f"{fmt(v)}²"  # noqa: E731
        verdict = f"|a| = √({sq(a[0])} + {sq(a[1])} + {sq(a[2])}) = {fmt(mag(a))}"
    elif kind == "scale":
        r = [lam * x for x in a]
        rows = [("a", a), (f"{fmt(lam)}a", r)]
        verdict = f"|{fmt(lam)}a| = {fmt(abs(lam))}|a| = {fmt(mag(r))}; {'same' if lam > 0 else 'opposite'} direction"
    elif kind == "equal":
        rows = [("a", a), ("b", b)]
        verdict = "a = b: every component matches" if all(abs(a[i] - b[i]) < 1e-9 for i in range(3)) else \
            "a ≠ b: " + ", ".join(f"{'îĵk̂'[i] if i < 2 else 'k̂'} differs" for i in range(3) if abs(a[i] - b[i]) >= 1e-9)
    elif kind == "collinear":
        rows = [("a", a), ("b", b)]
        ratios = [b[i] / a[i] for i in range(3) if abs(a[i]) > 1e-9]
        zero_ok = all(abs(b[i]) < 1e-9 for i in range(3) if abs(a[i]) <= 1e-9)
        if ratios and zero_ok and max(ratios) - min(ratios) < 1e-9:
            verdict = f"b = {fmt(ratios[0])}a: collinear"
        else:
            verdict = "no single λ with b = λa: not collinear"
    else:
        sgn = -1 if kind == "sub" else 1
        r = [a[i] + sgn * b[i] for i in range(3)]
        rows = [("a", a), ("b", b), ("a − b" if sgn < 0 else "a + b", r)]
        verdict = f"|{'a − b' if sgn < 0 else 'a + b'}| = {fmt(mag(r))}"
    g.text(120, 52, "vector", 12, SOFT, weight=700)
    for j, h in enumerate(("î", "ĵ", "k̂")):
        g.text(230 + 80 * j, 52, h, 14, SOFT, weight=700)
    for k, (lab, v) in enumerate(rows):
        y = 86 + 40 * k
        last = k == len(rows) - 1 and kind in ("add", "sub", "loop", "scale")
        if last:
            g.line(60, y - 22, 440, y - 22, INK, 1.4)
        g.text(120, y, lab, 13, RED if last else INK, weight=700)
        for j in range(3):
            g.text(230 + 80 * j, y, fmt(v[j]), 14, RED if last else BLUE, weight=700)
    g.text(240, 280, verdict, 13, RED, weight=700)
    if kind not in ("loop",):
        g.text(240, 304, "a = " + vec(a) + ("" if kind in ("zero", "magnitude", "scale") else "   b = " + vec(b)), 11, SOFT)
    _m(g).update({"rows": rows, "verdict": verdict})


def _incline(g: Svg, s: dict):
    """A line's inclination θ and slope m = tan θ (0° ≤ θ < 180°): m < 0 gives θ = 180° − tan⁻¹|m|; vertical (θ = 90°, slope
    undefined) and horizontal (m = 0); kind "perp": two lines with m₁m₂ = −1 (or a horizontal and a vertical one)."""
    kind = s.get("kind", "slope")
    X, Y = _frame(g, (-5, 5), (-4, 4))
    if kind == "vertical":
        g.line(X(1.5), Y(-4), X(1.5), Y(4), BLUE, 2.6)
        g.text(240, 290, "x = constant: θ = 90°, m = tan 90° is undefined", 13, RED, weight=700)
        _m(g).update({"m": None, "theta": 90.0})
        return
    m = float(s.get("m", 0 if kind == "horizontal" else 1.5)) if "theta" not in s else math.tan(math.radians(float(s["theta"])))
    th = math.degrees(math.atan(m)) % 180
    xi = -1.0  # x-intercept on the drawing
    if abs(m) < 1e-12:
        g.line(X(-5), Y(1.5), X(5), Y(1.5), BLUE, 2.6)
        g.text(240, 290, "y = constant: θ = 0°, m = 0", 13, RED, weight=700)
        _m(g).update({"m": 0.0, "theta": 0.0})
        return
    x1, x2 = -5, 5
    y1, y2 = m * (x1 - xi), m * (x2 - xi)
    if abs(y1) > 4 or abs(y2) > 4:
        x1, x2 = xi - 4 / abs(m), xi + 4 / abs(m)
        y1, y2 = m * (x1 - xi), m * (x2 - xi)
    g.line(X(x1), Y(y1), X(x2), Y(y2), BLUE, 2.6)
    r = 34
    g.path(f"M {X(xi) + r} {Y(0)} A {r} {r} 0 {1 if th > 180 else 0} 0 {X(xi) + r * math.cos(math.radians(th))} {Y(0) - r * math.sin(math.radians(th))}", RED, 2)
    g.text(X(xi) + r + 10, Y(0) - 14, f"θ = {th:.1f}°", 12, RED, "start", weight=700, avoid=True)
    line = f"m = tan θ = {fmt(m)}" + (f"; m < 0 → θ = 180° − tan⁻¹|m| = 180° − {math.degrees(math.atan(abs(m))):.1f}° = {th:.1f}°" if m < 0 else f" → θ = tan⁻¹ m = {th:.1f}°")
    g.text(240, 286, line, 12, INK, weight=700)
    if kind == "perp":
        m2 = -1 / m
        a1, a2 = -5, 5
        b1, b2 = m2 * (a1 - xi), m2 * (a2 - xi)
        if abs(b1) > 4 or abs(b2) > 4:
            a1, a2 = xi - 4 / abs(m2), xi + 4 / abs(m2)
            b1, b2 = m2 * (a1 - xi), m2 * (a2 - xi)
        g.line(X(a1), Y(b1), X(a2), Y(b2), ORANGE, 2.6)
        g.text(240, 306, f"perpendicular: m₂ = −1/m₁ = {fmt(m2)}, m₁m₂ = {fmt(m * m2)}", 12, RED, weight=700)
    _m(g).update({"m": m, "theta": th})


def _shiftorigin(g: Svg, s: dict):
    """Shift of origin to O′(h, k): new coordinates X = x − h, Y = y − k; the point P shown on both sets of axes."""
    h, k = float(s.get("h", 2)), float(s.get("k", 1))
    P = [float(v) for v in (s.get("P") or [5, 4])][:2]
    lo = min(0, h, P[0], P[1], k) - 1
    hi = max(h, k, P[0], P[1]) + 1.5
    X, Y = _frame(g, (lo, hi), (lo, hi))
    g.line(X(lo), Y(k), X(hi), Y(k), ORANGE, 1.8, dash=True), g.line(X(h), Y(lo), X(h), Y(hi), ORANGE, 1.8, dash=True)
    g.circle(X(h), Y(k), 4, ORANGE, ORANGE), g.text(X(h) - 8, Y(k) + 16, f"O′({fmt(h)}, {fmt(k)})", 11, ORANGE, "end", weight=700, avoid=True)
    g.circle(X(P[0]), Y(P[1]), 5, BLUE, BLUE), g.text(X(P[0]) + 8, Y(P[1]) - 8, "P", 13, BLUE, "start", weight=700)
    Xn, Yn = P[0] - h, P[1] - k
    g.text(240, 288, f"old: P({fmt(P[0])}, {fmt(P[1])})   new: X = x − h = {fmt(Xn)}, Y = y − k = {fmt(Yn)}", 12, INK, weight=700)
    g.text(240, 308, f"P is ({fmt(Xn)}, {fmt(Yn)}) about the new origin O′", 12, RED, weight=700)
    _m(g).update({"new": (Xn, Yn)})


def _centroid(g: Svg, s: dict):
    """Centroid G of the triangle ABC: ((x₁ + x₂ + x₃)/3, (y₁ + y₂ + y₃)/3), where the medians meet (2 : 1 from each vertex)."""
    pts = [[float(v) for v in p][:2] for p in (s.get("pts") or [[0, 0], [6, 0], [3, 6]])][:3]
    G = (sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    X, Y = _frame(g, (min(xs + [0]) - 1, max(xs) + 1.5), (min(ys + [0]) - 1, max(ys) + 1.5))
    g.poly([(X(p[0]), Y(p[1])) for p in pts], fill="#DCEBF7", c=INK, sw=2)
    for i, p in enumerate(pts):
        q, r = pts[(i + 1) % 3], pts[(i + 2) % 3]
        mid = ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2)
        g.line(X(p[0]), Y(p[1]), X(mid[0]), Y(mid[1]), SOFT, 1.2, dash=True)
        g.text(X(p[0]) + (-10 if p[0] <= G[0] else 10), Y(p[1]) + (16 if p[1] <= G[1] else -8), f"{'ABC'[i]}({fmt(p[0])}, {fmt(p[1])})", 11, INK,
               "end" if p[0] <= G[0] else "start", weight=700, avoid=True)
    g.circle(X(G[0]), Y(G[1]), 5, RED, RED)
    g.text(240, 292, f"G = (({' + '.join(fmt(x) for x in xs)})/3, ({' + '.join(fmt(y) for y in ys)})/3) = ({fmt(G[0])}, {fmt(G[1])})", 12, RED, weight=700)
    _m(g).update({"G": G})


def _rates(g: Svg, s: dict):
    """Related rates, by the chain rule d(·)/dt = d(·)/dx · dx/dt: circle (A = πr², C = 2πr), square (A = x², P = 4x), cube (V = x³,
    S = 6x²), sphere (V = 4/3 πr³, S = 4πr²), rectangle (A = xy, P = 2(x + y)); the rates at the card's instant are computed."""
    shape = s.get("shape", "circle")
    x, dx = float(s.get("x", 5)), float(s.get("dxdt", 2))
    y, dy = float(s.get("y", 3)), float(s.get("dydt", -1))
    cx, cy = 170, 150
    if shape in ("circle", "sphere"):
        g.circle(cx, cy, 80, "#DCEBF7", BLUE, 2.4)
        g.arrow(cx, cy, cx + 80, cy, RED, 2.2), g.text(cx + 40, cy - 10, "r", 13, RED, weight=700)
        g.arrow(cx + 84, cy, cx + 108, cy, ORANGE, 2.4)
        if shape == "circle":
            lines = [f"r = {fmt(x)}, dr/dt = {fmt(dx)}", f"dA/dt = 2πr·dr/dt = {fmt(2 * math.pi * x * dx)}", f"dC/dt = 2π·dr/dt = {fmt(2 * math.pi * dx)}"]
        else:
            lines = [f"r = {fmt(x)}, dr/dt = {fmt(dx)}", f"dV/dt = 4πr²·dr/dt = {fmt(4 * math.pi * x * x * dx)}", f"dS/dt = 8πr·dr/dt = {fmt(8 * math.pi * x * dx)}"]
    elif shape in ("square", "cube"):
        g.add(f'<rect x="{cx - 75}" y="{cy - 75}" width="150" height="150" fill="#DCEBF7" stroke="#1F5FAD" stroke-width="2.4"/>')
        if shape == "cube":
            g.poly([(cx - 75, cy - 75), (cx - 45, cy - 105), (cx + 105, cy - 105), (cx + 75, cy - 75)], fill="#EAF2FB", c=BLUE, sw=2)
            g.poly([(cx + 75, cy - 75), (cx + 105, cy - 105), (cx + 105, cy + 45), (cx + 75, cy + 75)], fill="#C9DDF2", c=BLUE, sw=2)
        g.text(cx, cy + 96, "x", 13, RED, weight=700)
        g.arrow(cx + 80 + (30 if shape == "cube" else 0), cy + 20, cx + 110 + (30 if shape == "cube" else 0), cy + 20, ORANGE, 2.4)
        if shape == "square":
            lines = [f"x = {fmt(x)}, dx/dt = {fmt(dx)}", f"dA/dt = 2x·dx/dt = {fmt(2 * x * dx)}", f"dP/dt = 4·dx/dt = {fmt(4 * dx)}"]
        else:
            lines = [f"x = {fmt(x)}, dx/dt = {fmt(dx)}", f"dV/dt = 3x²·dx/dt = {fmt(3 * x * x * dx)}", f"dS/dt = 12x·dx/dt = {fmt(12 * x * dx)}"]
    else:
        g.add(f'<rect x="{cx - 95}" y="{cy - 60}" width="190" height="120" fill="#DCEBF7" stroke="#1F5FAD" stroke-width="2.4"/>')
        g.text(cx, cy + 82, "x", 13, RED, weight=700), g.text(cx - 112, cy + 4, "y", 13, RED, weight=700)
        lines = [f"x = {fmt(x)}, y = {fmt(y)}, dx/dt = {fmt(dx)}, dy/dt = {fmt(dy)}", f"dA/dt = x·dy/dt + y·dx/dt = {fmt(x * dy + y * dx)}",
                 f"dP/dt = 2(dx/dt + dy/dt) = {fmt(2 * (dx + dy))}"]
    for k, t in enumerate(lines):
        g.text(470, 80 + 40 * k, t, 12, RED if k else INK, "end", weight=700)
    g.text(240, 300, "chain rule: d(·)/dt = d(·)/dx × dx/dt", 12, SOFT, weight=700)
    _m(g).update({"lines": lines})



def _surd(n2: float) -> str:
    """√n in simplest surd form when n is a whole number (18 → 3√2), else a decimal."""
    if abs(n2 - round(n2)) > 1e-9:
        return f"{math.sqrt(n2):.4g}"
    n = int(round(n2))
    out, k = 1, 2
    while k * k <= n:
        while n % (k * k) == 0:
            out, n = out * k, n // (k * k)
        k += 1
    return str(out) if n == 1 else (f"{out}√{n}" if out > 1 else f"√{n}")


def _dist2d(g: Svg, s: dict):
    """Distance between two points P(x₁, y₁) and Q(x₂, y₂) on the plane: the segment PQ with its horizontal and vertical legs,
    PQ = √[(x₂ − x₁)² + (y₂ − y₁)²] in simplest surd form, by code (P(0,0), Q(3,3) → 3√2)."""
    P, Q = [float(v) for v in (s.get("P") or [0, 0])], [float(v) for v in (s.get("Q") or [3, 3])]
    lo = math.floor(min(P[0], P[1], Q[0], Q[1], 0)) - 1
    hi = math.ceil(max(P[0], P[1], Q[0], Q[1], 0)) + 1
    X, Y = _frame(g, (lo, hi), (lo, hi))
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    g.line(X(P[0]), Y(P[1]), X(Q[0]), Y(P[1]), TONE["field"], 1.6)
    g.line(X(Q[0]), Y(P[1]), X(Q[0]), Y(Q[1]), TONE["field"], 1.6)
    g.line(X(P[0]), Y(P[1]), X(Q[0]), Y(Q[1]), TONE["force"], 3)
    for (x, y), nm in ((P, "P"), (Q, "Q")):
        g.circle(X(x), Y(y), 5, INK, INK)
        g.text(X(x) - 10, Y(y) - 10, f"{nm}({fmt(x)}, {fmt(y)})", 12, INK, anchor="end" if nm == "P" else "start", weight=800)
    g.text((X(P[0]) + X(Q[0])) / 2, Y(P[1]) + 18, f"Δx = {fmt(dx)}", 11, TONE["field"], weight=700)
    g.text(X(Q[0]) + 8, (Y(P[1]) + Y(Q[1])) / 2, f"Δy = {fmt(dy)}", 11, TONE["field"], anchor="start", weight=700)
    d2 = dx * dx + dy * dy
    if s.get("ratio"):  # iteration 93: the section / mid-point point R dividing PQ internally in m:n, computed by code
        m, n = [float(v) for v in s["ratio"]]
        R = ((m * Q[0] + n * P[0]) / (m + n), (m * Q[1] + n * P[1]) / (m + n))
        nm = "M" if m == n else "R"
        g.circle(X(R[0]), Y(R[1]), 6, TONE["force"], "#FFFFFF")
        g.text(X(R[0]) + 14, Y(R[1]) + 22, f"{nm}({fmt(R[0])}, {fmt(R[1])})", 12, TONE["force"], anchor="start", weight=800)
        g.text(240, Y(lo) + 34, ("mid-point M = ((x₁ + x₂)/2, (y₁ + y₂)/2)" if m == n else f"PR : RQ = {fmt(m)} : {fmt(n)}"), 13, TONE["force"], weight=800)
        _m(g).update({"R": R})
        return
    g.text(240, Y(lo) + 34, f"PQ = √({fmt(dx)}² + {fmt(dy)}²) = √{fmt(d2)} = {_surd(d2)}", 13, TONE["force"], weight=800)
    _m(g).update({"PQ2": d2, "PQ": _surd(d2)})

NEW = {"dist2d": _dist2d, "dirangles": _dirangles, "dr2pt": _dr2pt, "vecalg": _vecalg, "incline": _incline, "shiftorigin": _shiftorigin, "centroid": _centroid,
       "rates": _rates}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
