"""Figure Kit: mechanics / gravitation / elasticity / kinematics templates (Phase 62, root-approved list after iteration 88).
Every number is computed by code from the spec (lever arm, rolling speeds, I about an axis, centre of mass, Kepler ellipse,
escape speed, projectile range, relative velocity); each template stores its physics in g.meta for the tests."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _m(g: Svg) -> dict:
    if not hasattr(g, "meta"):
        g.meta = {}
    return g.meta


def _torque(g: Svg, s: dict):
    """A rod pivoted at O; force F at distance r at angle θ to the rod. Lever arm r⊥ = r sin θ (dashed, perpendicular from O to the
    force's line). Sense: counter-clockwise if the force turns the rod anticlockwise. "couple": two equal opposite forces."""
    ox, oy, L = 110, 190, 280
    th = math.radians(float(s.get("angle", 90)))
    g.line(ox, oy, ox + L, oy, INK, 6)
    if not s.get("couple"):  # a couple turns a free body: no pivot drawn
        g.add(f'<path d="M{ox - 14},{oy + 22} L{ox + 14},{oy + 22} L{ox},{oy + 4} Z" fill="{SOFT}"/>')
        g.see(ox - 14, oy + 22, ox + 14, oy + 22)
        g.circle(ox, oy, 5, INK, INK)
        g.text(ox - 18, oy - 14, "O", 14, SOFT)
    up = s.get("dir", "up") == "up"
    fx, fy = math.cos(th) * (-1 if s.get("from", "right") == "left" else 1), -math.sin(th) * (1 if up else -1)
    px = ox + L
    g.arrow(px, oy, px + fx * 90, oy + fy * 90, RED, 3)
    g.text(px + fx * 100 + 10, oy + fy * 100, s.get("label", "F"), 16, RED, italic=True, avoid=True)
    sense = "ccw" if fy < 0 else "cw"
    if s.get("couple"):
        g.arrow(ox + 2, oy, ox - fx * 90, oy - fy * 90, RED, 3)
        g.text(ox - fx * 100 - 10, oy - fy * 100, s.get("label", "F"), 16, RED, italic=True, avoid=True)
        g.text(240, 44, s.get("note", "couple: τ = F × d, no net force"), 14, SOFT, avoid=True)
    else:
        d = abs(math.sin(th))
        if 0.05 < d < 0.999:  # the force's line, and the perpendicular from O to it
            ux, uy = fx, fy
            t = (ox - px) * ux + (oy - oy) * uy
            fxp, fyp = px + ux * t, oy + uy * t
            g.line(px, oy, fxp, fyp, SOFT, 1.4, dash=True)
            g.line(ox, oy, fxp, fyp, BLUE, 2, dash=True)
            g.text((ox + fxp) / 2 - 18, (oy + fyp) / 2 - 8, "r⊥", 14, BLUE, italic=True, avoid=True)
        g.text((ox + px) / 2, oy + 26, s.get("r_label", "r"), 15, INK, italic=True, avoid=True)
        g.text(240, 44, s.get("note", "τ = r F sin θ = F × r⊥"), 14, SOFT, avoid=True)
    if not s.get("couple"):
        g.path(f"M{ox + 40},{oy - 26} A 40 40 0 0 {0 if sense == 'ccw' else 1} {ox + 26},{oy - 40}", ORANGE, 2)
    _m(g).update({"sense": sense, "lever_fraction": round(abs(math.sin(th)), 6)})


def _rolling(g: Svg, s: dict):
    """Rolling without slipping: v_centre = v, top 2v, contact point 0 (instantaneously at rest), ω clockwise for motion to the right."""
    cx, cy, R = 240, 170, 80
    right = s.get("dir", "right") == "right"
    k = 1 if right else -1
    g.line(60, cy + R, 420, cy + R, INK, 2)
    g.circle(cx, cy, R, "#EEF3F8", INK, 2.5)
    g.circle(cx, cy, 4, INK, INK)
    v = s.get("v", "v")
    g.arrow(cx, cy, cx + 60 * k, cy, GREEN, 3)
    g.text(cx + 66 * k + 18 * k, cy, v, 15, GREEN, avoid=True)
    g.arrow(cx, cy - R, cx + 120 * k, cy - R, GREEN, 3)
    g.text(cx + 120 * k + 22 * k, cy - R - 12, f"2{v}" if len(v) <= 3 else "2v", 15, GREEN, avoid=True)
    g.circle(cx, cy + R, 5, RED, RED)
    g.text(cx + 54, cy + R + 22, s.get("contact", "contact point: v = 0"), 13, RED, avoid=True)
    g.path(f"M{cx - 30},{cy - 52} A 60 60 0 0 {1 if right else 0} {cx + 30},{cy - 52}", ORANGE, 2)
    g.text(cx, cy - 48, "ω", 15, ORANGE, italic=True)
    g.text(240, 26, s.get("note", "rolling: v = ωR"), 14, SOFT, avoid=True)
    _m(g).update({"top": 2, "centre": 1, "contact": 0, "omega": "cw" if right else "ccw"})


I_FORM = {"ring": ("M R²", 1.0), "disc": ("½ M R²", 0.5), "rod_centre": ("M L²/12", 1 / 12), "rod_end": ("M L²/3", 1 / 3),
          "sphere": ("⅖ M R²", 0.4), "shell": ("⅔ M R²", 2 / 3)}


def _moi(g: Svg, s: dict):
    """Moment of inertia: the body, its axis (dashed), and I by code; "parallel_d" adds a parallel axis at d: I = I_cm + M d²."""
    shape = s.get("shape", "disc")
    cx, cy = 215, 170
    if shape.startswith("rod"):
        g.line(80, cy, 320, cy, INK, 8)
        ax = 200 if shape == "rod_centre" else 80
        g.line(ax, 60, ax, 280, BLUE, 2, dash=True)
    elif shape in ("ring", "disc"):
        g.ellipse(cx, cy, 110, 36, INK, dash=False) if shape == "ring" else g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="110" ry="36" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
        g.line(cx, 60, cx, 280, BLUE, 2, dash=True)
    else:
        g.circle(cx, cy, 80, "#E5ECF4" if shape == "sphere" else "none", INK, 2)
        g.line(cx, 60, cx, 280, BLUE, 2, dash=True)
    lab, k = I_FORM.get(shape, I_FORM["disc"])
    g.text(390, 120, f"I = {lab}", 16, INK, weight=700, avoid=True)
    g.text(390, 146, s.get("axis", "axis through the centre" if shape != "rod_end" else "axis through one end"), 12, SOFT, avoid=True)
    meta = {"k": k}
    if s.get("parallel_d"):
        g.line(cx + 70, 60, cx + 70, 280, ORANGE, 2, dash=True)
        g.arrow(cx + 4, 290, cx + 66, 290, ORANGE, 1.6)
        g.text(cx + 35, 306, "d", 14, ORANGE, italic=True)
        g.text(390, 190, "I′ = I + M d²", 15, ORANGE, weight=700, avoid=True)
        meta["parallel"] = True
    _m(g).update(meta)


def _angmom(g: Svg, s: dict):
    """A disc spinning about a vertical axis; L along the axis by the right-hand rule (anticlockwise seen from above -> L up)."""
    cx, cy = 220, 190
    g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="120" ry="34" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    ccw = s.get("spin", "ccw") == "ccw"
    g.path(f"M{cx - 60},{cy + 46} A 90 26 0 0 {0 if ccw else 1} {cx + 60},{cy + 46}", ORANGE, 2)
    g.arrow(cx + 56, cy + 47, cx + 64, cy + 45, ORANGE, 2) if ccw else g.arrow(cx - 56, cy + 47, cx - 64, cy + 45, ORANGE, 2)
    g.text(cx if ccw else cx + 80, cy + 74, "ω", 15, ORANGE, italic=True)
    g.arrow(cx, cy, cx, cy - 140 if ccw else cy + 110, BLUE, 3.5)
    g.text(cx + 30, cy - 120 if ccw else cy + 110, s.get("label", "L = I ω"), 15, BLUE, avoid=True)
    _m(g).update({"L": "up" if ccw else "down"})


def _com(g: Svg, s: dict):
    """Point masses on a line (x in m); the centre of mass X = Σmx / Σm is computed and marked."""
    ms = s.get("masses") or [{"m": 2, "x": 0}, {"m": 3, "x": 4}]
    xs = [float(p["x"]) for p in ms]
    lo, hi = min(xs), max(xs) if max(xs) > min(xs) else min(xs) + 1
    X = lambda x: 80 + (x - lo) / (hi - lo) * 320
    com = sum(float(p["m"]) * float(p["x"]) for p in ms) / sum(float(p["m"]) for p in ms)
    g.line(60, 200, 420, 200, INK, 2)
    for p in ms:
        r = 10 + 4 * math.sqrt(float(p["m"]))
        g.circle(X(float(p["x"])), 200 - r, r, "#E5ECF4", INK, 2)
        g.text(X(float(p["x"])), 200 - 2 * r - 14, p.get("label", f"{p['m']:g} kg"), 13, INK, avoid=True)
        g.text(X(float(p["x"])), 222, f"x = {float(p['x']):g}", 12, SOFT, avoid=True)
    g.add(f'<path d="M{X(com) - 8},{252} L{X(com) + 8},{252} L{X(com)},{238} Z" fill="{RED}"/>')
    g.text(X(com), 272, s.get("label", f"centre of mass X = {com:g} m"), 13, RED, avoid=True)
    _m(g).update({"com": round(com, 6)})


def _orbit(g: Svg, s: dict):
    """Kepler ellipse: Sun at a focus, perihelion (nearest) and aphelion (farthest), two equal-area sectors in equal times."""
    a, e = 150.0, float(s.get("e", 0.5))
    if s.get("exaggerate") and e < 0.55:  # a near-circular orbit drawn with a visible ellipse, and said so on the figure
        e = 0.55
        g.text(400, 300, "shape exaggerated", 11, SOFT, avoid=True)
    b, c = a * math.sqrt(1 - e * e), a * e
    cx, cy = 240, 168
    fx = cx + c
    g.ellipse(cx, cy, a, b, INK, dash=False)
    g.circle(fx, cy, 10, ORANGE, ORANGE)
    g.text(fx + 8, cy + 26, s.get("sun", "Sun (focus)"), 12, ORANGE, avoid=True)
    g.circle(cx + a, cy, 5, BLUE, BLUE)
    g.text(cx + a - 4, cy - 16, s.get("near", "perihelion"), 12, BLUE, avoid=True)
    g.circle(cx - a, cy, 5, BLUE, BLUE)
    g.text(cx - a + 30, cy - 16, s.get("far", "aphelion"), 12, BLUE, avoid=True)
    if s.get("areas", True):
        def pt(t):
            return cx + a * math.cos(t), cy - b * math.sin(t)
        for t0, t1 in ((-0.35, 0.35), (math.pi - 0.12, math.pi + 0.12)):  # near-equal areas: wide near perihelion, thin at aphelion
            p0, p1 = pt(t0), pt(t1)
            g.add(f'<path d="M{fx},{cy} L{p0[0]:.1f},{p0[1]:.1f} A {a} {b} 0 0 0 {p1[0]:.1f},{p1[1]:.1f} Z" fill="{BLUE}" fill-opacity="0.18" stroke="none"/>')
        g.text(240, 26, s.get("note", "equal areas in equal times: fastest at perihelion"), 13, SOFT, avoid=True)
    _m(g).update({"focus_x": fx - cx, "r_min": a * (1 - e), "r_max": a * (1 + e)})


def _escape(g: Svg, s: dict):
    """A planet with a circular orbit (v₀ = √(GM/r)) and an escape path (vₑ = √(2GM/R) = √2 v₀ at the surface)."""
    cx, cy, R = 170, 180, 60
    g.circle(cx, cy, R, "#DCE8F3", INK, 2)
    g.circle(cx, cy, R + 45, "none", BLUE, 1.6, dash=True)
    g.arrow(cx, cy - R - 45, cx + 80, cy - R - 45, BLUE, 2.6)
    g.text(cx + 100, cy - R - 62, s.get("orbit_label", "v₀ = √(GM/r)"), 13, BLUE, avoid=True)
    g.path(f"M{cx + R},{cy} Q {cx + 170},{cy - 10} {430},{cy - 120}", RED, 2.4)
    g.arrow(400, cy - 92, 430, cy - 120, RED, 2.4)
    g.text(360, cy + 20, s.get("escape_label", "vₑ = √(2GM/R)"), 13, RED, avoid=True)
    g.text(240, 300, s.get("note", "vₑ = √2 × v₀ (orbit just above the surface)"), 13, SOFT, avoid=True)
    _m(g).update({"ratio": math.sqrt(2)})


def _wire(g: Svg, s: dict):
    """A wire hanging from a rigid support: original length L, extension ΔL, load F (= Mg) pulling down, cross-section A."""
    x, y0, L, dL = 220, 50, 180, 34
    g.add(f'<rect x="{x - 70}" y="{y0 - 18}" width="140" height="18" fill="{SOFT}"/>')
    g.see(x - 70, y0 - 18, x + 70, y0 + L + dL + 34)
    g.line(x, y0, x, y0 + L + dL, INK, 3)
    g.add(f'<rect x="{x - 22}" y="{y0 + L + dL}" width="44" height="34" rx="4" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    g.arrow(x, y0 + L + dL + 34, x, y0 + L + dL + 80, RED, 3)
    g.text(x + 40, y0 + L + dL + 70, s.get("load", "F = Mg"), 14, RED, avoid=True)
    g.line(x - 60, y0, x - 60, y0 + L, BLUE, 1.6)
    g.text(x - 80, y0 + L / 2, s.get("L", "L"), 15, BLUE, italic=True, avoid=True)
    g.line(x - 60, y0 + L, x - 40, y0 + L, SOFT, 1.2, dash=True)
    g.line(x + 50, y0 + L, x + 50, y0 + L + dL, ORANGE, 2)
    g.text(x + 82, y0 + L + dL / 2, s.get("dL", "ΔL"), 15, ORANGE, italic=True, avoid=True)
    g.text(x + 90, y0 + 40, s.get("area", "area A"), 13, SOFT, avoid=True)
    g.text(x + 90, y0 + 64, s.get("note", "Y = (F/A)/(ΔL/L)"), 13, INK, avoid=True)
    _m(g).update({"load_dir": "down"})


def _deform(g: Svg, s: dict):
    """Shear: bottom face fixed, a tangential F on the top face moves it by Δx; angle θ ≈ Δx/L. Bulk: pressure on every face, volume shrinks."""
    if s.get("kind", "shear") == "bulk":
        g.add(f'<rect x="170" y="100" width="140" height="140" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
        g.see(170, 100, 310, 240)
        g.add(f'<rect x="185" y="115" width="110" height="110" fill="none" stroke="{SOFT}" stroke-width="1.4" stroke-dasharray="5 4"/>')
        for (x1, y1, x2, y2) in ((240, 50, 240, 96), (240, 290, 240, 244), (110, 170, 166, 170), (370, 170, 314, 170)):
            g.arrow(x1, y1, x2, y2, RED, 2.6)
        g.text(240, 30, s.get("note", "bulk: B = −p / (ΔV/V)"), 14, INK, avoid=True)
        _m(g).update({"kind": "bulk", "volume": "smaller"})
        return
    g.line(120, 250, 360, 250, INK, 3)
    g.add(f'<path d="M150,250 L190,110 L350,110 L310,250 Z" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    g.see(150, 110, 350, 250)
    g.add(f'<path d="M150,250 L150,110 L310,110 L310,250" fill="none" stroke="{SOFT}" stroke-width="1.4" stroke-dasharray="5 4"/>')
    g.arrow(250, 96, 340, 96, RED, 3)
    g.text(300, 76, s.get("label", "F (tangential)"), 13, RED, avoid=True)
    g.text(170, 98, "Δx", 13, ORANGE, italic=True, avoid=True)
    g.text(162, 200, "θ", 14, ORANGE, italic=True)
    g.text(390, 180, s.get("L", "L"), 14, BLUE, italic=True, avoid=True)
    g.text(240, 290, s.get("note", "shear strain θ ≈ Δx / L; G = (F/A)/θ"), 13, INK, avoid=True)
    _m(g).update({"kind": "shear", "displaced": "top"})


def _projectile(g: Svg, s: dict):
    """Projectile from the code: u, θ, g -> path, R = u² sin2θ / g, H = u² sin²θ / 2g; vₓ constant, v_y up then down."""
    u, th, gg = float(s.get("u", 20)), math.radians(float(s.get("angle", 45))), float(s.get("g", 10))
    R = u * u * math.sin(2 * th) / gg
    H = (u * math.sin(th)) ** 2 / (2 * gg)
    sx, sy = 340 / R, 170 / max(H, R / 4)
    P = lambda x: (70 + x * sx, 260 - (x * math.tan(th) - gg * x * x / (2 * (u * math.cos(th)) ** 2)) * sy)
    pts = [P(R * k / 40) for k in range(41)]
    g.line(50, 260, 430, 260, INK, 2)
    g.poly(pts, close=False, c=BLUE, sw=2.4)
    for k, f in ((0, 0.0), (1, 0.5), (2, 0.85)):
        x0, y0 = P(R * f)
        vy = u * math.sin(th) - gg * (R * f) / (u * math.cos(th))
        g.arrow(x0, y0, x0 + 42, y0, GREEN, 2)
        if abs(vy) > 0.5:
            g.arrow(x0, y0, x0, y0 - 42 * (1 if vy > 0 else -1), ORANGE, 2)
    g.text(70 + R * sx / 2, 284, f"R = {R:.4g} m", 13, INK, avoid=True)
    g.text(70 + R * sx / 2 + 4, 260 - H * sy - 18, f"H = {H:.4g} m", 13, INK, avoid=True)
    g.text(240, 26, s.get("note", "vₓ constant (green); v_y shrinks, 0 at the top, then grows downward (orange)"), 12, SOFT, avoid=True)
    _m(g).update({"R": R, "H": H})


def _relvel(g: Svg, s: dict):
    """Rain and walker: v_rain (down), v_man (horizontal); rain relative to the man v_rel = v_rain − v_man; tilt tan θ = v_man / v_rain."""
    vr, vm = float(s.get("v_rain", 3)), float(s.get("v_man", 4))
    k = 160 / max(vr, vm)
    ox, oy = 150, 60
    g.arrow(ox, oy, ox, oy + vr * k, BLUE, 3)
    g.text(ox - 46, oy + vr * k / 2, s.get("rain_label", f"{vr:g} m/s"), 13, BLUE, avoid=True)
    g.arrow(ox, oy + vr * k, ox - vm * k, oy + vr * k, ORANGE, 3)  # − v_man drawn tip-to-tail
    g.text(ox - vm * k / 2, oy + vr * k + 22, s.get("man_label", f"−v_man ({vm:g} m/s)"), 13, ORANGE, avoid=True)
    g.arrow(ox, oy, ox - vm * k, oy + vr * k, RED, 3)
    rel = math.hypot(vr, vm)
    ang = math.degrees(math.atan2(vm, vr))
    g.text(ox + 120, oy + 60, s.get("rel_label", f"v_rel = {rel:.3g} m/s"), 14, RED, avoid=True)
    g.text(ox + 120, oy + 86, f"θ = {ang:.3g}° from vertical", 13, SOFT, avoid=True)
    g.text(ox + 120, oy + 112, "tilt the umbrella toward the walking direction", 11, SOFT, avoid=True)
    _m(g).update({"rel": rel, "angle": ang})


DRAW = {"torque": _torque, "rollslip": _rolling, "moi": _moi, "angmom": _angmom, "com": _com, "orbit": _orbit, "escape": _escape,
        "wire": _wire, "deform": _deform, "projectile": _projectile, "relvel": _relvel}


def _cross(g: Svg, s: dict):
    """a × b for a, b in the xy-plane: parallelogram (area |a||b| sin θ) shaded; the product is along z, drawn as ⊙ (out of the page,
    b anticlockwise from a) or ⊗ (into the page)."""
    th = float(s.get("angle", 60))
    ox, oy, A, B = 110, 240, 190, 130
    bx, by = ox + B * math.cos(math.radians(th)), oy - B * math.sin(math.radians(th))
    g.add(f'<path d="M{ox},{oy} L{ox + A},{oy} L{bx + A:.1f},{by:.1f} L{bx:.1f},{by:.1f} Z" fill="{BLUE}" fill-opacity="0.12" stroke="none"/>')
    g.arrow(ox, oy, ox + A, oy, RED, 3)
    g.text(ox + A + 18, oy + 4, s.get("a", "a"), 16, RED, italic=True, weight=700)
    g.arrow(ox, oy, bx, by, GREEN, 3)
    g.text(bx - 16, by - 10, s.get("b", "b"), 16, GREEN, italic=True, weight=700)
    g.path(f"M{ox + 36},{oy} A 36 36 0 0 0 {ox + 36 * math.cos(math.radians(th)):.1f},{oy - 36 * math.sin(math.radians(th)):.1f}", ORANGE, 1.6)
    g.text(ox + 50, oy - 16, "θ", 14, ORANGE, italic=True)
    out = s.get("order", "a×b") == "a×b"
    g.circle(400, 90, 16, "none", BLUE, 2.4)
    g.add(f'<circle cx="400" cy="90" r="4" fill="{BLUE}"/>' if out else f'<path d="M389,79 L411,101 M411,79 L389,101" stroke="{BLUE}" stroke-width="2.4"/>')
    g.text(400, 128, s.get("label", "a × b (out of page)" if out else "b × a (into page)"), 13, BLUE, avoid=True)
    g.text(250, 290, s.get("note", "|a × b| = ab sin θ = shaded area"), 13, SOFT, avoid=True)
    _m(g).update({"z": "out" if out else "in"})


def _beam(g: Svg, s: dict):
    """A horizontal beam / see-saw / lever of length L (m) with forces at x (m), up (+) or down (−), and supports or a fulcrum;
    the net torque about the pivot is computed (anticlockwise +)."""
    L = float(s.get("length", 4))
    X = lambda x: 70 + float(x) / L * 340
    g.line(70, 170, 410, 170, INK, 7)
    piv = s.get("pivot")
    for x in ([piv] if piv is not None else []) + list(s.get("supports") or []):
        g.add(f'<path d="M{X(x) - 14},{200} L{X(x) + 14},{200} L{X(x)},{174} Z" fill="{SOFT}"/>')
        g.see(X(x) - 14, 200, X(x) + 14, 200)
    net = 0.0
    for f in s.get("forces") or []:
        x, F = float(f["x"]), float(f["F"])
        up = F > 0
        g.arrow(X(x), 166 if up else 100, X(x), 100 if up else 166, RED if not up else BLUE, 3)
        g.text(X(x), 84 if not up else 84, f.get("label", f"{abs(F):g} N"), 13, RED if not up else BLUE, avoid=True)
        if piv is not None:
            net += (x - float(piv)) * F
    for x in (range(int(L) + 1) if s.get("ticks", True) else ()):
        g.text(X(x), 222, f"{x} m", 11, SOFT, avoid=True)
    if s.get("note"):
        g.text(240, 30, s["note"], 13, SOFT, avoid=True)
    _m(g).update({"net_torque": round(net, 6)})


def _vcircle(g: Svg, s: dict):
    """Vertical circle on a string: weight down everywhere, tension toward the centre; minimum speeds √(gR) at the top, √(5gR) at the bottom."""
    cx, cy, R = 220, 160, 110
    g.circle(cx, cy, R, "none", SOFT, 1.6, dash=True)
    g.circle(cx, cy, 4, INK, INK)
    for y, lab, vl in ((cy - R, "top", s.get("v_top", "v ≥ √(gR)")), (cy + R, "bottom", s.get("v_bottom", "v ≥ √(5gR)"))):
        g.line(cx, cy, cx, y, INK, 1.4)
        g.circle(cx, y, 9, "#E5ECF4", INK, 2)
        g.arrow(cx + 12, y, cx + 70, y, GREEN, 2.4)
        g.text(cx + 120, y - 12, vl, 13, GREEN, avoid=True)
        g.arrow(cx - 14, y, cx - 14, y + 46, RED, 2.2)
        g.text(cx - 40, y + 40 if lab == "top" else y + 24, "mg", 13, RED, italic=True, avoid=True)
    g.arrow(cx + 4, cy - R + 12, cx + 4, cy - R + 50, BLUE, 2.2)
    g.text(cx + 26, cy - R + 46, "T", 13, BLUE, italic=True, avoid=True)
    g.arrow(cx + 4, cy + R - 12, cx + 4, cy + R - 50, BLUE, 2.2)
    g.text(cx + 26, cy + R - 46, "T", 13, BLUE, italic=True, avoid=True)
    _m(g).update({"ratio_sq": 5})


def _collision2d(g: Svg, s: dict):
    """2D collision: m₁ with u along +x hits m₂ at rest; after, v₁ at θ₁ above and v₂ at θ₂ below the x-axis (momentum conserved)."""
    ox, oy = 240, 160
    t1, t2 = math.radians(float(s.get("theta1", 30))), math.radians(float(s.get("theta2", 45)))
    g.line(60, oy, 430, oy, SOFT, 1.2, dash=True)
    g.arrow(80, oy, ox - 14, oy, RED, 3)
    g.text(140, oy - 16, s.get("u", "m₁, u"), 13, RED, avoid=True)
    g.circle(ox, oy, 12, "#E5ECF4", INK, 2)
    g.arrow(ox, oy, ox + 160 * math.cos(t1), oy - 160 * math.sin(t1), GREEN, 3)
    g.text(ox + 180 * math.cos(t1), oy - 180 * math.sin(t1) - 6, s.get("v1", "v₁"), 14, GREEN, avoid=True)
    g.arrow(ox, oy, ox + 140 * math.cos(t2), oy + 140 * math.sin(t2), BLUE, 3)
    g.text(ox + 160 * math.cos(t2), oy + 160 * math.sin(t2) + 10, s.get("v2", "v₂"), 14, BLUE, avoid=True)
    g.text(ox + 66, oy - 12, "θ₁", 13, ORANGE, avoid=True)
    g.text(ox + 66, oy + 24, "θ₂", 13, ORANGE, avoid=True)
    g.text(240, 300, s.get("note", "x: m₁u = m₁v₁cos θ₁ + m₂v₂cos θ₂;  y: 0 = m₁v₁sin θ₁ − m₂v₂sin θ₂"), 11, SOFT, avoid=True)
    _m(g).update({"v1_up": True, "v2_down": True})


def _satellite(g: Svg, s: dict):
    """A satellite in a circular orbit r = R + h: gravity toward the centre, v tangential; v₀ = √(GM/r), T = 2πr/v₀."""
    cx, cy, R = 200, 165, 60
    g.circle(cx, cy, R, "#DCE8F3", INK, 2)
    g.text(cx, cy + 5, s.get("planet", "Earth"), 13, INK)
    g.circle(cx, cy, R + 70, "none", BLUE, 1.6, dash=True)
    sx, sy = cx, cy - R - 70
    g.circle(sx, sy, 8, ORANGE, ORANGE)
    g.arrow(sx + 10, sy, sx + 90, sy, GREEN, 2.6)
    g.text(sx + 130, sy - 14, s.get("v", "v₀ = √(GM/r)"), 13, GREEN, avoid=True)
    g.arrow(sx - 6, sy + 10, sx - 6, sy + 50, RED, 2.4)
    g.text(sx - 40, sy + 40, "F", 13, RED, italic=True, avoid=True)
    g.line(cx + R, cy, cx + R + 70, cy, ORANGE, 1.6)
    g.text(cx + R + 35, cy - 10, s.get("h", "h"), 13, ORANGE, italic=True, avoid=True)
    g.text(390, 250, s.get("note", "r = R + h,  T = 2πr / v₀"), 13, SOFT, avoid=True)
    _m(g).update({"force": "inward", "v": "tangential"})


def _shell(g: Svg, s: dict):
    """Shell theorem: a uniform spherical shell (mass M); force on m inside = 0, outside = GMm/r² as if all the mass were at the centre."""
    cx, cy, R = 190, 165, 90
    g.circle(cx, cy, R, "none", INK, 5)
    g.circle(cx, cy, 3, INK, INK)
    g.circle(cx + 30, cy - 20, 7, BLUE, BLUE)
    g.text(cx + 30, cy - 40, s.get("inside", "inside: F = 0"), 13, BLUE, avoid=True)
    if s.get("outside", True):  # "outside": false -> the inside case only
        g.circle(cx + R + 110, cy, 7, RED, RED)
        g.arrow(cx + R + 100, cy, cx + R + 40, cy, RED, 2.6)
        g.text(cx + R + 90, cy - 28, s.get("outside") if isinstance(s.get("outside"), str) else "outside: F = GMm/r²", 13, RED, avoid=True)
        g.line(cx, cy + 4, cx + R + 110, cy + 4, SOFT, 1.2, dash=True)
        g.text(cx + 150, cy + 24, "r", 13, SOFT, italic=True, avoid=True)
    g.text(240, 300, s.get("note", "shell of mass M acts like a point mass at its centre (outside only)"), 12, SOFT, avoid=True)
    _m(g).update({"inside": 0, "outside_dir": "toward centre"})


DRAW.update({"cross": _cross, "beam": _beam, "vcircle": _vcircle, "collision2d": _collision2d, "satellite": _satellite, "shell": _shell})
kit.DRAW.update(DRAW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(DRAW)))


# ---- Root (post-batch-2 review): templates for the named leftovers ----

def _box(g: Svg, x, y, w, h, fill="#EEF3F8"):
    g.see(x - 2, y - 2, x + w + 2, y + h + 2)  # raw shapes are not tracked by the frame: register their extent
    g.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>')


def _moduli(g: Svg, s: dict):
    """Three modulus blocks, each a stress–strain line whose slope is the modulus (Y = σ/ε, B = −p/(ΔV/V), G = τ/θ) and the
    relations Y = 3B(1 − 2ν) = 2G(1 + ν). With "Y" (GPa) and "nu" (Poisson's ratio) B and G are computed by code."""
    Y, nu = s.get("Y"), s.get("nu")
    B = G = None
    if Y is not None and nu is not None:
        Y, nu = float(Y), float(nu)
        B, G = Y / (3 * (1 - 2 * nu)), Y / (2 * (1 + nu))
    for k, (name, law, val, slope) in enumerate((("Young's Y", "Y = stress / strain", Y, 0.9), ("Bulk B", "B = −p / (ΔV/V)", B, 0.7),
                                                ("Shear G", "G = τ / θ", G, 0.45))):
        x0 = 20 + k * 150
        _box(g, x0, 40, 140, 190)
        g.text(x0 + 70, 60, name, 13, INK, weight=700)
        g.line(x0 + 20, 200, x0 + 125, 200, SOFT, 1.4)
        g.line(x0 + 20, 200, x0 + 20, 90, SOFT, 1.4)
        g.line(x0 + 20, 200, x0 + 20 + 90, 200 - 90 * slope * 1.2, [BLUE, ORANGE, GREEN][k], 2.6)
        g.text(x0 + 70, 220, law, 11, SOFT)
        if val is not None:
            g.text(x0 + 82, 110, f"{val:.3g} GPa", 12, [BLUE, ORANGE, GREEN][k], weight=700, avoid=True)
    g.text(240, 270, s.get("note", "Y = 3B(1 − 2ν) = 2G(1 + ν),  ν = Poisson's ratio"), 13, INK, weight=700, avoid=True)
    _m(g).update({"B": B, "G": G})


def _beamsag(g: Svg, s: dict):
    """Beam deflection under a load W: cantilever (end load, δ = WL³/3YI, max at the free end) or simply supported (centre load,
    δ = WL³/48YI, max at the centre). The bent shape is the code's elastic curve; I = b d³/12 for a rectangular section."""
    cant = s.get("support", "simple") == "cantilever"
    x0, x1, y0, dmax = 70, 410, 150, 46
    L = x1 - x0
    if cant:
        g.add(f'<rect x="{x0 - 30}" y="{y0 - 60}" width="30" height="120" fill="{SOFT}"/>')
        g.see(x0 - 30, y0 - 60, x0, y0 + 60)
        f = lambda u: dmax * u * u * (3 - u) / 2  # end-loaded cantilever: y ∝ x²(3L − x)
        xw, coef = x1, 3
    else:
        for x in (x0, x1):
            g.add(f'<path d="M{x - 14},{y0 + 30} L{x + 14},{y0 + 30} L{x},{y0 + 6} Z" fill="{SOFT}"/>')
            g.see(x - 14, y0 + 30, x + 14, y0 + 30)
        f = lambda u: dmax * (3 * min(u, 1 - u) - 4 * min(u, 1 - u) ** 3)  # centre load: y ∝ 3Lx − 4x³ (each half), max 1 at u = ½
        xw, coef = (x0 + x1) / 2, 48
    g.line(x0, y0, x1, y0, SOFT, 1.2, dash=True)
    pts = [(x0 + L * k / 40, y0 + f(k / 40)) for k in range(41)]
    g.poly(pts, close=False, c=INK, sw=6)
    yw = y0 + f((xw - x0) / L)
    g.arrow(xw, yw - 80, xw, yw - 6, RED, 3)
    g.text(xw + (-30 if cant else 26), yw - 70, s.get("load", "W"), 15, RED, italic=True, avoid=True)
    g.arrow(xw + (30 if not cant else -30), y0, xw + (30 if not cant else -30), yw, ORANGE, 1.6)
    g.text(xw + (48 if not cant else -48), (y0 + yw) / 2 + 4, "δ", 15, ORANGE, italic=True)
    g.text((x0 + x1) / 2, 250, s.get("L", "span L"), 13, BLUE, avoid=True)
    g.text(240, 30, s.get("note", f"δ = W L³ / ({coef} Y I),  I = b d³ / 12"), 14, INK, weight=700, avoid=True)
    _m(g).update({"coef": coef, "max_at": "end" if cant else "centre", "sag_max": max(p[1] for p in pts) - y0})


def _ibeam(g: Svg, s: dict):
    """I-beam cross-section beside a solid rectangle of the SAME area; second moments computed by code:
    I = [b d³ − (b − t)(d − 2f)³] / 12 for the I, b′d³/12 for the rectangle of equal area and depth."""
    b, d, t, f = (float(s.get(k, v)) for k, v in (("b", 10), ("d", 20), ("t", 2), ("f", 2)))
    area = b * d - (b - t) * (d - 2 * f)
    I_i = (b * d ** 3 - (b - t) * (d - 2 * f) ** 3) / 12
    br = area / d
    I_r = br * d ** 3 / 12
    k = 9
    ox, oy = 90, 60
    g.see(ox - 4, oy - 4, ox + b * k + 4, oy + d * k + 4, 300 + area / d * k + 4, oy)
    g.add(f'<path d="M{ox},{oy} h{b * k} v{f * k} h{-(b - t) / 2 * k} v{(d - 2 * f) * k} h{(b - t) / 2 * k} v{f * k} h{-b * k} v{-f * k} '
          f'h{(b - t) / 2 * k} v{-(d - 2 * f) * k} h{-(b - t) / 2 * k} Z" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    g.text(ox + b * k / 2, oy - 10, s.get("b_label", "b"), 13, BLUE, italic=True)
    g.text(ox - 16, oy + d * k / 2, s.get("d_label", "d"), 13, BLUE, italic=True)
    g.line(ox - 10, oy + d * k / 2, ox + b * k + 10, oy + d * k / 2, SOFT, 1, dash=True)
    rx = 300
    g.add(f'<rect x="{rx}" y="{oy}" width="{br * k:.1f}" height="{d * k}" fill="#E5ECF4" stroke="{INK}" stroke-width="2"/>')
    g.text(ox + b * k / 2, oy + d * k + 22, "I-section", 12, INK, weight=700)
    g.text(rx + br * k / 2, oy + d * k + 22, "same area", 12, INK, weight=700)
    g.text(240, 30, s.get("note", "flanges far from the neutral axis: larger I, less bending"), 13, SOFT, avoid=True)
    _m(g).update({"area": area, "I_ibeam": I_i, "I_rect": I_r, "ratio": I_i / I_r})


def _comcont(g: Svg, s: dict):
    """Centre of mass of continuous bodies by code: rod with λ = λ₀(x/L)ⁿ (X = (n+1)L/(n+2)), semicircular ring (2R/π),
    semicircular disc (4R/3π), solid hemisphere (3R/8), hemispherical shell (R/2)."""
    kind = s.get("kind", "rod")
    if kind == "rod":
        n = float(s.get("n", 1))
        X = (n + 1) / (n + 2)
        for k in range(20):  # density shading grows with x
            op = 0.1 + 0.8 * ((k + 0.5) / 20) ** n
            g.add(f'<rect x="{70 + k * 17}" y="140" width="17" height="30" fill="{BLUE}" fill-opacity="{op:.2f}"/>')
        g.add(f'<rect x="70" y="140" width="340" height="30" fill="none" stroke="{INK}" stroke-width="1.6"/>')
        cx = 70 + 340 * X
        g.add(f'<path d="M{cx - 8:.1f},196 L{cx + 8:.1f},196 L{cx:.1f},178 Z" fill="{RED}"/>')
        g.text(cx, 216, s.get("label", "X = 2L/3" if n == 1 else f"X = {X:.3g} L"), 13, RED, avoid=True)
        g.text(70, 124, "x = 0", 12, SOFT)
        g.text(410, 124, "x = L", 12, SOFT)
        g.text(240, 40, s.get("note", "λ = λ₀ x / L: X = ∫x dm / ∫dm"), 14, INK, weight=700, avoid=True)
        _m(g).update({"X_over_L": X})
        return
    frac = {"semi_ring": 2 / math.pi, "semi_disc": 4 / (3 * math.pi), "hemisphere": 3 / 8, "hemi_shell": 0.5}[kind]
    lab = {"semi_ring": "2R/π", "semi_disc": "4R/3π", "hemisphere": "3R/8", "hemi_shell": "R/2"}[kind]
    cx, cy, R = 240, 230, 150
    fill = "none" if kind in ("semi_ring", "hemi_shell") else "#E5ECF4"
    g.see(cx - R - 4, cy - R - 4, cx + R + 4, cy + 44)
    g.add(f'<path d="M{cx - R},{cy} A {R} {R} 0 0 1 {cx + R},{cy}' + (" Z" if fill != "none" else "") +
          f'" fill="{fill}" stroke="{INK}" stroke-width="{5 if fill == "none" else 2}"/>')
    if kind in ("hemisphere", "hemi_shell"):
        g.ellipse(cx, cy, R, 22, SOFT, dash=True)
    g.line(cx, cy, cx, cy - R - 10, SOFT, 1.2, dash=True)
    g.circle(cx, cy - R * frac, 6, RED, RED)
    g.text(cx + 54, cy - R * frac, s.get("label", f"y = {lab}"), 14, RED, avoid=True)
    g.text(cx + R / 2, cy + (40 if kind in ("hemisphere", "hemi_shell") else 20), "R", 13, BLUE, italic=True)
    _m(g).update({"y_over_R": frac})


def _crossgrid(g: Svg, s: dict):
    """A × B by the determinant grid (î ĵ k̂ / Ax Ay Az / Bx By Bz); the components are computed by code."""
    A, B = [float(v) for v in s.get("A", [1, 2, 3])], [float(v) for v in s.get("B", [4, 5, 6])]
    C = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]]
    fmt = lambda v: f"{v:g}"
    rows = [["î", "ĵ", "k̂"], [fmt(v) for v in A], [fmt(v) for v in B]]
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            g.text(120 + c * 60, 70 + r * 42, v, 16, [INK, RED, GREEN][r], weight=700)
    g.line(86, 46, 86, 160, INK, 2)
    g.line(274, 46, 274, 160, INK, 2)
    g.text(60, 112, s.get("left", "A × B ="), 13, INK, anchor="end") if False else g.text(48, 112, "A×B", 13, INK)
    g.text(240, 200, f"= ({fmt(C[0])}) î + ({fmt(C[1])}) ĵ + ({fmt(C[2])}) k̂", 15, BLUE, weight=700, avoid=True)
    g.text(240, 236, s.get("note", "î: AyBz − AzBy,  ĵ: AzBx − AxBz,  k̂: AxBy − AyBx"), 12, SOFT, avoid=True)
    _m(g).update({"C": C})


def _cavendish(g: Svg, s: dict):
    """Cavendish torsion balance (top view): rod with small masses m on a fibre, large masses M beside them on opposite sides;
    the two attractions form a couple that twists the fibre by θ until G Mm L / r² = k θ; a mirror reflects a light spot."""
    cx, cy, h = 240, 160, 130
    g.circle(cx, cy, 6, INK, INK)
    g.text(cx + 14, cy - 12, "fibre", 11, SOFT)
    a = math.radians(-12)
    ex, ey = h * math.cos(a), h * math.sin(a)
    g.line(cx - ex, cy - ey, cx + ex, cy + ey, INK, 4)
    g.line(cx - h, cy, cx + h, cy, SOFT, 1.2, dash=True)
    for sgn in (1, -1):
        mx, my = cx + sgn * ex, cy + sgn * ey
        g.circle(mx, my, 9, "#E5ECF4", INK, 2)
        Mx, My = mx, my - sgn * 58
        g.circle(Mx, My, 24, "#C9D6E3", INK, 2)
        g.text(Mx + sgn * 44, My, "M", 14, INK, italic=True, weight=700)
        g.text(mx + sgn * 26, my + sgn * 18, "m", 13, INK, italic=True)
        g.arrow(mx, my - sgn * 10, mx, my - sgn * 30, RED, 2.4)
    g.text(cx + 70, cy + 26, "θ", 14, ORANGE, italic=True)
    g.add(f'<rect x="{cx - 14}" y="{cy + 14}" width="28" height="6" fill="{BLUE}"/>')
    g.line(cx, cy + 20, 120, 290, ORANGE, 1.4, dash=True)
    g.text(116, 300, "light spot", 11, ORANGE)
    g.text(330, 290, s.get("note", "G M m L / r² = k θ"), 14, INK, weight=700, avoid=True)
    _m(g).update({"forces": "toward M", "couple": True})


def _transfer(g: Svg, s: dict):
    """Orbit transfer: inner circular orbit r₁, outer r₂, and the half transfer ellipse tangent to both (a = (r₁ + r₂)/2);
    energy E = −GMm/2r on each circle, so the work needed is GMm/2 (1/r₁ − 1/r₂). Optional r1, r2 (any unit) -> ratio by code."""
    r1, r2 = float(s.get("r1", 1)), float(s.get("r2", 2))
    k = 120 / r2
    cx, cy = 200, 160
    A, B = r1 * k, r2 * k
    g.circle(cx, cy, 22, "#DCE8F3", INK, 2)
    g.circle(cx, cy, A, "none", BLUE, 2)
    g.circle(cx, cy, B, "none", GREEN, 2)
    a = (A + B) / 2
    ecx = cx + (A - B) / 2  # ellipse centre: perigee at cx + A, apogee at cx − B
    bb = math.sqrt(A * B)
    g.add(f'<path d="M{cx + A:.1f},{cy} A {a:.1f} {bb:.1f} 0 0 0 {cx - B:.1f},{cy}" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="6 4"/>')
    g.arrow(cx + A, cy, cx + A, cy - 40, RED, 2.4)
    g.text(cx + A + 26, cy - 34, "Δv₁", 13, RED, avoid=True)
    g.arrow(cx - B, cy, cx - B, cy + 40, RED, 2.4)
    g.text(cx - B + 30, cy + 40, "Δv₂", 13, RED, avoid=True)
    g.text(cx + A / 2, cy + 16, "r₁", 12, BLUE, italic=True)
    g.text(cx + 20, cy + B - 12, "r₂", 12, GREEN, italic=True)
    g.text(400, 60, s.get("e1", "E₁ = −GMm / 2r₁"), 12, BLUE, avoid=True)
    g.text(400, 84, s.get("e2", "E₂ = −GMm / 2r₂"), 12, GREEN, avoid=True)
    g.text(400, 260, s.get("note", "W = E₂ − E₁ > 0"), 13, INK, weight=700, avoid=True)
    _m(g).update({"a": (r1 + r2) / 2, "work_coef": 0.5 * (1 / r1 - 1 / r2), "ecx_offset": ecx - cx})


POWER_UNITS = (("1 W", "1 J/s"), ("1 hp", "746 W"), ("1 kW h", "3.6 × 10⁶ J"))


def _power(g: Svg, s: dict):
    """Power units (W, hp, kWh as energy) as conversion blocks, or a device rating plate: P (W) × t (h) = energy (kWh), by code."""
    if s.get("kind", "units") == "rating":
        P, t = float(s.get("P", 100)), float(s.get("hours", 10))
        E = P * t / 1000
        _box(g, 60, 70, 170, 150, "#FFF6E8")
        g.text(145, 100, s.get("device", "rated device"), 13, INK, weight=700)
        g.text(145, 140, f"{P:g} W", 22, ORANGE, weight=700)
        g.text(145, 176, s.get("volts", ""), 12, SOFT) if s.get("volts") else None
        g.arrow(240, 145, 290, 145, INK, 2)
        g.text(360, 125, f"× {t:g} h", 14, INK)
        g.text(360, 160, f"= {E:g} kW h", 16, BLUE, weight=700, avoid=True)
        g.text(240, 270, s.get("note", "energy = P × t; 1 kW h = 3.6 × 10⁶ J"), 13, SOFT, avoid=True)
        _m(g).update({"kWh": E})
        return
    for k, (a, b) in enumerate(POWER_UNITS):
        y = 60 + k * 70
        _box(g, 70, y, 120, 46)
        g.text(130, y + 28, a, 15, INK, weight=700)
        g.text(240, y + 28, "=", 16, SOFT)
        _box(g, 290, y, 140, 46, "#FFF6E8")
        g.text(360, y + 28, b, 14, ORANGE, weight=700)
    g.text(240, 286, s.get("note", "kW h is a unit of ENERGY, not power"), 13, RED, avoid=True)
    _m(g).update({"hp_W": 746, "kWh_J": 3.6e6})


NEW = {"moduli": _moduli, "beamsag": _beamsag, "ibeam": _ibeam, "comcont": _comcont, "crossgrid": _crossgrid, "cavendish": _cavendish,
       "transfer": _transfer, "power": _power}
DRAW.update(NEW)
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
