"""Figure Kit families Physics still needs (Phase 61, root): circuits, ray optics, waves, fields, P-V cycles, modern physics.
Everything is computed by code from the spec (ray paths from the lens / mirror formula and Snell's law, current direction from
the cell's + terminal, field lines traced along E from + to -, B around a wire / in a solenoid by the right-hand rule, P-V
curves from PV = const / PV^γ = const). Each drawing records its geometry on g.meta so the unit tests can check the physics.
Registered into kit.DRAW / kit.FAMILIES at import (kit imports this module last)."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg, _ground  # noqa: F401  (_ground kept for parity with the mechanics templates)

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _meta(g: Svg) -> dict:
    if not hasattr(g, "meta"):
        g.meta = {}
    return g.meta


# ================================================================ circuits
ELEMENTS = ("ac", "cell", "battery", "resistor", "rheostat", "capacitor", "inductor", "switch", "ammeter", "voltmeter", "galvanometer", "bulb", "wire")
HALF = 22  # half the gap an element takes in its wire


def _element(g: Svg, el: dict, cx, cy, ux, uy, forward=1):
    """One element centred at (cx, cy) on a wire along (ux, uy); forward = the loop's direction of travel along u (±1)."""
    t = el.get("type", "resistor")
    nx, ny = -uy, ux
    P = lambda a, b: (cx + ux * a + nx * b, cy + uy * a + ny * b)  # a along the wire, b across it
    lab = el.get("label", "")
    if t in ("cell", "battery"):
        sgn = -forward if el.get("reverse") else forward  # the long (+) plate faces the way current leaves the cell
        plates = [(4, 15, 2.0), (-4, 8, 4.0)] if t == "cell" else [(10, 15, 2.0), (2, 8, 4.0), (-4, 15, 2.0), (-12, 8, 4.0)]
        for a, half, sw in plates:
            (x1, y1), (x2, y2) = P(a * sgn, -half), P(a * sgn, half)
            g.line(x1, y1, x2, y2, INK, sw)
        end = 4 if t == "cell" else 10
        g.line(*P(-HALF, 0), *P(-end, 0), INK, 2)
        g.line(*P(end, 0), *P(HALF, 0), INK, 2)
        px, py = P(sgn * (HALF + 8), -14)  # outside the element's box, beside the + plate's wire
        g.text(px, py, "+", 15, INK)
        _meta(g).setdefault("cells", []).append({"plus": P(sgn * end, 0), "minus": P(-sgn * end, 0), "label": lab})
    elif t == "ac":  # an AC source: a circle with one sine cycle (never a DC cell)
        g.line(*P(-HALF, 0), *P(-14, 0), INK, 2), g.line(*P(14, 0), *P(HALF, 0), INK, 2)
        g.circle(*P(0, 0), 14, "#FFFFFF", INK, 2)
        g.poly([P(-9 + 18 * i / 20, -6 * math.sin(2 * math.pi * i / 20)) for i in range(21)], close=False, c=INK, sw=1.6)
    elif t in ("resistor", "rheostat"):
        pts = [P(-HALF, 0)] + [P(-HALF + 4 + 36 * (i + 0.5) / 6, 8 if i % 2 else -8) for i in range(6)] + [P(HALF, 0)]
        g.poly(pts, close=False, c=INK, sw=2)
        if t == "rheostat":
            g.arrow(*P(-16, 16), *P(16, -16), INK, 1.8)
    elif t == "capacitor":
        for a in (-5, 5):
            g.line(*P(a, -15), *P(a, 15), INK, 2.4)
        g.line(*P(-HALF, 0), *P(-5, 0), INK, 2)
        g.line(*P(5, 0), *P(HALF, 0), INK, 2)
    elif t == "inductor":
        d = [f"M{P(-HALF, 0)[0]:.1f},{P(-HALF, 0)[1]:.1f}"]
        for i in range(4):
            a1 = -HALF + 11 * (i + 1)
            x, y = P(a1, 0)
            d.append(f"A5.5,5.5 0 0,1 {x:.1f},{y:.1f}")
        g.path(" ".join(d), INK, 2)
        g.see(*P(-HALF, -8), *P(HALF, 8))
    elif t == "switch":
        g.circle(*P(-14, 0), 3, INK, INK)
        g.circle(*P(14, 0), 3, INK, INK)
        g.line(*P(-HALF, 0), *P(-14, 0), INK, 2)
        g.line(*P(14, 0), *P(HALF, 0), INK, 2)
        g.line(*P(-14, 0), *(P(14, 0) if el.get("closed") else P(10, -14)), INK, 2)
    elif t in ("ammeter", "voltmeter", "galvanometer", "bulb"):
        g.line(*P(-HALF, 0), *P(-15, 0), INK, 2)
        g.line(*P(15, 0), *P(HALF, 0), INK, 2)
        g.circle(cx, cy, 15, "#FFFFFF")
        if t == "bulb":
            g.line(*P(-10, -10), *P(10, 10), INK, 1.6)
            g.line(*P(-10, 10), *P(10, -10), INK, 1.6)
        else:
            g.text(cx, cy, {"ammeter": "A", "voltmeter": "V", "galvanometer": "G"}[t], 15, INK)
    else:
        g.line(*P(-HALF, 0), *P(HALF, 0), INK, 2)
    if lab:
        x, y = P(0, -30)
        g.text(x, y, lab, 15, INK, italic=len(lab) <= 3, avoid=True)
    g.solid.append((min(P(-HALF, -16)[0], P(HALF, 16)[0]), min(P(-HALF, -16)[1], P(HALF, 16)[1]),
                    max(P(-HALF, -16)[0], P(HALF, 16)[0]), max(P(-HALF, -16)[1], P(HALF, 16)[1])))


def _wire_with_gaps(g: Svg, a, b, centres):
    """A straight wire a -> b with a gap of 2 * HALF around each element centre (given as fractions along it)."""
    (x1, y1), (x2, y2) = a, b
    L = math.hypot(x2 - x1, y2 - y1)
    cuts = sorted(centres)
    t0 = 0.0
    for t in cuts:
        t1 = t - HALF / L
        if t1 > t0:
            g.line(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0, x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1, INK, 2)
        t0 = t + HALF / L
    if t0 < 1:
        g.line(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0, x2, y2, INK, 2)


def _current_arrow(g: Svg, x, y, ux, uy, label="I"):
    g.arrow(x - ux * 12, y - uy * 12, x + ux * 12, y + uy * 12, RED, 2.6)
    _meta(g).setdefault("current", []).append((x, y, ux, uy))
    g.text(x - uy * 16, y + ux * 16, label, 15, RED, italic=True, avoid=True)


def _loop(g: Svg, s: dict):
    els = list(s.get("elements") or [])
    corners = [(80, 70), (400, 70), (400, 250), (80, 250)]  # clockwise on screen: top, right, bottom, left
    sides = [[] for _ in range(4)]
    names = ("top", "right", "bottom", "left")
    auto = [e for e in els if e.get("side") not in names]
    for e in els:
        if e.get("side") in names:
            sides[names.index(e["side"])].append(e)
    for i, e in enumerate(auto):
        min(sides, key=len).append(e) if i >= 4 else sides[i].append(e)
    cells = [e for e in els if e.get("type") in ("cell", "battery")]
    forward = -1 if (cells and cells[0].get("reverse")) else 1  # current leaves the first cell's + terminal
    placed = {}
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        ux, uy = (b[0] - a[0]), (b[1] - a[1])
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        n = len(sides[k])
        ts = [(j + 1) / (n + 1) for j in range(n)]
        _wire_with_gaps(g, a, b, ts)
        for e, t in zip(sides[k], ts):
            cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            _element(g, e, cx, cy, ux, uy, forward=1)
            placed[id(e)] = (cx, cy, ux, uy, k)
    if cells and s.get("current", True):
        for k in (0, 2):  # one arrow near the start of the top and of the bottom wire, along the current
            a, b = corners[k], corners[(k + 1) % 4]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            x, y = a[0] + ux * 26, a[1] + uy * 26
            _current_arrow(g, x, y, ux * forward, uy * forward)
    for m in s.get("meters") or []:  # a voltmeter (or any meter) across an element: a bridge outside the loop
        e = els[int(m.get("across", 0))] if els else None
        if e is None or id(e) not in placed:
            continue
        cx, cy, ux, uy, k = placed[id(e)]
        ox, oy = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[k]
        p1 = (cx - ux * (HALF + 8), cy - uy * (HALF + 8))
        p2 = (cx + ux * (HALF + 8), cy + uy * (HALF + 8))
        q1, q2 = (p1[0] + ox * 50, p1[1] + oy * 50), (p2[0] + ox * 50, p2[1] + oy * 50)
        g.line(*p1, *q1, INK, 1.8)
        g.line(*p2, *q2, INK, 1.8)
        mx, my = (q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2
        _wire_with_gaps(g, q1, q2, [0.5])
        _element(g, {"type": m.get("type", "voltmeter"), "label": m.get("label", "")}, mx, my, ux, uy)
        for p in (p1, p2):
            g.circle(*p, 3, INK, INK)


def _wheatstone(g: Svg, s: dict):
    """Wheatstone bridge: arms P (A-B), Q (B-C), R (A-D), S (D-C); galvanometer B-D; cell across A-C (below)."""
    A, B, C, D = (100, 160), (240, 60), (380, 160), (240, 260)
    arms = (s.get("arms") or ["P", "Q", "R", "S"])[:4]
    for (p, q), lab in zip(((A, B), (B, C), (A, D), (D, C)), arms):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        _wire_with_gaps(g, p, q, [0.5])
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        _element(g, {"type": "resistor"}, mx, my, ux, uy)
        ox, oy = mx - 240, my - 160  # the arm's label sits outside the diamond, clear of the element's box
        L2 = math.hypot(ox, oy)
        g.text(mx + ox / L2 * 40, my + oy / L2 * 40, lab, 15, INK, italic=len(lab) <= 3, avoid=True)
    _wire_with_gaps(g, B, D, [0.5])
    _element(g, {"type": "galvanometer"}, 240, 160, 0, 1)
    for (x, y), n in zip((A, B, C, D), "ABCD"):
        g.circle(x, y, 3.5, INK, INK)
        g.text(x + {"A": -16, "B": 0, "C": 16, "D": 0}[n], y + {"A": 0, "B": -16, "C": 0, "D": 16}[n], n, 14, SOFT)
    g.line(A[0], A[1], A[0], 300, INK, 2)
    g.line(C[0], C[1], C[0], 300, INK, 2)
    _wire_with_gaps(g, (A[0], 300), (C[0], 300), [0.5])
    _element(g, {"type": "cell"}, 240, 300, 1, 0, forward=-1 if s.get("reverse") else 1)
    g.text(240, 24, s.get("note", "balanced: P/Q = R/S, no galvanometer current"), 14, SOFT, weight=500, avoid=True)


def _meter_bridge(g: Svg, s: dict):
    """Meter bridge: a 100 cm wire A-C on a scale, R and S in the two gaps of the top strip, galvanometer from the middle
    terminal B to the jockey J at the balance length l from A (R/S = l / (100 - l)); cell and key across the wire."""
    y, xa, xc, yt = 228, 80, 400, 108
    l = float(s.get("l", 40))
    xj = xa + (xc - xa) * l / 100
    g.line(xa, y, xc, y, INK, 3.5)
    for k in range(0, 101, 10):
        x = xa + (xc - xa) * k / 100
        g.line(x, y + 4, x, y + (12 if k % 50 == 0 else 8), SOFT, 1.2)
    for k in (0, 50, 100):
        g.text(xa + (xc - xa) * k / 100 + (8 if k == 0 else -8 if k == 100 else 0), y + 22, f"{k}", 10, SOFT)
    g.line(xa, y, xa, yt, INK, 4)
    g.line(xc, y, xc, yt, INK, 4)
    for x1, x2 in ((xa, 140), (200, 280), (340, xc)):
        g.line(x1, yt, x2, yt, INK, 4)
    for cx, lab in ((170, s.get("R", "R")), (310, s.get("S", "S"))):
        _element(g, {"type": "resistor"}, cx, yt, 1, 0)
        g.text(cx, yt - 30, lab, 15, INK, italic=len(lab) <= 3, avoid=True)
    g.circle(240, yt, 3.5, INK, INK)
    g.text(240, yt - 18, "B", 13, SOFT)
    g.line(240, yt, 240, 150, INK, 2)
    _element(g, {"type": "galvanometer"}, 240, 168, 0, 1)
    g.line(240, 186, xj, y - 8, INK, 2)
    g.add(f'<path d="M{xj - 6:.1f},{y - 14:.1f} L{xj + 6:.1f},{y - 14:.1f} L{xj:.1f},{y - 1:.1f} Z" fill="{RED}"/>')
    g.text(xj - 16, y - 20, "J", 13, RED, weight=600)
    for (x, n) in ((xa, "A"), (xc, "C")):
        g.text(x + (13 if n == "A" else -13), y - 15, n, 13, SOFT)
    yl = y + 42
    g.line(xa, y, xa - 30, y, INK, 2)  # cell and key across the wire's ends A and C (current A -> C in the wire)
    g.line(xa - 30, y, xa - 30, 306, INK, 2)
    g.line(xc, y, xc + 30, y, INK, 2)
    g.line(xc + 30, y, xc + 30, 306, INK, 2)
    _wire_with_gaps(g, (xa - 30, 306), (xc + 30, 306), [0.5])
    _element(g, {"type": "cell"}, 240, 306, -1, 0, forward=1)
    g.arrow(xj - 2, yl, xa + 2, yl, BLUE, 1.6)
    g.arrow(xa + 2, yl, xj - 2, yl, BLUE, 1.6)
    g.text((xa + xj) / 2, yl - 12, s.get("l_label", f"l = {l:g} cm"), 13, BLUE, avoid=True)
    g.arrow(xj + 2, yl, xc - 2, yl, ORANGE, 1.6)
    g.arrow(xc - 2, yl, xj + 2, yl, ORANGE, 1.6)
    g.text((xj + xc) / 2, yl - 12, s.get("rest_label", f"100 − l = {100 - l:g} cm"), 13, ORANGE, avoid=True)
    g.text(240, 28, s.get("note", "balance: R / S = l / (100 − l)"), 14, SOFT, weight=500, avoid=True)
    _meta(g).update({"l": l, "ratio": l / (100 - l) if l < 100 else None})


def _potentiometer(g: Svg, s: dict):
    """Potentiometer: wire A-B (length L) with a driver cell; a secondary cell E with its + also at A, galvanometer, jockey J at
    a balancing length l from A (E = k l)."""
    y, xa, xb = 150, 70, 420
    g.line(xa, y, xb, y, INK, 4)
    for i in range(11):
        x = xa + (xb - xa) * i / 10
        g.line(x, y + 4, x, y + 10, SOFT, 1)
    g.text(xa - 14, y, "A", 14, SOFT)
    g.text(xb + 14, y, "B", 14, SOFT)
    g.line(xa, y, xa, 60, INK, 2)
    g.line(xb, y, xb, 60, INK, 2)
    _wire_with_gaps(g, (xa, 60), (xb, 60), [0.3, 0.6])
    # driver: + toward A (the current enters the wire at A)
    _element(g, {"type": "cell", "label": s.get("driver", "E₀"), "reverse": True}, xa + (xb - xa) * 0.3, 60, 1, 0)
    _element(g, {"type": "rheostat", "label": "Rh"}, xa + (xb - xa) * 0.6, 60, 1, 0)
    l = float(s.get("l", 0.55))
    jx = xa + (xb - xa) * l
    g.line(xa, y, xa, 250, INK, 2)
    _wire_with_gaps(g, (xa, 250), (jx, 250), [0.3, 0.7])
    _element(g, {"type": "cell", "label": s.get("cell", "E"), "reverse": True}, xa + (jx - xa) * 0.3, 250, 1, 0)
    _element(g, {"type": "galvanometer"}, xa + (jx - xa) * 0.7, 250, 1, 0)
    g.line(jx, 250, jx, y + 12, INK, 2)
    g.poly([(jx - 6, y + 22), (jx + 6, y + 22), (jx, y + 6)], INK, INK, 1)
    g.text(jx + 16, y + 30, "J", 14, SOFT, italic=True)
    g.line(xa, y - 26, jx, y - 26, BLUE, 1.4)
    g.text((xa + jx) / 2, y - 38, s.get("l_label", "l"), 15, BLUE, italic=True, avoid=True)
    _meta(g)["jockey"] = (jx - xa) / (xb - xa)
    g.text(240, 292, s.get("note", "balance: E = k l (no current through G)"), 14, SOFT, weight=500, avoid=True)


SUBS = "₁₂₃₄₅₆"


def _parallel(g: Svg, s: dict):
    """Branches in parallel between nodes A (left) and B (right), stacked; an optional external path B -> A along the bottom.
    Assumed directions (Kirchhoff): every branch current A -> B (a cell's + faces B unless "reverse"), the external current B -> A."""
    br = [list(b) for b in (s.get("branches") or [[{"type": "cell", "label": "ε₁, r₁"}], [{"type": "cell", "label": "ε₂, r₂"}]])][:4]
    ext = list(s.get("external") or [])
    xa, xb = 110, 370
    ys = [70 + i * (150 / max(1, len(br) - 1)) for i in range(len(br))] if len(br) > 1 else [120]
    yb = 268 if ext else ys[-1]
    g.line(xa, ys[0], xa, yb, INK, 2)
    g.line(xb, ys[0], xb, yb, INK, 2)
    m = _meta(g)
    m["branch_dirs"] = []
    for k, (y, els) in enumerate(zip(ys, br)):
        ts = [0.42 + 0.32 * (j + 0.5) / len(els) for j in range(len(els))] if els else []
        _wire_with_gaps(g, (xa, y), (xb, y), ts)
        for e, t in zip(els, ts):
            _element(g, e, xa + (xb - xa) * t, y, 1, 0, forward=1)
        lab = (s.get("labels") or [])[k] if k < len(s.get("labels") or []) else f"I{SUBS[k]}"
        _current_arrow(g, xa + 34, y, 1, 0, lab)
        m["branch_dirs"].append(1)
    if ext:
        ts = [(j + 1) / (len(ext) + 1) for j in range(len(ext))]
        _wire_with_gaps(g, (xb, yb), (xa, yb), ts)  # drawn B -> A: an external cell's + faces A
        for e, t in zip(ext, ts):
            _element(g, e, xb + (xa - xb) * t, yb, -1, 0, forward=1)
        _current_arrow(g, xb - 30, yb, -1, 0, s.get("external_label", "I"))
        m["external_dir"] = -1
    for (x, y), n in (((xa, ys[0]), "A"), ((xb, ys[0]), "B")):
        g.circle(x, y, 3.5, INK, INK)
        g.text(x + (-16 if n == "A" else 16), y - 14, n, 14, SOFT)
    if s.get("note"):
        g.text(240, 26, s["note"], 14, SOFT, weight=500, avoid=True)


def _junction(g: Svg, s: dict):
    """Kirchhoff's junction rule: wires meet at a node; each current flows "in" (arrow toward the node) or "out"."""
    cur = s.get("currents") or [{"label": "I₁", "dir": "in", "angle": 180}, {"label": "I₂", "dir": "in", "angle": 90}, {"label": "I₃", "dir": "out", "angle": 0}]
    cx, cy, R = 240, 150, 105
    m = _meta(g)
    m["in"], m["out"] = [], []
    for c in cur[:6]:
        a = math.radians(float(c.get("angle", 0)))
        ux, uy = math.cos(a), -math.sin(a)
        ex, ey = cx + ux * R, cy + uy * R
        g.line(cx, cy, ex, ey, INK, 2)
        mx, my = cx + ux * R * 0.55, cy + uy * R * 0.55
        inward = c.get("dir", "in") == "in"
        d = -1 if inward else 1
        g.arrow(mx - ux * d * 14, my - uy * d * 14, mx + ux * d * 14, my + uy * d * 14, RED, 2.6)
        g.text(cx + ux * (R + 18), cy + uy * (R + 18), c.get("label", "I"), 15, RED, italic=True, avoid=True)
        m["in" if inward else "out"].append(c.get("label", "I"))
        m.setdefault("arrows", []).append((ux * d, uy * d, ux, uy))
    g.circle(cx, cy, 5, INK, INK)
    g.text(240, 308, s.get("note", "Σ I(in) = Σ I(out)"), 15, INK, weight=600, avoid=True)


def _two_loop(g: Svg, s: dict):
    """A two-mesh network: three vertical branches (left, middle, right) between a top and a bottom rail, branch currents
    with assumed directions (up through a branch whose cell's + faces up, else down), and clockwise loop arrows."""
    br = [list(b) for b in (s.get("branches") or [[{"type": "cell", "label": "ε₁"}], [{"type": "resistor", "label": "R₂"}], [{"type": "cell", "label": "ε₂"}]])][:3]
    xs, yt, yb = (100, 240, 380), 66, 262
    g.line(xs[0], yt, xs[2], yt, INK, 2)
    g.line(xs[0], yb, xs[2], yb, INK, 2)
    m = _meta(g)
    m["branch_dirs"] = []
    for k, (x, els) in enumerate(zip(xs, br)):
        ts = [0.35 + 0.45 * (j + 0.5) / len(els) for j in range(len(els))] if els else []
        _wire_with_gaps(g, (x, yb), (x, yt), ts)  # drawn bottom -> top: forward = up, a cell's + faces up
        for e, t in zip(els, ts):
            _element(g, e, x, yb + (yt - yb) * t, 0, -1, forward=1)
        up = any(e.get("type") in ("cell", "battery") and not e.get("reverse") for e in els)
        d = s.get("dirs", [])[k] if k < len(s.get("dirs") or []) else ("up" if up else "down")
        uy = -1 if d == "up" else 1
        lab = (s.get("labels") or [])[k] if k < len(s.get("labels") or []) else f"I{SUBS[k]}"
        _current_arrow(g, x, yb - 30 if uy < 0 else yt + 30, 0, uy, lab)
        m["branch_dirs"].append(d)
    for (x, y), n in (((xs[1], yt), "P"), ((xs[1], yb), "Q")):
        g.circle(x, y, 3.5, INK, INK)
        g.text(x + 14, y + (-12 if n == "P" else 14), n, 13, SOFT)
    if s.get("loops", True):
        for cx, lab in ((170, "loop 1"), (310, "loop 2")):
            r = 26
            g.path(f"M{cx - r:.1f},{164:.1f} A{r},{r} 0 1,1 {cx:.1f},{164 + r:.1f}", BLUE, 1.8)
            g.arrow(cx + 6, 164 + r, cx - 2, 164 + r, BLUE, 1.8)
            g.text(cx, 164 - r - 14, lab, 12, BLUE, avoid=True)
        m["loops"] = "clockwise"


def _circuit(g: Svg, s: dict):
    {"wheatstone": _wheatstone, "potentiometer": _potentiometer, "meter_bridge": _meter_bridge, "parallel": _parallel, "junction": _junction,
     "two_loop": _two_loop}.get(s.get("layout", "loop"), _loop)(g, s)


# ================================================================ ray optics
def _line_through(p, q, x):
    """y on the line p -> q at a given x."""
    (x1, y1), (x2, y2) = p, q
    return y1 + (y2 - y1) * (x - x1) / ((x2 - x1) or 1e-9)


def _optics(g: Svg, s: dict):
    el = s.get("element", "convex_lens")
    if el == "prism":
        return _prism(g, s)
    F = 70.0
    u = float(s.get("u", 3)) * F / 1.0 if float(s.get("u", 3)) < 20 else float(s.get("u"))  # in units of f (default) or px
    u = max(12.0, min(u, 220.0))
    h = 46.0 * float(s.get("h", 1))
    mirror = "mirror" in el
    X0, Y0 = (330 if mirror else 240), 170
    S = lambda x, y: (X0 + x, Y0 - y)  # optics coords (x right, y up, element at 0) -> screen
    g.line(20, Y0, 460, Y0, SOFT, 1.4, dash=True)  # principal axis
    obj = (-u, h)
    rays, img = [], None
    if not mirror:
        f = F if el == "convex_lens" else -F
        if abs(1 / f - 1 / u) < 1e-9:
            raise ValueError("object at the focus: image at infinity")  # a figure failure, never a crash
        v = 1 / (1 / f + 1 / (-u))  # 1/v - 1/u = 1/f, u = -u (object on the left)
        img = (v, h * v / (-u))
        if el == "convex_lens":
            g.path(f"M{X0},{Y0 - 110} Q{X0 + 22},{Y0} {X0},{Y0 + 110} Q{X0 - 22},{Y0} {X0},{Y0 - 110}", BLUE, 2, "#1F5FAD", 0.12)
        else:
            g.path(f"M{X0 - 12},{Y0 - 110} L{X0 + 12},{Y0 - 110} Q{X0},{Y0} {X0 + 12},{Y0 + 110} L{X0 - 12},{Y0 + 110} Q{X0},{Y0} {X0 - 12},{Y0 - 110}", BLUE, 2, "#1F5FAD", 0.12)
        for x, lab in ((-F, "F"), (F, "F′"), (-2 * F, "2F"), (2 * F, "2F′")):
            g.circle(*S(x, 0), 2.6, INK, INK)
            g.text(*S(x, -14), lab, 13, SOFT)
        # ray 1: parallel to the axis, then through F' (convex) / as if from F (concave)
        hit = (0, h)
        rays.append([obj, hit, (300, _line_through(hit, (f, 0), 300) if el == "convex_lens" else _line_through((f, 0), hit, 300))])
        if el != "convex_lens":
            rays[-1].append(("virtual", (f, 0)))
        # ray 2: through the optical centre, undeviated
        rays.append([obj, (0, 0), (300, _line_through(obj, (0, 0), 300))])
        # ray 3 (convex, object beyond F): through F, then parallel to the axis
        if el == "convex_lens" and u > F + 4:
            y3 = _line_through(obj, (-F, 0), 0)
            rays.append([obj, (0, y3), (300, y3)])
    else:
        R_ = 2 * F
        f = -F if el == "concave_mirror" else (F if el == "convex_mirror" else None)
        if f is None:  # plane mirror
            img = (u, h)
        else:
            v = 1 / (1 / f - 1 / (-u))  # 1/v + 1/u = 1/f
            img = (v, -h * v / (-u))
        bend = {"concave_mirror": -14, "convex_mirror": 14}.get(el, 0)
        g.path(f"M{X0},{Y0 - 110} Q{X0 + bend * 2},{Y0} {X0},{Y0 + 110}", INK, 3)
        for k in range(-100, 110, 16):
            g.line(X0 + 4 + (bend * 2 * (1 - (k / 110) ** 2)) / 2, Y0 + k, X0 + 14 + (bend * (1 - (k / 110) ** 2)), Y0 + k - 8, SOFT, 1.1)
        if f is not None:
            for x, lab in ((f, "F"), (2 * f, "C")):
                g.circle(*S(x, 0), 2.6, INK, INK)
                g.text(*S(x, -14), lab, 13, SOFT)
        hit = (0, h)
        if f is None:
            rays.append([obj, hit, (-300, h)])  # normal incidence on the plane mirror: straight back
            rays[-1].append(("virtual", (img[0], h)))
            rays.append([obj, (0, 0), (-300, _line_through((0, 0), (-u, -h), -300))])
            rays[-1].append(("virtual", img))
        else:
            # ray 1: parallel -> reflected through F (concave) / as if from F behind (convex)
            far = -300
            rays.append([obj, hit, (far, _line_through(hit, (f, 0), far))])
            if el == "convex_mirror":
                rays[-1].append(("virtual", (f, 0)))
            # ray 2: to the pole, reflected symmetrically about the axis
            rays.append([obj, (0, 0), (far, _line_through((0, 0), (-u, -h), far))])
            if el == "convex_mirror":
                rays[-1].append(("virtual", img))
            # ray 3: toward C, reflected back on itself
            if el == "concave_mirror" and abs(u - R_) > 6:
                yc = _line_through(obj, (2 * f, 0), 0)
                rays.append([obj, (0, yc), (far, _line_through((0, yc), (2 * f, 0), far))])
    # draw the object, the rays (arrow on each leg), the image
    g.arrow(*S(-u, 0), *S(-u, h), GREEN, 3)
    g.text(*S(-u, h + 16), s.get("object", "O"), 14, GREEN, avoid=True)
    real = (img[0] > 0) if not mirror else (img[0] < 0)
    clip = lambda p: (max(-235.0, min(p[0], 225.0)) if not mirror else max(-320.0, min(p[0], 140.0)), p[1])
    for r in rays:
        pts = [p for p in r if not (isinstance(p, tuple) and p and p[0] == "virtual")]
        virt = [p[1] for p in r if isinstance(p, tuple) and p and p[0] == "virtual"]
        a, b, c = pts[0], pts[1], pts[2]
        # the leg after the element stops at the plate's edge (y within +-140)
        cx_, cy_ = c
        if abs(cy_) > 140:
            cx_ = b[0] + (c[0] - b[0]) * (math.copysign(140, cy_) - b[1]) / ((c[1] - b[1]) or 1e-9)
            cy_ = math.copysign(140, cy_)
        c = clip((cx_, cy_))
        g.line(*S(*a), *S(*b), RED, 2)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        g.arrow(*S(mx - 8 * (b[0] - a[0]) / L, my - 8 * (b[1] - a[1]) / L), *S(mx + 8 * (b[0] - a[0]) / L, my + 8 * (b[1] - a[1]) / L), RED, 2.2)
        g.line(*S(*b), *S(*c), RED, 2)
        mx, my = (b[0] + c[0]) / 2, (b[1] + c[1]) / 2
        L = math.hypot(c[0] - b[0], c[1] - b[1]) or 1
        g.arrow(*S(mx - 8 * (c[0] - b[0]) / L, my - 8 * (c[1] - b[1]) / L), *S(mx + 8 * (c[0] - b[0]) / L, my + 8 * (c[1] - b[1]) / L), RED, 2.2)
        for vp in virt + ([img] if not real and img not in virt else []):  # a virtual image: every ray traced back to it, dashed
            g.line(*S(*b), *S(*vp), RED, 1.4, dash=True)
        _meta(g).setdefault("rays", []).append({"in": (a, b), "out": (b, (pts[2][0], pts[2][1]))})
    if img and abs(img[0]) < 230 and abs(img[1]) < 140:
        g.add(f'<line x1="{S(img[0], 0)[0]:.1f}" y1="{Y0}" x2="{S(*img)[0]:.1f}" y2="{S(*img)[1]:.1f}" stroke="{ORANGE}" stroke-width="3"'
              + ("" if real else ' stroke-dasharray="6 4"') + f' marker-end="{g.head(ORANGE)}"/>')
        g.see(*S(img[0], 0), *S(*img))
        g.segs.append((*S(img[0], 0), *S(*img)))
        g.text(*S(img[0], img[1] + math.copysign(16, img[1] or 1)), s.get("image", "I") + ("" if real else " (virtual)"), 14, ORANGE, avoid=True)
    _meta(g).update({"image": img, "f": F, "u": u, "real": real, "element": el})


def _refract(d, n, n1, n2):
    """Snell's law in vector form: unit direction d, unit normal n (pointing against d), n1 -> n2. None = total internal reflection."""
    cosi = -(d[0] * n[0] + d[1] * n[1])
    r = n1 / n2
    k = 1 - r * r * (1 - cosi * cosi)
    if k < 0:
        return None
    t = (r * d[0] + (r * cosi - math.sqrt(k)) * n[0], r * d[1] + (r * cosi - math.sqrt(k)) * n[1])
    L = math.hypot(*t)
    return (t[0] / L, t[1] / L)


def _prism(g: Svg, s: dict):
    """A glass prism (apex up): the ray bends toward the base at both faces (Snell, n = 1.5), deviation δ."""
    A, B, C = (240, 50), (130, 250), (350, 250)  # screen coords, y down
    n = float(s.get("n", 1.5))
    i = math.radians(float(s.get("i", 45)))
    g.poly([A, B, C], "#1F5FAD", BLUE, 2)
    g.parts[-1] = g.parts[-1].replace('fill="#1F5FAD"', 'fill="#1F5FAD" fill-opacity="0.10"')
    g.text(240, 82, "A", 14, SOFT, italic=True)
    t = 0.5
    P = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
    ex, ey = B[0] - A[0], B[1] - A[1]
    L = math.hypot(ex, ey)
    nl = (-ey / L, ex / L)  # outward normal of the left face (pointing left / up)
    if nl[0] > 0:
        nl = (-nl[0], -nl[1])
    # incident direction: angle i to the normal, coming from the lower left (toward the face)
    dn = (-nl[0], -nl[1])  # inward normal
    nang = math.atan2(dn[1], dn[0])
    d0 = (math.cos(nang - i), math.sin(nang - i))  # angle i to the normal, on the side that comes in from the left, rising
    d1 = _refract(d0, nl, 1.0, n)
    # inside: from P along d1 to the right face A-C
    fx, fy = C[0] - A[0], C[1] - A[1]
    den = d1[0] * fy - d1[1] * fx
    tt = ((A[0] - P[0]) * fy - (A[1] - P[1]) * fx) / den
    Q = (P[0] + d1[0] * tt, P[1] + d1[1] * tt)
    Lf = math.hypot(fx, fy)
    nr = (fy / Lf, -fx / Lf)  # outward normal of the right face
    if nr[0] < 0:
        nr = (-nr[0], -nr[1])
    d2 = _refract(d1, (-nr[0], -nr[1]), n, 1.0) or d1
    start = (P[0] - d0[0] * 120, P[1] - d0[1] * 120)
    end = (Q[0] + d2[0] * 120, Q[1] + d2[1] * 120)
    g.line(*start, *P, RED, 2.2)
    g.arrow(start[0] + d0[0] * 50, start[1] + d0[1] * 50, start[0] + d0[0] * 70, start[1] + d0[1] * 70, RED, 2.2)
    g.line(*P, *Q, RED, 2.2)
    g.line(*Q, *end, RED, 2.2)
    g.arrow(Q[0] + d2[0] * 60, Q[1] + d2[1] * 60, Q[0] + d2[0] * 80, Q[1] + d2[1] * 80, RED, 2.2)
    for p, nn in ((P, nl), (Q, nr)):
        g.line(p[0] - nn[0] * 34, p[1] - nn[1] * 34, p[0] + nn[0] * 34, p[1] + nn[1] * 34, SOFT, 1.2, dash=True)
    g.line(*P, P[0] + d0[0] * 150, P[1] + d0[1] * 150, SOFT, 1.2, dash=True)  # the undeviated path, to show δ
    dev = math.degrees(math.acos(max(-1, min(1, d0[0] * d2[0] + d0[1] * d2[1]))))
    g.text(Q[0] + 70, Q[1] + 6, s.get("delta", "δ"), 16, SOFT, italic=True, avoid=True)
    _meta(g).update({"d_in": d0, "d_out": d2, "deviation": dev, "base_y": 250})


# ================================================================ waves
def _wave(g: Svg, s: dict):
    kind = s.get("kind", "sine")
    x0, x1, y0 = 50, 440, 165
    A = 60 * float(s.get("amp", 1))
    if kind == "wavefront":
        return _wavefront(g, s)
    g.arrow(x0 - 10, y0, x1 + 18, y0, SOFT, 1.4)
    g.text(x1 + 22, y0 + 14, s.get("x_label", "x"), 14, SOFT, italic=True)
    if kind == "standing":
        n = int(s.get("harmonic", 3))
        L = x1 - x0
        f = lambda x: A * math.sin(n * math.pi * (x - x0) / L)
        for sgn, dash, c in ((1, False, BLUE), (-1, True, BLUE)):
            pts = [(x, y0 - sgn * f(x)) for x in range(x0, x1 + 1, 4)]
            g.poly(pts, close=False, c=c, sw=2.4 if not dash else 1.6)
            if dash:
                g.parts[-1] = g.parts[-1].replace("/>", ' stroke-dasharray="6 5"/>')
        nodes = [x0 + L * k / n for k in range(n + 1)]
        anti = [x0 + L * (k + 0.5) / n for k in range(n)]
        for k, x in enumerate(nodes):
            g.circle(x, y0, 4, INK, INK)
            g.text(x + (14 if k == 0 else -14 if k == n else 0), y0 + 22, "N", 14, INK, avoid=True)
        for x in anti:
            g.text(x, y0 - A - 22, "A", 14, ORANGE, avoid=True)
        g.line(x0, y0 - 80, x0, y0 + 80, INK, 3)
        g.line(x1, y0 - 80, x1, y0 + 80, INK, 3)
        g.line(nodes[0], y0 + 46, nodes[1], y0 + 46, SOFT, 1.2)
        g.text((nodes[0] + nodes[1]) / 2, y0 + 60, s.get("spacing", "λ/2"), 14, SOFT, italic=True, avoid=True)
        _meta(g).update({"nodes": nodes, "antinodes": anti, "n": n})
        return
    lam = (x1 - x0) / float(s.get("cycles", 2))
    if kind == "superposition":
        r = float(s.get("ratio", 1.5))
        ph = math.radians(float(s.get("phase", 0)))
        f1 = lambda x: 0.6 * A * math.sin(2 * math.pi * (x - x0) / lam)
        f2 = lambda x: 0.6 * A * math.sin(2 * math.pi * r * (x - x0) / lam + ph)
        for f, c in ((f1, BLUE), (f2, ORANGE)):
            g.poly([(x, y0 - f(x)) for x in range(x0, x1 + 1, 3)], close=False, c=c, sw=1.6)
            g.parts[-1] = g.parts[-1].replace("/>", ' stroke-dasharray="6 5"/>')
        g.poly([(x, y0 - f1(x) - f2(x)) for x in range(x0, x1 + 1, 3)], close=False, c=RED, sw=2.6)
        g.text(x1 - 30, y0 - 1.3 * A - 10, s.get("label", "y = y₁ + y₂"), 14, RED, avoid=True)
        _meta(g).update({"f1": f1, "f2": f2, "x": list(range(x0, x1 + 1, 3)), "y0": y0})
        return
    f = lambda x: A * math.sin(2 * math.pi * (x - x0) / lam)
    g.poly([(x, y0 - f(x)) for x in range(x0, x1 + 1, 3)], close=False, c=BLUE, sw=2.6)
    c1, c2 = x0 + lam / 4, x0 + lam * 5 / 4
    g.line(c1, y0 - A - 20, c2, y0 - A - 20, SOFT, 1.4)
    for x in (c1, c2):
        g.line(x, y0 - A - 26, x, y0 - A - 4, SOFT, 1.2)
    g.text((c1 + c2) / 2, y0 - A - 34, s.get("wavelength", "λ"), 16, SOFT, italic=True, avoid=True)
    g.line(c1, y0, c1, y0 - A, ORANGE, 1.6)
    g.text(c1 - 16, y0 - A / 2, s.get("amplitude", "A"), 15, ORANGE, italic=True, avoid=True)
    if s.get("travel"):
        sg = 1 if s["travel"] == "right" else -1
        g.arrow(240 - 40 * sg, y0 + A + 34, 240 + 40 * sg, y0 + A + 34, GREEN, 2.4)
        g.text(240 + 60 * sg, y0 + A + 34, "v", 15, GREEN, italic=True)
    _meta(g).update({"crests": [c1, c2], "lambda": lam})


def _wavefront(g: Svg, s: dict):
    """Plane wavefronts (parallel lines, rays perpendicular) or spherical ones (arcs around S, rays radial)."""
    arrows = []
    if s.get("shape", "plane") == "plane":
        for k in range(5):
            x = 110 + 60 * k
            g.line(x, 50, x, 280, BLUE, 2)
        for y in (90, 165, 240):
            g.arrow(70, y, 420, y, RED, 2)
            arrows.append(((70, y), (420, y)))
        g.text(110, 34, s.get("label", "wavefronts"), 13, SOFT, weight=500)
        _meta(g).update({"fronts": "vertical", "rays": arrows})
        return
    sx, sy = 120, 165
    g.circle(sx, sy, 5, INK, INK)
    g.text(sx - 14, sy + 16, "S", 14, INK, italic=True)
    for r in (50, 100, 150, 200):
        g.path(f"M{sx + r * math.cos(math.radians(-55)):.1f},{sy + r * math.sin(math.radians(-55)):.1f} A{r},{r} 0 0,1 "
               f"{sx + r * math.cos(math.radians(55)):.1f},{sy + r * math.sin(math.radians(55)):.1f}", BLUE, 2)
        g.see(sx - 4, sy - r, sx + r, sy + r)
    for a in (-40, 0, 40):
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        g.arrow(sx + ux * 14, sy + uy * 14, sx + ux * 230, sy + uy * 230, RED, 2)
        arrows.append(((sx, sy), (sx + ux * 230, sy + uy * 230)))
    _meta(g).update({"source": (sx, sy), "rays": arrows})


# ================================================================ fields
def _E(charges, x, y):
    ex = ey = 0.0
    for q, cx, cy in charges:
        dx, dy = x - cx, y - cy
        r2 = dx * dx + dy * dy + 1e-6
        k = q / (r2 * math.sqrt(r2))
        ex += k * dx
        ey += k * dy
    return ex, ey


def _V(charges, x, y):
    return sum(q / math.hypot(x - cx, y - cy) for q, cx, cy in charges if math.hypot(x - cx, y - cy) > 1e-6)


def _field_charges(g: Svg, s: dict):
    cs = [(float(c.get("q", 1)), float(c.get("x", 0.5)) * 480, float(c.get("y", 0.5)) * 320) for c in s.get("charges") or [{"q": 1, "x": 0.35}, {"q": -1, "x": 0.65}]]
    pos = [c for c in cs if c[0] > 0]
    sgn = 1 if pos else -1  # with no positive charge, lines are traced backward from the negative ones
    starts = pos or [c for c in cs if c[0] < 0]
    arrows = []
    for q, cx, cy in starts:
        n = int(8 * abs(q))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            x, y = cx + 12 * math.cos(a), cy + 12 * math.sin(a)
            pts = [(x, y)]
            for _ in range(500):
                ex, ey = _E(cs, x, y)
                m = math.hypot(ex, ey) or 1
                x, y = x + sgn * 4 * ex / m, y + sgn * 4 * ey / m
                pts.append((x, y))
                if not (-30 < x < 510 and -30 < y < 350) or any(qq * sgn < 0 and math.hypot(x - xx, y - yy) < 12 for qq, xx, yy in cs):
                    break
            cut = next((k for k, (px, py) in enumerate(pts) if not (10 <= px <= 470 and 10 <= py <= 310)), len(pts))
            pts = pts[:max(2, cut)]  # a line ends where it leaves the plate (never clamped into a bent edge run)
            g.poly(pts, close=False, c=BLUE, sw=1.5)
            j = min(len(pts) - 2, max(1, len(pts) // 3))
            (ax, ay), (bx, by) = pts[j], pts[j + 1]
            d = math.hypot(bx - ax, by - ay) or 1
            ex, ey = _E(cs, ax, ay)  # root (iteration 91): the arrow is the field's own direction there (+ outward, − inward)
            m = math.hypot(ex, ey) or 1
            ux, uy = ex / m, ey / m
            g.arrow(ax - ux * 6, ay - uy * 6, ax + ux * 6, ay + uy * 6, BLUE, 2)
            arrows.append((ax, ay, ux, uy))
    if s.get("equipotentials", True):  # marching squares on V: dashed-looking thin contours
        levels = []
        for q, cx, cy in cs:
            for r in (34, 70):
                levels.append(_V(cs, cx + r, cy + 0.01))
        step = 6
        grid = {(i, j): _V(cs, i * step, j * step) for i in range(0, 81) for j in range(0, 54)}
        for lv in levels:
            for i in range(80):
                for j in range(53):
                    v = [grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]]
                    pts = []
                    corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    for e in range(4):
                        a, b = v[e], v[(e + 1) % 4]
                        if (a - lv) * (b - lv) < 0:
                            t = (lv - a) / (b - a)
                            (x1, y1), (x2, y2) = corners[e], corners[(e + 1) % 4]
                            pts.append(((x1 + (x2 - x1) * t) * step, (y1 + (y2 - y1) * t) * step))
                    if len(pts) == 2:
                        g.add(f'<line x1="{pts[0][0]:.1f}" y1="{pts[0][1]:.1f}" x2="{pts[1][0]:.1f}" y2="{pts[1][1]:.1f}" stroke="{ORANGE}" stroke-width="1.1"/>')
    for q, cx, cy in cs:
        g.circle(cx, cy, 13, "#F2E3D3" if q > 0 else "#DCE6F0", RED if q > 0 else BLUE, 2)
        g.text(cx, cy, "+" if q > 0 else "−", 17, RED if q > 0 else BLUE)
        g.solid.append((cx - 13, cy - 13, cx + 13, cy + 13))
    _meta(g).update({"charges": cs, "arrows": arrows})


def _field_wire(g: Svg, s: dict):
    """A straight wire perpendicular to the page: current out (⊙) -> B anticlockwise as seen; into (⊗) -> clockwise."""
    cx, cy = 240, 165
    out = s.get("current", "out") == "out"
    g.circle(cx, cy, 12, "#FFFFFF", INK, 2)
    if out:
        g.circle(cx, cy, 3.5, INK, INK)
    else:
        g.line(cx - 7, cy - 7, cx + 7, cy + 7, INK, 2)
        g.line(cx - 7, cy + 7, cx + 7, cy - 7, INK, 2)
    arrows = []
    for r in (44, 84, 124):
        g.circle(cx, cy, r, "none", BLUE, 1.6)
        # tangent at the top of the circle: anticlockwise on screen = moving left at the top
        ux = -1 if out else 1
        g.arrow(cx - ux * 10, cy - r, cx + ux * 10, cy - r, BLUE, 2.4)
        arrows.append((cx, cy - r, ux, 0))
        g.arrow(cx + ux * 10, cy + r, cx - ux * 10, cy + r, BLUE, 2.4)
        g.arrow(cx - r, cy + ux * 10, cx - r, cy - ux * 10, BLUE, 2.4)  # left side: down when anticlockwise
        g.arrow(cx + r, cy - ux * 10, cx + r, cy + ux * 10, BLUE, 2.4)
    g.text(cx + 150, cy - 110, s.get("label", "B"), 17, BLUE, italic=True, avoid=True)
    g.text(cx, cy + 150, s.get("note", "I out of the page (⊙)" if out else "I into the page (⊗)"), 13, SOFT, weight=500, avoid=True)
    _meta(g).update({"out": out, "arrows": arrows})


def _field_solenoid(g: Svg, s: dict):
    """A solenoid along x: front-side current 'up' or 'down'; the right-hand rule gives B inside (front up -> B to the left);
    B leaves the N end."""
    x0, x1, cy, ry = 130, 350, 165, 50
    up = s.get("front", "up") == "up"
    turns = int(s.get("turns", 7))
    bdir = -1 if up else 1  # +1 = B points right inside
    for k in range(turns):
        x = x0 + (x1 - x0) * k / (turns - 1)
        g.path(f"M{x:.1f},{cy - ry} A12,{ry} 0 0,0 {x:.1f},{cy + ry}", SOFT, 1.4)  # back half (thin)
        g.path(f"M{x:.1f},{cy + ry} A12,{ry} 0 0,0 {x:.1f},{cy - ry}", ORANGE, 2.4)  # front half
        g.see(x - 14, cy - ry - 2, x + 14, cy + ry + 2)
    xm = x0 + (x1 - x0) * 0.5 / (turns - 1)
    g.arrow(xm + 14, cy + (14 if up else -14), xm + 14, cy + (-14 if up else 14), ORANGE, 2.4)
    g.text(xm + 32, cy + (-30 if up else 30), "I", 15, ORANGE, italic=True, avoid=True)
    for dy in (-22, 0, 22):
        a, b = (x1 + 30, x0 - 30) if bdir < 0 else (x0 - 30, x1 + 30)
        g.arrow(a, cy + dy, b, cy + dy, BLUE, 2)
    for sgn in (-1, 1):  # outside return loops
        g.path(f"M{x0 - 30},{cy} C{x0 - 90},{cy + sgn * 150} {x1 + 90},{cy + sgn * 150} {x1 + 30},{cy}", BLUE, 1.4)
        g.see(x0 - 90, cy + sgn * 120, x1 + 90, cy)
    nx, sx = (x0 - 52, x1 + 52) if bdir < 0 else (x1 + 52, x0 - 52)
    g.text(nx, cy - 44, "N", 17, RED)
    g.text(sx, cy - 44, "S", 17, BLUE)
    g.text(240, cy - ry - 30, s.get("label", "B inside: uniform"), 13, SOFT, weight=500, avoid=True)
    _meta(g).update({"b_inside": bdir, "north_x": nx, "front_up": up})


def _field_sample(g: Svg, s: dict):
    """A sample in a uniform external B: diamagnetic -> lines bend AROUND it (fewer inside, expelled); para / ferro -> lines crowd INTO it."""
    cx, cy, R = 240, 160, 52
    dia = s.get("material", "dia").startswith("dia")
    g.circle(cx, cy, R, "#EEF2F7", INK, 2)
    k = 1.0 if dia else -0.45  # streamlines of psi = y (1 - k R^2 / r^2): k > 0 bends lines around (expelled), k < 0 draws them in
    psi = lambda x, y: y * (1 - k * R * R / max(x * x + y * y, 1))
    for y0 in (-120, -90, -60, -30, 30, 60, 90, 120):
        pts = []
        for j in range(61):
            x = -220 + j * 440 / 60
            lo, hi = (1e-3, 200) if y0 > 0 else (-200, -1e-3)
            for _ in range(50):  # bisection on |y| for psi(x, y) = y0 (psi is monotonic in y outside the sample)
                mid = (lo + hi) / 2
                if (psi(x, mid) - y0) * (1 if y0 > 0 else -1) > 0:
                    hi, lo = (mid, lo) if y0 > 0 else (hi, mid)
                else:
                    lo, hi = (mid, hi) if y0 > 0 else (lo, mid)
            yy = (lo + hi) / 2
            if x * x + yy * yy < R * R and pts:  # inside the sample: the line runs straight on (denser, para) at its entry height
                yy = pts[-1][1] - cy
            pts.append((cx + x, cy + yy))
        g.poly(pts, close=False, c=BLUE, sw=1.5)
        g.arrow(pts[8][0], pts[8][1], pts[9][0], pts[9][1], BLUE, 2)
    g.text(cx, cy, s.get("label", "diamagnetic" if dia else "paramagnetic"), 11, INK, weight=700)
    g.text(400, 24, s.get("b_label", "external B"), 13, BLUE, avoid=True)
    g.text(240, 306, s.get("note", "lines pushed out: B inside slightly less" if dia else "lines drawn in: B inside slightly more"), 12, SOFT, avoid=True)


def _field(g: Svg, s: dict):
    {"wire": _field_wire, "solenoid": _field_solenoid, "sample": _field_sample}.get(s.get("kind", "charges"), _field_charges)(g, s)


# ================================================================ thermodynamics: P-V
LAWS = ("isobaric", "isochoric", "isothermal", "adiabatic")


def pv_problems(s: dict) -> list[str]:
    st, pr = s.get("states") or [], s.get("processes") or []
    errs = []
    if len(st) < 2 or len(pr) not in (len(st) - 1, len(st)):
        return ["P-V figure: states and processes do not match (n states, n-1 or n processes)"]
    g_ = float(s.get("gamma", 1.4))
    for k, law in enumerate(pr):
        a, b = st[k], st[(k + 1) % len(st)]
        Va, Pa, Vb, Pb = (float(a["V"]), float(a["P"]), float(b["V"]), float(b["P"]))
        exp_ = {"isobaric": None, "isochoric": None, "isothermal": 1.0, "adiabatic": g_}.get(law, "bad") if isinstance(law, str) else "bad"
        if exp_ == "bad":
            errs.append(f"unknown process {law!r}")
        elif law == "isobaric" and abs(Pa - Pb) > 0.02 * max(Pa, Pb):
            errs.append(f"isobaric {a.get('label')}→{b.get('label')}: P changes")
        elif law == "isochoric" and abs(Va - Vb) > 0.02 * max(Va, Vb):
            errs.append(f"isochoric {a.get('label')}→{b.get('label')}: V changes")
        elif exp_ not in (None, "bad") and abs(Pa * Va ** exp_ - Pb * Vb ** exp_) > 0.03 * Pa * Va ** exp_:
            errs.append(f"{law} {a.get('label')}→{b.get('label')}: P·V^{exp_:g} not constant")
    return errs


def _pv(g: Svg, s: dict):
    st, pr = s.get("states") or [], s.get("processes") or []
    g_ = float(s.get("gamma", 1.4))
    Vs, Ps = [float(x["V"]) for x in st], [float(x["P"]) for x in st]
    vmax, pmax = max(Vs) * 1.15, max(Ps) * 1.15
    X = lambda v: 80 + v / vmax * 360
    Y = lambda p: 275 - p / pmax * 235
    g.arrow(80, 275, 455, 275, SOFT, 1.4)
    g.arrow(80, 275, 80, 30, SOFT, 1.4)
    g.text(455, 292, "V", 15, SOFT, italic=True)
    g.text(66, 34, "P", 15, SOFT, italic=True)
    poly = []
    for k, law in enumerate(pr):
        a, b = st[k], st[(k + 1) % len(st)]
        Va, Pa, Vb, Pb = float(a["V"]), float(a["P"]), float(b["V"]), float(b["P"])
        n = 40
        if law in ("isothermal", "adiabatic"):
            e = 1.0 if law == "isothermal" else g_
            pts = [(Va + (Vb - Va) * i / n, Pa * (Va / (Va + (Vb - Va) * i / n)) ** e) for i in range(n + 1)]
        else:
            pts = [(Va + (Vb - Va) * i / n, Pa + (Pb - Pa) * i / n) for i in range(n + 1)]
        scr = [(X(v), Y(p)) for v, p in pts]
        g.poly(scr, close=False, c=RED if law in ("isothermal",) else (BLUE if law == "adiabatic" else INK), sw=2.4)
        m = n // 2
        (ax, ay), (bx, by) = scr[m - 1], scr[m + 1]
        d = math.hypot(bx - ax, by - ay) or 1
        g.arrow(scr[m][0] - 7 * (bx - ax) / d, scr[m][1] - 7 * (by - ay) / d, scr[m][0] + 7 * (bx - ax) / d, scr[m][1] + 7 * (by - ay) / d, INK, 2.2)
        poly += pts[:-1]
        _meta(g).setdefault("curves", []).append({"law": law, "pts": pts})
    closed = len(pr) == len(st)
    work = 0.0
    if closed:
        for (v1, p1), (v2, p2) in zip(poly, poly[1:] + poly[:1]):
            work += (v2 - v1) * (p1 + p2) / 2  # ∮ P dV: clockwise in the P-V plane -> positive
        if s.get("shade", True):
            g.add('<polygon points="' + " ".join(f"{X(v):.1f},{Y(p):.1f}" for v, p in poly) + f'" fill="{ORANGE}" fill-opacity="0.12" stroke="none"/>')
        cx = sum(X(v) for v, _ in poly) / len(poly)
        cy = sum(Y(p) for _, p in poly) / len(poly)
        g.text(cx, cy, s.get("work_label", "W > 0 (clockwise)" if work > 0 else "W < 0 (anticlockwise)"), 13, ORANGE, weight=600, avoid=True)
    for x in st:
        g.circle(X(float(x["V"])), Y(float(x["P"])), 3.5, INK, INK)
        g.text(X(float(x["V"])) + 12, Y(float(x["P"])) - 12, x.get("label", ""), 14, INK, avoid=True)
    _meta(g).update({"work": work, "closed": closed})


# ================================================================ modern physics
def _modern(g: Svg, s: dict):
    kind = s.get("kind", "photoelectric_ke")
    if kind == "decay_chain":
        return _decay_chain(g, s)
    L, R, T, B = 80, 440, 40, 260
    if kind == "photoelectric_ke":  # K_max = h ν − φ: a line from the threshold ν₀, slope h, intercept −φ
        y0 = 190
        g.arrow(L, y0, R + 10, y0, SOFT, 1.4)
        g.arrow(L, 290, L, T, SOFT, 1.4)
        g.text(R + 12, y0 + 16, "ν", 15, SOFT, italic=True)
        g.text(L - 10, T - 6, "K_max", 14, SOFT, "end")
        nu0 = L + 120
        g.line(L, y0 + (nu0 - L) * 0.55, nu0, y0, RED, 1.6, dash=True)  # extension to −φ
        g.line(nu0, y0, R, y0 - (R - nu0) * 0.55, RED, 2.6)
        g.circle(nu0, y0, 3.5, INK, INK)
        g.text(nu0, y0 + 18, "ν₀", 14, INK, italic=True)
        g.text(L - 8, y0 + (nu0 - L) * 0.55, "−φ", 14, RED, "end")
        g.text(R - 60, y0 - (R - nu0) * 0.55 + 6, s.get("slope", "slope = h"), 14, RED, avoid=True)
        _meta(g).update({"threshold_x": nu0, "slope": 0.55})
    elif kind == "photoelectric_iv":  # same stopping potential −V₀; saturation current ∝ intensity
        x0 = 230
        g.arrow(L, B, R + 10, B, SOFT, 1.4)
        g.arrow(x0, B + 10, x0, T, SOFT, 1.4)
        g.text(R + 12, B + 16, "V", 15, SOFT, italic=True)
        g.text(x0 - 10, T - 6, "I", 15, SOFT, italic=True, anchor="end")
        v0 = x0 - 110
        sat = []
        for k, (lab, c) in enumerate(((s.get("high", "I₂ (high intensity)"), RED), (s.get("low", "I₁"), BLUE))):
            top = T + 30 + k * 70
            pts = [(v0, B)] + [(v0 + (x0 + 60 - v0) * t, B - (B - top) * (1 - math.exp(-4 * t)) / (1 - math.exp(-4))) for t in [i / 20 for i in range(1, 21)]] + [(R, top)]
            g.poly(pts, close=False, c=c, sw=2.4)
            g.text(R - 50, top - 14, lab, 13, c, avoid=True)
            sat.append(B - top)
        g.circle(v0, B, 3.5, INK, INK)
        g.text(v0, B + 18, "−V₀", 14, INK)
        _meta(g).update({"stopping_x": v0, "saturation": sat})
    elif kind == "decay":  # N = N₀ e^{−λt}; half-life marks: N₀/2 at T½, N₀/4 at 2T½
        g.arrow(L, B, R + 10, B, SOFT, 1.4)
        g.arrow(L, B, L, T - 10, SOFT, 1.4)
        g.text(R + 12, B + 16, "t", 15, SOFT, italic=True)
        g.text(L - 8, T - 10, "N", 15, SOFT, italic=True, anchor="end")
        th = 90.0  # px per half-life
        f = lambda t: (B - T) * 0.5 ** (t / th)
        g.poly([(L + t, B - f(t)) for t in range(0, int(R - L) + 1, 4)], close=False, c=RED, sw=2.6)
        marks = []
        for k, lab in ((1, "N₀/2"), (2, "N₀/4"), (3, "N₀/8")):
            x, y = L + k * th, B - f(k * th)
            g.line(x, B, x, y, SOFT, 1.2, dash=True)
            g.line(L, y, x, y, SOFT, 1.2, dash=True)
            g.text(L - 8, y, lab, 12, SOFT, "end")
            g.text(x, B + 16, f"{k}T½" if k > 1 else "T½", 12, SOFT)
            marks.append((k, (B - y) / (B - T)))
        g.text(L - 8, T, "N₀", 13, SOFT, "end")
        _meta(g).update({"marks": marks})


SYMBOLS = {92: "U", 91: "Pa", 90: "Th", 89: "Ac", 88: "Ra", 87: "Fr", 86: "Rn", 85: "At", 84: "Po", 83: "Bi", 82: "Pb", 81: "Tl", 6: "C", 7: "N",
           55: "Cs", 56: "Ba", 27: "Co", 28: "Ni", 19: "K", 20: "Ca", 18: "Ar", 11: "Na", 12: "Mg", 1: "H", 2: "He", 15: "P", 16: "S", 53: "I", 54: "Xe"}


def decay_step(A: int, Z: int, mode: str) -> tuple[int, int]:
    return {"alpha": (A - 4, Z - 2), "beta-": (A, Z + 1), "beta+": (A, Z - 1), "gamma": (A, Z)}[mode]


def _decay_chain(g: Svg, s: dict):
    st = s.get("start") or {"A": 238, "Z": 92}
    A, Z = int(st["A"]), int(st["Z"])
    steps = (s.get("steps") or ["alpha", "beta-"])[:3]
    chain = [(A, Z)]
    for m in steps:
        A, Z = decay_step(A, Z, m)
        chain.append((A, Z))
    n = len(chain)
    xs = [60 + (360 / max(1, n - 1)) * i for i in range(n)]
    part = {"alpha": "α (⁴₂He)", "beta-": "β⁻ (e⁻ + ν̄)", "beta+": "β⁺ (e⁺ + ν)", "gamma": "γ"}
    for i, ((a, z), x) in enumerate(zip(chain, xs)):
        g.add(f'<rect x="{x - 40:.1f}" y="140" width="80" height="54" rx="8" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>')
        g.see(x - 42, 138, x + 42, 196)
        g.solid.append((x - 40, 140, x + 40, 194))
        g.text(x, 158, f"A = {a}", 12, SOFT)
        g.text(x, 178, f"{SYMBOLS.get(z, 'X')}  Z = {z}", 14, INK)
        if i < n - 1:
            g.arrow(x + 44, 167, xs[i + 1] - 44, 167, RED, 2.4)
            g.text((x + xs[i + 1]) / 2, 128, part[steps[i]], 13, RED, avoid=True)
    _meta(g).update({"chain": chain})


def _drift(g: Svg, s: dict):
    """Free electrons in a conductor: random thermal paths, a net drift v_d OPPOSITE to the field E; the conventional current I
    runs along E. Optional ions (lattice) and the cross-section A with length l (for I = n e A v_d)."""
    import random
    rnd = random.Random(int(s.get("seed", 3)))
    x0, x1, y0, y1 = 70, 410, 90, 230
    g.add(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="14" fill="#EEF3F8" stroke="{INK}" stroke-width="2"/>')
    right = s.get("field", "right") == "right"
    ex = 1 if right else -1
    if s.get("ions", True):
        for i in range(5):
            for j in range(3):
                g.circle(x0 + 40 + i * 68, y0 + 30 + j * 40, 5, SOFT, "#D5DCE4")
    n = int(s.get("electrons", 6))
    for k in range(n):
        x, y = x0 + 50 + rnd.random() * (x1 - x0 - 100), y0 + 20 + rnd.random() * (y1 - y0 - 40)
        pts = [(x, y)]
        for _ in range(3):  # a short zig-zag thermal path, biased against E
            x += rnd.uniform(-22, 22) - ex * 9
            y = min(y1 - 14, max(y0 + 14, y + rnd.uniform(-20, 20)))
            pts.append((x, y))
        g.poly(pts, close=False, c=SOFT, sw=1.2)
        g.circle(*pts[-1], 5, BLUE, BLUE)
    g.arrow(240 - 0 * ex, 60, 240 + 70 * ex, 60, ORANGE, 2.6)
    g.text(240 + 35 * ex, 42, s.get("field_label", "E"), 16, ORANGE, italic=True, avoid=True)
    g.arrow(240, 262, 240 - 70 * ex, 262, BLUE, 2.6)
    g.text(240 - 35 * ex, 284, s.get("label", "v_d (electrons)"), 14, BLUE, avoid=True)
    if s.get("current", True):
        g.arrow(x1 + 10 if right else x0 - 10, 160, x1 + 50 if right else x0 - 50, 160, RED, 2.6)
        g.text(x1 + 30 if right else x0 - 30, 140, "I", 16, RED, italic=True, avoid=True)
    if s.get("note"):
        g.text(240, 22, s["note"], 13, SOFT, weight=500, avoid=True)
    _meta(g).update({"field": ex, "drift": -ex, "current": ex})


_lay = lambda name: (lambda g, s: _circuit(g, dict(s, layout=name)))
DRAW = {"drift": _drift, "junction": _lay("junction"), "parallel": _lay("parallel"), "two_loop": _lay("two_loop"), "wheatstone": _lay("wheatstone"),
        "potentiometer": _lay("potentiometer"), "meter_bridge": _lay("meter_bridge"), "circuit": _circuit, "optics": _optics, "wave": _wave, "field": _field, "pv": _pv, "modern": _modern}


def problems(spec: dict) -> list[str]:
    fam = spec.get("family")
    errs = []
    if fam == "circuit":
        for e in spec.get("elements") or []:
            if e.get("type") not in ELEMENTS:
                errs.append(f"circuit: unknown element {e.get('type')!r}")
    if fam == "optics" and spec.get("element") not in ("convex_lens", "concave_lens", "concave_mirror", "convex_mirror", "plane_mirror", "prism"):
        errs.append(f"optics: unknown element {spec.get('element')!r}")
    if fam == "pv":
        errs += pv_problems(spec)
    if fam == "modern" and spec.get("kind") == "decay_chain":
        for m in spec.get("steps") or []:
            if m not in ("alpha", "beta-", "beta+", "gamma"):
                errs.append(f"decay: unknown mode {m!r}")
    return errs


kit.DRAW.update(DRAW)
kit.FAMILIES = kit.FAMILIES + tuple(DRAW)
kit.EXTRA_CHECKS.append(problems)
