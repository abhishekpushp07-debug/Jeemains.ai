"""Maths kit (root: Maths families drawn by code). Curves come from a whitelisted expression evaluator; every derived value
(roots, foci, areas, slopes, probabilities, determinants, counts) is computed, never typed in by the drafter."""
import ast
import math
from fractions import Fraction

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-9 else (f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.3g}")
FUN = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "exp": math.exp, "log": math.log, "ln": math.log, "sqrt": math.sqrt,
       "abs": abs, "asin": math.asin, "acos": math.acos, "atan": math.atan, "floor": math.floor}
CONST = {"pi": math.pi, "e": math.e}
OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Mod)


def fexpr(src: str):
    """Compile 'x**2 - 3*x + 2' (also ^ for power) into f(x) using only + − × ÷ ^, numbers, x, pi, e and FUN; anything else raises."""
    tree = ast.parse(str(src).replace("^", "**").replace("−", "-"), mode="eval")
    for n in ast.walk(tree):
        ok = isinstance(n, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Call, ast.Load) + OPS)
        if not ok or (isinstance(n, ast.Name) and n.id not in FUN and n.id not in CONST and n.id != "x") or \
                (isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in FUN)):
            raise ValueError(f"expression not allowed: {src}")
    code = compile(tree, "<f>", "eval")
    return lambda x: eval(code, {"__builtins__": {}}, {**FUN, **CONST, "x": x})  # noqa: S307 - AST whitelisted above


def _sample(f, a, b, n=400):
    out = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        try:
            y = f(x)
            out.append((x, y if isinstance(y, (int, float)) and math.isfinite(y) else None))
        except (ValueError, ZeroDivisionError, OverflowError):
            out.append((x, None))
    return out


def _curve(g, X, Y, pts, c, ylim, sw=2.2):
    seg = []
    for x, y in pts:
        if y is None or not (ylim[0] - 1e-9 <= y <= ylim[1] + 1e-9):
            if len(seg) > 1:
                g.poly(seg, close=False, c=c, sw=sw)
            seg = []
        else:
            seg.append((X(x), Y(y)))
    if len(seg) > 1:
        g.poly(seg, close=False, c=c, sw=sw)


def _frame(g, xr, yr, xl="x", yl="y"):
    X = lambda v: 60 + (v - xr[0]) / (xr[1] - xr[0]) * 370
    Y = lambda v: 260 - (v - yr[0]) / (yr[1] - yr[0]) * 220
    ox = X(0) if xr[0] <= 0 <= xr[1] else 60
    oy = Y(0) if yr[0] <= 0 <= yr[1] else 260
    g.arrow(60, oy, 442, oy, INK, 1.4), g.arrow(ox, 270, ox, 30, INK, 1.4)
    g.text(446, oy + 16, xl, 12, SOFT, "end"), g.text(ox + 8, 34, yl, 12, SOFT, "start")
    return X, Y


def _fplot(g: Svg, s: dict):
    """Function plot(s) y = f(x) from expressions; real roots (sign changes) and the y-intercept are found and marked by code."""
    fs = s.get("f") if isinstance(s.get("f"), list) else [s.get("f", "x**2 - 3*x + 2")]
    xr = tuple(s.get("x", [-2, 5]))
    curves = [(e, _sample(fexpr(e), *xr)) for e in fs[:3]]
    ys = [y for _, p in curves for _, y in p if y is not None]
    yr = tuple(s.get("y") or [max(min(ys), -12), min(max(ys), 12)])
    if yr[0] >= 0:
        yr = (-0.15 * (yr[1] or 1), yr[1])
    if yr[1] <= 0:
        yr = (yr[0], 0.15 * abs(yr[0] or 1))
    X, Y = _frame(g, xr, yr)
    roots = []
    for (e, pts), c in zip(curves, (BLUE, RED, GREEN)):
        _curve(g, X, Y, pts, c, yr)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if y1 is not None and y2 is not None and (y1 == 0 or y1 * y2 < 0) and abs(y1 - y2) < (yr[1] - yr[0]):
                r = x1
                if y1 != 0:  # refine by bisection on f itself
                    fn, lo_, hi_ = fexpr(e), x1, x2
                    for _ in range(60):
                        mid = (lo_ + hi_) / 2
                        if (fn(lo_) < 0) == (fn(mid) < 0):
                            lo_ = mid
                        else:
                            hi_ = mid
                    r = (lo_ + hi_) / 2
                if not roots or abs(roots[-1] - r) > 1e-6:
                    roots.append(r)
                    g.circle(X(r), Y(0), 4, c, c)
    leg = "; ".join("y = " + str(e).replace("**", "^").replace("*", "·") for e in fs[:3])
    g.text(240, 286, leg, 12, BLUE, weight=700)
    if roots:
        g.text(240, 306, "roots: x = " + ", ".join(fmt(r) for r in roots[:5]), 13, RED, weight=700)
    _m(g).update({"roots": roots})


def _conic(g: Svg, s: dict):
    """Standard conics with foci, vertices, directrices and eccentricity computed: parabola y² = 4ax, ellipse x²/a² + y²/b² = 1,
    hyperbola x²/a² − y²/b² = 1, circle x² + y² = r²."""
    k = s.get("kind", "ellipse")
    a, b = float(s.get("a", 3)), float(s.get("b", 2))
    L = max(a, b) * (2.2 if k != "parabola" else 3)
    X, Y = _frame(g, (-L, L), (-L * 0.6, L * 0.6))
    ts = [i / 200 * 2 * math.pi for i in range(201)]
    if k == "parabola":
        tm = min(math.sqrt(L / a), 0.6 * L / (2 * a)) * 0.98
        pts = [(a * t * t, 2 * a * t) for t in [tm * (i / 100 - 1) for i in range(201)]]
        foci, e, info = [(a, 0)], 1.0, f"y² = {fmt(4 * a)}x: focus ({fmt(a)}, 0), directrix x = {fmt(-a)}, latus rectum {fmt(4 * a)}"
        g.line(X(-a), 30, X(-a), 270, ORANGE, 1.6, dash=True)
    elif k == "hyperbola":
        c = math.sqrt(a * a + b * b)
        e = c / a
        pts = None
        for sg in (1, -1):
            um = min(math.acosh(L / a), math.asinh(0.6 * L / b)) * 0.98
            g.poly([(X(sg * a * math.cosh(u)), Y(b * math.sinh(u))) for u in [um * (i / 80 - 1) for i in range(161)]], close=False, c=BLUE, sw=2.2)
        xm = min(L, 0.6 * L * a / b)
        g.line(X(-xm), Y(-xm * b / a), X(xm), Y(xm * b / a), SOFT, 1, dash=True), g.line(X(-xm), Y(xm * b / a), X(xm), Y(-xm * b / a), SOFT, 1, dash=True)
        foci, info = [(c, 0), (-c, 0)], f"c = √(a² + b²) = {fmt(c)}, e = c/a = {fmt(e)}, asymptotes y = ±{fmt(b / a)}x"
    elif k == "circle":
        pts, foci, e, info = [(a * math.cos(t), a * math.sin(t)) for t in ts], [(0, 0)], 0.0, f"x² + y² = {fmt(a * a)}: centre (0, 0), r = {fmt(a)}"
    else:
        big, small = max(a, b), min(a, b)
        c = math.sqrt(big * big - small * small)
        e = c / big
        pts = [(a * math.cos(t), b * math.sin(t)) for t in ts]
        foci = [(c, 0), (-c, 0)] if a >= b else [(0, c), (0, -c)]
        info = f"c = √(a² − b²) = {fmt(c)}, e = {fmt(e)}, latus rectum 2b²/a = {fmt(2 * small * small / big)}"
    if pts:
        g.poly([(X(x), Y(y)) for x, y in pts], close=False, c=BLUE, sw=2.2)
    for fx, fy in foci:
        g.circle(X(fx), Y(fy), 4, RED, RED)
    g.text(240, 300, info, 12, INK, weight=700)
    _m(g).update({"e": e, "foci": foci})


def _tangent(g: Svg, s: dict):
    """Tangent and normal to y = f(x) at x₀: slope f′(x₀) by a central difference, equations computed."""
    f = fexpr(s.get("f", "x**2"))
    x0 = float(s.get("x0", 1))
    xr = tuple(s.get("x", [x0 - 3, x0 + 3]))
    h = 1e-5
    m = (f(x0 + h) - f(x0 - h)) / (2 * h)
    y0 = f(x0)
    pts = _sample(f, *xr)
    ys = [y for _, y in pts if y is not None]
    yr = (min(min(ys), y0 - 3, 0) - 0.5, max(max(ys), y0 + 3) + 0.5)
    X, Y = _frame(g, xr, yr)
    _curve(g, X, Y, pts, BLUE, yr)
    _curve(g, X, Y, [(x, y0 + m * (x - x0)) for x in (xr[0], xr[1])], RED, (-1e9, 1e9), 1.8)
    if s.get("normal") and abs(m) > 1e-9:
        _curve(g, X, Y, [(x, y0 - (x - x0) / m) for x in (xr[0], xr[1])], GREEN, (-1e9, 1e9), 1.6)
    g.circle(X(x0), Y(y0), 5, RED, RED)
    g.text(240, 300, f"at x = {fmt(x0)}: slope f′ = {fmt(m)}, tangent y − {fmt(y0)} = {fmt(m)}(x − {fmt(x0)})", 12, RED, weight=700)
    _m(g).update({"slope": m})


def _area(g: Svg, s: dict):
    """Area under y = f(x) (or between f and g) from a to b, shaded; the integral of |f − g| computed by Simpson's rule."""
    f = fexpr(s.get("f", "x**2"))
    gg = fexpr(s["g"]) if s.get("g") else (lambda x: 0.0)
    a, b = float(s.get("a", 0)), float(s.get("b", 2))
    n = 400
    hh = (b - a) / n
    A = sum((1 if i in (0, n) else 4 if i % 2 else 2) * abs(f(a + i * hh) - gg(a + i * hh)) for i in range(n + 1)) * hh / 3
    pad = (b - a) * 0.4 + 0.5
    xr = (min(a - pad, 0), b + pad)
    pts = _sample(f, *xr)
    ys = [y for _, y in pts if y is not None] + [gg(x) for x, _ in pts]
    yr = (min(min(ys), 0) - 0.3, max(ys) * 1.1 + 0.3)
    X, Y = _frame(g, xr, yr)
    poly = [(X(a + (b - a) * i / 100), Y(f(a + (b - a) * i / 100))) for i in range(101)] + \
           [(X(b - (b - a) * i / 100), Y(gg(b - (b - a) * i / 100))) for i in range(101)]
    g.add('<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in poly) + f' Z" fill="{BLUE}" fill-opacity="0.25" stroke="none"/>')
    _curve(g, X, Y, pts, BLUE, yr)
    if s.get("g"):
        _curve(g, X, Y, [(x, gg(x)) for x, _ in pts], RED, yr)
    g.line(X(a), Y(0), X(a), Y(f(a)), SOFT, 1, dash=True), g.line(X(b), Y(0), X(b), Y(f(b)), SOFT, 1, dash=True)
    g.text(X(a) + (8 if a == 0 else 0), Y(0) + 16, fmt(a), 11, INK, "start" if a == 0 else "middle"), g.text(X(b) + 6, Y(0) + 16, fmt(b), 11, INK, "start")
    fr = Fraction(A).limit_denominator(60)
    nice = f"{fr.numerator}/{fr.denominator}" if fr.denominator != 1 and abs(float(fr) - A) < 1e-6 else fmt(A)
    g.text(240, 300, f"area = {nice} square units" + (f" ≈ {A:.4g}" if "/" in nice else ""), 13, RED, weight=700)
    _m(g).update({"area": A})


def _unitcircle(g: Svg, s: dict):
    """Unit circle: angle θ (degrees), the point (cos θ, sin θ), its projections and the signs in that quadrant (ASTC) by code."""
    th = float(s.get("deg", 150))
    r = math.radians(th)
    cx, cy, R = 200, 160, 110
    g.circle(cx, cy, R, "none", SOFT, 1.4)
    g.arrow(cx - R - 20, cy, cx + R + 30, cy, INK, 1.4), g.arrow(cx, cy + R + 20, cx, cy - R - 26, INK, 1.4)
    px, py = cx + R * math.cos(r), cy - R * math.sin(r)
    g.line(cx, cy, px, py, BLUE, 2.4), g.circle(px, py, 5, RED, RED)
    g.line(px, py, px, cy, GREEN, 2, dash=True), g.line(px, py, cx, py, ORANGE, 2, dash=True)
    g.path(f"M {cx + 28} {cy} A 28 28 0 {1 if th % 360 > 180 else 0} 0 {cx + 28 * math.cos(r):.1f} {cy - 28 * math.sin(r):.1f}", RED, 1.6)
    c, sn = math.cos(r), math.sin(r)
    q = int((th % 360) // 90) + 1 if (th % 90) else None
    g.text(338, 90, f"θ = {fmt(th)}°", 14, INK, "start", weight=700)
    g.text(338, 120, f"cos θ = {c:.3g}", 13, ORANGE, "start", weight=700), g.text(338, 146, f"sin θ = {sn:.3g}", 13, GREEN, "start", weight=700)
    if abs(c) > 1e-9:
        g.text(338, 172, f"tan θ = {sn / c:.3g}", 13, BLUE, "start", weight=700)
    if q:
        g.text(338, 210, f"quadrant {['I', 'II', 'III', 'IV'][q - 1]}: {['all +', 'sin +', 'tan +', 'cos +'][q - 1]}", 12, RED, "start", weight=700)
    _m(g).update({"cos": c, "sin": sn})


def _trigplot(g: Svg, s: dict):
    """y = A·f(Bx + C) for sin / cos / tan over two periods; amplitude and period 2π/|B| (π/|B| for tan) computed."""
    fn, A, B, C = s.get("fn", "sin"), float(s.get("A", 1)), float(s.get("B", 1)), float(s.get("C", 0))
    per = (math.pi if fn == "tan" else 2 * math.pi) / abs(B)
    f = {"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn]
    xr = (-C / B, -C / B + 2 * per)
    lim = abs(A) * (3 if fn == "tan" else 1.3)
    pts = [(x, A * f(B * x + C)) for x in [xr[0] + (xr[1] - xr[0]) * i / 600 for i in range(601)]]
    X, Y = _frame(g, xr, (-lim, lim))
    _curve(g, X, Y, [(x, y if abs(y) <= lim else None) for x, y in pts], BLUE, (-lim, lim))
    pp = per / math.pi
    ptxt = f"period {'' if abs(pp - 1) < 1e-9 else fmt(pp)}π" if abs(pp * 12 - round(pp * 12)) < 1e-9 else f"period {per:.3g}"
    g.text(240, 300, f"y = {fmt(A)}{fn}({fmt(B)}x{' + ' + fmt(C) if C else ''}): " + (f"amplitude {fmt(abs(A))}, " if fn != "tan" else "") + ptxt,
           12, RED, weight=700)
    _m(g).update({"period": per})


def _numline(g: Svg, s: dict):
    """Number line for an interval / inequality solution: intervals [[a, b, "[)"], ...] with open / closed ends (∞ allowed)."""
    ivs = s.get("intervals") or [[-2, 3, "[)"]]
    vals = [v for a, b, _ in ivs for v in (a, b) if isinstance(v, (int, float))]
    lo, hi = min(vals) - 2, max(vals) + 2
    X = lambda v: 50 + (v - lo) / (hi - lo) * 380
    g.arrow(30, 160, 450, 160, INK, 1.6), g.arrow(60, 160, 26, 160, INK, 1.6)
    for v in range(math.ceil(lo), math.floor(hi) + 1):
        g.line(X(v), 154, X(v), 166, SOFT, 1), g.text(X(v), 186, str(v), 11, SOFT)
    for a, b, br in ivs:
        xa = 30 if a in ("-inf", "−∞", None) else X(a)
        xb = 450 if b in ("inf", "∞", None) else X(b)
        g.line(xa, 160, xb, 160, BLUE, 6)
        for x, v, ch in ((xa, a, br[0]), (xb, b, br[1])):
            if isinstance(v, (int, float)):
                g.circle(x, 160, 6, BLUE if ch in "[]" else "#FFFFFF", BLUE, 2)
    txt = " ∪ ".join(f"{br[0]}{'−∞' if not isinstance(a, (int, float)) else fmt(a)}, {'∞' if not isinstance(b, (int, float)) else fmt(b)}{br[1]}" for a, b, br in ivs)
    g.text(240, 100, s.get("inequality", ""), 15, INK, weight=700)
    g.text(240, 240, "x ∈ " + txt, 15, RED, weight=700)
    g.text(240, 290, "filled dot: included, hollow dot: excluded", 11, SOFT)


def _ptree(g: Svg, s: dict):
    """Two-stage probability tree: branch probabilities from the spec, path products and P(event) summed by code."""
    a = s.get("first") or [["A", 0.4], ["B", 0.6]]
    b = s.get("second") or [[["D", 0.1], ["N", 0.9]], [["D", 0.2], ["N", 0.8]]]
    want = s.get("event", "D")
    tot = 0.0
    g.circle(50, 170, 4, INK, INK)
    for i, ((n1, p1), sub) in enumerate(zip(a, b)):
        gap = min(120, 240 / len(a))
        y1 = 170 + (i - (len(a) - 1) / 2) * gap
        g.line(54, 170, 176, y1, INK, 1.8), g.text(190, y1 + 5, n1, 14, BLUE, weight=700)
        g.text(100, (170 + y1) / 2 + (-14 if y1 < 170 else 24 if y1 > 170 else -8), fmt(float(p1)), 11, BLUE, "end", weight=700)
        for j, (n2, p2) in enumerate(sub):
            y2 = y1 + (j - (len(sub) - 1) / 2) * min(52, gap * 0.42)
            g.line(204, y1, 306, y2, INK, 1.4), g.text(318, y2 + 5, n2, 13, INK, weight=700)
            g.text(250, (y1 + y2) / 2 - (12 if y2 < y1 else -18), fmt(float(p2)), 10, SOFT, "end", weight=700)
            pr = float(p1) * float(p2)
            g.text(340, y2 + 5, f"{fmt(float(p1))} × {fmt(float(p2))} = {pr:.4g}", 11, RED if n2 == want else SOFT, "start", weight=700 if n2 == want else 500)
            tot += pr if n2 == want else 0
    g.text(240, 30, f"P({want}) = sum of the {want} paths = {tot:.4g}", 13, RED, weight=700)
    _m(g).update({"P": tot})


def _perm(g: Svg, s: dict):
    """Filling r slots from n objects: choices n, n−1, … per slot; nPr = n!/(n−r)! and nCr = nPr / r! by code."""
    n, r = int(s.get("n", 5)), int(s.get("r", 3))
    r = max(1, min(r, n, 8))
    w = min(60, 380 // r)
    for i in range(r):
        x = 240 + (i - (r - 1) / 2) * (w + 8)
        g.add(f'<rect x="{x - w / 2:.1f}" y="110" width="{w}" height="60" fill="none" stroke="{INK}" stroke-width="2"/>')
        g.text(x, 148, str(n - i), 18, BLUE, weight=700), g.text(x, 190, f"slot {i + 1}", 10, SOFT)
    npr = math.perm(n, r)
    g.text(240, 70, f"arrange {r} of {n} distinct objects", 14, INK, weight=700)
    g.text(240, 240, " × ".join(str(n - i) for i in range(r)) + f" = {npr} = {n}P{r}", 15, RED, weight=700)
    g.text(240, 280, f"selections (order ignored): {n}C{r} = {npr}/{r}! = {math.comb(n, r)}", 13, GREEN, weight=700)
    _m(g).update({"nPr": npr, "nCr": math.comb(n, r)})


def _matrix(g: Svg, s: dict):
    """2 × 2 matrix as a transformation: the unit square → parallelogram; area scale = |det|, orientation flips when det < 0."""
    M = s.get("M") or [[2, 1], [1, 3]]
    (a, b), (c, d) = M
    det = a * d - b * c
    L = max(2, abs(a) + abs(b), abs(c) + abs(d)) + 0.5
    X, Y = _frame(g, (-L, L), (-L * 0.6 if min(c, d, c + d) < 0 else -L * 0.3, L))
    g.add('<path d="M {} {} L {} {} L {} {} L {} {} Z" fill="{}" fill-opacity="0.15" stroke="{}" stroke-width="1.6"/>'.format(
        X(0), Y(0), X(1), Y(0), X(1), Y(1), X(0), Y(1), SOFT, SOFT))
    P = [(0, 0), (a, c), (a + b, c + d), (b, d)]
    g.add('<path d="M ' + " L ".join(f"{X(x):.1f} {Y(y):.1f}" for x, y in P) + f' Z" fill="{BLUE}" fill-opacity="0.25" stroke="{BLUE}" stroke-width="2"/>')
    g.arrow(X(0), Y(0), X(a), Y(c), RED, 2.2), g.arrow(X(0), Y(0), X(b), Y(d), GREEN, 2.2)
    g.text(240, 300, f"[[{fmt(a)}, {fmt(b)}], [{fmt(c)}, {fmt(d)}]]: det = {fmt(a)}·{fmt(d)} − {fmt(b)}·{fmt(c)} = {fmt(det)} → area × {fmt(abs(det))}", 12, INK, weight=700)
    _m(g).update({"det": det})


def _argand(g: Svg, s: dict):
    """Argand plane: z = a + ib with modulus |z| and argument (principal, degrees) computed; conjugate optional."""
    a, b = float(s.get("a", 3)), float(s.get("b", 4))
    L = max(abs(a), abs(b)) * 1.4 + 1
    X, Y = _frame(g, (-L, L), (-L * 0.9, L * 0.9), "Re", "Im")
    g.arrow(X(0), Y(0), X(a), Y(b), BLUE, 2.4), g.circle(X(a), Y(b), 5, BLUE, BLUE)
    g.line(X(a), Y(b), X(a), Y(0), SOFT, 1, dash=True), g.line(X(a), Y(b), X(0), Y(b), SOFT, 1, dash=True)
    if s.get("conjugate"):
        g.arrow(X(0), Y(0), X(a), Y(-b), RED, 2), g.text(X(a) + 8, Y(-b) + 4, "z̄", 13, RED, "start", weight=700)
    r, th = math.hypot(a, b), math.degrees(math.atan2(b, a))
    g.text(X(a) + 8, Y(b) - 8, f"z = {fmt(a)} {'+' if b >= 0 else '−'} {fmt(abs(b))}i", 13, BLUE, "start", weight=700)
    g.text(240, 300, f"|z| = √({fmt(a)}² + {fmt(b)}²) = {fmt(r)}, arg z = {th:.4g}°", 13, RED, weight=700)
    _m(g).update({"mod": r, "arg": th})


def _stats(g: Svg, s: dict):
    """Data as a bar chart (or frequency table): mean, median, mode, variance and standard deviation computed."""
    data = [float(v) for v in (s.get("data") or [2, 4, 4, 4, 5, 5, 7, 9])]
    xs = sorted(data)
    n = len(xs)
    mean = sum(xs) / n
    med = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
    freq = {v: xs.count(v) for v in xs}
    mode = max(freq, key=freq.get)
    var = sum((v - mean) ** 2 for v in xs) / n
    keys = sorted(freq)
    top = max(freq.values())
    for i, v in enumerate(keys):
        x = 70 + i * min(60, 360 / len(keys))
        hgt = 150 * freq[v] / top
        g.add(f'<rect x="{x}" y="{220 - hgt:.1f}" width="{min(44, 340 / len(keys)):.1f}" height="{hgt:.1f}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x + min(22, 170 / len(keys)), 238, fmt(v), 11, INK), g.text(x + min(22, 170 / len(keys)), 212 - hgt, str(freq[v]), 11, SOFT)
    g.text(240, 40, f"n = {n}: mean {fmt(mean)}, median {fmt(med)}, mode {fmt(mode)}", 13, INK, weight=700)
    g.text(240, 290, f"variance σ² = {fmt(var)}, standard deviation σ = {fmt(math.sqrt(var))}", 13, RED, weight=700)
    _m(g).update({"mean": mean, "median": med, "sd": math.sqrt(var)})


def _seq(g: Svg, s: dict):
    """Arithmetic / geometric progression: first terms plotted; nth term and the sum Sₙ computed."""
    kind, a, d, n = s.get("kind", "AP"), float(s.get("a", 2)), float(s.get("d", 3)), int(s.get("n", 8))
    terms = [a + k * d for k in range(n)] if kind == "AP" else [a * d ** k for k in range(n)]
    S = sum(terms)
    top = max(abs(t) for t in terms) or 1
    for k, t in enumerate(terms):
        x = 70 + k * (360 / n)
        hgt = 170 * abs(t) / top
        g.add(f'<rect x="{x:.1f}" y="{230 - hgt:.1f}" width="{0.6 * 360 / n:.1f}" height="{hgt:.1f}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x + 0.3 * 360 / n, 222 - hgt, fmt(t), 10, INK), g.text(x + 0.3 * 360 / n, 248, f"a{k + 1}".translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")), 10, SOFT)
    rule = f"aₙ = {fmt(a)} + (n − 1)·{fmt(d)}" if kind == "AP" else f"aₙ = {fmt(a)}·{fmt(d)}ⁿ⁻¹"
    g.text(240, 30, f"{kind}: {rule}", 14, INK, weight=700)
    g.text(240, 290, f"sum of the first {n} terms Sₙ = {fmt(S)}", 13, RED, weight=700)
    _m(g).update({"S": S, "last": terms[-1]})


def _line2d(g: Svg, s: dict):
    """Straight lines y = mx + c (or through two points): slopes, angle between them, intersection and a point's distance by code."""
    ls = s.get("lines") or [[1, 1], [-0.5, 4]]
    X, Y = _frame(g, (-6, 6), (-4, 6))
    for (m, c), col in zip(ls[:2], (BLUE, RED)):
        _curve(g, X, Y, [(x, m * x + c) for x in (-6, 6)], col, (-1e9, 1e9))
    info = []
    if len(ls) >= 2:
        (m1, c1), (m2, c2) = ls[:2]
        if abs(m1 - m2) > 1e-12:
            xi = (c2 - c1) / (m1 - m2)
            g.circle(X(xi), Y(m1 * xi + c1), 5, INK, INK)
            ang = math.degrees(math.atan(abs((m1 - m2) / (1 + m1 * m2)))) if abs(1 + m1 * m2) > 1e-12 else 90.0
            info.append(f"meet at ({fmt(xi)}, {fmt(m1 * xi + c1)}), angle {ang:.4g}°")
        else:
            info.append(f"parallel: distance {abs(c1 - c2) / math.sqrt(1 + m1 * m1):.4g}")
    if s.get("point"):
        px, py = s["point"]
        m, c = ls[0]
        dist = abs(m * px - py + c) / math.sqrt(m * m + 1)
        g.circle(X(px), Y(py), 5, GREEN, GREEN)
        info.append(f"distance of ({fmt(px)}, {fmt(py)}) from line 1 = {dist:.4g}")
    g.text(240, 300, "; ".join(info), 12, INK, weight=700)


NEW = {"fplot": _fplot, "conic": _conic, "tangent": _tangent, "area": _area, "unitcircle": _unitcircle, "trigplot": _trigplot,
       "numline": _numline, "ptree": _ptree, "perm": _perm, "matrix": _matrix, "argand": _argand, "stats": _stats, "seq": _seq,
       "line2d": _line2d}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
