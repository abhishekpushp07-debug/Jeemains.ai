"""Physics kit 10 (root, 18 Dec): the five Class XII chapters with the most text boxes, drawn by code with every number computed
from the card's own values. Ray optics: image formation by lenses / mirrors for any object position, prism deviation (δ and δm),
microscope / telescope. Wave optics: Huygens wavefronts (plane, spherical, refraction), Brewster's angle. EMI: Lenz's law, eddy
currents, LR growth / decay. Atoms: hydrogen spectral series with exact eV and λ. Nuclei: decay chains, the N–Z stability plot,
fission / fusion with Q from atomic masses."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-9 else (f"{x:.0f}" if abs(x) >= 1000 else f"{x:.3g}")  # noqa: E731
U_MEV = 931.494
HC_EV_NM = 1239.84


def _clip(x1, y1, x2, y2, box=(12, 34, 468, 270)):
    """Liang–Barsky: the part of a segment inside the drawing box (None when outside)."""
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - box[0]), (dx, box[2] - x1), (-dy, y1 - box[1]), (dy, box[3] - y1)):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return x1 + t0 * dx, y1 + t0 * dy, x1 + t1 * dx, y1 + t1 * dy


def _seg(g, x1, y1, x2, y2, c, sw=2.0, dash=False, arrow=False):
    s = _clip(x1, y1, x2, y2)
    if s:
        (g.arrow if arrow else g.line)(*s, c, sw, dash)


# ---------------------------------------------------------------- ray optics
def _imagerays(g: Svg, s: dict):
    """Image by a thin lens or spherical mirror for the card's object position (Cartesian signs, distances in cm): lens
    1/v − 1/u = 1/f, m = v/u; mirror 1/v + 1/u = 1/f, m = −v/u. Three principal rays drawn to the computed image."""
    el = s.get("element", "convex_lens")
    lens = el.endswith("lens")
    fa, ua, h = abs(float(s.get("f", 10))), abs(float(s.get("u", 30))), abs(float(s.get("h", 2)))
    f = (fa if el in ("convex_lens", "convex_mirror") else -fa) if lens else (-fa if el == "concave_mirror" else fa)
    u = -ua
    inv = (1 / f + 1 / u) if lens else (1 / f - 1 / u)
    v = None if abs(inv) < 1e-9 else 1 / inv
    m = None if v is None else (v / u if lens else -v / u)
    ox, oy = (250 if lens else 360), 160
    span = max(ua, 2 * fa, abs(v) if v is not None and abs(v) < 6 * ua else 0)
    sc = (200 if lens else 300) / span if lens or v is None or v < 0 else 150 / max(ua, fa * 2, v)
    sc = min(sc, 300 / max(ua, 1e-9))
    hi = None if m is None else m * h
    hs = 80 / max(h, abs(hi) if hi is not None and abs(hi) < 6 * h else h)
    X, Y = (lambda x: ox + x * sc), (lambda y: oy - y * hs)
    g.line(14, oy, 466, oy, SOFT, 1.2)
    if lens:
        g.ellipse(ox, oy, 10, 110, INK, dash=False) if f > 0 else (g.line(ox, oy - 110, ox, oy + 110, INK, 3), g.line(ox - 9, oy - 110, ox + 9, oy - 110, INK, 2), g.line(ox - 9, oy + 110, ox + 9, oy + 110, INK, 2))
        marks = [(-fa, "F"), (fa, "F"), (-2 * fa, "2F"), (2 * fa, "2F")]
    else:
        bend = -14 if el == "concave_mirror" else 14
        g.path(f"M {ox + bend} {oy - 115} Q {ox - bend} {oy} {ox + bend} {oy + 115}", INK, 3)
        marks = [(f, "F"), (2 * f, "C")]
    for x, lab in marks:
        if 16 < X(x) < 464:
            g.circle(X(x), oy, 2.6, INK, INK), g.text(X(x), oy + 16, lab, 11, INK, weight=700, avoid=True)
    g.arrow(X(u), oy, X(u), Y(h), GREEN, 3)
    g.text(X(u) - 8, Y(h * 0.5) + 4, "object", 11, GREEN, "end", weight=700, avoid=True)
    pts = [(0, h), (0, 0)] + ([(0, hi)] if hi is not None and abs(hi) < 3 * h else [])
    for lx, ly in pts:
        _seg(g, X(u), Y(h), X(lx), Y(ly), BLUE, 1.8)
        if v is None:  # object at F: rays leave parallel to the central ray
            dx, dy = (0 - u), (0 - h)
            sgn = 1 if lens else -1
            _seg(g, X(0), Y(ly), X(sgn * 40 * fa), Y(ly + dy * 40 * fa / dx), RED, 1.8)
            continue
        real = (v > 0) if lens else (v < 0)
        dxv, dyv = v - lx, hi - ly
        if real:
            k = 3.0
            _seg(g, X(lx), Y(ly), X(lx + dxv * k), Y(ly + dyv * k), RED, 1.8)
        else:  # diverging: the ray leaves away from the virtual image; its back-extension (dashed) meets there
            k = 2.5
            _seg(g, X(lx), Y(ly), X(lx - dxv * k), Y(ly - dyv * k), RED, 1.8)
            _seg(g, X(lx), Y(ly), X(v), Y(hi), SOFT, 1.2, dash=True)
    if v is not None and hi is not None and 16 < X(v) < 464:
        g.arrow(X(v), oy, X(v), Y(hi), ORANGE, 3, dash=not ((v > 0) if lens else (v < 0)))
    if v is None:
        line2 = "object at F: image at infinity"
        nat = ""
    else:
        real = (v > 0) if lens else (v < 0)
        nat = f"{'real, inverted' if real else 'virtual, erect'}, {'magnified' if abs(m) > 1.001 else 'same size' if abs(abs(m) - 1) <= 1e-3 else 'diminished'}"
        line2 = f"v = {fmt(v)} cm, m = {fmt(m)}: {nat}"
    name = el.replace("_", " ")
    eq = "1/v − 1/u = 1/f" if lens else "1/v + 1/u = 1/f"
    g.text(240, 290, f"{name}: f = {fmt(f)} cm, u = {fmt(u)} cm ({eq})", 12, INK, weight=700)
    g.text(240, 310, line2, 12, RED, weight=700)
    _m(g).update({"v": v, "m": m, "nature": nat})


def _sphref(g: Svg, s: dict):
    """Refraction at a spherical surface: n₂/v − n₁/u = (n₂ − n₁)/R (Cartesian signs, cm); an axial object point O and its image I by
    code, one ray refracted at the surface (real image when v > 0, else virtual, traced back dashed)."""
    n1, n2, R, ua = float(s.get("n1", 1.0)), float(s.get("n2", 1.5)), float(s.get("R", 20)), abs(float(s.get("u", 30)))
    u = -ua
    inv = ((n2 - n1) / R + n1 / u) / n2
    v = None if abs(inv) < 1e-12 else 1 / inv
    ox, oy = 240, 160
    span = max(ua, abs(v) if v is not None and abs(v) < 4 * ua else 0, abs(R))
    sc = 200 / span
    X = lambda x: ox + x * sc  # noqa: E731
    g.line(14, oy, 466, oy, SOFT, 1.2)
    rp = abs(R) * sc
    bulge = 1 if R > 0 else -1  # R > 0: centre on the right (convex towards the object)
    cx = ox + bulge * rp
    a = math.asin(min(0.95, 100 / rp)) if rp > 0 else 0.5
    x1, y1 = cx - bulge * rp * math.cos(a), oy - rp * math.sin(a)
    x2, y2 = cx - bulge * rp * math.cos(a), oy + rp * math.sin(a)
    g.path(f"M {x1} {y1} A {rp} {rp} 0 0 {0 if bulge > 0 else 1} {x2} {y2}", INK, 3)
    g.text(420, oy - 100, f"n₂ = {fmt(n2)}", 11, SOFT, "end")
    g.text(60, oy - 100, f"n₁ = {fmt(n1)}", 11, SOFT, "start")
    if 16 < cx < 464:
        g.circle(cx, oy, 2.6, INK, INK), g.text(cx, oy + 16, "C", 11, INK, weight=700, avoid=True)
    g.circle(X(u), oy, 4, GREEN, GREEN), g.text(X(u), oy + 18, "O", 12, GREEN, weight=700, avoid=True)
    hy = min(50, 0.8 * rp)  # the ray meets the surface this far above the axis (on the drawn arc)
    sx = cx - bulge * math.sqrt(max(0.0, rp ** 2 - hy ** 2))
    _seg(g, X(u), oy, sx, oy - hy, BLUE, 2)
    if v is not None:
        real = v > 0
        if real:
            _seg(g, sx, oy - hy, X(v) + (X(v) - sx) * 0.3, oy + hy * 0.3, RED, 2)
        else:
            _seg(g, sx, oy - hy, sx + (sx - X(v)), oy - 2 * hy, RED, 2)
            _seg(g, sx, oy - hy, X(v), oy, SOFT, 1.2, dash=True)
        if 16 < X(v) < 464:
            g.circle(X(v), oy, 4, ORANGE, ORANGE), g.text(X(v), oy + 18, "I", 12, ORANGE, weight=700, avoid=True)
        res = f"v = {fmt(v)} cm ({'real' if real else 'virtual'} image)"
    else:
        res = "rays leave parallel: image at infinity"
    g.text(240, 288, f"n₂/v − n₁/u = (n₂ − n₁)/R: n₁ = {fmt(n1)}, n₂ = {fmt(n2)}, u = {fmt(u)} cm, R = {fmt(R)} cm", 11, INK, weight=700)
    g.text(240, 308, res, 12, RED, weight=700)
    _m(g).update({"v": v})


def _prism(g: Svg, s: dict):
    """Refraction through a prism of angle A and index n: r₁ + r₂ = A, δ = i + e − A; minimum deviation δm = 2 sin⁻¹(n sin A/2) − A
    (at i = (A + δm)/2, the ray inside ∥ base). TIR at the second face when n sin r₂ > 1."""
    A, n = float(s.get("A", 60)), float(s.get("n", 1.5))
    dm = 2 * math.degrees(math.asin(min(1, n * math.sin(math.radians(A / 2))))) - A
    i = float(s.get("i") or (A + dm) / 2)
    r1 = math.degrees(math.asin(math.sin(math.radians(i)) / n))
    r2 = A - r1
    se = n * math.sin(math.radians(r2))
    e = math.degrees(math.asin(se)) if se <= 1 else None
    P = (240, 50)
    hgt = 210
    w = hgt * math.tan(math.radians(A / 2))
    B, C = (240 - w, 50 + hgt), (240 + w, 50 + hgt)
    g.poly([P, B, C], fill="#DCEBF7", c=INK, sw=2)
    g.text(240, 38, f"A = {fmt(A)}°", 11, INK, weight=700)
    ang = lambda a: (math.cos(math.radians(a)), -math.sin(math.radians(a)))  # noqa: E731  (y down)
    E1 = (P[0] + 0.55 * (B[0] - P[0]), P[1] + 0.55 * (B[1] - P[1]))
    din = ang(-A / 2 + i)
    g.arrow(E1[0] - 120 * din[0], E1[1] - 120 * din[1], E1[0], E1[1], BLUE, 2.4)
    nn = ang(180 - A / 2)
    g.line(E1[0] - 40 * nn[0], E1[1] - 40 * nn[1], E1[0] + 40 * nn[0], E1[1] + 40 * nn[1], SOFT, 1.1, dash=True)
    d2 = ang(r1 - A / 2)
    # intersection with the right face P + t (C − P)
    ex, ey = C[0] - P[0], C[1] - P[1]
    den = d2[0] * ey - d2[1] * ex
    t = ((P[0] - E1[0]) * ey - (P[1] - E1[1]) * ex) / den
    E2 = (E1[0] + t * d2[0], E1[1] + t * d2[1])
    g.line(E1[0], E1[1], E2[0], E2[1], BLUE, 2.4)
    n2 = ang(A / 2)
    g.line(E2[0] - 40 * n2[0], E2[1] - 40 * n2[1], E2[0] + 40 * n2[0], E2[1] + 40 * n2[1], SOFT, 1.1, dash=True)
    if e is None:
        g.text(240, 292, f"n sin r₂ = {se:.2f} > 1: total internal reflection at the second face", 12, RED, weight=700)
    else:
        dout = ang(A / 2 - e)
        g.arrow(E2[0], E2[1], E2[0] + 120 * dout[0], E2[1] + 120 * dout[1], RED, 2.4)
        dev = i + e - A
        g.text(240, 292, f"i = {fmt(i)}°, r₁ = {r1:.1f}°, r₂ = {r2:.1f}°, e = {e:.1f}°  →  δ = i + e − A = {dev:.1f}°", 12, INK, weight=700)
    g.text(240, 312, f"n = {fmt(n)}: δm = 2 sin⁻¹(n sin A/2) − A = {dm:.1f}° (at i = {(A + dm) / 2:.1f}°)", 12, RED, weight=700)
    _m(g).update({"dm": dm, "r1": r1, "e": e})


def _scope(g: Svg, s: dict):
    """Compound microscope (normal adjustment: m ≈ (L/fo)(D/fe)) or astronomical telescope (m = fo/fe, length fo + fe). The rays are
    drawn on a schematic layout (not to scale) that obeys the lens formula; every number printed is the card's own."""
    kind = s.get("kind", "telescope")
    fo, fe, D = float(s.get("fo", 100 if kind == "telescope" else 1)), float(s.get("fe", 5 if kind == "telescope" else 2.5)), float(s.get("D", 25))
    oy = 150
    if kind == "telescope":
        xo, fod, fed = 60, 280, 80
        xi, xe = xo + fod, xo + fod + fed
        sl1 = 0.12
        yi = oy + fod * sl1
        for h0 in (-40, 0, 40):
            g.line(14, oy + h0 - (xo - 14) * sl1, xo, oy + h0, BLUE, 1.6)
            ye = yi + (yi - (oy + h0)) / (xi - xo) * (xe - xi)
            g.line(xo, oy + h0, xe, ye, BLUE, 1.6)
            sl = (oy - yi) / (xe - xi)
            _seg(g, xe, ye, xe + 40, ye + sl * 40, RED, 1.8, arrow=True)
        g.arrow(xi, oy, xi, yi, ORANGE, 2.4)
        m = fo / fe
        line = f"telescope: m = fo/fe = {fmt(fo)}/{fmt(fe)} = {fmt(m)}, length = fo + fe = {fmt(fo + fe)} cm"
        line2 = f"final image at the near point: m = (fo/fe)(1 + fe/D) = {fmt(m * (1 + fe / D))}"
    else:
        L = float(s.get("L", 15))
        vo = fo + L
        uo = 1 / (1 / vo - 1 / fo)
        mo = vo / uo
        xo, ud, vd, fed = 110, 50, 230, 80
        xi, xe = xo + vd, xo + vd + fed
        h = 14
        hi = -h * vd / ud
        g.arrow(xo - ud, oy, xo - ud, oy - h, GREEN, 2.6)
        for ly in (oy - h, oy):
            g.line(xo - ud, oy - h, xo, ly, BLUE, 1.6)
            ye = (oy - hi) + ((oy - hi) - ly) / (xi - xo) * (xe - xi)
            g.line(xo, ly, xe, ye, BLUE, 1.6)
            sl = hi / (xe - xi)
            _seg(g, xe, ye, xe + 40, ye + sl * 40, RED, 1.8, arrow=True)
        g.arrow(xi, oy, xi, oy - hi, ORANGE, 2.6)
        near = s.get("image", "infinity") == "near"  # final image at the near point: me = 1 + D/fe
        me = (1 + D / fe) if near else D / fe
        m = (L / fo) * me
        line = f"microscope: mo ≈ L/fo = {fmt(L / fo)}, me = {'1 + D/fe' if near else 'D/fe'} = {fmt(me)}"
        line2 = f"m = mo × me = {fmt(L / fo)} × {fmt(me)} = {fmt(m)} ({'image at the near point' if near else 'normal adjustment'})"
    g.line(14, oy, 466, oy, SOFT, 1.1)
    for x, lab in ((xo, "objective"), (xe, "eyepiece")):
        g.ellipse(x, oy, 6, 80, INK, dash=False)
        g.text(x, oy - 94, lab, 11, INK, weight=700)
    g.text(240, 268, "(schematic, not to scale)", 10, SOFT)
    g.text(240, 288, line, 12, INK, weight=700)
    g.text(240, 308, line2, 12, RED, weight=700)
    _m(g).update({"m": m})


# ---------------------------------------------------------------- wave optics
def _huygens(g: Svg, s: dict):
    """Huygens' principle: every point of a wavefront is a source of secondary wavelets; the new front is their envelope (plane or
    spherical). kind "refraction": a plane front meeting a denser medium; speed v₂ = v₁/n, λ₂ = λ₁/n and sin i / sin r = n₂/n₁."""
    kind = s.get("kind", "plane")
    if kind == "spherical":
        sx, sy = 70, 150
        for r in (50, 100, 150):
            g.path(f"M {sx + r * math.cos(1.0)} {sy - r * math.sin(1.0)} A {r} {r} 0 0 1 {sx + r * math.cos(1.0)} {sy + r * math.sin(1.0)}", BLUE if r < 150 else RED, 2.2)
        for a in (-0.6, -0.2, 0.2, 0.6):
            cx, cy = sx + 100 * math.cos(a), sy + 100 * math.sin(a)
            g.circle(cx, cy, 2.5, INK, INK)
            g.path(f"M {cx + 50 * math.cos(-1.2)} {cy + 50 * math.sin(-1.2)} A 50 50 0 0 1 {cx + 50 * math.cos(1.2)} {cy + 50 * math.sin(1.2)}", SOFT, 1.1)
        g.circle(sx, sy, 4, INK, INK), g.text(sx, sy + 20, "source", 11, INK, weight=700)
        g.text(240, 290, "spherical wavefront: wavelets of radius vt from every point → the new (larger) sphere", 12, INK, weight=700)
        return
    if kind == "plane":
        for x, c in ((120, BLUE), (220, RED)):
            g.line(x, 50, x, 250, c, 2.4)
        for y in (70, 110, 150, 190, 230):
            g.circle(120, y, 2.5, INK, INK)
            g.path(f"M 120 {y - 100} A 100 100 0 0 1 120 {y + 100}", SOFT, 1.0)
        g.arrow(240, 150, 300, 150, INK, 2.2)
        g.text(330, 154, "direction of travel", 11, INK, "start", weight=700)
        g.text(240, 290, "plane wavefront AB → wavelets of radius vt → new front A′B′ (their envelope), perpendicular to the rays", 12, INK, weight=700)
        return
    n1, n2, i = float(s.get("n1", 1.0)), float(s.get("n2", 1.5)), float(s.get("i", 40))
    lam = float(s.get("lambda_nm", 600))
    r = math.degrees(math.asin(min(1, n1 * math.sin(math.radians(i)) / n2)))
    yb = 160
    g.add(f'<rect x="20" y="{yb}" width="440" height="110" fill="#DCEBF7" stroke="none"/>')
    g.line(20, yb, 460, yb, INK, 2)
    ri, rr = math.radians(i), math.radians(r)
    x0 = 240
    g.arrow(x0 - 120 * math.sin(ri), yb - 120 * math.cos(ri), x0, yb, BLUE, 2.4)
    g.arrow(x0, yb, x0 + 100 * math.sin(rr), yb + 100 * math.cos(rr), RED, 2.4)
    g.line(x0, yb - 90, x0, yb + 100, SOFT, 1.1, dash=True)
    sp1, sp2 = 30.0, 30.0 * n1 / n2
    for k in range(1, 4):  # wavefronts ⟂ to the ray, spaced λ₁ above and λ₂ = λ₁ n₁/n₂ below
        cx, cy = x0 - k * sp1 * math.sin(ri), yb - k * sp1 * math.cos(ri)
        dx, dy = math.cos(ri), -math.sin(ri)
        a = _clip(cx - 70 * dx, cy - 70 * dy, cx + 70 * dx, cy + 70 * dy, (20, 34, 460, yb))
        if a:
            g.line(*a, BLUE, 1.4)
        cx, cy = x0 + k * sp2 * math.sin(rr), yb + k * sp2 * math.cos(rr)
        dx, dy = math.cos(rr), -math.sin(rr)
        b = _clip(cx - 70 * dx, cy - 70 * dy, cx + 70 * dx, cy + 70 * dy, (20, yb, 460, 268))
        if b:
            g.line(*b, RED, 1.4)
    g.text(60, yb - 12, f"n₁ = {fmt(n1)}", 11, INK, "start"), g.text(60, yb + 22, f"n₂ = {fmt(n2)}", 11, INK, "start")
    g.text(240, 290, f"sin i / sin r = n₂/n₁: i = {fmt(i)}° → r = {r:.1f}°; fronts closer below", 12, INK, weight=700)
    g.text(240, 310, f"λ₂ = λ₁ n₁/n₂ = {fmt(lam)} × {fmt(n1)}/{fmt(n2)} = {fmt(lam * n1 / n2)} nm; v₂ = v₁ n₁/n₂", 12, RED, weight=700)
    _m(g).update({"r": r})


def _brewster(g: Svg, s: dict):
    """Brewster's law: at i_B = tan⁻¹ n the reflected light is completely plane-polarised (⟂ to the plane of incidence) and the
    reflected and refracted rays are at 90°; r = 90° − i_B."""
    n = float(s.get("n", 1.5))
    iB = math.degrees(math.atan(n))
    r = 90 - iB
    yb, x0, L = 160, 240, 120
    g.add(f'<rect x="20" y="{yb}" width="440" height="110" fill="#DCEBF7" stroke="none"/>')
    g.line(20, yb, 460, yb, INK, 2), g.line(x0, yb - 110, x0, yb + 100, SOFT, 1.1, dash=True)
    a, b = math.radians(iB), math.radians(r)
    P = (x0 - L * math.sin(a), yb - L * math.cos(a))
    g.arrow(*P, x0, yb, BLUE, 2.4)
    Q = (x0 + L * math.sin(a), yb - L * math.cos(a))
    g.arrow(x0, yb, *Q, RED, 2.4)
    R = (x0 + 100 * math.sin(b), yb + 100 * math.cos(b))
    g.arrow(x0, yb, *R, GREEN, 2.4)
    for t in (0.35, 0.65):  # unpolarised: dots + strokes; reflected: dots only
        x, y = P[0] + (x0 - P[0]) * t, P[1] + (yb - P[1]) * t
        g.circle(x, y, 3, INK, INK)
        g.line(x - 8 * math.cos(a), y + 8 * math.sin(a), x + 8 * math.cos(a), y - 8 * math.sin(a), INK, 2)
        x, y = x0 + (Q[0] - x0) * t, yb + (Q[1] - yb) * t
        g.circle(x, y, 3, RED, RED)
    g.text(100, 60, "unpolarised", 11, BLUE, weight=700), g.text(380, 60, "plane-polarised", 11, RED, weight=700)
    g.text(60, yb + 22, f"n = {fmt(n)}", 11, INK, "start")
    g.text(240, 290, f"tan i_B = n → i_B = tan⁻¹({fmt(n)}) = {iB:.1f}°, r = 90° − i_B = {r:.1f}°", 12, INK, weight=700)
    g.text(240, 310, "reflected and refracted rays at 90°; reflected light vibrates normal to the plane of incidence", 11, RED, weight=700)
    _m(g).update({"iB": iB, "r": r})


# ---------------------------------------------------------------- EMI
def _lenz(g: Svg, s: dict):
    """Lenz's law with a bar magnet and a coil: the induced current makes the near face of the coil repel an approaching pole (same
    pole) or attract a receding one (opposite pole); seen from the magnet, an N face carries an anticlockwise current."""
    pole, motion = s.get("pole", "N").upper()[:1], s.get("motion", "toward")
    near = pole if motion == "toward" else ("S" if pole == "N" else "N")
    g.add('<rect x="40" y="130" width="130" height="44" fill="#F3D5D1" stroke="#1F2A37" stroke-width="2"/>')
    other = "S" if pole == "N" else "N"
    g.text(70, 157, other, 16, INK, weight=800), g.text(140, 157, pole, 16, RED, weight=800)
    g.arrow(110, 112, 160 if motion == "toward" else 60, 112, GREEN, 2.6)
    g.text(110, 96, f"magnet moved {'towards' if motion == 'toward' else 'away from'} the coil", 11, GREEN, weight=700)
    g.ellipse(320, 152, 24, 70, INK, dash=False)
    anti = near == "N"
    y1, y2 = (100, 204) if anti else (204, 100)
    g.arrow(284, y1, 284, y2 + (8 if anti else -8), RED, 2.4)
    g.text(320, 240, f"near face becomes {near}", 12, RED, weight=700)
    g.text(390, 152, f"{'anticlockwise' if anti else 'clockwise'}", 11, RED, "start", weight=700)
    g.text(390, 168, "(seen from magnet)", 10, SOFT, "start")
    verb = "repels the approaching" if motion == "toward" else "attracts the receding"
    g.text(240, 290, f"induced current opposes the change: the coil {verb} {pole} pole", 12, INK, weight=700)
    g.text(240, 310, "ε = −dΦ/dt; the work done against this force becomes electrical energy", 11, SOFT)
    _m(g).update({"near_face": near, "sense": "anticlockwise" if anti else "clockwise"})


def _eddy(g: Svg, s: dict):
    """Eddy currents: a metal plate swinging through a magnetic field has closed current loops induced in it that oppose its motion
    (electromagnetic damping); slots cut in the plate break the loops and the damping falls. Uses: brakes, meters, induction furnace."""
    slotted = bool(s.get("slotted", False))
    g.add('<rect x="250" y="60" width="190" height="190" fill="#E8F0FB" stroke="#1F5FAD" stroke-width="1.5" stroke-dasharray="5 4"/>')
    for x in range(270, 440, 34):
        for y in range(80, 250, 34):
            if not (240 <= x <= 350 and 120 <= y <= 210):  # none under the plate
                g.text(x, y + 4, "×", 12, BLUE)
    g.line(150, 30, 290, 150, INK, 2)
    g.add('<rect x="250" y="130" width="90" height="70" fill="#D9D9D9" stroke="#1F2A37" stroke-width="2"/>')
    if slotted:
        for x in (272, 295, 318):
            g.line(x, 150, x, 200, INK, 2)
    else:
        g.circle(295, 165, 20, "none", RED, 2)
        g.arrow(315, 163, 314, 170, RED, 2)
    g.arrow(240, 225, 180, 225, GREEN, 2.4), g.text(210, 245, "motion", 11, GREEN, weight=700)
    g.text(120, 120, "metal plate", 11, INK, weight=700)
    txt = "slots break the eddy loops: little damping, the plate swings on" if slotted else "eddy currents oppose the motion: the plate stops quickly"
    g.text(240, 290, txt, 12, RED, weight=700)
    g.text(240, 310, "B into the page (×); uses: magnetic braking, dead-beat meters, induction furnace", 11, SOFT)


def _lrcurve(g: Svg, s: dict):
    """Current in an LR circuit: growth I = I₀(1 − e^(−t/τ)) or decay I = I₀ e^(−t/τ), τ = L/R, I₀ = E/R; at t = τ the current is 63%
    of I₀ (growth) or 37% (decay). Values by code."""
    mode = s.get("mode", "growth")
    L, R, E = float(s.get("L", 0.5)), float(s.get("R", 10)), float(s.get("E", 5))
    tau, I0 = L / R, E / R
    x0, y0, w, h = 70, 50, 340, 190
    X = lambda t: x0 + t / (5 * tau) * w  # noqa: E731
    Yv = lambda i: y0 + h - i / (1.1 * I0) * h  # noqa: E731
    g.arrow(x0, y0 + h, x0 + w + 14, y0 + h, INK, 1.6), g.arrow(x0, y0 + h, x0, y0 - 12, INK, 1.6)
    g.text(x0 + w + 8, y0 + h + 20, "t", 12, SOFT, "end"), g.text(x0 + 6, y0 - 16, "I", 12, SOFT, "start")
    f = (lambda t: I0 * (1 - math.exp(-t / tau))) if mode == "growth" else (lambda t: I0 * math.exp(-t / tau))
    g.poly([(X(5 * tau * k / 100), Yv(f(5 * tau * k / 100))) for k in range(101)], c=BLUE, sw=2.6, close=False)
    g.line(x0, Yv(I0), x0 + w, Yv(I0), SOFT, 1.1, dash=True)
    g.text(x0 - 6, Yv(I0) + 4, f"I₀ = {fmt(I0)} A", 10, INK, "end")
    it = f(tau)
    g.line(X(tau), y0 + h, X(tau), Yv(it), RED, 1.4, dash=True), g.line(x0, Yv(it), X(tau), Yv(it), RED, 1.4, dash=True)
    g.circle(X(tau), Yv(it), 4, RED, RED)
    g.text(X(tau), y0 + h + 18, "τ", 12, RED, weight=700)
    g.text(240, 280, f"τ = L/R = {fmt(L)}/{fmt(R)} = {fmt(tau)} s, I₀ = E/R = {fmt(E)}/{fmt(R)} = {fmt(I0)} A", 12, INK, weight=700)
    pct = "63%" if mode == "growth" else "37%"
    eq = "I = I₀(1 − e^(−t/τ))" if mode == "growth" else "I = I₀ e^(−t/τ)"
    g.text(240, 302, f"{mode}: {eq}; at t = τ, I = {pct} of I₀ = {fmt(it)} A", 12, RED, weight=700)
    _m(g).update({"tau": tau, "I0": I0, "I_tau": it})


# ---------------------------------------------------------------- atoms
SERIES = {"lyman": 1, "balmer": 2, "paschen": 3, "brackett": 4, "pfund": 5}


def _hseries(g: Svg, s: dict):
    """Hydrogen spectral series: E_n = −13.6/n² eV; a series ends on n_f (Lyman 1, Balmer 2, Paschen 3, Brackett 4, Pfund 5).
    Lines from n_i = n_f + 1 … with photon energy ΔE and λ = hc/ΔE (1239.84 eV nm) by code, plus the series limit."""
    name = s.get("series", "balmer").lower()
    nf = SERIES.get(name, 2)
    hi = [int(x) for x in (s.get("from") or range(nf + 1, nf + 4))][:4]
    E = lambda n: -13.6 / n ** 2  # noqa: E731
    top, bot = 50, 250
    emin = E(1) if nf == 1 else E(nf) * 1.05
    Y = lambda e: top + (e / emin) * (bot - top) if nf > 1 else top + (math.sqrt(-e / 13.6)) * (bot - top)  # noqa: E731
    levels = sorted(set([nf] + hi + [n for n in range(1, 7) if n >= nf]))
    last = None
    for n in levels:
        y = Y(E(n))
        g.line(150, y, 400, y, INK if n in hi or n == nf else SOFT, 1.6)
        if last is None or abs(y - last) >= 13:  # crowded top levels keep their line, not a label
            g.text(140, y + 4, f"n = {n}", 10, INK, "end")
            g.text(410, y + 4, f"{E(n):.2f} eV", 10, SOFT, "start")
            last = y
    g.line(150, Y(-1e-9) if nf > 1 else top, 400, Y(-1e-9) if nf > 1 else top, SOFT, 1.0, dash=True)
    g.text(140, top + 4 if nf == 1 else Y(-1e-9) + 4, "n = ∞", 10, SOFT, "end")
    lines = []
    for k, ni in enumerate(hi):
        x = 190 + k * 50
        g.arrow(x, Y(E(ni)), x, Y(E(nf)), RED if k == 0 else BLUE, 2.2)
        dE = E(ni) - E(nf)
        lines.append((ni, dE, HC_EV_NM / dE))
    lim = HC_EV_NM / (13.6 / nf ** 2)
    first = lines[0]
    g.text(240, 286, f"{name.title()} (n_f = {nf}): {first[0]}→{nf}: ΔE = {first[1]:.2f} eV, λ = {first[2]:.0f} nm", 12, RED, weight=700)
    g.text(240, 306, "; ".join(f"{a}→{nf}: {lam:.0f} nm" for a, _, lam in lines[1:]) + f"; limit {lim:.0f} nm", 11, INK, weight=700)
    _m(g).update({"lines": lines, "limit_nm": lim})


# ---------------------------------------------------------------- nuclei
SYM = ("n H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh "
       "Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra "
       "Ac Th Pa U Np Pu Am Cm Bk Cf").split()


def _decaychain(g: Svg, s: dict):
    """A radioactive decay chain: α removes (A − 4, Z − 2), β⁻ (A, Z + 1), β⁺ (A, Z − 1), γ changes neither; every daughter (A, Z,
    symbol) by code, with the totals: number of α = ΔA/4, number of β⁻ = 2nα − ΔZ."""
    A, Z = int(s.get("A", 238)), int(s.get("Z", 92))
    steps = [str(x).lower() for x in (s.get("steps") or ["a", "b-", "b-", "a"])][:5]
    chain = [(A, Z)]
    for st in steps:
        a, z = chain[-1]
        chain.append((a - 4, z - 2) if st.startswith("a") else (a, z + 1) if st in ("b", "b-", "beta-") else (a, z - 1) if st in ("b+", "beta+") else (a, z))
    gap = 440 / len(chain)
    for k, (a, z) in enumerate(chain):
        x = 20 + gap * (k + 0.5)
        g.add(f'<rect x="{x - 32}" y="120" width="64" height="56" rx="8" fill="#FFFFFF" stroke="{RED if k in (0, len(chain) - 1) else INK}" stroke-width="2"/>')
        g.text(x, 146, SYM[z] if z < len(SYM) else f"Z{z}", 15, INK, weight=800)
        g.text(x, 166, f"A {a}, Z {z}", 9, SOFT)
        if k < len(steps):
            st = steps[k]
            lab = "α" if st.startswith("a") else "β⁻" if st in ("b", "b-", "beta-") else "β⁺" if st in ("b+", "beta+") else "γ"
            g.arrow(x + 34, 148, x + gap - 34, 148, BLUE, 2)
            g.text(x + gap / 2, 108, lab, 13, BLUE, weight=700)
    dA, dZ = A - chain[-1][0], Z - chain[-1][1]
    na = dA // 4
    nb = 2 * na - dZ
    g.text(240, 240, f"{SYM[Z]}-{A} → {SYM[chain[-1][1]]}-{chain[-1][0]}: ΔA = {dA}, ΔZ = {dZ}", 13, INK, weight=700)
    g.text(240, 270, f"α decays = ΔA/4 = {na}; β⁻ decays = 2·{na} − {dZ} = {nb}", 13, RED, weight=700)
    _m(g).update({"chain": chain, "n_alpha": na, "n_beta": nb})


def _nzplot(g: Svg, s: dict):
    """Stability of nuclei: stable nuclides lie on a belt that starts at N = Z and bends to N ≈ 1.5 Z for heavy nuclei
    (Z_stable = A/(1.98 + 0.0155 A^(2/3))). Above the belt (too many neutrons) → β⁻; below → β⁺ / electron capture; Z > 83 → α."""
    x0, y0, w, h = 70, 40, 340, 200
    X = lambda z: x0 + z / 100 * w  # noqa: E731
    Y = lambda n: y0 + h - n / 150 * h  # noqa: E731
    g.arrow(x0, y0 + h, x0 + w + 12, y0 + h, INK, 1.6), g.arrow(x0, y0 + h, x0, y0 - 12, INK, 1.6)
    g.text(x0 + w + 8, y0 + h + 20, "Z (protons)", 11, SOFT, "end"), g.text(x0 + 6, y0 - 16, "N (neutrons)", 11, SOFT, "start")
    g.line(X(0), Y(0), X(100), Y(100), SOFT, 1.2, dash=True), g.text(X(100) + 4, Y(100) + 14, "N = Z", 10, SOFT, "end")
    pts = []
    for A in range(2, 251, 4):
        z = A / (1.98 + 0.0155 * A ** (2 / 3))
        if z <= 100:
            pts.append((X(z), Y(A - z)))
    g.poly(pts, c=RED, sw=4, close=False)
    verdicts = []
    for mk in (s.get("mark") or [])[:3]:
        Z, N = int(mk[0]), int(mk[1])
        lab = str(mk[2]) if len(mk) > 2 else f"Z{Z}"
        A_ = Z + N
        zs = A_ / (1.98 + 0.0155 * A_ ** (2 / 3))  # the most stable Z for this A
        known = {"a": "α decay", "alpha": "α decay", "b-": "β⁻ decay", "beta-": "β⁻ decay", "b+": "β⁺ / EC", "beta+": "β⁺ / EC", "stable": "stable"}
        v = known.get(str(mk[3]).lower(), str(mk[3])) if len(mk) > 3 else ("α decay (Z > 83)" if Z > 83 else "on / near the belt" if abs(Z - zs) <= 1.0
                                                                           else "β⁻ (n-rich)" if Z < zs else "β⁺ / EC (p-rich)")
        verdicts.append(f"{lab}: {v}")
        g.circle(X(Z), Y(N), 5, BLUE, BLUE), g.text(X(Z) + 8, Y(N) - 8, lab, 11, BLUE, "start", weight=700, avoid=True)
    g.text(X(30), Y(110), "β⁻ region", 11, INK, weight=700), g.text(X(20), Y(140), "Z > 83: α decay", 10, INK, "start", weight=700), g.text(X(75), Y(40), "β⁺ / EC region", 11, INK, weight=700)
    g.text(240, 280, "stability belt: N = Z for light nuclei, N/Z → 1.5 for heavy ones", 12, INK, weight=700)
    if verdicts:
        g.text(240, 302, "; ".join(verdicts), 12, RED, weight=700)
    _m(g).update({"verdicts": verdicts})


MASS = {"n": 1.008665, "H-1": 1.007825, "H-2": 2.014102, "H-3": 3.016049, "He-3": 3.016029, "He-4": 4.002603, "U-235": 235.043930,
        "Ba-141": 140.914411, "Kr-92": 91.926156, "Ba-144": 143.922953, "Kr-89": 88.917631, "Sr-94": 93.915361, "Xe-140": 139.921641}


def _fission(g: Svg, s: dict):
    """Fission (n + U-235 → Ba-141 + Kr-92 + 3n) or fusion (H-2 + H-3 → He-4 + n): Q = (Σm before − Σm after) × 931.5 MeV/u from
    atomic masses, by code; the mass lost and the energy released shown."""
    kind = s.get("kind", "fission")
    if kind == "fusion":
        lhs, rhs = s.get("lhs") or ["H-2", "H-3"], s.get("rhs") or ["He-4", "n"]
    else:
        lhs, rhs = s.get("lhs") or ["n", "U-235"], s.get("rhs") or ["Ba-141", "Kr-92", "n", "n", "n"]
    dm = sum(MASS[x] for x in lhs) - sum(MASS[x] for x in rhs)
    Q = dm * U_MEV
    def nuc(x, y, name, big):
        r = 10 if name == "n" else 16 + (14 if big else 0)
        g.circle(x, y, r, "#FFFFFF" if name == "n" else "#F3D5D1", BLUE if name == "n" else RED, 2)
        g.text(x, y + 4 if name != "n" else y + 4, name if name != "n" else "n", 10 if name == "n" else 11, INK, weight=700)
    xs = 50
    for k, nme in enumerate(lhs):
        nuc(xs + k * 90, 140, nme, nme.startswith("U"))
    g.arrow(xs + len(lhs) * 90 - 30, 140, 270, 140, INK, 2.4)
    heavy = [x for x in rhs if x != "n"]
    for k, nme in enumerate(heavy):
        nuc(310 + k * 90, 110 + k * 70, nme, False)
    nn = sum(1 for x in rhs if x == "n")
    for k in range(nn):
        nuc(330 + k * 40, 220 if kind == "fission" else 140, "n", False)
    eq = " + ".join(lhs) + " → " + " + ".join(f"{nn} n" if x == "n" and kind == "fission" else x for x in dict.fromkeys(rhs))
    g.text(240, 262, eq, 12, INK, weight=700)
    g.text(240, 284, f"Δm = {dm:.6f} u", 12, INK, weight=700)
    g.text(240, 306, f"Q = Δm × 931.5 MeV/u = {Q:.1f} MeV ({kind})", 13, RED, weight=700)
    _m(g).update({"dm": dm, "Q": Q})


NEW = {"imagerays": _imagerays, "sphref": _sphref, "prism": _prism, "scope": _scope, "huygens": _huygens, "brewster": _brewster, "lenz": _lenz, "eddy": _eddy,
       "lrcurve": _lrcurve, "hseries": _hseries, "decaychain": _decaychain, "nzplot": _nzplot, "fission": _fission}
def _noted(fn):
    """The card's own short title line (spec "note") on top, so two cards on the same case never share one picture (app-wide unique)."""
    def draw(g: Svg, s: dict):
        fn(g, s)
        if s.get("note") and not s.get("caption"):
            g.text(240, 18, str(s["note"])[:60], 11, SOFT, weight=700)
    draw.__doc__ = fn.__doc__
    return draw


NEW = {k: _noted(v) for k, v in NEW.items()}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
