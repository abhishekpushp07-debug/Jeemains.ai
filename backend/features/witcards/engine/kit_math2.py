"""Maths kit 2 (root, 17 Dec: the Maths ideas no template draws yet). Vectors in 2D (sum, components, dot / projection, cross-product
area) and 3D (point, direction cosines, line, plane, distance between lines), function arrow diagrams (one-one / onto classified by
code), Venn regions with counts, Pascal's triangle, piecewise continuity / differentiability at a point, limits with a hole,
increasing / decreasing with extrema, slope fields with a solution curve, inverse-trig principal branches, determinant area of a
triangle. Every derived value is computed."""
import math
from fractions import Fraction
from itertools import product

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_math import _curve, _frame, _sample, fexpr, fmt

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _vec2d(g: Svg, s: dict):
    """a and b from the origin: kind 'sum' (triangle / parallelogram law, a + b), 'components' (a = aₓi + a_yj, |a|, angle),
    'dot' (a·b, angle, projection of a on b), 'cross' (|a × b| = parallelogram area)."""
    kind = s.get("kind", "sum")
    a, b = [float(v) for v in (s.get("a") or [3, 1])][:2], [float(v) for v in (s.get("b") or [1, 2])][:2]
    pts = [(0, 0), tuple(a), tuple(b), (a[0] + b[0], a[1] + b[1])]
    lo = min(min(p[0] for p in pts), min(p[1] for p in pts), 0) - 0.6
    hi = max(max(p[0] for p in pts), max(p[1] for p in pts)) + 0.8
    X, Y = _frame(g, (lo, hi), (lo, hi))
    g.arrow(X(0), Y(0), X(a[0]), Y(a[1]), BLUE, 2.6), g.text(X(a[0]) + 10, Y(a[1]) + 4, "a", 14, BLUE, "start", weight=700)
    dot = a[0] * b[0] + a[1] * b[1]
    na, nb = math.hypot(*a), math.hypot(*b)
    cross = a[0] * b[1] - a[1] * b[0]
    if kind != "components":
        g.arrow(X(0), Y(0), X(b[0]), Y(b[1]), RED, 2.6), g.text(X(b[0]) - 10, Y(b[1]) - 6, "b", 14, RED, "end", weight=700)
    if kind == "sum":
        g.line(X(a[0]), Y(a[1]), X(pts[3][0]), Y(pts[3][1]), RED, 1.4, dash=True), g.line(X(b[0]), Y(b[1]), X(pts[3][0]), Y(pts[3][1]), BLUE, 1.4, dash=True)
        g.arrow(X(0), Y(0), X(pts[3][0]), Y(pts[3][1]), GREEN, 2.8)
        g.text(240, 300, f"a + b = ({fmt(pts[3][0])}, {fmt(pts[3][1])}), |a + b| = {fmt(math.hypot(*pts[3]))}", 13, GREEN, weight=700)
    elif kind == "components":
        g.line(X(a[0]), Y(0), X(a[0]), Y(a[1]), SOFT, 1.4, dash=True), g.line(X(0), Y(a[1]), X(a[0]), Y(a[1]), SOFT, 1.4, dash=True)
        g.text(X(a[0] / 2), Y(0) + 16, f"aₓ = {fmt(a[0])}", 11, INK), g.text(X(0) - 6, Y(a[1] / 2), f"a_y = {fmt(a[1])}", 11, INK, "end")
        g.text(240, 300, f"|a| = √({fmt(a[0])}² + {fmt(a[1])}²) = {fmt(na)}, θ = {fmt(math.degrees(math.atan2(a[1], a[0])))}°", 13, BLUE, weight=700)
    elif kind == "dot":
        t = dot / (nb * nb)
        g.line(X(a[0]), Y(a[1]), X(b[0] * t), Y(b[1] * t), SOFT, 1.4, dash=True)
        g.text(240, 286, f"a·b = {fmt(dot)}, θ = {fmt(math.degrees(math.acos(max(-1, min(1, dot / (na * nb))))))}°", 13, INK, weight=700)
        g.text(240, 306, f"projection of a on b = a·b/|b| = {fmt(dot / nb)}", 13, RED, weight=700)
    else:
        g.add('<polygon points="' + " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in [(0, 0), tuple(a), pts[3], tuple(b)]) + '" fill="#16A34A" fill-opacity="0.18"/>')
        g.text(240, 300, f"|a × b| = |aₓb_y − a_ybₓ| = {fmt(abs(cross))} = parallelogram area", 13, GREEN, weight=700)
    _m(g).update({"dot": dot, "cross": cross, "sum": pts[3]})


def _p3(x, y, z, o=(200, 190), sc=34):
    return o[0] + sc * (y - 0.55 * x), o[1] - sc * (z - 0.4 * x)


def _vec3d(g: Svg, s: dict):
    """3D: kind 'point' (P(x, y, z) with its box, distance from O, direction cosines l, m, n with l² + m² + n² = 1), 'line'
    (r = a + λb through A along b) or 'skew' (two lines, shortest distance |(a₂ − a₁)·(b₁ × b₂)| / |b₁ × b₂|)."""
    kind = s.get("kind", "point")
    for (dx, dy, dz), lab in (((5, 0, 0), "x"), ((0, 5, 0), "y"), ((0, 0, 4), "z")):
        x1, y1 = _p3(0, 0, 0)
        x2, y2 = _p3(dx, dy, dz)
        g.arrow(x1, y1, x2, y2, INK, 1.4), g.text(x2 + (8 if lab != "z" else 0), y2 - (8 if lab == "z" else -4), lab, 12, SOFT, weight=700)
    if kind == "point":
        x, y, z = [float(v) for v in (s.get("p") or [2, 3, 2])][:3]
        corners = [(x, 0, 0), (x, y, 0), (0, y, 0), (x, y, z)]
        for p, q in ((corners[0], corners[1]), (corners[2], corners[1]), (corners[1], corners[3])):
            g.line(*_p3(*p), *_p3(*q), SOFT, 1.2, dash=True)
        g.arrow(*_p3(0, 0, 0), *_p3(x, y, z), BLUE, 2.6)
        px, py = _p3(x, y, z)
        g.text(px + 8, py - 8, f"P({fmt(x)}, {fmt(y)}, {fmt(z)})", 12, BLUE, "start", weight=700)
        r = math.sqrt(x * x + y * y + z * z)
        g.text(240, 286, f"OP = √(x² + y² + z²) = {fmt(r)}", 13, INK, weight=700)
        g.text(240, 306, f"l, m, n = {fmt(x / r)}, {fmt(y / r)}, {fmt(z / r)} (l² + m² + n² = 1)", 12, RED, weight=700)
        _m(g).update({"r": r, "dc": (x / r, y / r, z / r)})
        return
    a1, b1 = [float(v) for v in (s.get("a1") or [0, 0, 1])], [float(v) for v in (s.get("b1") or [1, 1, 0])]
    lines = [(a1, b1, BLUE, "L₁")]
    if kind == "skew":
        a2, b2 = [float(v) for v in (s.get("a2") or [1, 0, 3])], [float(v) for v in (s.get("b2") or [0, 1, -1])]
        lines.append((a2, b2, RED, "L₂"))
    for a, b, c, lab in lines:
        p, q = [a[i] - 1.5 * b[i] for i in range(3)], [a[i] + 2.5 * b[i] for i in range(3)]
        g.line(*_p3(*p), *_p3(*q), c, 2.4)
        g.circle(*_p3(*a), 4, c, c, 1), g.text(*(lambda u: (u[0] + 14, u[1] - 14))(_p3(*q)), lab, 12, c, "start", weight=700) if False else g.text(*(lambda u: (u[0] - 12, u[1] - 10))(_p3(*p)), lab, 12, c, "end", weight=700)
    if kind == "skew":
        cx = [b1[1] * b2[2] - b1[2] * b2[1], b1[2] * b2[0] - b1[0] * b2[2], b1[0] * b2[1] - b1[1] * b2[0]]
        n = math.sqrt(sum(v * v for v in cx))
        d = abs(sum((a2[i] - a1[i]) * cx[i] for i in range(3))) / n if n else float("nan")
        g.text(240, 286, "d = |(a₂ − a₁)·(b₁ × b₂)| / |b₁ × b₂|", 12, INK, weight=700)
        g.text(240, 306, f"b₁ × b₂ = ({fmt(cx[0])}, {fmt(cx[1])}, {fmt(cx[2])}), d = {fmt(d)}" if n else "parallel lines: b₁ × b₂ = 0", 12, RED, weight=700)
        _m(g).update({"d": d})
    else:
        g.text(240, 300, f"r = ({fmt(a1[0])}, {fmt(a1[1])}, {fmt(a1[2])}) + λ({fmt(b1[0])}, {fmt(b1[1])}, {fmt(b1[2])})", 13, BLUE, weight=700)


def _mapping(g: Svg, s: dict):
    """Arrow diagram of f: A → B from its pairs; one-one / onto / bijection / many-one decided by code (and 'not a function' when an
    element of A has no image or two)."""
    A = [str(v) for v in (s.get("A") or [1, 2, 3])]
    B = [str(v) for v in (s.get("B") or ["a", "b", "c"])]
    pairs = [(str(x), str(y)) for x, y in (s.get("pairs") or [[1, "a"], [2, "b"], [3, "c"]])]
    for col, items, cx in ((BLUE, A, 140), (RED, B, 340)):
        g.add(f'<ellipse cx="{cx}" cy="150" rx="56" ry="{30 + 26 * len(items)}" fill="none" stroke="{col}" stroke-width="2"/>')
    ya = {v: 150 + (k - (len(A) - 1) / 2) * 44 for k, v in enumerate(A)}
    yb = {v: 150 + (k - (len(B) - 1) / 2) * 44 for k, v in enumerate(B)}
    for v, y in ya.items():
        g.text(140, y + 4, v, 14, BLUE, weight=700)
    for v, y in yb.items():
        g.text(340, y + 4, v, 14, RED, weight=700)
    for x, y in pairs:
        if x in ya and y in yb:
            g.arrow(156, ya[x], 322, yb[y], INK, 1.6)
    img = {}
    for x, y in pairs:
        img.setdefault(x, []).append(y)
    func = all(len(img.get(x, [])) == 1 for x in A)
    one = func and len({img[x][0] for x in A}) == len(A)
    onto = func and {img[x][0] for x in A} == set(B)
    kind = "not a function" if not func else "bijection (one-one and onto)" if one and onto else "one-one, not onto" if one else "onto, many-one" if onto else "many-one, into"
    g.text(140, 40, "A", 14, BLUE, weight=700), g.text(340, 40, "B", 14, RED, weight=700)
    g.text(240, 300, f"f: A → B is {kind}", 14, RED if not func else GREEN, weight=700)
    _m(g).update({"kind": kind})


def _venn_p(g: Svg, s: dict, op: str):
    """P(A − B) = P(A) − P(A ∩ B), shaded by code ('A but not B'); P(B) is optional (B-only gets a number only when given)."""
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v))  # noqa: E731
    pA, pAB = float(s["pA"]), float(s.get("pAB", 0))
    pB = float(s["pB"]) if "pB" in s else None
    g.add('<rect x="40" y="40" width="400" height="220" rx="10" fill="none" stroke="#1F2937" stroke-width="1.6"/>')
    if op == "difference":
        g.add('<path d="M 240 87.55 A 80 80 0 1 0 240 212.45 A 80 80 0 0 1 240 87.55 Z" fill="#2563EB" fill-opacity="0.3"/>')
    elif op == "intersection":
        g.add('<path d="M 240 87.55 A 80 80 0 0 1 240 212.45 A 80 80 0 0 1 240 87.55 Z" fill="#2563EB" fill-opacity="0.35"/>')
    g.circle(190, 150, 80, "none", BLUE, 2), g.circle(290, 150, 80, "none", RED, 2)
    na, nb = s.get("a", "A"), s.get("b", "B")
    g.text(130, 62, na, 14, BLUE, weight=700), g.text(350, 62, nb, 14, RED, weight=700)
    g.text(158, 140, s.get("region_label", "A but not B") if op == "difference" else "", 11, INK, weight=700)
    g.text(158, 162, f(pA - pAB), 14, INK, weight=700)
    g.text(240, 162, f(pAB), 14, INK, weight=700)
    if pB is not None:
        g.text(322, 162, f(pB - pAB), 14, INK, weight=700)
    name = {"difference": "P(A − B)", "intersection": "P(A ∩ B)"}.get(op, op)
    g.text(240, 290, f"{name} = P(A) − P(A ∩ B) = {f(pA)} − {f(pAB)} = {f(pA - pAB)}" if op == "difference" else f"{name} = {f(pAB)}",
           14, RED, weight=700)
    g.meta = {**getattr(g, "meta", {}), "P(A-B)": round(pA - pAB, 6)}


def _venn(g: Svg, s: dict):
    """Two-set Venn diagram: the region of 'op' (union, intersection, difference, complement, symmetric) shaded by code, with counts
    from n(A), n(B), n(A ∩ B), n(U): n(A ∪ B) = n(A) + n(B) − n(A ∩ B)."""
    op = s.get("op", "union")
    if "pA" in s:  # iteration 94: probability mode - P(A), P(A ∩ B) (and P(B) if known); only known regions get a number
        return _venn_p(g, s, op)
    nA, nB, nAB, nU = (int(s.get(k, d)) for k, d in (("nA", 20), ("nB", 15), ("nAB", 5), ("nU", 50)))
    onlyA, onlyB, out = nA - nAB, nB - nAB, nU - (nA + nB - nAB)
    g.add('<rect x="40" y="40" width="400" height="220" rx="10" fill="none" stroke="#1F2937" stroke-width="1.6"/>')
    regions = {"A only": onlyA, "A∩B": nAB, "B only": onlyB, "outside": out}
    shade = {"union": {"A only", "A∩B", "B only"}, "intersection": {"A∩B"}, "difference": {"A only"}, "complement": {"outside", "B only"},
             "symmetric": {"A only", "B only"}}.get(op, set())
    if "outside" in shade:
        g.add('<rect x="40" y="40" width="400" height="220" rx="10" fill="#2563EB" fill-opacity="0.18"/>')
        g.add('<circle cx="190" cy="150" r="80" fill="#F8FAFC"/>')
        if "B only" in shade:
            g.add('<circle cx="290" cy="150" r="80" fill="#2563EB" fill-opacity="0.18"/>')
            g.add('<path d="M 240 87.55 A 80 80 0 0 1 240 212.45 A 80 80 0 0 1 240 87.55 Z" fill="#F8FAFC"/>')
    else:
        if shade & {"A only", "A∩B"} == {"A only", "A∩B"}:
            g.add('<circle cx="190" cy="150" r="80" fill="#2563EB" fill-opacity="0.22"/>')
        if shade & {"B only", "A∩B"} == {"B only", "A∩B"}:
            g.add('<circle cx="290" cy="150" r="80" fill="#2563EB" fill-opacity="0.22"/>')
        if shade == {"A∩B"}:
            g.add('<path d="M 240 87.55 A 80 80 0 0 1 240 212.45 A 80 80 0 0 1 240 87.55 Z" fill="#2563EB" fill-opacity="0.35"/>')
        if "A only" in shade and "A∩B" not in shade:
            g.add('<path d="M 240 87.55 A 80 80 0 1 0 240 212.45 A 80 80 0 0 1 240 87.55 Z" fill="#2563EB" fill-opacity="0.3"/>')
        if "B only" in shade and "A∩B" not in shade:
            g.add('<path d="M 240 87.55 A 80 80 0 1 1 240 212.45 A 80 80 0 0 0 240 87.55 Z" fill="#2563EB" fill-opacity="0.3"/>')
    g.circle(190, 150, 80, "none", BLUE, 2), g.circle(290, 150, 80, "none", RED, 2)
    g.text(140, 82, "A", 14, BLUE, weight=700), g.text(340, 82, "B", 14, RED, weight=700), g.text(420, 60, "U", 13, INK, "end", weight=700)
    for (lab, x) in (("A only", 160), ("A∩B", 240), ("B only", 320)):
        g.text(x, 155, str(regions[lab]), 14, INK, weight=700)
    g.text(80, 244, str(out), 13, INK, weight=700)
    val = sum(regions[r] for r in shade)
    name = {"union": "n(A ∪ B)", "intersection": "n(A ∩ B)", "difference": "n(A − B)", "complement": "n(A′)", "symmetric": "n(A Δ B)"}.get(op, op)
    g.text(240, 290, f"{name} = {val}" + (f" = {nA} + {nB} − {nAB}" if op == "union" else ""), 14, RED, weight=700)
    _m(g).update({"value": val})


def _pascal(g: Svg, s: dict):
    """Pascal's triangle to row n; the coefficient ⁿCᵣ (the (r + 1)th term of (a + b)ⁿ) highlighted, each entry = sum of the two above."""
    n, r = max(1, min(8, int(s.get("n", 5)))), int(s.get("r", 2))
    for i in range(n + 1):
        for j in range(i + 1):
            x, y = 240 + (j - i / 2) * 46, 36 + i * 30
            on = i == n and j == r
            if on:
                g.circle(x, y - 4, 15, "none", RED, 2)
            g.text(x, y, str(math.comb(i, j)), 13, RED if on else INK, weight=700 if on or i == n else 400)
    g.text(240, 300, f"T{r + 1} of (a + b){str(n).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}: {n}C{r} = {math.comb(n, r)}", 14, RED, weight=700)
    _m(g).update({"c": math.comb(n, r)})


def _piecewise(g: Svg, s: dict):
    """f(x) = left(x) for x < a, right(x) for x ≥ a (value at a from 'at' if given): LHL, RHL, f(a) and the one-sided slopes are computed,
    so the figure says continuous / jump / removable and differentiable / corner by code."""
    a = float(s.get("a", 1))
    L, R = fexpr(s.get("left", "x**2")), fexpr(s.get("right", "2*x - 1"))
    fa = float(s["at"]) if s.get("at") is not None else R(a)
    xr = tuple(s.get("x", [a - 2.5, a + 2.5]))
    lhl, rhl = round(L(a - 1e-9), 6) + 0.0, round(R(a + 1e-9), 6) + 0.0
    dl, dr = (L(a) - L(a - 1e-5)) / 1e-5, (R(a + 1e-5) - R(a)) / 1e-5
    pl, pr = [p for p in _sample(L, xr[0], a, 200)], [p for p in _sample(R, a, xr[1], 200)]
    ys = [y for _, y in pl + pr if y is not None] + [fa]
    yr = (min(ys) - 0.5, max(ys) + 0.5)
    X, Y = _frame(g, xr, yr)
    _curve(g, X, Y, pl, BLUE, yr), _curve(g, X, Y, pr, RED, yr)
    cont = abs(lhl - rhl) < 1e-4 and abs(lhl - fa) < 1e-4
    g.circle(X(a), Y(lhl), 5, "#FFFFFF" if abs(lhl - fa) > 1e-4 else BLUE, BLUE, 2)
    g.circle(X(a), Y(fa), 5, INK, INK, 1)
    diff = cont and abs(dl - dr) < 1e-3
    kind = ("differentiable" if diff else "continuous, not differentiable (corner)") if cont else \
        ("removable discontinuity" if abs(lhl - rhl) < 1e-4 else "jump discontinuity")
    g.text(240, 286, f"LHL = {fmt(lhl)}, RHL = {fmt(rhl)}, f({fmt(a)}) = {fmt(fa)}" + (f"; slopes {fmt(dl)} | {fmt(dr)}" if cont else ""), 12, INK, weight=700)
    g.text(240, 306, f"at x = {fmt(a)}: {kind}", 13, RED if not diff else GREEN, weight=700)
    _m(g).update({"kind": kind, "lhl": lhl, "rhl": rhl})


def _extrema(g: Svg, s: dict):
    """Polynomial f (coefficients, highest power first): f′ roots found by code, intervals where f increases / decreases shaded,
    local maxima / minima marked with the second-derivative test."""
    c = [float(v) for v in (s.get("coeffs") or [1, 0, -3, 0])]  # x³ − 3x
    f = lambda x: sum(k * x ** (len(c) - 1 - i) for i, k in enumerate(c))  # noqa: E731
    d = [k * (len(c) - 1 - i) for i, k in enumerate(c[:-1])]
    fp = lambda x: sum(k * x ** (len(d) - 1 - i) for i, k in enumerate(d))  # noqa: E731
    xr = tuple(s.get("x", [-2.5, 2.5]))
    crit = []
    pts = [(xr[0] + (xr[1] - xr[0]) * i / 800, fp(xr[0] + (xr[1] - xr[0]) * i / 800)) for i in range(801)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if (y1 < 0) != (y2 < 0) and not (crit and abs(crit[-1] - x1) < 1e-3):
            lo, hi = x1, x2
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (fp(lo) < 0) == (fp(mid) < 0) else (lo, mid)
            crit.append((lo + hi) / 2)
    cur = _sample(f, *xr)
    ys = [y for _, y in cur if y is not None]
    yr = (min(ys) - 0.5, max(ys) + 0.5)
    X, Y = _frame(g, xr, yr)
    edges = [xr[0]] + crit + [xr[1]]
    for p, q in zip(edges, edges[1:]):
        up = fp((p + q) / 2) > 0
        g.add(f'<rect x="{X(p):.1f}" y="40" width="{X(q) - X(p):.1f}" height="220" fill="{"#16A34A" if up else "#DC2626"}" fill-opacity="0.07"/>')
    _curve(g, X, Y, cur, BLUE, yr)
    marks = []
    for x0 in crit:
        h = 1e-4
        second = (fp(x0 + h) - fp(x0 - h)) / (2 * h)
        lab = "max" if second < 0 else "min"
        marks.append((x0, f(x0), lab))
        g.circle(X(x0), Y(f(x0)), 5, RED, RED, 1)
        g.text(X(x0), Y(f(x0)) + (-12 if lab == "max" else 22), f"local {lab} ({fmt(x0)}, {fmt(f(x0))})", 11, RED, weight=700)
    g.text(240, 300, "f′(x) = 0 at x = " + ", ".join(fmt(x) for x in crit) + " · green: increasing, red: decreasing", 11, INK, weight=700)
    _m(g).update({"critical": crit, "marks": marks})


def _limit(g: Svg, s: dict):
    """lim x→a f(x) where f(a) is undefined (0/0): the curve with a hole at (a, L), L computed from values approaching a from both sides."""
    a = float(s.get("a", 1))
    f = fexpr(s.get("f", "(x**2 - 1)/(x - 1)"))
    xr = tuple(s.get("x", [a - 3, a + 3]))
    pts = [(x, y) for x, y in _sample(f, *xr) if abs(x - a) > 1e-9]
    L = (f(a - 1e-6) + f(a + 1e-6)) / 2
    ys = [y for _, y in pts if y is not None]
    yr = (max(min(ys), L - 6) - 0.5, min(max(ys), L + 6) + 0.5)
    X, Y = _frame(g, xr, yr)
    _curve(g, X, Y, pts, BLUE, yr)
    g.circle(X(a), Y(L), 5, "#FFFFFF", BLUE, 2)
    g.line(X(a), Y(yr[0]), X(a), Y(L), SOFT, 1.2, dash=True)
    g.text(240, 286, f"f({fmt(a)}) undefined (0/0), but values approach {fmt(L)} from both sides", 12, INK, weight=700)
    g.text(240, 306, f"lim x→{fmt(a)} f(x) = {fmt(L)}", 14, RED, weight=700)
    _m(g).update({"L": L})


SLOPE = {"x+y": lambda x, y: x + y, "y": lambda x, y: y, "-x/y": lambda x, y: -x / y if y else float("inf"), "x": lambda x, y: x,
         "-y": lambda x, y: -y, "x*y": lambda x, y: x * y, "y/x": lambda x, y: y / x if x else float("inf")}


def _slopefield(g: Svg, s: dict):
    """dy/dx = f(x, y) (preset): the slope field and the particular solution through (x₀, y₀) integrated by RK4."""
    key = s.get("f", "y")
    F = SLOPE[key]
    x0, y0 = float(s.get("x0", 0)), float(s.get("y0", 1))
    xr, yr = (-3, 3), (-3, 3)
    X, Y = _frame(g, xr, yr)
    for i, j in product(range(-3, 4), range(-3, 4)):
        try:
            m = F(i, j)
        except ZeroDivisionError:
            continue
        ang = math.atan(m) if math.isfinite(m) else math.pi / 2
        dx, dy = 0.28 * math.cos(ang), 0.28 * math.sin(ang)
        g.line(X(i - dx), Y(j - dy), X(i + dx), Y(j + dy), SOFT, 1.4)
    for sgn in (1, -1):
        x, y, seg, h = x0, y0, [(X(x0), Y(y0))], 0.01 * sgn
        for _ in range(600):
            try:
                k1 = F(x, y); k2 = F(x + h / 2, y + h * k1 / 2); k3 = F(x + h / 2, y + h * k2 / 2); k4 = F(x + h, y + h * k3)
            except ZeroDivisionError:
                break
            if max(abs(k1), abs(k4)) > 12:  # the curve turns vertical (y → 0 for −x/y): stop before the field blows up
                break
            y += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            x += h
            if not (xr[0] <= x <= xr[1] and yr[0] <= y <= yr[1]) or not math.isfinite(y):
                break
            seg.append((X(x), Y(y)))
        if len(seg) > 1:
            g.poly(seg, close=False, c=RED, sw=2.4)
    g.circle(X(x0), Y(y0), 4, RED, RED, 1)
    g.text(240, 300, f"dy/dx = {key}, solution through ({fmt(x0)}, {fmt(y0)})", 13, RED, weight=700)


INV = {"asin": ("sin⁻¹x", (-1, 1), (-math.pi / 2, math.pi / 2), math.asin, "[−π/2, π/2]"),
       "acos": ("cos⁻¹x", (-1, 1), (0, math.pi), math.acos, "[0, π]"),
       "atan": ("tan⁻¹x", (-4, 4), (-math.pi / 2, math.pi / 2), math.atan, "(−π/2, π/2)")}


def _invtrig(g: Svg, s: dict):
    """The principal-value branch of sin⁻¹, cos⁻¹ or tan⁻¹ with its domain and range; the value at x (if given) computed."""
    k = s.get("fn", "asin")
    lab, dom, rng, fn, rtxt = INV[k]
    X, Y = _frame(g, (min(dom[0], -1.5) - 0.2, max(dom[1], 1.5) + 0.2), (min(rng[0], -0.3) - 0.3, rng[1] + 0.4), "x", "y")
    _curve(g, X, Y, _sample(fn, dom[0], dom[1]), BLUE, (-10, 10))
    for v in rng:
        g.line(X(dom[0]), Y(v), X(dom[1]), Y(v), SOFT, 1, dash=True)
    if s.get("x") is not None:
        x = float(s["x"])
        y = fn(x)
        g.circle(X(x), Y(y), 5, RED, RED, 1)
        g.text(240, 286, f"{lab.replace('x', '')}({fmt(x)}) = {fmt(y)} rad = {fmt(math.degrees(y))}°", 13, RED, weight=700)
    g.text(240, 306, f"y = {lab}: domain [{fmt(dom[0])}, {fmt(dom[1])}]" if k != "atan" else f"y = {lab}: domain ℝ", 12, INK, weight=700)
    g.text(440, 40, "range " + rtxt, 12, BLUE, "end", weight=700)


def _detarea(g: Svg, s: dict):
    """Area of the triangle with vertices (x₁, y₁), (x₂, y₂), (x₃, y₃) = ½|det| (zero → collinear), computed with fractions."""
    P = [tuple(float(v) for v in p) for p in (s.get("pts") or [[1, 0], [6, 0], [4, 3]])][:3]
    det = P[0][0] * (P[1][1] - P[2][1]) + P[1][0] * (P[2][1] - P[0][1]) + P[2][0] * (P[0][1] - P[1][1])
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    X, Y = _frame(g, (min(xs + [0]) - 1, max(xs) + 1), (min(ys + [0]) - 1, max(ys) + 1))
    g.add('<polygon points="' + " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in P) + '" fill="#2563EB" fill-opacity="0.15" stroke="#2563EB" stroke-width="2"/>')
    for (x, y), lab in zip(P, "ABC"):
        g.circle(X(x), Y(y), 4, BLUE, BLUE, 1), g.text(X(x) + 8, Y(y) - 8, f"{lab}({fmt(x)}, {fmt(y)})", 11, BLUE, "start", weight=700)
    area = Fraction(abs(det)).limit_denominator(1000) / 2
    g.text(240, 300, "collinear: det = 0" if det == 0 else f"area = ½|det| = ½·{fmt(abs(det))} = {fmt(float(area))}", 14, RED, weight=700)
    _m(g).update({"area": float(area)})


def _minor(g: Svg, s: dict):
    """Iteration 94: the minor M_ij - row i and column j of the determinant struck out by code, the rest highlighted, and
    M_ij = the determinant of what is left (computed by code; for a 2×2 it is the single remaining element)."""
    M = [[float(v) for v in r] for r in s["M"]]
    n, i, j = len(M), int(s.get("i", 1)), int(s.get("j", 1))
    f = lambda v: str(int(v)) if v == int(v) else f"{v:g}"  # noqa: E731
    sub = [[M[r][c] for c in range(n) if c != j - 1] for r in range(n) if r != i - 1]

    def det(A):
        if len(A) == 1:
            return A[0][0]
        return sum((-1) ** c * A[0][c] * det([row[:c] + row[c + 1:] for row in A[1:]]) for c in range(len(A)))
    cell, x0, y0 = 64, 240 - len(M) * 32, 70
    g.add(f'<path d="M {x0 - 10} {y0 - 6} L {x0 - 10} {y0 + n * cell + 6}" stroke="#1F2937" stroke-width="2.4" fill="none"/>')
    g.add(f'<path d="M {x0 + n * cell + 10} {y0 - 6} L {x0 + n * cell + 10} {y0 + n * cell + 6}" stroke="#1F2937" stroke-width="2.4" fill="none"/>')
    for r in range(n):
        for c in range(n):
            keep = r != i - 1 and c != j - 1
            if keep:
                g.add(f'<rect x="{x0 + c * cell + 4}" y="{y0 + r * cell + 4}" width="{cell - 8}" height="{cell - 8}" rx="8" fill="#2563EB" fill-opacity="0.16"/>')
            g.text(x0 + c * cell + cell / 2, y0 + r * cell + cell / 2, f(M[r][c]), 20, INK if keep else SOFT, weight=800 if keep else 500)
    yr = y0 + (i - 1) * cell + cell / 2
    xc = x0 + (j - 1) * cell + cell / 2
    g.add(f'<line x1="{x0 - 4}" y1="{yr}" x2="{x0 + n * cell + 4}" y2="{yr}" stroke="{RED}" stroke-width="3"/>')
    g.add(f'<line x1="{xc}" y1="{y0 - 2}" x2="{xc}" y2="{y0 + n * cell + 2}" stroke="{RED}" stroke-width="3"/>')
    g.text(x0 - 22, yr + 5, f"R{i}", 13, RED, "end", weight=700)
    g.text(xc, y0 + n * cell + 26, f"C{j}", 13, RED, weight=700)
    sb0 = "₀₁₂₃₄₅₆₇₈₉"
    g.text(240, y0 - 26, f"element a{sb0[i]}{sb0[j]} = {f(M[i - 1][j - 1])}: strike out its row and column", 14, SOFT, weight=700)
    sub_txt = f(sub[0][0]) if len(sub) == 1 else "|" + "; ".join(" ".join(f(v) for v in row) for row in sub) + "|"
    sb = "₀₁₂₃₄₅₆₇₈₉"
    g.text(240, y0 + n * cell + 62, f"delete R{i} and C{j}: M{sb[i]}{sb[j]} = {sub_txt}" + ("" if len(sub) == 1 else f" = {f(det(sub))}"),
           15, RED, weight=800)
    g.meta = {**getattr(g, "meta", {}), "minor": det(sub)}


NEW = {"minor": _minor, "vec2d": _vec2d, "vec3d": _vec3d, "mapping": _mapping, "venn2": _venn, "pascal": _pascal, "piecewise": _piecewise,
       "extrema": _extrema, "limit": _limit, "slopefield": _slopefield, "invtrig": _invtrig, "detarea": _detarea}
assert not set(NEW) & set(kit.DRAW), set(NEW) & set(kit.DRAW)  # never overwrite another kit's family
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
