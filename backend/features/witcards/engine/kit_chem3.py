"""Chemistry kit 3 (root: most 'concept-only' chemistry ideas are drawable by code). Every curve, value and count is computed
from the spec or from the tabulated NCERT data below - never typed into the figure by the drafter."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}")
SUP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

# NCERT Class XI tabulated data (Unit 3): first ionization enthalpy kJ/mol, atomic radius pm, Pauling EN, electron gain enthalpy kJ/mol
SYM = ["", "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca"]
Z_OF = {s: i for i, s in enumerate(SYM) if s} | {"Br": 35, "Rb": 37, "I": 53, "Cs": 55}
DATA = {
    "IE1": {"H": 1312, "He": 2372, "Li": 520, "Be": 899, "B": 801, "C": 1086, "N": 1402, "O": 1314, "F": 1681, "Ne": 2081, "Na": 496,
            "Mg": 738, "Al": 578, "Si": 787, "P": 1012, "S": 1000, "Cl": 1251, "Ar": 1521, "K": 419, "Ca": 590, "Rb": 403, "Cs": 376,
            "Br": 1140, "I": 1008},
    "radius": {"H": 37, "Li": 152, "Be": 111, "B": 88, "C": 77, "N": 74, "O": 66, "F": 64, "Na": 186, "Mg": 160, "Al": 143, "Si": 117,
               "P": 110, "S": 104, "Cl": 99, "K": 231, "Rb": 244, "Cs": 262, "Br": 114, "I": 133},
    "EN": {"H": 2.2, "Li": 1.0, "Be": 1.5, "B": 2.0, "C": 2.5, "N": 3.0, "O": 3.5, "F": 4.0, "Na": 0.9, "Mg": 1.2, "Al": 1.5, "Si": 1.8,
           "P": 2.1, "S": 2.5, "Cl": 3.0, "K": 0.8, "Ca": 1.0, "Rb": 0.8, "Cs": 0.7, "Br": 2.8, "I": 2.5},
    "EA": {"H": -73, "He": 48, "Li": -60, "O": -141, "F": -328, "Ne": 116, "Na": -53, "S": -200, "Cl": -349, "Ar": 96, "K": -48,
           "Rb": -46, "Cs": -45, "Br": -325, "I": -295},
}
PROP = {"IE1": ("first ionization enthalpy (kJ/mol)", "ΔiH₁"), "radius": ("atomic radius (pm)", "r"),
        "EN": ("electronegativity (Pauling)", "EN"), "EA": ("electron gain enthalpy (kJ/mol)", "ΔegH")}
SERIES = {"period2": ["Li", "Be", "B", "C", "N", "O", "F", "Ne"], "period3": ["Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar"],
          "group1": ["Li", "Na", "K", "Rb", "Cs"], "group17": ["F", "Cl", "Br", "I"]}


def _axes(g, x0, y0, w, h, xr, yr, xl, yl, ticks=True):
    """Axes box; returns (X, Y) value -> pixel maps."""
    X = lambda v: x0 + (v - xr[0]) / (xr[1] - xr[0]) * w
    Y = lambda v: y0 + h - (v - yr[0]) / (yr[1] - yr[0]) * h
    g.arrow(x0, y0 + h, x0 + w + 12, y0 + h, INK, 1.6), g.arrow(x0, y0 + h, x0, y0 - 12, INK, 1.6)
    g.text(x0 + w + 10, y0 + h + 20, xl, 12, SOFT, "end"), g.text(x0 + 6, y0 - 16, yl, 12, SOFT, "start")
    return X, Y


def _quantum(g: Svg, s: dict):
    """Quantum numbers: shell n -> subshells l = 0..n-1 -> 2l+1 orbitals labelled mₗ; one electron (n, l, mₗ, mₛ) placed by code."""
    n = max(1, min(4, int(s.get("n", 3))))
    l = max(0, min(n - 1, int(s.get("l", n - 1))))
    ml = max(-l, min(l, int(s.get("ml", 0))))
    ms = "+½" if str(s.get("ms", "+")).strip().startswith("+") else "−½"
    g.text(240, 30, f"n = {n}: l = 0 … {n - 1}, {n * n} orbitals, up to {2 * n * n} electrons", 14, INK, weight=700)
    y = 70
    for L in range(n):
        name = f"{n}{'spdf'[L]}"
        k = 2 * L + 1
        x0 = 150
        g.text(60, y + 18, f"{name} (l = {L})", 12, BLUE if L == l else SOFT, "start", weight=700 if L == l else 500)
        for j in range(k):
            m = j - L
            x = x0 + j * 40
            sel = L == l and m == ml
            g.add(f'<rect x="{x}" y="{y}" width="34" height="30" fill="{"#FDE7D3" if sel else "none"}" stroke="{INK}" stroke-width="1.6"/>')
            if sel:
                (g.arrow(x + 17, y + 26, x + 17, y + 5, RED, 2.2) if ms == "+½" else g.arrow(x + 17, y + 5, x + 17, y + 26, RED, 2.2))
            if L == l:
                g.text(x + 17, y + 46, f"{m:+d}" if m else "0", 11, SOFT)
        y += 62 if L == l else 46
    g.text(240, 300, f"electron: n = {n}, l = {l} ({'spdf'[l]}), mₗ = {ml:+d}, mₛ = {ms}" if ml else
           f"electron: n = {n}, l = {l} ({'spdf'[l]}), mₗ = 0, mₛ = {ms}", 13, RED, weight=700)
    _m(g).update({"orbitals": n * n, "electrons": 2 * n * n})


def _wavepacket(g: Svg, s: dict):
    """Uncertainty: a short wave packet (small Δx) needs a broad spread of momenta (large Δp), a long wave the reverse; Δx·Δp ≥ h/4π.
    Optional "m_kg" and "dx_m" give the minimum Δv = h/(4π m Δx) by code."""
    for k, (sig, ttl) in enumerate(((0.6, "small Δx → large Δp"), (3.0, "large Δx → small Δp"))):
        x0 = 30 + k * 230
        g.text(x0 + 100, 40, ttl, 13, BLUE if k == 0 else GREEN, weight=700)
        pts = [(x0 + 100 + u * 18, 105 - 40 * math.cos(6 * u) * math.exp(-u * u / (2 * sig * sig))) for u in [i / 20 - 5 for i in range(201)]]
        g.poly(pts, close=False, c=BLUE if k == 0 else GREEN, sw=2)
        g.line(x0, 105, x0 + 200, 105, SOFT, 1), g.text(x0 + 200, 124, "x", 11, SOFT, "end")
        ps = 1 / sig
        pts = [(x0 + 100 + u * 18, 250 - 60 * math.exp(-u * u / (2 * ps * ps * 4))) for u in [i / 20 - 5 for i in range(201)]]
        g.poly(pts, close=False, c=ORANGE, sw=2)
        g.line(x0, 250, x0 + 200, 250, SOFT, 1), g.text(x0 + 200, 268, "p", 11, SOFT, "end")
        g.text(x0 + 100, 166, "momentum spread", 11, ORANGE)
    msg = "Δx · Δp ≥ h/4π"
    if s.get("m_kg") and s.get("dx_m"):
        dv = 6.626e-34 / (4 * math.pi * float(s["m_kg"]) * float(s["dx_m"]))
        msg += f";  Δv ≥ {sci(dv)} m/s"
        _m(g).update({"dv": dv})
    g.text(240, 300, msg, 14, INK, weight=700)


R_NL = {"1s": (lambda r: 2 * math.exp(-r)), "2s": (lambda r: (2 - r) * math.exp(-r / 2) / (2 * math.sqrt(2))),
        "2p": (lambda r: r * math.exp(-r / 2) / (2 * math.sqrt(6))),
        "3s": (lambda r: (27 - 18 * r + 2 * r * r) * math.exp(-r / 3) * 2 / (81 * math.sqrt(3))),
        "3p": (lambda r: (6 * r - r * r) * math.exp(-r / 3) * 4 / (81 * math.sqrt(6))),
        "3d": (lambda r: r * r * math.exp(-r / 3) * 4 / (81 * math.sqrt(30)))}


def _radial(g: Svg, s: dict):
    """Hydrogen radial probability 4πr²R² computed from R_nl (r in a₀); radial nodes found numerically and checked = n − l − 1."""
    orbs = [o for o in (s.get("orbitals") or ["1s", "2s", "2p"]) if o in R_NL][:3] or ["1s"]
    rmax = 8 if all(o[0] in "12" for o in orbs) else 20
    rs = [rmax * (i + 0.5) / 400 for i in range(400)]  # off-grid so an exact node is never sampled as 0
    curves = {o: [r * r * R_NL[o](r) ** 2 for r in rs] for o in orbs}
    top = max(max(v) for v in curves.values())
    X, Y = _axes(g, 60, 50, 370, 210, (0, rmax), (0, top * 1.1), "r (a₀)", "4πr²R²")
    nodes = {}
    for o, c in zip(orbs, (BLUE, RED, GREEN)):
        g.poly([(X(r), Y(p)) for r, p in zip(rs, curves[o])], close=False, c=c, sw=2.2)
        sign = [R_NL[o](r) for r in rs]
        nd = [rs[i] for i in range(1, len(rs)) if sign[i - 1] * sign[i] < 0]
        n, l = int(o[0]), "spdf".index(o[1])
        assert len(nd) == n - l - 1, (o, nd)
        nodes[o] = len(nd)
        for r in nd:
            g.circle(X(r), Y(0), 4, c, c)
        k = orbs.index(o)
        g.line(330, 62 + k * 20, 350, 62 + k * 20, c, 3)
        g.text(356, 66 + k * 20, f"{o}: {len(nd)} node{'s' if len(nd) != 1 else ''}", 12, c, "start", weight=700)
    g.text(240, 300, "radial nodes = n − l − 1 (dots on the axis)", 13, INK, weight=700)
    _m(g).update({"nodes": nodes})


def _trend(g: Svg, s: dict):
    """Periodic trend bar chart from NCERT tabulated values: "property" IE1 | radius | EN | EA and "series" period2 | period3 |
    group1 | group17 (or "elements": [...])."""
    p = s.get("property") if s.get("property") in DATA else "IE1"
    els = [e for e in (s.get("elements") or SERIES.get(s.get("series"), SERIES["period2"])) if e in DATA[p]][:8]
    vals = [DATA[p][e] for e in els]
    lo, hi = min(0, min(vals)), max(0, max(vals))
    X, Y = _axes(g, 60, 50, 380, 200, (0, len(els)), (lo, hi * 1.15 if hi > 0 else 0), "", PROP[p][0], ticks=False)
    bw = 380 / len(els) * 0.6
    for i, (e, v) in enumerate(zip(els, vals)):
        xc = X(i + 0.5)
        y1, y2 = sorted((Y(0), Y(v)))
        g.add(f'<rect x="{xc - bw / 2:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{max(1, y2 - y1):.1f}" fill="{BLUE}" fill-opacity="0.75"/>')
        g.text(xc, (y1 - 8) if v >= 0 else (y2 - 6), fmt(v), 11, INK if v >= 0 else "#FFFFFF", weight=700)
        g.text(xc, 270, e, 12, INK, weight=700)
    g.line(60, Y(0), 440, Y(0), INK, 1.2)
    i_hi = vals.index(min(vals) if p == "EA" else max(vals))
    word = {"EA": "most negative", "radius": "largest"}.get(p, "highest")
    g.text(240, 300, f"{word} {PROP[p][1]}: {els[i_hi]} ({fmt(vals[i_hi])})", 13, RED, weight=700)
    _m(g).update({"values": dict(zip(els, vals))})


def _bornhaber(g: Svg, s: dict):
    """Born–Haber cycle as an energy ladder: atomisation, ionisation, dissociation, electron gain, lattice; ΔfH = sum by code."""
    st = s.get("steps") or {"sublimation": 108, "ionization": 496, "½ dissociation": 121, "electron gain": -349, "lattice": -788}
    names, vals = list(st), [float(v) for v in st.values()]
    lev = [0.0]
    for v in vals:
        lev.append(lev[-1] + v)
    lo, hi = min(lev), max(lev)
    Y = lambda e: 270 - (e - lo) / ((hi - lo) or 1) * 190
    for i, v in enumerate(vals):
        x = 70 + i * 66
        g.line(x - 24, Y(lev[i]), x + 24, Y(lev[i]), INK, 2)
        g.arrow(x, Y(lev[i]), x, Y(lev[i + 1]), RED if v > 0 else BLUE, 2.2)
        nm = f"{names[i]} {v:+.0f}"
        g.text(x, 30 if i % 2 == 0 else 46, nm, 10, RED if v > 0 else BLUE)
    dfh = lev[-1]
    g.line(70 + len(vals) * 66 - 24, Y(dfh), 70 + len(vals) * 66 + 24, Y(dfh), GREEN, 3)
    g.line(30, Y(0), 60, Y(0), GREEN, 3)
    g.text(240, 290, f"{s.get('salt', 'NaCl')}: ΔfH = sum of steps = {dfh:+.0f} kJ/mol", 14, GREEN, weight=700)
    lat = [v for n, v in zip(names, vals) if "lattice" in n.lower()]
    if lat and lat[0] < 0:
        g.text(240, 310, f"lattice step drawn as ions → solid; ΔlatticeH (solid → ions) = {-lat[0]:+.0f} kJ/mol", 11, SOFT)
    _m(g).update({"dfH": dfh})


def _lechat(g: Svg, s: dict):
    """Le Chatelier for A ⇌ B (kf, kr): at equilibrium, at t₁ a change ("add_A" | "remove_A" | "add_B" | "remove_B" | "K_up" |
    "K_down", amount "d") is applied and the curves re-equilibrate by integrated kinetics; K is checked before and after."""
    kf, kr, A, B = float(s.get("kf", 2)), float(s.get("kr", 1)), float(s.get("A0", 1)), 0.0
    ch, d = s.get("change", "add_A"), float(s.get("d", 0.5))
    dt, ts, As, Bs, t1 = 0.01, [], [], [], 3.0
    t = 0.0
    while t < 7:
        if abs(t - t1) < dt / 2:
            if ch == "add_A": A += d
            elif ch == "remove_A": A = max(0.0, A - d)
            elif ch == "add_B": B += d
            elif ch == "remove_B": B = max(0.0, B - d)
            elif ch == "K_up": kf *= 2
            elif ch == "K_down": kf /= 2
        r = kf * A - kr * B
        A, B, t = A - r * dt, B + r * dt, t + dt
        ts.append(t), As.append(A), Bs.append(B)
    top = max(As + Bs) * 1.15
    X, Y = _axes(g, 60, 50, 380, 200, (0, 7), (0, top), "t", "concentration")
    g.poly([(X(a), Y(b)) for a, b in zip(ts, As)], close=False, c=BLUE, sw=2.2)
    g.poly([(X(a), Y(b)) for a, b in zip(ts, Bs)], close=False, c=RED, sw=2.2)
    g.line(X(t1), 50, X(t1), 250, SOFT, 1.2, dash=True), g.text(X(t1), 268, "change at t₁", 11, SOFT)
    g.text(440, Y(As[-1]) - 6, "[A]", 12, BLUE, "end", weight=700), g.text(440, Y(Bs[-1]) - 6, "[B]", 12, RED, "end", weight=700)
    K2 = Bs[-1] / As[-1]
    shift = {"add_A": "forward", "remove_B": "forward", "remove_A": "backward", "add_B": "backward", "K_up": "forward", "K_down": "backward"}[ch]
    g.text(240, 300, f"{ch.replace('_', ' ')} → shifts {shift}; new equilibrium [B]/[A] = {K2:.2f}", 13, INK, weight=700)
    _m(g).update({"K_after": K2})


def _kenu(g: Svg, s: dict):
    """Photoelectric K_max vs ν: straight lines of slope h for each metal, cut-off ν₀ = φ/h computed (φ in eV)."""
    phis = [float(p) for p in (s.get("phi_eV") if isinstance(s.get("phi_eV"), list) else [s.get("phi_eV", 2.3)])][:3]
    h = 4.136e-15  # eV s
    nus = [p / h for p in phis]
    numax = max(nus) * 2
    X, Y = _axes(g, 60, 50, 380, 200, (0, numax / 1e14), (0, h * numax - min(phis)), "ν (×10¹⁴ Hz)", "K_max (eV)")
    for p, nu0, c in zip(phis, nus, (BLUE, RED, GREEN)):
        g.line(X(nu0 / 1e14), Y(0), X(numax / 1e14), Y(h * numax - p), c, 2.2)
        g.circle(X(nu0 / 1e14), Y(0), 4, c, c)
        g.text(X(nu0 / 1e14), 270, f"ν₀ = {nu0 / 1e14:.2f}", 11, c)
    g.text(240, 300, "slope = h for every metal; no emission below ν₀ = φ/h", 13, INK, weight=700)
    _m(g).update({"nu0": nus})


def _buffer(g: Svg, s: dict):
    """Henderson–Hasselbalch: pH = pKa + log([salt]/[acid]) computed; the point is marked on the pH vs log ratio line."""
    pKa, salt, acid = float(s.get("pKa", 4.76)), float(s.get("salt", 0.1)), float(s.get("acid", 0.1))
    lr = math.log10(salt / acid)
    pH = pKa + lr
    X, Y = _axes(g, 60, 50, 380, 200, (-2, 2), (pKa - 2.5, pKa + 2.5), "log([salt]/[acid])", "pH")
    g.line(X(-2), Y(pKa - 2), X(2), Y(pKa + 2), BLUE, 2.2)
    g.circle(X(lr), Y(pH), 6, RED, RED)
    g.line(X(0), Y(pKa), 60, Y(pKa), SOFT, 1, dash=True), g.text(66, Y(pKa) - 6, f"pKa = {pKa:g}", 11, SOFT, "start")
    g.text(240, 300, f"pH = {pKa:g} + log({salt:g}/{acid:g}) = {pH:.2f}", 14, RED, weight=700)
    _m(g).update({"pH": pH})


def _ksp(g: Svg, s: dict):
    """Solubility product for AₓBᵧ: s = (Ksp / xˣyʸ)^(1/(x+y)); with a common ion c (1:1 salt) s′ ≈ Ksp / c. Bars by code."""
    K, x, y = float(s.get("Ksp", 1.8e-10)), int(s.get("x", 1)), int(s.get("y", 1))
    sol = (K / (x ** x * y ** y)) ** (1 / (x + y))
    c = s.get("common")
    bars = [("pure water", sol)] + ([(f"with {sci(float(c))} M common ion", K / float(c))] if c and x == y == 1 else [])
    top = max(b[1] for b in bars)
    for i, (lab, v) in enumerate(bars):
        hgt = 180 * v / top
        g.add(f'<rect x="{120 + i * 160}" y="{250 - hgt:.1f}" width="90" height="{max(2, hgt):.1f}" fill="{BLUE if i == 0 else ORANGE}" fill-opacity="0.8"/>')
        g.text(165 + i * 160, 240 - hgt, f"s = {sci(v)} M", 12, INK, weight=700)
        g.text(165 + i * 160, 270, lab, 11, SOFT)
    g.text(240, 40, f"{s.get('salt', 'AgCl')}: Ksp = {sci(K)}", 14, INK, weight=700)
    g.text(240, 300, f"s = (Ksp / {x ** x * y ** y})^(1/{x + y})" if (x, y) != (1, 1) else "s = √Ksp; a common ion lowers s", 13, RED, weight=700)
    _m(g).update({"s": sol})


def _shells(Z):
    out, left = [], Z
    for cap in (2, 8, 8, 2):
        if left <= 0:
            break
        out.append(min(cap, left))
        left -= cap
    return out


def _kossel(g: Svg, s: dict):
    """Kossel ionic bond: the metal gives its valence electrons to the non-metal; shells (Z ≤ 20), charges and formula by code."""
    M, X = s.get("metal", "Na"), s.get("nonmetal", "Cl")
    zm, zx = Z_OF.get(M, 11), Z_OF.get(X, 17)
    sm, sx = _shells(min(zm, 20)), _shells(min(zx, 20))
    vm, vx = sm[-1], 8 - sx[-1]
    lcm = vm * vx // math.gcd(vm, vx)
    a, b = lcm // vm, lcm // vx
    for cx, sh, sym, col in ((120, sm, M, BLUE), (350, sx, X, GREEN)):
        g.circle(cx, 160, 12, col, col), g.text(cx, 165, sym, 11, "#FFFFFF", weight=700)
        for k, ne in enumerate(sh):
            r = 30 + k * 22
            g.circle(cx, 160, r, "none", SOFT, 1.2)
            for j in range(ne):
                t = 2 * math.pi * j / ne
                last = k == len(sh) - 1 and sym == M
                g.circle(cx + r * math.cos(t), 160 + r * math.sin(t), 3.5, RED if last else INK, RED if last else INK)
    g.arrow(200, 90, 290, 90, RED, 2.4), g.text(245, 78, f"{vm} e⁻ transferred" if a == b == 1 else "e⁻ transfer", 12, RED, weight=700)
    form = f"{M}{str(a).translate(SUB) if a > 1 else ''}{X}{str(b).translate(SUB) if b > 1 else ''}"
    q = lambda k, sg: (str(k).translate(SUP) if k > 1 else "") + sg
    g.text(240, 290, f"{str(a) + ' ' if a > 1 else ''}{M}{q(vm, '⁺')}  +  {str(b) + ' ' if b > 1 else ''}{X}{q(vx, '⁻')}  →  {form}", 14, INK, weight=700)
    _m(g).update({"formula": form})


GEOM = {  # 2-D projections of bond directions (deg from +x) and whether the bond dipole points to the outer atom (+1) or centre (-1)
    "CO2": ([0, 180], 1), "BF3": ([90, 210, 330], 1), "CH4": ([90, 210, 330, 270], 0), "CCl4": ([90, 210, 330, 270], 1),
    "H2O": ([232.25, 307.75], -1), "NH3": ([235, 305, 270], -1), "HCl": ([0], 1), "BeCl2": ([0, 180], 1), "NF3": ([235, 305, 270], 1),
}


def _dipole(g: Svg, s: dict):
    """Molecular dipole: bond dipoles (toward the more electronegative atom) added as vectors; net μ = 0 for symmetric shapes."""
    mol = str(s.get("molecule", "H2O")).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    angs, sign = GEOM.get(mol, GEOM["H2O"])
    cx, cy = 240, 150
    nx = ny = 0.0
    for a in angs:
        ux, uy = math.cos(math.radians(a)), -math.sin(math.radians(a))
        if mol in ("NH3", "NF3") and a == 270:
            ux, uy = 0, 0.45  # bond toward the viewer: drawn foreshortened
        g.line(cx, cy, cx + ux * 90, cy + uy * 90, INK, 2.4)
        g.circle(cx + ux * 90, cy + uy * 90, 11, SOFT, SOFT)
        if sign:
            x1, y1, x2, y2 = (cx + ux * 30, cy + uy * 30, cx + ux * 70, cy + uy * 70)
            (g.arrow(x1, y1 + 12, x2, y2 + 12, ORANGE, 2) if sign > 0 else g.arrow(x2, y2 + 12, x1, y1 + 12, ORANGE, 2))
            nx, ny = nx + sign * ux, ny + sign * uy
    g.circle(cx, cy, 14, BLUE, BLUE)
    net = math.hypot(nx, ny)
    if net > 0.05:
        g.arrow(400, 160, 400 + nx / net * 60, 160 + ny / net * 60, RED, 3), g.text(412, 200, "net μ", 12, RED, "start", weight=700)
    g.text(240, 300, f"{mol.translate(SUB)}: bond dipoles {'cancel → μ = 0 (non-polar)' if net <= 0.05 else 'add → μ ≠ 0 (polar)'}", 14,
           RED if net > 0.05 else GREEN, weight=700)
    _m(g).update({"polar": net > 0.05})


def _kpkc(g: Svg, s: dict):
    """Kp = Kc (RT)^Δn with R = 0.0831 bar L mol⁻¹ K⁻¹; both constants drawn as bars on a log scale by code."""
    Kc, T, dn = float(s.get("Kc", 0.5)), float(s.get("T", 500)), int(s.get("dn", -2))
    Kp = Kc * (0.0831 * T) ** dn
    g.text(240, 40, f"Kp = Kc (RT)^Δn,  Δn = {dn:+d},  T = {T:g} K", 14, INK, weight=700)
    for i, (lab, v, c) in enumerate((("Kc", Kc, BLUE), ("Kp", Kp, RED))):
        hgt = 20 + 18 * (math.log10(v) + 6)
        g.add(f'<rect x="{140 + i * 130}" y="{250 - hgt:.1f}" width="80" height="{max(4, hgt):.1f}" fill="{c}" fill-opacity="0.8"/>')
        g.text(180 + i * 130, 240 - hgt, sci(v), 13, c, weight=700), g.text(180 + i * 130, 272, lab, 13, INK, weight=700)
    g.text(240, 300, "Δn = 0 → Kp = Kc;  Δn < 0 → Kp < Kc when RT > 1", 12, SOFT)
    _m(g).update({"Kp": Kp})


ION_R = {"N³⁻": (7, 171), "O²⁻": (8, 140), "F⁻": (9, 136), "Na⁺": (11, 95), "Mg²⁺": (12, 65), "Al³⁺": (13, 50)}  # (Z, ionic radius pm)


def _isoelectronic(g: Svg, s: dict):
    """Isoelectronic species (10 electrons each): same electron count, radius falls as nuclear charge Z rises (NCERT radii, pm)."""
    sp = [k for k in (s.get("species") or list(ION_R)) if k in ION_R][:6] or list(ION_R)
    for i, k in enumerate(sp):
        z, r = ION_R[k]
        q = int("".join(ch for ch in k.translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")) if ch.isdigit()) or 1)
        q = -q if "⁻" in k else q
        cx = 50 + i * 76
        g.circle(cx, 140, r * 0.21, BLUE, BLUE), g.text(cx, 200, k, 13, INK, weight=700)
        g.text(cx, 222, f"Z = {z}", 11, INK), g.text(cx, 240, f"{z - q} e⁻", 11, SOFT), g.text(cx, 258, f"{r} pm", 11, RED, weight=700)
        assert z - q == 10
    g.text(240, 40, "isoelectronic: all have 10 electrons", 14, INK, weight=700)
    g.text(240, 300, "more protons pull the same electrons closer → smaller radius", 13, RED, weight=700)


OXIDES = [("Na₂O", "basic"), ("MgO", "basic"), ("Al₂O₃", "amphoteric"), ("SiO₂", "acidic"), ("P₄O₁₀", "acidic"), ("SO₃", "acidic"), ("Cl₂O₇", "acidic")]


def _oxides(g: Svg, s: dict):
    """Period 3 oxides left → right: basic → amphoteric → acidic (NCERT). The card's oxide is outlined."""
    mark = str(s.get("oxide", "")).translate(SUB)
    col = {"basic": BLUE, "amphoteric": GREEN, "acidic": RED}
    for i, (ox, kind) in enumerate(OXIDES):
        x = 36 + i * 60
        g.add(f'<rect x="{x}" y="110" width="52" height="70" rx="6" fill="{col[kind]}" fill-opacity="0.75"'
              + (f' stroke="{INK}" stroke-width="3"' if ox == mark else "") + "/>")
        g.text(x + 26, 150, ox, 12, "#FFFFFF", weight=700), g.text(x + 26, 200, kind, 10, col[kind], weight=700)
    g.arrow(40, 240, 440, 240, INK, 2), g.text(240, 262, "across period 3: metallic → non-metallic", 12, SOFT)
    g.text(240, 60, "oxides: basic (react with acids) → amphoteric → acidic (react with bases)", 13, INK, weight=700)


MENDELEEV = {"eka-aluminium": ("gallium", [("atomic mass", "68", "70"), ("density / g cm⁻³", "5.9", "5.94"), ("melting point / K", "low", "302.93"),
                                          ("oxide", "E₂O₃", "Ga₂O₃")]),
             "eka-silicon": ("germanium", [("atomic mass", "72", "72.6"), ("density / g cm⁻³", "5.5", "5.36"), ("melting point / K", "high", "1231"),
                                         ("oxide", "EO₂", "GeO₂")])}


def _mendeleev(g: Svg, s: dict):
    """Mendeleev's predictions for a gap element vs the later observed values (NCERT table 3.2)."""
    k = s.get("element") if s.get("element") in MENDELEEV else "eka-aluminium"
    real, rows = MENDELEEV[k]
    g.text(240, 40, f"{k} predicted (1871) vs {real} found", 15, INK, weight=700)
    g.text(150, 80, "property", 12, SOFT, weight=700), g.text(290, 80, "predicted", 12, BLUE, weight=700), g.text(400, 80, "observed", 12, GREEN, weight=700)
    for i, (p, a, b) in enumerate(rows):
        y = 116 + i * 40
        g.line(60, y - 22, 450, y - 22, SOFT, 0.8)
        g.text(150, y, p, 12, INK), g.text(290, y, a, 13, BLUE, weight=700), g.text(400, y, b, 13, GREEN, weight=700)
    g.text(240, 300, "gaps left in the table → properties predicted correctly", 13, RED, weight=700)


def _lewisdot(g: Svg, s: dict):
    """Lewis symbols: the kernel (nucleus + inner electrons) as the symbol, valence electrons as dots (count from Z by code)."""
    els = [e for e in (s.get("elements") or ["Li", "Be", "B", "C", "N", "O", "F", "Ne"]) if e in Z_OF and Z_OF[e] <= 20][:8]
    for i, e in enumerate(els):
        v = _shells(Z_OF[e])[-1]
        cx, cy = 50 + i * 55, 150
        g.text(cx, cy + 6, e, 18, INK, weight=700)
        spots = [(0, -22), (18, 0), (0, 22), (-18, 0)]
        for j in range(v):
            dx, dy = spots[j % 4]
            off = -4 if j >= 4 else 4
            g.circle(cx + dx + (off if dx == 0 else 0), cy + dy + (off if dy == 0 else 0), 2.8, RED, RED)
        g.text(cx, 200, f"{v} e⁻", 11, SOFT)
    g.text(240, 50, "symbol = kernel (nucleus + inner electrons); dots = valence electrons", 13, INK, weight=700)


def _mooverlap(g: Svg, s: dict):
    """LCAO along the internuclear axis: ψA + ψB (bonding, density between the nuclei) and ψA − ψB (antibonding, node midway)."""
    xs = [i / 100 for i in range(-300, 301)]
    a, b = -1.0, 1.0
    for k, (sg, ttl, c, y0) in enumerate(((1, "bonding σ = ψA + ψB: density builds between nuclei", BLUE, 110),
                                          (-1, "antibonding σ* = ψA − ψB: node midway, density pushed out", RED, 240))):
        f = [math.exp(-abs(x - a)) + sg * math.exp(-abs(x - b)) for x in xs]
        g.poly([(240 + x * 65, y0 - 45 * v) for x, v in zip(xs, f)], close=False, c=c, sw=2.2)
        g.line(40, y0, 440, y0, SOFT, 1)
        g.circle(240 + a * 65, y0, 4, INK, INK), g.circle(240 + b * 65, y0, 4, INK, INK)
        g.text(240, y0 - 86 if k == 0 else y0 + 56, ttl, 12, c, weight=700)
        if sg < 0:
            g.circle(240, y0, 5, "none", RED, 2), g.text(320, y0 - 30, "node at the midpoint", 11, RED, "start")


def _statefn(g: Svg, s: dict):
    """State function vs path function: two paths A → B on a p–V plane; ΔU (state) is the same, w = −area (path) differs (computed)."""
    pA, VA, pB, VB = float(s.get("pA", 3)), float(s.get("VA", 1)), float(s.get("pB", 1)), float(s.get("VB", 3))
    X, Y = _axes(g, 60, 50, 340, 200, (0, max(VA, VB) * 1.2), (0, max(pA, pB) * 1.25), "V", "p")
    w1, w2 = -pA * (VB - VA), -pB * (VB - VA)  # path 1: expand at pA then cool; path 2: cool then expand at pB
    g.poly([(X(VA), Y(pA)), (X(VB), Y(pA)), (X(VB), Y(pB))], close=False, c=RED, sw=2.4)
    g.poly([(X(VA), Y(pA)), (X(VA), Y(pB)), (X(VB), Y(pB))], close=False, c=BLUE, sw=2.4)
    g.circle(X(VA), Y(pA), 5, INK, INK), g.circle(X(VB), Y(pB), 5, INK, INK)
    g.text(X(VA) - 10, Y(pA) - 10, "A", 13, INK, "end", weight=700), g.text(X(VB) + 10, Y(pB) + 18, "B", 13, INK, "start", weight=700)
    g.text(356, 140, f"path 1: w = {fmt(w1)} (p·V)", 12, RED, "start", weight=700), g.text(356, 162, f"path 2: w = {fmt(w2)} (p·V)", 12, BLUE, "start", weight=700)
    g.text(240, 300, "ΔU, p, V, T: same for both paths (state functions); q and w differ", 13, INK, weight=700)
    _m(g).update({"w1": w1, "w2": w2})


def _firstlaw(g: Svg, s: dict):
    """First law ΔU = q + w with IUPAC signs: heat / work INTO the system positive. ΔU computed from the card's q and w (J or kJ)."""
    q, w, u = float(s.get("q", 500)), float(s.get("w", -200)), s.get("unit", "J")
    g.add('<rect x="170" y="100" width="140" height="110" rx="10" fill="#E8F0FA" stroke="#1F5FAD" stroke-width="2.4"/>')
    g.text(240, 150, "system", 14, BLUE, weight=700), g.text(240, 172, f"ΔU = {fmt(q + w)} {u}", 13, INK, weight=700)
    (g.arrow(60, 130, 166, 130, RED, 3) if q >= 0 else g.arrow(166, 130, 60, 130, RED, 3))
    g.text(110, 116, f"q = {fmt(q)} {u}", 12, RED, weight=700), g.text(110, 150, "heat in" if q >= 0 else "heat out", 11, RED)
    (g.arrow(420, 180, 314, 180, GREEN, 3) if w >= 0 else g.arrow(314, 180, 420, 180, GREEN, 3))
    g.text(370, 166, f"w = {fmt(w)} {u}", 12, GREEN, weight=700), g.text(370, 200, "work on system" if w >= 0 else "work by system", 11, GREEN)
    g.text(240, 60, "ΔU = q + w   (energy into the system is +)", 14, INK, weight=700)
    g.text(240, 290, f"ΔU = {fmt(q)} + ({fmt(w)}) = {fmt(q + w)} {u}", 13, RED, weight=700)
    _m(g).update({"dU": q + w})


def _dhdu(g: Svg, s: dict):
    """ΔH = ΔU + Δn_g RT computed (R = 8.314 J mol⁻¹ K⁻¹), Δn_g from the card's gaseous moles."""
    du, dn, T = float(s.get("dU_kJ", -10)), float(s.get("dn_g", -2)), float(s.get("T", 298))
    dh = du + dn * 8.314e-3 * T
    for i, (lab, v, c) in enumerate((("ΔU", du, BLUE), ("ΔH", dh, RED))):
        top = max(abs(du), abs(dh)) or 1
        hgt = 90 * abs(v) / top
        y = 170 if v < 0 else 170 - hgt
        g.add(f'<rect x="{150 + i * 120}" y="{y:.1f}" width="70" height="{max(2, hgt):.1f}" fill="{c}" fill-opacity="0.8"/>')
        g.text(185 + i * 120, (y + hgt + 16) if v < 0 else (y - 8), f"{lab} = {fmt(v)} kJ", 12, c, weight=700)
    g.line(120, 170, 380, 170, INK, 1.4)
    g.text(240, 40, f"ΔH = ΔU + Δn_g RT, Δn_g = {fmt(dn)}, T = {fmt(T)} K", 14, INK, weight=700)
    g.text(240, 300, f"Δn_g RT = {fmt(dn * 8.314e-3 * T)} kJ → ΔH = {fmt(dh)} kJ/mol", 13, RED, weight=700)
    _m(g).update({"dH": dh})


def _heatcurve(g: Svg, s: dict):
    """Heating curve of one mole of water (computed): plateaus at 273 K and 373 K whose lengths are ΔfusH = 6.01 and ΔvapH = 40.79 kJ."""
    cs, cl, cg, fus, vap = 0.038, 0.0753, 0.0336, 6.01, 40.79
    seg = [(250, 273, cs), (273, 273, fus), (273, 373, cl), (373, 373, vap), (373, 400, cg)]
    q, pts = 0.0, [(0.0, 250.0)]
    for t0, t1, c in seg:
        q += (t1 - t0) * c if t1 != t0 else c
        pts.append((q, t1))
    X, Y = _axes(g, 60, 50, 380, 200, (0, q * 1.05), (240, 410), "heat added (kJ/mol)", "T (K)")
    g.poly([(X(a), Y(b)) for a, b in pts], close=False, c=BLUE, sw=2.4)
    g.text(X(pts[2][0]) + 6, Y(273) + 18, f"melting ΔfusH = {fus}", 11, RED, "start", weight=700)
    g.text(X((pts[3][0] + pts[4][0]) / 2), Y(373) - 10, f"boiling ΔvapH = {vap}", 11, RED, weight=700)
    foc = s.get("focus")
    if foc in ("fusion", "vaporization"):
        a, b, T = (pts[1][0], pts[2][0], 273) if foc == "fusion" else (pts[3][0], pts[4][0], 373)
        g.line(X(a), Y(T), X(b), Y(T), RED, 5)
        g.text(240, 300, f"{'melting' if foc == 'fusion' else 'boiling'} plateau: {'ΔfusH = 6.01' if foc == 'fusion' else 'ΔvapH = 40.79'} kJ/mol absorbed at constant T", 12, RED, weight=700)
    else:
        g.text(240, 300, "flat steps: heat breaks intermolecular forces, T stays constant", 13, INK, weight=700)


BOND_H = {"H-H": 435.8, "C-H": 414, "O=O": 498, "C=O": 803, "O-H": 464, "Cl-Cl": 242, "H-Cl": 431, "N≡N": 946, "N-H": 389, "C-C": 347, "C=C": 611}


def _bondenth(g: Svg, s: dict):
    """ΔrH = Σ bonds broken − Σ bonds formed (gas phase, NCERT mean bond enthalpies kJ/mol); energy ladder by code."""
    br = s.get("broken") or {"H-H": 1, "Cl-Cl": 1}
    fo = s.get("formed") or {"H-Cl": 2}
    eb = sum(BOND_H[k] * float(n) for k, n in br.items() if k in BOND_H)
    ef = sum(BOND_H[k] * float(n) for k, n in fo.items() if k in BOND_H)
    dh = eb - ef
    lo, hi = min(0, dh), max(eb, 1)
    Y = lambda e: 255 - (e - lo) / (hi - lo) * 185
    g.line(60, Y(0), 140, Y(0), INK, 2.4), g.text(100, Y(0) + 18, "reactants", 11, INK)
    g.line(200, Y(eb), 280, Y(eb), INK, 2.4), g.text(240, Y(eb) - 8, "atoms", 11, INK)
    g.line(340, Y(dh), 420, Y(dh), INK, 2.4), g.text(380, Y(dh) + 18, "products", 11, INK)
    g.arrow(170, Y(0), 170, Y(eb), RED, 2.4), g.text(164, (Y(0) + Y(eb)) / 2, f"break +{fmt(eb)}", 11, RED, "end", weight=700)
    g.arrow(310, Y(eb), 310, Y(dh), BLUE, 2.4), g.text(316, (Y(eb) + Y(dh)) / 2, f"form −{fmt(ef)}", 11, BLUE, "start", weight=700)
    g.text(240, 300, f"ΔrH = {fmt(eb)} − {fmt(ef)} = {fmt(dh)} kJ/mol", 14, RED if dh < 0 else ORANGE, weight=700)
    _m(g).update({"dH": dh})


def _entropy(g: Svg, s: dict):
    """Entropy rises solid → liquid → gas (more ways to arrange): particle pictures and ΔS sign of the card's change."""
    import random
    rnd = random.Random(7)
    for i, (k, n) in enumerate((("solid", 0), ("liquid", 1), ("gas", 2))):
        x0 = 30 + i * 150
        g.add(f'<rect x="{x0}" y="80" width="120" height="120" fill="none" stroke="{SOFT}" stroke-width="1.6"/>')
        if n == 0:
            pts = [(x0 + 16 + 18 * a, 96 + 18 * b) for a in range(6) for b in range(6)]
        elif n == 1:
            pts = [(x0 + 12 + rnd.random() * 96, 120 + rnd.random() * 72) for _ in range(30)]
        else:
            pts = [(x0 + 12 + rnd.random() * 96, 92 + rnd.random() * 100) for _ in range(9)]
        for x, y in pts:
            g.circle(x, y, 5, BLUE, BLUE)
        g.text(x0 + 60, 222, k, 13, INK, weight=700)
    g.arrow(60, 250, 420, 250, RED, 2.4), g.text(240, 272, "entropy S increases (more disorder)", 12, RED, weight=700)
    ch = s.get("change")
    if ch:
        c = ch.lower()
        order = {"solid": 0, "ice": 0, "liquid": 1, "water": 1, "gas": 2, "vapour": 2, "vapor": 2, "steam": 2}
        seq = sorted(((c.find(w), v) for w, v in order.items() if w in c), key=lambda t: t[0])
        if len(seq) >= 2 and seq[0][1] != seq[-1][1]:
            up = seq[-1][1] > seq[0][1]
        else:
            up = any(w in c for w in ("melt", "vapor", "vapour", "boil", "sublim", "dissol", "evapor", "expan"))
        g.text(240, 300, f"{ch}: ΔS {'> 0' if up else '< 0'}", 13, INK, weight=700)
    g.text(240, 50, "S: solid < liquid < gas", 14, INK, weight=700)


def _dgk(g: Svg, s: dict):
    """ΔG° = −RT ln K computed at T: the card's K marked on the ΔG° vs log K line; ΔG° < 0 ⇔ K > 1 (products favoured)."""
    K, T = float(s.get("K", 1e3)), float(s.get("T", 298))
    f = lambda lk: -8.314e-3 * T * lk * math.log(10)
    lk = math.log10(K)
    span = max(6, abs(lk) * 1.2)
    X, Y = _axes(g, 60, 50, 380, 200, (-span, span), (f(span), f(-span)), "log K", "ΔG° (kJ/mol)")
    g.line(X(-span), Y(f(-span)), X(span), Y(f(span)), BLUE, 2.2)
    g.line(X(0), 50, X(0), 250, SOFT, 1, dash=True), g.line(60, Y(0), 440, Y(0), SOFT, 1, dash=True)
    g.circle(X(lk), Y(f(lk)), 6, RED, RED)
    g.text(X(span) - 4, Y(0) + 18, "K > 1, ΔG° < 0", 11, GREEN, "end", weight=700), g.text(X(-span) + 4, Y(0) - 10, "K < 1, ΔG° > 0", 11, ORANGE, "start", weight=700)
    g.text(240, 300, f"K = {sci(K)} → ΔG° = −RT ln K = {fmt(f(lk))} kJ/mol", 13, RED, weight=700)
    _m(g).update({"dG": f(lk)})


def _pshift(g: Svg, s: dict):
    """Pressure change on a gas equilibrium: moles of gas each side counted by code; higher pressure favours fewer moles."""
    lhs, rhs = s.get("lhs") or [["N₂", 1], ["H₂", 3]], s.get("rhs") or [["NH₃", 2]]
    nl, nr = sum(float(n) for _, n in lhs), sum(float(n) for _, n in rhs)
    up = s.get("change", "increase") != "decrease"
    side = "none" if nl == nr else (("right" if nr < nl else "left") if up else ("right" if nr > nl else "left"))
    eq = " + ".join(f"{fmt(float(n)) if float(n) != 1 else ''}{sp}" for sp, n in lhs) + "  ⇌  " + " + ".join(f"{fmt(float(n)) if float(n) != 1 else ''}{sp}" for sp, n in rhs)
    g.text(240, 60, eq, 16, INK, weight=700)
    g.text(130, 110, f"{fmt(nl)} mol gas", 13, BLUE, weight=700), g.text(350, 110, f"{fmt(nr)} mol gas", 13, BLUE, weight=700)
    for i, (n, x0) in enumerate(((nl, 70), (nr, 290))):
        for j in range(int(round(n))):
            g.circle(x0 + 20 + (j % 4) * 30, 150 + (j // 4) * 30, 10, BLUE, BLUE)
    if side != "none":
        (g.arrow(200, 230, 290, 230, RED, 3) if side == "right" else g.arrow(290, 230, 200, 230, RED, 3))
    g.text(240, 300, f"pressure {'increased' if up else 'decreased'} → " + ("no shift (equal moles)" if side == "none" else f"shifts {side} (to {'fewer' if up else 'more'} moles)"), 13, RED, weight=700)
    _m(g).update({"shift": side})


def _catalyst(g: Svg, s: dict):
    """A catalyst lowers Ea for BOTH directions by the same amount; ΔH and K are unchanged (profiles computed)."""
    Ea, Ec, dH = float(s.get("Ea", 120)), float(s.get("Ea_cat", 70)), float(s.get("dH", -40))
    top = max(Ea, 0) * 1.1
    Y = lambda e: 230 - (e - min(dH, 0)) / (top - min(dH, 0)) * 170
    for E, c, dash in ((Ea, RED, False), (Ec, GREEN, True)):
        pts = []
        for i in range(101):
            t = i / 100
            base = dH * (1 / (1 + math.exp(-(t - 0.5) * 18)))
            pts.append((60 + t * 360, Y(base + (E - base) * math.exp(-((t - 0.5) / 0.12) ** 2))))
        g.poly(pts, close=False, c=c, sw=2.4)
    g.text(400, Y(dH) + 18, f"ΔH = {fmt(dH)} (same)", 11, INK, "end", weight=700)
    g.text(240, Y(Ea) - 10, f"uncatalysed Ea = {fmt(Ea)}", 11, RED, weight=700), g.text(330, Y(Ec) + 4, f"catalysed {fmt(Ec)}", 11, GREEN, "start", weight=700)
    g.text(240, 300, "catalyst: lower Ea both ways, equilibrium reached faster, K unchanged", 12, INK, weight=700)


def _conjugate(g: Svg, s: dict):
    """Brønsted–Lowry: the acid gives H⁺ to the base; each acid / base forms its conjugate pair (differ by one H⁺)."""
    a, b, cb, ca = s.get("acid", "CH₃COOH"), s.get("base", "H₂O"), s.get("conj_base", "CH₃COO⁻"), s.get("conj_acid", "H₃O⁺")
    xs = (70, 180, 300, 410)
    for x, t, c in zip(xs, (a, b, cb, ca), (RED, BLUE, BLUE, RED)):
        g.text(x, 150, t, 15, c, weight=700)
    g.text(125, 150, "+", 15, INK), g.text(240, 150, "⇌", 18, INK), g.text(355, 150, "+", 15, INK)
    g.path(f"M {xs[0]} 128 Q {(xs[0] + xs[1]) / 2} 84 {xs[1]} 128", ORANGE, 2), g.arrow(xs[1] - 6, 122, xs[1], 128, ORANGE, 2)
    g.text((xs[0] + xs[1]) / 2, 86, "H⁺", 12, ORANGE, weight=700)
    g.path(f"M {xs[0]} 170 Q {(xs[0] + xs[2]) / 2} 236 {xs[2]} 170", RED, 1.6), g.text((xs[0] + xs[2]) / 2, 228, "conjugate pair (acid / base)", 11, RED)
    g.path(f"M {xs[1]} 172 Q {(xs[1] + xs[3]) / 2} 268 {xs[3]} 172", BLUE, 1.6), g.text((xs[1] + xs[3]) / 2, 262, "conjugate pair (base / acid)", 11, BLUE)
    g.text(240, 40, "acid = H⁺ donor, base = H⁺ acceptor", 14, INK, weight=700)


def _weakacid(g: Svg, s: dict):
    """Weak acid HA of concentration C: α = √(Ka/C), [H⁺] = √(Ka·C), pH computed; the ionised fraction drawn as a bar."""
    Ka, C = float(s.get("Ka", 1.8e-5)), float(s.get("C", 0.1))
    a = math.sqrt(Ka / C)
    H = math.sqrt(Ka * C)
    g.add(f'<rect x="60" y="120" width="360" height="40" fill="{SOFT}" fill-opacity="0.35"/>')
    g.add(f'<rect x="60" y="120" width="{max(3, 360 * a):.1f}" height="40" fill="{RED}"/>')
    g.text(240, 100, f"ionised fraction α = √(Ka/C) = {a:.3g} ({a * 100:.2g} %)", 13, RED, weight=700)
    g.text(240, 190, "un-ionised HA (most of the acid)", 12, SOFT)
    g.text(240, 50, f"Ka = {sci(Ka)}, C = {fmt(C)} M", 14, INK, weight=700)
    g.text(240, 300, f"[H⁺] = √(Ka·C) = {sci(H)} M → pH = {-math.log10(H):.2f}", 13, BLUE, weight=700)
    _m(g).update({"pH": -math.log10(H), "alpha": a})


def _kw(g: Svg, s: dict):
    """Kw = [H₃O⁺][OH⁻] = 1.0 × 10⁻¹⁴ at 298 K: pH + pOH = 14 line with the card's solution marked."""
    pH = float(s.get("pH", 3))
    X, Y = _axes(g, 60, 50, 340, 200, (0, 14), (0, 14), "pH", "pOH")
    g.line(X(0), Y(14), X(14), Y(0), BLUE, 2.2), g.circle(X(pH), Y(14 - pH), 6, RED, RED)
    g.circle(X(7), Y(7), 4, GREEN, GREEN), g.text(X(7) + 8, Y(7) - 8, "neutral (7, 7)", 11, GREEN, "start")
    g.text(240, 300, f"pH = {pH:g} → pOH = {14 - pH:g}; [H₃O⁺] = {sci(10 ** -pH)}, [OH⁻] = {sci(10 ** -(14 - pH))} M", 12, RED, weight=700)


def _qsp(g: Svg, s: dict):
    """Ionic product Qsp vs Ksp on a log line: Q < K unsaturated (dissolves), Q = K saturated, Q > K precipitates."""
    Q, K = float(s.get("Q", 1e-8)), float(s.get("K", 1.8e-10))
    lq, lk = math.log10(Q), math.log10(K)
    lo, hi = min(lq, lk) - 2, max(lq, lk) + 2
    X = lambda v: 60 + (v - lo) / (hi - lo) * 360
    g.arrow(60, 160, 430, 160, INK, 2), g.text(430, 182, "log [ions] product", 11, SOFT, "end")
    g.line(X(lk), 130, X(lk), 190, GREEN, 3), g.text(X(lk), 120, f"Ksp = {sci(K)}", 12, GREEN, weight=700)
    g.circle(X(lq), 160, 7, RED, RED), g.text(X(lq), 214, f"Qsp = {sci(Q)}", 12, RED, weight=700)
    st = "precipitate forms (Qsp > Ksp)" if Q > K * 1.0001 else "unsaturated: more dissolves (Qsp < Ksp)" if Q < K * 0.9999 else "saturated (Qsp = Ksp)"
    g.text(240, 300, st, 14, INK, weight=700)
    _m(g).update({"state": st})


def _hydrolysis(g: Svg, s: dict):
    """Salt hydrolysis (C M, 298 K): pH by code for weak acid + strong base (pH = 7 + ½(pKa + log C)), strong acid + weak base
    (pH = 7 − ½(pKb + log C)), weak + weak (pH = 7 + ½(pKa − pKb)), strong + strong (7)."""
    t, C = s.get("type", "WA-SB"), float(s.get("C", 0.1))
    pKa, pKb = float(s.get("pKa", 4.76)), float(s.get("pKb", 4.75))
    pH = {"WA-SB": 7 + 0.5 * (pKa + math.log10(C)), "SA-WB": 7 - 0.5 * (pKb + math.log10(C)), "WA-WB": 7 + 0.5 * (pKa - pKb)}.get(t, 7.0)
    X = lambda v: 60 + v / 14 * 360
    g.add(f'<rect x="60" y="140" width="360" height="30" fill="{SOFT}" fill-opacity="0.3"/>')
    for v in range(0, 15, 2):
        g.text(X(v), 194, str(v), 11, SOFT)
    g.line(X(7), 130, X(7), 180, GREEN, 2), g.circle(X(pH), 155, 8, RED, RED)
    name = {"WA-SB": "weak acid + strong base salt (e.g. CH₃COONa): basic", "SA-WB": "strong acid + weak base salt (e.g. NH₄Cl): acidic",
            "WA-WB": "weak acid + weak base salt (e.g. CH₃COONH₄)", "SA-SB": "strong acid + strong base salt (e.g. NaCl): neutral"}.get(t, t)
    g.text(240, 80, name, 13, INK, weight=700)
    g.text(240, 300, f"pH = {pH:.2f}", 15, RED, weight=700)
    _m(g).update({"pH": pH})


LEWIS = {  # atoms (symbol, x, y), bonds (i, j, order), lone pairs per atom; the octet / duet of every atom is checked by code
    "H2": ([("H", 180, 150), ("H", 300, 150)], [(0, 1, 1)], [0, 0]),
    "Cl2": ([("Cl", 180, 150), ("Cl", 300, 150)], [(0, 1, 1)], [3, 3]),
    "HCl": ([("H", 180, 150), ("Cl", 300, 150)], [(0, 1, 1)], [0, 3]),
    "H2O": ([("O", 240, 130), ("H", 160, 200), ("H", 320, 200)], [(0, 1, 1), (0, 2, 1)], [2, 0, 0]),
    "NH3": ([("N", 240, 120), ("H", 150, 170), ("H", 330, 170), ("H", 240, 220)], [(0, 1, 1), (0, 2, 1), (0, 3, 1)], [1, 0, 0, 0]),
    "CH4": ([("C", 240, 150), ("H", 240, 70), ("H", 150, 150), ("H", 330, 150), ("H", 240, 230)], [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)], [0] * 5),
    "O2": ([("O", 190, 150), ("O", 290, 150)], [(0, 1, 2)], [2, 2]),
    "N2": ([("N", 190, 150), ("N", 290, 150)], [(0, 1, 3)], [1, 1]),
    "CO2": ([("O", 130, 150), ("C", 240, 150), ("O", 350, 150)], [(0, 1, 2), (1, 2, 2)], [2, 0, 2]),
    "CCl4": ([("C", 240, 150), ("Cl", 240, 70), ("Cl", 150, 150), ("Cl", 330, 150), ("Cl", 240, 230)], [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)], [0, 3, 3, 3, 3]),
    "F2": ([("F", 190, 150), ("F", 290, 150)], [(0, 1, 1)], [3, 3]),
    "HF": ([("H", 190, 150), ("F", 290, 150)], [(0, 1, 1)], [0, 3]),
    "C2H4": ([("C", 200, 150), ("C", 280, 150), ("H", 140, 100), ("H", 140, 200), ("H", 340, 100), ("H", 340, 200)],
             [(0, 1, 2), (0, 2, 1), (0, 3, 1), (1, 4, 1), (1, 5, 1)], [0] * 6),
}


def _lewis(g: Svg, s: dict):
    """Lewis (electron-dot) structure: shared pairs as dot pairs between atoms, lone pairs around; octet (H: duet) checked by code."""
    mol = str(s.get("molecule", "H2O")).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    atoms, bonds, lps = LEWIS.get(mol, LEWIS["H2O"])
    shared = [0] * len(atoms)
    for i, j, o in bonds:
        shared[i] += o
        shared[j] += o
        (x1, y1), (x2, y2) = atoms[i][1:], atoms[j][1:]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        for k in range(o):
            off = (k - (o - 1) / 2) * 9
            for t in (-5, 5):
                g.circle(mx + ux * t - uy * off, my + uy * t + ux * off, 3, RED, RED)
    for n, ((sym, x, y), lp) in enumerate(zip(atoms, lps)):
        assert 2 * shared[n] + 2 * lp == (2 if sym == "H" else 8), (mol, sym)
        g.text(x, y + 7, sym, 20, INK, weight=700)
        nb = [atoms[j if i == n else i] for i, j, _ in bonds if n in (i, j)]
        bang = [math.degrees(math.atan2(-(b[2] - y), b[1] - x)) for b in nb]
        far = lambda a: min([abs(((a - b + 180) % 360) - 180) for b in bang] or [180])
        free = sorted((a for a in (0, 90, 180, 270) if far(a) > 40), key=lambda a: -far(a))  # away from the bonds first
        for a in free[:lp]:
            cx, cy = x + 24 * math.cos(math.radians(a)), y - 24 * math.sin(math.radians(a)) + 2
            px, py = -math.sin(math.radians(a)) * 5, -math.cos(math.radians(a)) * 5
            g.circle(cx + px, cy + py, 3, BLUE, BLUE), g.circle(cx - px, cy - py, 3, BLUE, BLUE)
    g.text(240, 285, f"{mol.translate(SUB)}: red = shared pairs, blue = lone pairs; every atom has an octet (H: duet)", 12, INK, weight=700)
    _m(g).update({"shared": shared})


def _overlap(g: Svg, s: dict):
    """Orbital overlap: "s-s" | "s-p" | "p-p" (head-on, σ) | "pi" (sideways p-p) | "negative" (opposite phases) | "zero" (perpendicular)."""
    k = s.get("kind", "s-s")
    cy = 150

    def lobe(cx, cy, ang, c, L=70, w=28):
        ux, uy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
        nx, ny = -uy, ux
        g.path(f"M {cx:.1f} {cy:.1f} C {cx + ux * L * 0.5 + nx * w:.1f} {cy + uy * L * 0.5 + ny * w:.1f} {cx + ux * L + nx * w * 0.6:.1f} "
               f"{cy + uy * L + ny * w * 0.6:.1f} {cx + ux * L:.1f} {cy + uy * L:.1f} C {cx + ux * L - nx * w * 0.6:.1f} {cy + uy * L - ny * w * 0.6:.1f} "
               f"{cx + ux * L * 0.5 - nx * w:.1f} {cy + uy * L * 0.5 - ny * w:.1f} {cx:.1f} {cy:.1f} Z", c, 2, c, 0.3)

    def p(cx, ang, signs=(BLUE, RED)):
        lobe(cx, cy, ang, signs[0]), lobe(cx, cy, ang + 180, signs[1])
        g.circle(cx, cy, 3, INK, INK)
    ttl = {"s-s": "s–s overlap: σ bond (head-on)", "s-p": "s–p overlap: σ bond (head-on)", "p-p": "p–p head-on overlap: σ bond",
           "pi": "sideways p–p overlap: π bond (density above and below the axis)", "negative": "opposite phases: negative overlap, no bond",
           "zero": "perpendicular orbitals: zero overlap, no bond"}.get(k, k)
    if k == "s-s":
        for x in (200, 280):
            g.add(f'<circle cx="{x}" cy="{cy}" r="55" fill="{BLUE}" fill-opacity="0.3" stroke="{BLUE}" stroke-width="2"/>')
    elif k == "s-p":
        g.add(f'<circle cx="170" cy="{cy}" r="50" fill="{BLUE}" fill-opacity="0.3" stroke="{BLUE}" stroke-width="2"/>'), p(270, 180, (BLUE, RED))
    elif k == "p-p":
        p(180, 0, (BLUE, RED)), p(300, 180, (BLUE, RED))
    elif k == "pi":
        p(222, 90, (BLUE, RED)), p(258, 90, (BLUE, RED)), g.line(120, cy, 360, cy, SOFT, 1, dash=True)
    elif k == "negative":
        p(180, 0, (RED, BLUE)), p(300, 180, (BLUE, RED))
    else:
        p(200, 0, (BLUE, RED)), p(290, 90, (BLUE, RED))
    g.text(240, 40, ttl, 13, INK, weight=700)
    g.text(240, 290, "blue / red = + / − phase; same phase overlapping → bond", 12, SOFT)


def _blackbody(g: Svg, s: dict):
    """Black-body radiation computed from Planck's law for each T; the peak moves to shorter λ as T rises (λmax = b/T, b = 2.898 mm K)."""
    Ts = [float(t) for t in (s.get("T") or [3000, 4000, 5000])][:3]
    h, c, k = 6.626e-34, 3e8, 1.381e-23
    B = lambda lam, T: 1 / (lam ** 5 * (math.exp(min(700, h * c / (lam * k * T))) - 1))
    lams = [i * 1e-8 for i in range(10, 301)]
    top = max(B(2.898e-3 / T, T) for T in Ts)
    X, Y = _axes(g, 60, 50, 380, 200, (0, 3000), (0, top * 1.1), "λ (nm)", "intensity")
    for T, col in zip(sorted(Ts), (RED, ORANGE, BLUE)):
        g.poly([(X(l * 1e9), Y(B(l, T))) for l in lams], close=False, c=col, sw=2.2)
        lm = 2.898e-3 / T
        g.circle(X(lm * 1e9), Y(B(lm, T)), 4, col, col)
        k2 = sorted(Ts).index(T)
        g.line(300, 62 + k2 * 20, 318, 62 + k2 * 20, col, 3)
        g.text(324, 66 + k2 * 20, f"{T:.0f} K: λmax {lm * 1e9:.0f} nm", 11, col, "start", weight=700)
    g.text(240, 300, "hotter body → higher intensity, peak shifts to shorter λ", 13, INK, weight=700)


SIGMAPI = {"C2H6": (7, 0, "sp³"), "C2H4": (5, 1, "sp²"), "C2H2": (3, 2, "sp")}


def _sigmapi(g: Svg, s: dict):
    """σ framework + π bonds of ethane / ethene / ethyne: σ and π counts and C hybridisation by code."""
    mol = str(s.get("molecule", "C2H4")).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    ns, npi, hyb = SIGMAPI.get(mol, SIGMAPI["C2H4"])
    cy = 160
    g.line(203, cy, 277, cy, INK, 3), g.circle(190, cy, 12, INK, INK), g.circle(290, cy, 12, INK, INK)
    g.text(190, cy + 5, "C", 11, "#FFFFFF", weight=700), g.text(290, cy + 5, "C", 11, "#FFFFFF", weight=700)
    nh = {"C2H6": 3, "C2H4": 2, "C2H2": 1}[mol]
    for side, x in ((-1, 190), (1, 290)):
        angs = {3: [120, 180, 240], 2: [130, 230], 1: [180]}[nh]
        for a in angs:
            a2 = a if side < 0 else 180 - a
            hx, hy = x + 70 * math.cos(math.radians(a2)), cy - 70 * math.sin(math.radians(a2))
            ux, uy = (hx - x) / 70, (hy - cy) / 70
            g.line(x + ux * 13, cy + uy * 13, hx - ux * 10, hy - uy * 10, INK, 2), g.circle(hx, hy, 9, SOFT, SOFT), g.text(hx, hy + 4, "H", 10, "#FFFFFF", weight=700)
    for k in range(npi):
        ang = 90 if k == 0 else 0
        for x in (190, 290):
            if k == 0:
                g.add(f'<ellipse cx="{x}" cy="{cy - 38}" rx="16" ry="30" fill="{BLUE}" fill-opacity="0.3" stroke="{BLUE}"/>')
                g.add(f'<ellipse cx="{x}" cy="{cy + 38}" rx="16" ry="30" fill="{RED}" fill-opacity="0.3" stroke="{RED}"/>')
            else:
                g.add(f'<ellipse cx="{x}" cy="{cy}" rx="10" ry="10" fill="{GREEN}" fill-opacity="0.35" stroke="{GREEN}"/>')
        del ang
    g.text(240, 40, f"{mol.translate(SUB)}: each C is {hyb} hybridised", 14, INK, weight=700)
    g.text(240, 290, f"{ns} σ bonds + {npi} π bond{'s' if npi != 1 else ''}" + (" (π: sideways p overlap)" if npi else ""), 13, RED, weight=700)
    _m(g).update({"sigma": ns, "pi": npi})


def _radii(g: Svg, s: dict):
    """Covalent radius = half the bonded internuclear distance; van der Waals radius = half the distance between non-bonded atoms of
    neighbouring molecules (Cl: 99 pm and 180 pm, NCERT)."""
    rc, rv = float(s.get("r_cov", 99)), float(s.get("r_vdw", 180))
    k = 0.42
    xs = [60, 60 + 2 * rc * k, 60 + 2 * rc * k + 2 * rv * k, 60 + 4 * rc * k + 2 * rv * k]
    for x in xs:
        g.add(f'<circle cx="{x:.1f}" cy="150" r="{rv * k:.1f}" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="1.4"/>')
        g.circle(x, 150, 4, INK, INK)
    g.arrow(xs[0], 220, xs[1], 220, RED, 2), g.text((xs[0] + xs[1]) / 2, 240, f"bond: 2 × {fmt(rc)} pm", 11, RED, weight=700)
    g.arrow(xs[1], 250, xs[2], 250, GREEN, 2), g.text((xs[1] + xs[2]) / 2, 270, f"non-bonded: 2 × {fmt(rv)} pm", 11, GREEN, weight=700)
    g.text(240, 50, f"covalent radius {fmt(rc)} pm < van der Waals radius {fmt(rv)} pm", 13, INK, weight=700)


def _hbond(g: Svg, s: dict):
    """Hydrogen bonds (dotted) between H on F / O / N and a lone pair of a neighbouring electronegative atom: HF chain or water."""
    kind = s.get("kind", "HF")
    X = "O" if kind == "water" else "F"
    if True:
        for i in range(4):
            x = 60 + i * 105
            g.text(x, 156, "H", 16, INK, weight=700), g.line(x + 10, 150, x + 32, 150, INK, 2.4), g.text(x + 44, 156, X, 16, RED, weight=700)
            if X == "O":
                g.line(x + 44, 170, x + 44, 190, INK, 2.4), g.text(x + 44, 210, "H", 14, INK, weight=700)
            if i < 3:
                g.line(x + 56, 150, x + 95, 150, BLUE, 2, dash=True)
        g.text(240, 120, f"δ+ H … {X} δ−", 13, SOFT)
    g.text(240, 50, "hydrogen bond (dotted): H on F/O/N attracted to a lone pair of another F/O/N", 12, INK, weight=700)
    g.text(240, 290, "weaker than a covalent bond, stronger than other intermolecular forces", 12, BLUE, weight=700)


def _fajans(g: Svg, s: dict):
    """Fajans' rules: a small, highly charged cation distorts (polarises) a large anion's electron cloud → covalent character."""
    for k, (rq, ttl, d) in enumerate(((30, "large cation, small charge: little distortion (ionic)", 0.0),
                                      (14, "small, highly charged cation: anion cloud pulled (covalent character)", 0.45))):
        y = 110 + k * 120
        g.circle(130 + k * 30, y, rq, BLUE, BLUE), g.text(130 + k * 30, y + 5, "M⁺" if k == 0 else "M³⁺", 11, "#FFFFFF", weight=700)
        cx = 270
        g.path(f"M {cx - 60 - d * 60:.1f} {y:.1f} C {cx - 60:.1f} {y - 50:.1f} {cx + 60:.1f} {y - 50:.1f} {cx + 60:.1f} {y:.1f} "
               f"C {cx + 60:.1f} {y + 50:.1f} {cx - 60:.1f} {y + 50:.1f} {cx - 60 - d * 60:.1f} {y:.1f} Z", RED, 2, RED, 0.2)
        g.text(cx, y + 5, "X⁻", 13, RED, weight=700)
        g.text(240, y + 62, ttl, 11, INK, weight=700)
    g.text(240, 30, "Fajans: small cation, high charge, large anion → more covalent", 13, INK, weight=700)


def _vseprrep(g: Svg, s: dict):
    """Lone-pair repulsion lp–lp > lp–bp > bp–bp: the tetrahedral angle closes as lone pairs replace bonds (CH₄, NH₃, H₂O, NCERT)."""
    rows = [("CH₄", 0, 109.5), ("NH₃", 1, 107.0), ("H₂O", 2, 104.5)]
    for i, (m, lp, a) in enumerate(rows):
        x = 100 + i * 140
        hgt = (a - 100) * 16
        g.add(f'<rect x="{x - 30}" y="{240 - hgt:.1f}" width="60" height="{hgt:.1f}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x, 232 - hgt, f"{a}°", 13, INK, weight=700)
        g.text(x, 262, m, 14, INK, weight=700), g.text(x, 280, f"{lp} lone pair{'s' if lp != 1 else ''}", 11, SOFT)
    g.text(240, 40, "repulsion: lp–lp > lp–bp > bp–bp → bond angle shrinks", 14, RED, weight=700)


BOND_ORD = [("C–C", 1, 154, 347), ("C=C", 2, 134, 611), ("C≡C", 3, 120, 837)]


def _bondorder(g: Svg, s: dict):
    """Bond order vs bond length and bond enthalpy (carbon–carbon, NCERT): higher order → shorter and stronger."""
    for i, (b, o, L, H) in enumerate(BOND_ORD):
        x = 110 + i * 130
        g.add(f'<rect x="{x - 40}" y="{240 - H * 0.2:.1f}" width="36" height="{H * 0.2:.1f}" fill="{RED}" fill-opacity="0.8"/>')
        g.add(f'<rect x="{x + 4}" y="{240 - L * 0.8:.1f}" width="36" height="{L * 0.8:.1f}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x - 22, 232 - H * 0.2, f"{H}", 11, RED, weight=700), g.text(x + 22, 232 - L * 0.8, f"{L}", 11, BLUE, weight=700)
        g.text(x, 262, f"{b} (order {o})", 13, INK, weight=700)
    g.text(240, 30, "red: bond enthalpy (kJ/mol), blue: bond length (pm)", 13, INK, weight=700)
    g.text(240, 290, "higher bond order → shorter, stronger bond", 13, RED, weight=700)


def _hladder(g: Svg, s: dict):
    """One-step enthalpy level diagram for a named enthalpy (combustion, atomization, solution, neutralization, ionization, fusion,
    formation …): reactant and product levels placed by the sign of ΔH; the arrow and value by code."""
    kind, R, P, dH = s.get("kind", "combustion"), s.get("reactants", "CH₄(g) + 2O₂(g)"), s.get("products", "CO₂(g) + 2H₂O(l)"), float(s.get("dH", -890))
    yr, yp = (100, 230) if dH < 0 else (230, 100)
    g.line(80, yr, 220, yr, INK, 3), g.text(150, yr - 12 if dH < 0 else yr + 22, R, 13, INK, weight=700)
    g.line(260, yp, 400, yp, INK, 3), g.text(330, yp + 22 if dH < 0 else yp - 12, P, 13, INK, weight=700)
    g.arrow(240, yr, 240, yp, RED if dH < 0 else BLUE, 2.6)
    g.text(250, (yr + yp) / 2, f"Δ{({'combustion': 'c', 'atomization': 'a', 'atomisation': 'a', 'solution': 'sol', 'neutralization': 'neut', 'ionization': 'i', 'fusion': 'fus', 'vaporization': 'vap', 'formation': 'f', 'sublimation': 'sub'}).get(kind, 'r')}H° = {fmt(dH)} kJ/mol",
           12, RED if dH < 0 else BLUE, "start", weight=700)
    g.text(240, 40, f"enthalpy of {kind}: {'exothermic (energy released)' if dH < 0 else 'endothermic (energy absorbed)'}", 13, INK, weight=700)
    g.text(240, 290, "enthalpy H ↑ (higher level = more enthalpy)", 11, SOFT)


def _stotal(g: Svg, s: dict):
    """Second law: ΔS_total = ΔS_sys + ΔS_surr with ΔS_surr = −ΔH/T (J/K mol); spontaneous when ΔS_total > 0 (bars by code)."""
    dH, dS, T = float(s.get("dH", -92.4)), float(s.get("dS", -198.3)), float(s.get("T", 298))
    surr = -dH * 1000 / T
    tot = dS + surr
    vals = [("ΔS_sys", dS, BLUE), ("ΔS_surr = −ΔH/T", surr, ORANGE), ("ΔS_total", tot, GREEN if tot > 0 else RED)]
    top = max(abs(v) for _, v, _ in vals) or 1
    for i, (lab, v, c) in enumerate(vals):
        x = 110 + i * 130
        hgt = 90 * abs(v) / top
        y = 160 - hgt if v > 0 else 160
        g.add(f'<rect x="{x - 30}" y="{y:.1f}" width="60" height="{max(2, hgt):.1f}" fill="{c}" fill-opacity="0.8"/>')
        g.text(x, (y - 8) if v > 0 else (y + hgt + 16), f"{fmt(v)}", 12, c, weight=700)
        g.text(x, 282, lab, 11, INK, weight=700)
    g.line(60, 160, 430, 160, INK, 1.4)
    g.text(240, 30, f"ΔH = {fmt(dH)} kJ/mol, T = {fmt(T)} K", 13, INK, weight=700)
    g.text(240, 306, "ΔS_total > 0 → spontaneous" if tot > 0 else "ΔS_total < 0 → not spontaneous", 12, GREEN if tot > 0 else RED, weight=700)
    _m(g).update({"S_total": tot})


def _gquad(g: Svg, s: dict):
    """Signs of ΔH and ΔS → spontaneity (ΔG = ΔH − TΔS): the four NCERT cases; the card's case is outlined."""
    hi = s.get("case")  # e.g. "-+" for ΔH < 0, ΔS > 0
    cases = [("-+", "ΔH < 0, ΔS > 0", "spontaneous at all T", GREEN), ("--", "ΔH < 0, ΔS < 0", "spontaneous at low T", BLUE),
             ("++", "ΔH > 0, ΔS > 0", "spontaneous at high T", ORANGE), ("+-", "ΔH > 0, ΔS < 0", "never spontaneous", RED)]
    for k, (code, a, b, c) in enumerate(cases):
        x, y = 50 + (k % 2) * 200, 60 + (k // 2) * 110
        g.add(f'<rect x="{x}" y="{y}" width="180" height="90" rx="8" fill="{c}" fill-opacity="0.15" stroke="{c}" stroke-width="{4 if code == hi else 1.4}"/>')
        g.text(x + 90, y + 36, a, 13, INK, weight=700), g.text(x + 90, y + 62, b, 12, c, weight=700)
    g.text(240, 300, "ΔG = ΔH − TΔS < 0 → spontaneous", 13, INK, weight=700)


NEW = {"hladder": _hladder, "stotal": _stotal, "gquad": _gquad, "radii": _radii, "hbond": _hbond, "fajans": _fajans, "vseprrep": _vseprrep, "bondorder": _bondorder, "lewis": _lewis, "overlap": _overlap, "blackbody": _blackbody, "sigmapi": _sigmapi, "dgk": _dgk, "pshift": _pshift, "catalyst": _catalyst, "conjugate": _conjugate, "weakacid": _weakacid, "kw": _kw, "qsp": _qsp, "hydrolysis": _hydrolysis, "statefn": _statefn, "firstlaw": _firstlaw, "dhdu": _dhdu, "heatcurve": _heatcurve, "bondenth": _bondenth, "entropy": _entropy, "isoelectronic": _isoelectronic, "oxides": _oxides, "mendeleev": _mendeleev, "lewisdot": _lewisdot, "mooverlap": _mooverlap, "quantum": _quantum, "wavepacket": _wavepacket, "radial": _radial, "ptrend": _trend, "bornhaber": _bornhaber, "lechat": _lechat,
       "kenu": _kenu, "buffer": _buffer, "ksp": _ksp, "kossel": _kossel, "dipole": _dipole, "kpkc": _kpkc}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
