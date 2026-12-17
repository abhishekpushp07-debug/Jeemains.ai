"""Chemistry kit 2 (root: templates for Structure of Atom, Classification, Bonding, Thermodynamics, Equilibrium). Shapes, angles,
positions and every number are computed from the spec by code."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 1000 else f"{x:.3g}")


def _lobe(g, cx, cy, ang, L, w, c):
    a = math.radians(ang)
    ux, uy, nx, ny = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
    tip = (cx + ux * L, cy + uy * L)
    g.path(f"M {cx:.1f} {cy:.1f} C {cx + ux * L * 0.5 + nx * w:.1f} {cy + uy * L * 0.5 + ny * w:.1f} {tip[0] + nx * w * 0.6:.1f} "
           f"{tip[1] + ny * w * 0.6:.1f} {tip[0]:.1f} {tip[1]:.1f} C {tip[0] - nx * w * 0.6:.1f} {tip[1] - ny * w * 0.6:.1f} "
           f"{cx + ux * L * 0.5 - nx * w:.1f} {cy + uy * L * 0.5 - ny * w:.1f} {cx:.1f} {cy:.1f} Z", c, 2, c, 0.28)  # a filled lobe (probability cloud)
    g.text(cx + ux * L * 0.62 + nx * w * 0.55, cy + uy * L * 0.62 + ny * w * 0.55 + 4, "+" if c == BLUE else "−", 14, INK, weight=700)


def _orbital(g: Svg, s: dict):
    """Orbital shapes: s (sphere), p_x / p_y / p_z (two lobes, one nodal plane), d_xy / d_x²−y² / d_z² (four lobes, two nodal
    planes; d_z² a dumbbell with a ring); nodes by code: radial n − l − 1, angular l."""
    o = str(s.get("orbital", "p_x")).replace("2", "²")
    n = int(s.get("n", 2 if o.startswith("p") else 3 if o.startswith("d") else 1))
    l = {"s": 0, "p": 1, "d": 2}[o[0]]
    cx, cy = 200, 160
    g.line(70, cy, 330, cy, SOFT, 1), g.line(cx, 30, cx, 290, SOFT, 1)
    ax = ("y", "z") if o == "p_z" or o == "d_z²" else ("x", "y")
    g.text(338, cy, ax[0], 13, SOFT, "start"), g.text(cx + 8, 30, ax[1], 13, SOFT, "start")
    if l == 0:
        g.add(f'<circle cx="{cx}" cy="{cy}" r="70" fill="{BLUE}" fill-opacity="0.22" stroke="{BLUE}" stroke-width="2.4"/>')
        if n > 1:
            g.circle(cx, cy, 34, "none", RED, 1.6)
    elif l == 1:
        a = {"p_x": 0, "p_y": 30, "p_z": 90}.get(o, 0)
        _lobe(g, cx, cy, a, 110, 40, BLUE), _lobe(g, cx, cy, a + 180, 110, 40, RED)
    else:
        if o in ("d_z²",):
            _lobe(g, cx, cy, 90, 110, 34, BLUE), _lobe(g, cx, cy, 270, 110, 34, BLUE)
            g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="56" ry="16" fill="none" stroke="{RED}" stroke-width="2"/>')
        else:
            base = 45 if o == "d_xy" else 0
            for k in range(4):
                _lobe(g, cx, cy, base + 90 * k, 100, 30, BLUE if k % 2 == 0 else RED)
    g.text(430, 70, o.replace("_", ""), 22, INK, weight=700)
    g.text(430, 110, f"n = {n}, l = {l}", 13, INK)
    g.text(430, 210, f"angular nodes = l = {l}", 12, SOFT)
    g.text(430, 236, f"radial nodes = n − l − 1 = {n - l - 1}", 12, SOFT)
    _m(g).update({"radial": n - l - 1, "angular": l})


ORDER = ["1s", "2s", "2p", "3s", "3p", "4s", "3d", "4p", "5s", "4d", "5p", "6s", "4f", "5d", "6p", "7s"]


def _aufbau(g: Svg, s: dict):
    """Aufbau filling order by the (n + l) rule, by code; with Z it writes the configuration (the Cr / Cu half-filled / filled d
    exceptions are applied)."""
    cap = {"s": 2, "p": 6, "d": 10, "f": 14}
    for k, o in enumerate(ORDER[:12]):
        x, y = 60 + (k % 6) * 70, 60 + (k // 6) * 50
        nl = int(o[0]) + "spdf".index(o[1])
        g.add(f'<rect x="{x - 24}" y="{y - 14}" width="48" height="28" rx="6" fill="#DCE6F0" stroke="#1F2A37" stroke-width="1.4"/>')
        g.text(x, y, o, 12, INK, weight=700), g.text(x, y + 24, f"n+l={nl}", 9, SOFT)
        if k:
            g.arrow(x - 46, y, x - 26, y, SOFT, 1.2) if k % 6 else None
    Z = s.get("Z")
    if Z:
        Z, left, conf = int(Z), int(Z), []
        for o in ORDER:
            if left <= 0:
                break
            e = min(left, cap[o[1]])
            conf.append([o, e])
            left -= e
        if Z in (24, 29):  # Cr 3d⁵4s¹, Cu 3d¹⁰4s¹
            conf = [[o, (1 if o == "4s" else e + 1 if o == "3d" else e)] for o, e in conf]
        sup = lambda v: "".join("⁰¹²³⁴⁵⁶⁷⁸⁹"[int(c)] for c in str(v))
        g.text(240, 230, f"Z = {Z}: " + " ".join(f"{o}{sup(e)}" for o, e in conf), 14, RED, weight=700)
    g.text(240, 290, "fill in order of increasing n + l; equal n + l: lower n first", 12, INK)


BLOCK = lambda z: ("s" if z in (1, 2) or (z - 2) % 8 in (1, 2) and z < 21 else None)


def _ptable(g: Svg, s: dict):
    """Long-form periodic table outline (blocks s / p / d / f coloured) with one element located by its Z: period, group and block
    by code (from the electron configuration)."""
    starts = [1, 3, 11, 19, 37, 55, 87]
    W, H = 22, 26
    for p in range(1, 8):
        for gr in range(1, 19):
            if p == 1 and 2 <= gr <= 17:
                continue
            if p in (2, 3) and 3 <= gr <= 12:
                continue
            blk = "s" if gr <= 2 else "d" if gr <= 12 else "p"
            fill = {"s": "#F2D7D5", "d": "#D6E4F0", "p": "#E2F0D9"}[blk]
            g.add(f'<rect x="{30 + (gr - 1) * W}" y="{20 + (p - 1) * H}" width="{W - 2}" height="{H - 2}" fill="{fill}" stroke="#9AA5B1" stroke-width="0.6"/>')
    for r in range(2):
        for k in range(14):
            g.add(f'<rect x="{30 + (3 + k) * W}" y="{215 + r * H}" width="{W - 2}" height="{H - 2}" fill="#F7EBC8" stroke="#9AA5B1" stroke-width="0.6"/>')
    g.text(30 + 0.5 * W, 12, "s", 11, INK), g.text(30 + 7 * W, 12, "d", 11, INK), g.text(30 + 14.5 * W, 12, "p", 11, INK), g.text(26, 228, "f", 11, INK, "end")
    hl = s.get("highlight")
    cells, label = _region(hl, s.get("elements"))
    for (p, gr) in cells:
        if gr:
            x, y = 30 + (gr - 1) * W, 20 + (p - 1) * H
            g.add(f'<rect x="{x}" y="{y}" width="{W - 2}" height="{H - 2}" fill="{RED}" fill-opacity="0.55"/>')
    if label and not s.get("Z"):
        g.text(240, 292, label, 13, RED, weight=700)
    Z = s.get("Z")
    if Z:
        Z = int(Z)
        p, gr = _pos(Z)
        if gr:
            g.add(f'<rect x="{30 + (gr - 1) * W - 1}" y="{20 + (p - 1) * H - 1}" width="{W}" height="{H}" fill="none" stroke="{RED}" stroke-width="3"/>')
            blk = "s" if gr <= 2 else "d" if gr <= 12 else "p"
        else:
            blk = "f"
        g.text(240, 292, f"Z = {Z}: period {p}, " + (f"group {gr}, " if gr else "") + f"{blk}-block", 14, RED, weight=700)
        _m(g).update({"period": p, "group": gr, "block": blk})


SYMS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh "
        "Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac "
        "Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og").split()
NONMETALS = "H He C N O F Ne P S Cl Ar Se Br Kr I Xe Rn".split()
METALLOIDS = "B Si Ge As Sb Te".split()


def _pos(Z: int):
    """(period, group) of Z in the long form (group None for the f-block), from the period starts and lengths."""
    starts = [1, 3, 11, 19, 37, 55, 87]
    p = max(i + 1 for i, a in enumerate(starts) if Z >= a)
    k = Z - starts[p - 1] + 1
    if p == 1:
        return p, (1 if Z == 1 else 18)
    if p <= 3:
        return p, (k if k <= 2 else k + 10)
    if p <= 5:
        return p, k
    return p, (k if k <= 2 else (3 if k == 3 else None if k <= 17 else k - 14))


def _region(hl, elements):
    """Cells to shade for "highlight" (metals | nonmetals | metalloids | noble | s | p | d | f | period:N | group:N) or a list of
    element symbols, and the caption naming them."""
    allz = range(1, 119)
    pick = []
    if elements:
        pick = [SYMS.index(e) + 1 for e in elements if e in SYMS]
        cap = "highlighted: " + ", ".join(e for e in elements if e in SYMS)
    elif hl:
        h = str(hl).lower()
        blk = lambda z: (lambda pg: "f" if pg[1] is None else "s" if pg[1] <= 2 else "d" if pg[1] <= 12 else "p")(_pos(z))
        if h == "metalloids":
            pick, cap = [SYMS.index(e) + 1 for e in METALLOIDS], "metalloids along the zig-zag line: " + ", ".join(METALLOIDS)
        elif h == "nonmetals":
            pick, cap = [SYMS.index(e) + 1 for e in NONMETALS], "non-metals: top right (and H)"
        elif h == "metals":
            pick, cap = [z for z in allz if SYMS[z - 1] not in NONMETALS + METALLOIDS], "metals: left and centre (most elements)"
        elif h == "noble":
            pick, cap = [2, 10, 18, 36, 54, 86, 118], "noble gases: group 18"
        elif h in ("s", "p", "d", "f"):
            pick, cap = [z for z in allz if blk(z) == h], f"{h}-block"
        elif h.startswith("period:"):
            n = int(h.split(":")[1])
            pick = [z for z in allz if _pos(z)[0] == n]
            cap = f"period {n}: {len(pick)} elements"
        elif h.startswith("group:"):
            n = int(h.split(":")[1])
            pick, cap = [z for z in allz if _pos(z)[1] == n], f"group {n}"
        else:
            cap = ""
    else:
        return [], ""
    return [_pos(z) for z in pick], cap


SHAPES = {  # (bond pairs, lone pairs): (name, ideal angle text, bond directions in degrees on the page)
    (2, 0): ("linear", "180°", [180, 0]), (3, 0): ("trigonal planar", "120°", [90, 210, 330]),
    (4, 0): ("tetrahedral", "109.5°", [90, 200, 270, 340]), (3, 1): ("trigonal pyramidal", "107° (NH₃)", [200, 270, 340]),
    (2, 2): ("bent", "104.5° (H₂O)", [215, 325]), (5, 0): ("trigonal bipyramidal", "120°, 90°", [90, 270, 0, 140, 220]),
    (6, 0): ("octahedral", "90°", [0, 90, 180, 270, 135, 315]), (4, 1): ("see-saw", "< 120°, < 90°", [90, 270, 160, 20]),
    (3, 2): ("T-shaped", "< 90°", [90, 270, 0]), (4, 2): ("square planar", "90°", [0, 90, 180, 270]), (2, 3): ("linear", "180°", [180, 0]),
}


def _vsepr(g: Svg, s: dict):
    """VSEPR by code: the shape and ideal angle follow from bond pairs + lone pairs on the central atom."""
    bp, lp = int(s.get("bp", 4)), int(s.get("lp", 0))
    name, ang, dirs = SHAPES.get((bp, lp), ("?", "?", []))
    A, X = s.get("A", "A"), s.get("X", "X")
    cx, cy = 180, 160
    for d in dirs:
        r = math.radians(d)
        x, y = cx + 90 * math.cos(r), cy - 90 * math.sin(r)
        g.line(cx + 19 * math.cos(r), cy - 19 * math.sin(r), x - 16 * math.cos(r), y + 16 * math.sin(r), INK, 3)  # bond stops at the atoms
        g.circle(x, y, 15, "#DCE6F0", INK, 1.6), g.text(x, y + 4, X, 11, INK, weight=700)
    for k in range(lp):
        r = math.radians((dirs[0] + 180 + 60 * k) if (bp, lp) not in ((2, 2), (3, 1)) else 90 + (k - (lp - 1) / 2) * 50)
        g.add(f'<ellipse cx="{cx + 42 * math.cos(r):.1f}" cy="{cy - 42 * math.sin(r):.1f}" rx="13" ry="8" transform="rotate({-math.degrees(r):.1f} {cx + 42 * math.cos(r):.1f} {cy - 42 * math.sin(r):.1f})" fill="#F6D9A8" stroke="{ORANGE}" stroke-width="1.4"/>')
    g.circle(cx, cy, 18, "#F2E3D3", INK, 2), g.text(cx, cy + 4, A, 12, INK, weight=700)
    g.text(380, 110, f"{bp} bond pair{'s' if bp > 1 else ''}, {lp} lone pair{'s' if lp != 1 else ''}", 12, INK)
    g.text(380, 140, name, 15, RED, weight=700), g.text(380, 168, f"angle {ang}", 12, INK)
    if s.get("formula"):
        g.text(380, 80, s["formula"], 15, INK, weight=700)
    _m(g).update({"shape": name})


def _hybrid(g: Svg, s: dict):
    """Hybrid orbitals by code: sp (2, 180°), sp² (3, 120°), sp³ (4, 109.5°), sp³d (5), sp³d² (6); % s character = 100/(count)."""
    h = s.get("kind", "sp3").replace("2", "²").replace("3", "³")
    n = {"sp": 2, "sp²": 3, "sp³": 4, "sp³d": 5, "sp³d²": 6}.get(h, 4)
    dirs = {2: [0, 180], 3: [90, 210, 330], 4: [90, 200, 270, 340], 5: [90, 270, 0, 140, 220], 6: [0, 90, 180, 270, 135, 315]}[n]
    for d in dirs:
        _lobe(g, 180, 160, d, 105, 30, BLUE)
    g.circle(180, 160, 6, INK, INK)
    ang = {2: "180°", 3: "120°", 4: "109.5°", 5: "120° / 90°", 6: "90°"}[n]
    g.text(380, 110, f"{h}: {n} hybrid orbitals", 14, RED, weight=700)
    g.text(380, 140, f"angle {ang}", 12, INK)
    if n <= 4:
        g.text(380, 166, f"s character = {100 / n:.0f} %", 12, INK)


def _hess(g: Svg, s: dict):
    """Hess's law by code: the direct ΔH equals the sum along the indirect path (A → B → C vs A → C)."""
    steps = [float(x) for x in (s.get("steps") or [-110.5, -283.0])]
    names = s.get("species") or ["C + O₂", "CO + ½O₂", "CO₂"]
    tot = sum(steps)
    xs = [80, 250, 420]
    ys = [50, 150, 250] if tot < 0 else [250, 150, 50]
    for x, y, nm in zip(xs, ys, names):
        g.add(f'<rect x="{x - 60}" y="{y - 16}" width="120" height="32" rx="6" fill="#DCE6F0" stroke="#1F2A37" stroke-width="1.6"/>')
        g.text(x, y, nm, 12, INK, weight=700)
    for k, dh in enumerate(steps[:2]):
        g.arrow(xs[k] + 60, ys[k], xs[k + 1] - 60, ys[k + 1], BLUE, 2)
        g.text((xs[k] + xs[k + 1]) / 2 + 40, (ys[k] + ys[k + 1]) / 2 - 10, f"ΔH{'₁₂'[k]} = {fmt(dh)} kJ", 11, BLUE, "start", avoid=True)
    g.arrow(xs[0], ys[0] + 18 * (1 if tot < 0 else -1), xs[2] - 62, ys[2] - 6 * (1 if tot < 0 else -1), RED, 2.4)
    g.text(240, 300, f"ΔH = ΔH₁ + ΔH₂ = {fmt(tot)} kJ (path independent)", 13, RED, weight=700)
    _m(g).update({"dH": tot})


def _gibbs(g: Svg, s: dict):
    """ΔG = ΔH − TΔS vs T by code (ΔH in kJ/mol, ΔS in J/K mol); spontaneous where ΔG < 0; crossover T = ΔH/ΔS."""
    dH, dS = float(s.get("dH", 178)), float(s.get("dS", 160)) / 1000
    Tmax = float(s.get("T_max", 2000))
    f = lambda T: dH - T * dS
    vals = [f(Tmax * j / 100) for j in range(101)]
    lo, hi = min(vals + [0]), max(vals + [0])
    ys = lambda v: 260 - (v - lo) / (hi - lo + 1e-9) * 220
    g.line(60, ys(0), 450, ys(0), SOFT, 1.4)
    g.poly([(60 + 390 * j / 100, ys(v)) for j, v in enumerate(vals)], close=False, c=BLUE, sw=2.4)
    g.text(452, ys(0) + 16, "T (K)", 12, SOFT, "end"), g.text(56, 26, "ΔG (kJ/mol)", 12, SOFT, "start")
    g.arrow(60, 268, 60, 40, INK, 1.4)
    g.circle(60, ys(dH), 4, BLUE, BLUE)
    if dS and 0 < dH / dS < Tmax:
        Tc = dH / dS
        g.circle(60 + 390 * Tc / Tmax, ys(0), 5, RED, RED)
        g.text(60 + 390 * Tc / Tmax, ys(0) - 18, f"T = ΔH/ΔS = {Tc:.0f} K", 12, RED, weight=700, avoid=True)
    g.text(240, 300, f"ΔH = {fmt(dH)} kJ/mol (= ΔG at T = 0), ΔS = {fmt(dS * 1000)} J/K mol", 12, INK, weight=700)


def _systems(g: Svg, s: dict):
    """Open (matter + energy cross), closed (energy only) and isolated (neither) systems, side by side."""
    for k, (name, mat, en) in enumerate((("open", True, True), ("closed", False, True), ("isolated", False, False))):
        x = 90 + k * 150
        hi = s.get("highlight") == name
        g.add(f'<rect x="{x - 55}" y="90" width="110" height="110" rx="8" fill="#EEF2F7" stroke="{RED if hi else INK}" stroke-width="{3 if hi else 1.8}"/>')
        g.text(x, 220, name, 13, RED if hi else INK, weight=700)
        if mat:
            g.arrow(x - 40, 60, x - 20, 100, BLUE, 2), g.text(x - 40, 48, "matter", 10, BLUE)
        if en:
            g.arrow(x + 20, 100, x + 40, 60, ORANGE, 2), g.text(x + 42, 48, "energy", 10, ORANGE)
        if not (mat or en):
            g.text(x, 145, "no exchange", 11, SOFT)


def _eqconc(g: Svg, s: dict):
    """Approach to equilibrium for A ⇌ B by code: [A] falls and [B] rises until both are flat; K = [B]eq/[A]eq = kf/kr."""
    kf, kr, A0 = float(s.get("kf", 2)), float(s.get("kr", 1)), float(s.get("A0", 1))
    k = kf + kr
    Aeq = A0 * kr / k
    A = lambda t: Aeq + (A0 - Aeq) * math.exp(-k * t)
    T = 4 / k
    g.arrow(60, 260, 450, 260, SOFT, 1.4), g.arrow(60, 260, 60, 30, SOFT, 1.4)
    g.poly([(60 + 380 * j / 100, 260 - A(T * j / 100) / A0 * 210) for j in range(101)], close=False, c=BLUE, sw=2.4)
    g.poly([(60 + 380 * j / 100, 260 - (A0 - A(T * j / 100)) / A0 * 210) for j in range(101)], close=False, c=RED, sw=2.4)
    g.text(446, 260 - Aeq / A0 * 210 - 12, "[A]", 12, BLUE, "end"), g.text(446, 260 - (A0 - Aeq) / A0 * 210 - 12, "[B]", 12, RED, "end")
    g.text(240, 300, f"K = kf/kr = {fmt(kf / kr)} = [B]eq/[A]eq (rates equal, not concentrations)", 12, INK, weight=700)
    g.text(452, 280, "t", 12, SOFT), g.text(64, 22, "concentration", 11, SOFT, "start")
    _m(g).update({"K": kf / kr})


def _qk(g: Svg, s: dict):
    """Reaction quotient vs K by code: Q < K -> forward, Q > K -> backward, Q = K -> at equilibrium (Le Chatelier direction)."""
    Q, K = float(s.get("Q", 0.5)), float(s.get("K", 4))
    lg = lambda v: 60 + (math.log10(v) + 3) / 6 * 360
    g.line(60, 150, 420, 150, INK, 2)
    for e in range(-3, 4):
        g.line(lg(10 ** e), 144, lg(10 ** e), 156, INK, 1.4), g.text(lg(10 ** e), 172, f"10^{e}" if e else "1", 10, SOFT)
    g.circle(lg(K), 150, 7, RED, RED), g.text(lg(K), 124, f"K = {fmt(K)}", 12, RED, weight=700)
    g.circle(lg(Q), 150, 7, BLUE, BLUE), g.text(lg(Q), 196, f"Q = {fmt(Q)}", 12, BLUE, weight=700, avoid=True)
    d = "forward (→ products)" if Q < K else "backward (← reactants)" if Q > K else "at equilibrium"
    g.text(240, 260, f"Q {'<' if Q < K else '>' if Q > K else '='} K: net reaction {d}", 14, INK, weight=700)


def _phscale(g: Svg, s: dict):
    """pH scale 0-14 by code: pH = −log[H⁺], pOH = 14 − pH at 298 K; the given solution is marked."""
    for k in range(15):
        c = (255 - k * 12, 80 + k * 8, 60 + k * 12)
        g.add(f'<rect x="{30 + k * 28}" y="110" width="28" height="50" fill="rgb{c}" stroke="#1F2A37" stroke-width="0.6"/>')
        g.text(44 + k * 28, 176, str(k), 10, INK)
    g.text(70, 96, "acidic", 12, RED), g.text(240, 96, "neutral", 12, INK), g.text(400, 96, "basic", 12, BLUE)
    H = s.get("H")
    if H:
        pH = -math.log10(float(H))
        x = 30 + pH * 28
        g.arrow(x, 230, x, 166, INK, 2.4)
        g.text(240, 262, f"[H⁺] = {sci(float(H))} M → pH = −log[H⁺] = {pH:.2f}, pOH = {14 - pH:.2f}", 13, RED, weight=700)
        _m(g).update({"pH": pH})


def _crt(g: Svg, s: dict):
    """Cathode-ray (discharge) tube: rays leave the cathode (−) toward the anode (+); with "E": true they bend toward the + plate
    (negative particles); "kind": "anode" draws canal (anode) rays going the other way through a perforated cathode."""
    g.add('<rect x="40" y="90" width="400" height="120" rx="58" fill="none" stroke="#1F2937" stroke-width="2.4"/>')
    canal = s.get("kind") == "anode"
    g.add(f'<rect x="64" y="118" width="10" height="64" fill="{BLUE}"/>'), g.text(69, 106, "cathode (−)", 11, BLUE)
    g.add(f'<rect x="406" y="118" width="10" height="64" fill="{RED}"/>'), g.text(411, 106, "anode (+)", 11, RED)
    g.line(240, 210, 240, 236, INK, 1.4), g.text(240, 252, "to vacuum pump (low pressure)", 11, SOFT)
    if canal:
        for y in (136, 150, 164):
            g.arrow(400, y, 90, y, ORANGE, 2)
        g.text(240, 74, "canal (anode) rays: positive ions travel anode → cathode", 12, ORANGE, weight=700)
        return
    if s.get("E"):
        g.line(200, 112, 300, 112, RED, 3), g.text(250, 104, "+", 13, RED, weight=700)
        g.line(200, 190, 300, 190, BLUE, 3), g.text(250, 204, "−", 13, BLUE, weight=700)
        g.path("M 80 160 L 200 160 Q 260 158 300 136 L 396 112", GREEN, 2.4), g.arrow(380, 115, 396, 112, GREEN, 2.4)
        g.text(240, 74, "cathode rays bend toward the + plate → they are negative (electrons)", 12, GREEN, weight=700)
    else:
        g.arrow(80, 150, 400, 150, GREEN, 2.4)
        g.text(240, 74, "cathode rays travel in straight lines from cathode (−) to anode (+)", 12, GREEN, weight=700)


def _oildrop(g: Svg, s: dict):
    """Millikan oil-drop: charged drop held still between plates when qE = mg; charges are whole multiples of e."""
    g.line(120, 90, 360, 90, RED, 4), g.text(372, 94, "+ plate", 12, RED, "start")
    g.line(120, 250, 360, 250, BLUE, 4), g.text(372, 254, "− plate", 12, BLUE, "start")
    g.circle(240, 170, 9, ORANGE, ORANGE)
    g.arrow(240, 158, 240, 112, RED, 2.4), g.text(252, 124, "qE (up)", 12, RED, "start")
    g.arrow(240, 182, 240, 228, BLUE, 2.4), g.text(252, 222, "mg (down)", 12, BLUE, "start")
    g.text(240, 40, "drop held still: qE = mg  →  q = mg/E", 14, INK, weight=700)
    n = [int(x) for x in (s.get("multiples") or [1, 2, 3])]
    g.text(240, 290, "measured q = " + ", ".join(f"{k}e" for k in n) + f"  (e = {sci(1.602e-19)} C)", 12, SOFT)


def _debroglie(g: Svg, s: dict):
    """Bohr orbit as a standing de Broglie wave: exactly n wavelengths fit the circumference, 2πr = nλ."""
    n = max(1, min(8, int(s.get("n", 4))))
    cx, cy, R = 170, 165, 95
    g.circle(cx, cy, R, "none", SOFT, 1.2), g.circle(cx, cy, 7, RED, RED)
    pts = [(cx + (R + 16 * math.sin(n * t)) * math.cos(t), cy + (R + 16 * math.sin(n * t)) * math.sin(t))
           for t in [k * 2 * math.pi / 360 for k in range(361)]]
    g.poly(pts, close=False, c=BLUE, sw=2.4)
    g.text(390, 120, f"n = {n}: {n} whole wavelengths", 14, BLUE, weight=700)
    g.text(390, 160, "2πr = nλ,  λ = h/mv", 14, INK, weight=700)
    g.text(390, 200, "→ mvr = nh/2π (Bohr's rule)", 13, SOFT)


NEW = {"crt": _crt, "oildrop": _oildrop, "debroglie": _debroglie, "orbital": _orbital, "aufbau": _aufbau, "ptable": _ptable, "vsepr": _vsepr, "hybrid": _hybrid, "hess": _hess, "gibbs": _gibbs,
       "systems": _systems, "eqconc": _eqconc, "qk": _qk, "phscale": _phscale}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
