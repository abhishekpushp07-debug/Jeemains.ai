"""Chemistry kit 4 (batch 2: Redox, Organic basics, Hydrocarbons, Solutions, Electrochemistry). Every value, count and curve is
computed by code from the spec or from NCERT tabulated data below."""
import math
import re

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUPR = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻₀₁₂₃₄₅₆₇₈₉−", "0123456789+-0123456789-")
G1, G2 = {"H", "Li", "Na", "K", "Rb", "Cs"}, {"Be", "Mg", "Ca", "Sr", "Ba"}


def oxidation_numbers(formula: str, charge_given=None) -> tuple[dict, int, str]:
    """{element: oxidation number} by the NCERT rules (F −1; O −2, −1 in peroxides, +2 in OF₂; H +1, −1 with metals; group 1 +1,
    group 2 +2; halogens −1 unless bonded to O/F); the one remaining element is solved from the overall charge."""
    raw = formula.replace(" ", "")
    m = re.search(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]*)([⁺⁻])$", raw)
    charge = 0
    if m:
        charge = (int(m.group(1).translate(SUPR)) if m.group(1) else 1) * (1 if m.group(2) == "⁺" else -1)
        raw = raw[:m.start()]
    elif raw[-1:] in "+-":
        charge, raw = (1 if raw[-1] == "+" else -1), raw[:-1]
    f = raw.translate(SUPR)
    if charge_given is not None:
        charge = int(charge_given)
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", f)
    cnt: dict = {}
    for e, n in parts:
        cnt[e] = cnt.get(e, 0) + (int(n) if n else 1)
    on: dict = {}
    els = list(cnt)
    if len(els) == 1:  # an element (O.N. 0) or a monatomic / homonuclear ion (charge shared equally)
        return {els[0]: charge / cnt[els[0]]}, charge, els[0]
    metal = any(e in G1 - {"H"} or e in G2 for e in els)
    for e in els:
        if e == "F":
            on[e] = -1
        elif e == "O" and formula.replace(" ", "") in ("KO2", "KO₂", "RbO2", "RbO₂", "CsO2", "CsO₂"):
            on[e] = -0.5  # superoxide
        elif e == "O":
            on[e] = 2 if "F" in cnt else (-1 if formula.replace(" ", "") in ("H2O2", "H₂O₂", "Na2O2", "Na₂O₂", "BaO2", "BaO₂") else -2)
        elif e == "H":
            on[e] = -1 if metal and len(els) == 2 else 1
        elif e in G1:
            on[e] = 1
        elif e in G2:
            on[e] = 2
        elif e in ("Cl", "Br", "I") and not ({"O", "F"} & set(cnt)):
            on[e] = -1
    unknown = [e for e in els if e not in on]
    x = unknown[0] if unknown else next((e for e in els if e not in ("H", "F") and e not in G1 | G2), els[-1])
    if unknown:
        on[x] = (charge - sum(on[e] * cnt[e] for e in on)) / cnt[x]
    return on, charge, x


def _frac(v: float) -> str:
    from fractions import Fraction
    fr = Fraction(v).limit_denominator(8)
    return f"{'+' if fr > 0 else ''}{fr.numerator}" + (f"/{fr.denominator}" if fr.denominator != 1 else "")


def _oxnum(g: Svg, s: dict):
    """Oxidation numbers of every element in the card's formula / ion by the NCERT rules; the arithmetic shown."""
    fm = s.get("formula", "K2Cr2O7")
    on, q, x = oxidation_numbers(fm, s.get("charge"))
    f = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]$|[+-]$", "", fm.replace(" ", "")).translate(SUPR)
    cnt: dict = {}
    for e, n in re.findall(r"([A-Z][a-z]?)(\d*)", f):
        cnt[e] = cnt.get(e, 0) + (int(n) if n else 1)
    disp = re.sub(r"(\d+)", lambda mm: mm.group(1).translate(SUB), f)
    g.text(240, 60, disp + (f" (charge {q:+d})" if q else ""), 22, INK, weight=700)
    for i, (e, v) in enumerate(on.items()):
        x0 = 240 + (i - (len(on) - 1) / 2) * 110
        g.text(x0, 120, e, 16, BLUE if e == x else INK, weight=700)
        g.text(x0, 146, _frac(v), 15, RED if e == x else SOFT, weight=700)
    terms = " + ".join(f"{cnt[e]}({'x' if e == x else f'{on[e]:+g}'})" for e in on)
    g.text(240, 210, f"{terms} = {q}", 13, INK, weight=700)
    g.text(240, 290, f"oxidation number of {x} = {_frac(on[x])}", 15, RED, weight=700)
    _m(g).update({"on": on})


E0 = [("Li⁺/Li", -3.05), ("K⁺/K", -2.93), ("Ca²⁺/Ca", -2.87), ("Na⁺/Na", -2.71), ("Mg²⁺/Mg", -2.37), ("Al³⁺/Al", -1.66), ("Zn²⁺/Zn", -0.76),
      ("Fe²⁺/Fe", -0.44), ("Ni²⁺/Ni", -0.25), ("Sn²⁺/Sn", -0.14), ("Pb²⁺/Pb", -0.13), ("H⁺/H₂", 0.0), ("Cu²⁺/Cu", 0.34), ("I₂/I⁻", 0.54),
      ("Ag⁺/Ag", 0.80), ("Br₂/Br⁻", 1.09), ("Cl₂/Cl⁻", 1.36), ("Au³⁺/Au", 1.40), ("F₂/F⁻", 2.87)]


def _eseries(g: Svg, s: dict):
    """Electrochemical series (NCERT E° at 298 K, V): the card's two couples marked; the higher E° is reduced (cathode),
    E°cell = E°cathode − E°anode by code."""
    pick = [c for c in (s.get("couples") or ["Zn²⁺/Zn", "Cu²⁺/Cu"]) if c in dict(E0)][:2]
    Y = lambda e: 270 - (e + 3.2) / 6.2 * 240
    g.arrow(120, 280, 120, 26, INK, 1.6), g.text(128, 30, "E° (V)", 11, SOFT, "start")
    for i, (c, e) in enumerate(E0):
        sel = c in pick
        g.line(112, Y(e), 128, Y(e), RED if sel else SOFT, 2.4 if sel else 1)
        if sel or i % 3 == 0:
            g.text(104, Y(e) + 4, f"{c} {e:+.2f}", 10 if not sel else 12, RED if sel else SOFT, "end", weight=700 if sel else 500)
    g.text(330, 60, "stronger oxidising agents ↑", 11, SOFT), g.text(330, 270, "stronger reducing agents ↓", 11, SOFT)
    if len(pick) == 2:
        d = dict(E0)
        an, ca = sorted(pick, key=lambda c: d[c])
        g.text(330, 130, f"cathode (reduced): {ca}", 12, RED, weight=700), g.text(330, 156, f"anode (oxidised): {an}", 12, BLUE, weight=700)
        g.text(330, 200, f"E°cell = {d[ca]:+.2f} − ({d[an]:+.2f}) = {d[ca] - d[an]:.2f} V", 13, INK, weight=700)
        _m(g).update({"E_cell": d[ca] - d[an]})


def _halfrxn(g: Svg, s: dict):
    """Redox as two half-reactions: electrons lost in oxidation = electrons gained in reduction (LCM balancing by code)."""
    ox, red = s.get("ox") or ["Zn", "Zn²⁺", 2], s.get("red") or ["Cu²⁺", "Cu", 2]
    a, b = int(ox[2]), int(red[2])
    l = a * b // math.gcd(a, b)
    p, q = l // a, l // b
    k = lambda n: f"{n} " if n > 1 else ""
    g.text(240, 70, f"oxidation: {k(p)}{ox[0]} → {k(p)}{ox[1]} + {l} e⁻", 15, BLUE, weight=700)
    g.text(240, 130, f"reduction: {k(q)}{red[0]} + {l} e⁻ → {k(q)}{red[1]}", 15, RED, weight=700)
    g.line(60, 160, 420, 160, SOFT, 1.2)
    g.text(240, 200, f"{k(p)}{ox[0]} + {k(q)}{red[0]} → {k(p)}{ox[1]} + {k(q)}{red[1]}", 16, INK, weight=700)
    g.text(240, 290, f"electrons lost ({l}) = electrons gained ({l}); {ox[0]} is the reducing agent", 12, INK, weight=700)
    _m(g).update({"electrons": l})


def _inductive(g: Svg, s: dict):
    """Inductive effect along a carbon chain: −I (Cl, NO₂ …) pulls σ electrons toward the group, charge δ+ fades with distance;
    +I (alkyl) pushes electrons away."""
    X, eff = s.get("group", "Cl"), s.get("effect", "-I")
    xs = [80, 170, 260, 350]
    labels = ["C₃", "C₂", "C₁", X]
    for i, (x, t) in enumerate(zip(xs, labels)):
        g.text(x, 156, t, 16, RED if i == 3 else INK, weight=700)
        if i < 3:
            (g.arrow(x + 22, 150, xs[i + 1] - 22, 150, ORANGE, 2.4) if eff == "-I" else g.arrow(xs[i + 1] - 22, 150, x + 22, 150, ORANGE, 2.4))
    if eff == "-I":
        for x, t in zip(xs, ("δδδ+", "δδ+", "δ+", "δ−")):
            g.text(x, 120, t, 12, BLUE if "+" in t else RED, weight=700)
        g.text(240, 60, f"−I effect of {X}: σ electrons pulled toward {X}", 14, INK, weight=700)
    else:
        g.text(240, 60, f"+I effect of {X}: electrons pushed into the chain", 14, INK, weight=700)
    g.text(240, 290, "the effect weakens rapidly along the chain (negligible beyond 3 bonds)", 12, SOFT)


def _cstab(g: Svg, s: dict):
    """Stability of carbocations / free radicals 3° > 2° > 1° > methyl (carbanions the reverse): α-H count for hyperconjugation by code."""
    kind = s.get("kind", "carbocation")
    rows = [("CH₃⁺", 0), ("1° (CH₃CH₂⁺)", 3), ("2° ((CH₃)₂CH⁺)", 6), ("3° ((CH₃)₃C⁺)", 9)]
    if kind == "radical":
        rows = [(n.replace("⁺", "•"), h) for n, h in rows]
    if kind == "carbanion":
        rows = [(n.replace("⁺", "⁻"), h) for n, h in rows][::-1]
    for i, (n, h) in enumerate(rows):
        x = 80 + i * 108
        hgt = 40 + i * 45
        g.add(f'<rect x="{x - 32}" y="{240 - hgt}" width="64" height="{hgt}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x, 262, n, 10, INK, weight=700)
        if kind != "carbanion":
            g.text(x, 232 - hgt, f"{h} α-H", 11, RED, weight=700)
    g.text(240, 40, f"{kind} stability increases →", 14, INK, weight=700)
    g.text(240, 290, "more α-H: more hyperconjugation and +I → more stable" if kind != "carbanion" else "carbanions: alkyl +I destabilises → methyl most stable", 12, RED, weight=700)


def _cleave(g: Svg, s: dict):
    """Bond cleavage: homolytic (each atom keeps one electron → free radicals, fish-hook arrows) vs heterolytic (one atom takes both →
    ions, full arrow)."""
    A, B = s.get("A", "C"), s.get("B", "Cl")
    for k, y in enumerate((100, 220)):
        g.text(80, y + 6, f"{A} – {B}", 18, INK, weight=700)
        g.arrow(150, y, 200, y, INK, 2)
        if k == 0:
            g.text(300, y + 6, f"{A}•  +  •{B}", 18, BLUE, weight=700), g.text(240, y - 34, "homolytic: free radicals (fish-hook arrows, 1 e⁻ each)", 12, BLUE, weight=700)
        else:
            g.text(300, y + 6, f"{A}⁺  +  :{B}⁻", 18, RED, weight=700), g.text(240, y - 34, "heterolytic: ions (full arrow, both e⁻ to the more electronegative atom)", 12, RED, weight=700)
    g.text(240, 300, "homolysis: heat / light, non-polar media; heterolysis: polar solvents", 11, SOFT)


def _newman(g: Svg, s: dict):
    """Ethane conformations: Newman projection at dihedral φ and the torsional energy E = (Eb/2)(1 + cos 3φ), Eb = 12.5 kJ/mol."""
    phi = float(s.get("phi", 60)) % 360
    Eb = float(s.get("Eb", 12.5))
    cx, cy = 110, 150
    g.circle(cx, cy, 40, "none", INK, 2)
    for a in (90, 210, 330):
        r = math.radians(a)
        g.line(cx, cy, cx + 70 * math.cos(r), cy - 70 * math.sin(r), INK, 2), g.text(cx + 82 * math.cos(r), cy - 82 * math.sin(r) + 4, "H", 11, INK)
    for a in (90, 210, 330):
        r = math.radians(a + phi)
        g.line(cx + 40 * math.cos(r), cy - 40 * math.sin(r), cx + 70 * math.cos(r), cy - 70 * math.sin(r), BLUE, 2)
        g.text(cx + 82 * math.cos(r), cy - 82 * math.sin(r) + 4, "H", 11, BLUE)
    X, Y = _axes(g, 250, 70, 200, 150, (0, 360), (0, Eb * 1.25), "φ (°)", "E (kJ/mol)")
    g.poly([(X(p), Y(Eb / 2 * (1 + math.cos(math.radians(3 * p))))) for p in range(0, 361, 5)], close=False, c=RED, sw=2)
    E = Eb / 2 * (1 + math.cos(math.radians(3 * phi)))
    g.circle(X(phi), Y(E), 5, BLUE, BLUE)
    name = "eclipsed" if abs(E - Eb) < 0.05 * Eb else "staggered" if E < 0.05 * Eb else "skew"
    g.text(240, 300, f"φ = {phi:g}°: {name}, torsional energy {E:.1f} kJ/mol (barrier {Eb:g})", 12, INK, weight=700)
    _m(g).update({"E": E, "conformation": name})


ALK = [("CH₄", -162), ("C₂H₆", -89), ("C₃H₈", -42), ("C₄H₁₀", -0.5), ("C₅H₁₂", 36), ("C₆H₁₄", 69), ("C₇H₁₆", 98), ("C₈H₁₈", 126)]
PENT = [("n-pentane", 36), ("isopentane", 28), ("neopentane", 9.5)]


def _alkanebp(g: Svg, s: dict):
    """Boiling points (°C, NCERT): n-alkanes rise with chain length; branched isomers of pentane boil lower (less surface contact)."""
    rows = PENT if s.get("kind") == "branching" else ALK
    lo, hi = min(v for _, v in rows) - 20, max(v for _, v in rows) + 25
    X, Y = _axes(g, 60, 40, 380, 210, (0, len(rows)), (min(lo, 0), hi), "", "b.p. (°C)")
    for i, (n, v) in enumerate(rows):
        x = X(i + 0.5)
        y1, y2 = sorted((Y(0), Y(v)))
        g.add(f'<rect x="{x - 14}" y="{y1:.1f}" width="28" height="{max(2, y2 - y1):.1f}" fill="{BLUE}" fill-opacity="0.8"/>')
        g.text(x, (y1 - 6) if v >= 0 else (y2 - 6), f"{v:g}", 10, INK if v >= 0 else "#FFFFFF", weight=700)
        g.text(x, 268, n, 10, INK, weight=700)
    g.line(60, Y(0), 440, Y(0), INK, 1)
    g.text(240, 300, "branching lowers b.p. (smaller surface area)" if rows is PENT else "b.p. rises with molar mass (stronger van der Waals forces)", 12, RED, weight=700)


def _raoult(g: Svg, s: dict):
    """Raoult's law for liquids A + B: p = p°A xA + p°B xB (ideal, straight lines) or a positive / negative deviation (γ = e^(±A x²))."""
    pa, pb, dev = float(s.get("pA0", 100)), float(s.get("pB0", 40)), s.get("deviation", "ideal")
    A = {"positive": 0.9, "negative": -0.9}.get(dev, 0.0)
    xs = [i / 100 for i in range(101)]
    PA = [pa * x * math.exp(A * (1 - x) ** 2) for x in xs]
    PB = [pb * (1 - x) * math.exp(A * x ** 2) for x in xs]
    top = max(a + b for a, b in zip(PA, PB)) * 1.1
    X, Y = _axes(g, 60, 40, 360, 210, (0, 1), (0, top), "x_A", "p")
    for arr, c, lab in ((PA, BLUE, "p_A"), (PB, GREEN, "p_B"), ([a + b for a, b in zip(PA, PB)], RED, "p_total")):
        g.poly([(X(x), Y(p)) for x, p in zip(xs, arr)], close=False, c=c, sw=2.2)
        j, dy = {"p_B": (15, -10), "p_A": (88, 18), "p_total": (50, -12)}[lab]
        g.text(X(xs[j]), Y(arr[j]) + dy, lab, 11, c, weight=700)
    if A:
        g.poly([(X(x), Y(pb + (pa - pb) * x)) for x in (0, 1)], close=False, c=SOFT, sw=1.2)
    g.text(240, 300, {"ideal": "ideal solution: p_total linear in x_A (Raoult)", "positive": "positive deviation: p above Raoult (A–B weaker than A–A, B–B)",
                      "negative": "negative deviation: p below Raoult (A–B stronger)"}.get(dev, dev), 12, INK, weight=700)


def _henry(g: Svg, s: dict):
    """Henry's law p = K_H x: the mole fraction of a dissolved gas rises linearly with its partial pressure; larger K_H → less soluble."""
    ks = [float(k) for k in (s.get("KH") if isinstance(s.get("KH"), list) else [s.get("KH", 1.0)])][:3]
    X, Y = _axes(g, 60, 40, 360, 210, (0, 1), (0, max(ks) * 1.1), "x (gas in solution, ×10⁻³)", "p (kbar)")
    for k, c in zip(ks, (BLUE, RED, GREEN)):
        g.line(X(0), Y(0), X(1), Y(k), c, 2.4), g.text(X(1) + 4, Y(k) + 4, f"K_H = {fmt(k)}", 11, c, "start", weight=700)
    g.text(240, 300, "p = K_H · x: higher pressure → more gas dissolves", 13, INK, weight=700)


def _osmosis(g: Svg, s: dict):
    """Osmosis through a semipermeable membrane: solvent flows into the solution; osmotic pressure π = CRT (R = 0.0831 L bar mol⁻¹ K⁻¹)."""
    C, T = float(s.get("C", 0.1)), float(s.get("T", 298))
    pi = C * 0.0831 * T
    g.add('<path d="M 120 80 L 120 240 Q 120 270 150 270 L 330 270 Q 360 270 360 240 L 360 80" fill="none" stroke="#1F2937" stroke-width="2.4"/>')
    g.line(240, 150, 240, 270, ORANGE, 3, dash=True), g.text(240, 140, "semipermeable membrane", 11, ORANGE)
    g.add(f'<rect x="122" y="190" width="116" height="78" fill="{BLUE}" fill-opacity="0.18"/>')
    g.add(f'<rect x="242" y="160" width="116" height="108" fill="{RED}" fill-opacity="0.18"/>')
    g.text(180, 230, "solvent", 12, BLUE, weight=700), g.text(300, 220, "solution", 12, RED, weight=700)
    g.arrow(200, 250, 280, 250, BLUE, 2.4)
    g.text(240, 40, "solvent moves into the solution; the level difference = osmotic pressure", 12, INK, weight=700)
    g.text(240, 300, f"π = CRT = {fmt(C)} × 0.0831 × {fmt(T)} = {pi:.3g} bar", 13, RED, weight=700)
    _m(g).update({"pi": pi})


def _molarcond(g: Svg, s: dict):
    """Molar conductivity vs √c: strong electrolyte (KCl) falls linearly, Λm = Λ°m − A√c; weak (CH₃COOH) falls steeply as α = √(Ka/c)."""
    Ls, As, Lw, Ka = 149.9, 94.0, 390.5, 1.8e-5
    cs = [((i + 1) / 100) ** 2 * 0.25 for i in range(100)]
    X, Y = _axes(g, 60, 40, 360, 210, (0, 0.5), (0, 400), "√c (mol/L)^½", "Λm (S cm² mol⁻¹)")
    g.poly([(X(math.sqrt(c)), Y(Ls - As * math.sqrt(c))) for c in cs], close=False, c=BLUE, sw=2.2)
    g.poly([(X(math.sqrt(c)), Y(Lw * min(1, math.sqrt(Ka / c)))) for c in cs if c > 2e-4], close=False, c=RED, sw=2.2)
    g.circle(X(0), Y(Ls), 4, BLUE, BLUE), g.text(X(0.25), Y(Ls - As * 0.25) - 12, "KCl (strong): Λ°m by extrapolation", 11, BLUE, "start", weight=700)
    g.text(X(0.2), Y(60), "CH₃COOH (weak): Λ°m from Kohlrausch's law", 11, RED, "start", weight=700)
    g.text(240, 300, "Λm rises on dilution for both; steeply for a weak electrolyte (α increases)", 12, INK, weight=700)


def _nernst(g: Svg, s: dict):
    """Nernst equation at 298 K: E = E° − (0.059/n) log Q, a straight line vs log Q; the card's Q marked."""
    E0v, n, Q = float(s.get("E0", 1.10)), int(s.get("n", 2)), float(s.get("Q", 0.01))
    lq = math.log10(Q)
    span = max(4, abs(lq) + 1)
    f = lambda x: E0v - 0.059 / n * x
    X, Y = _axes(g, 60, 40, 360, 210, (-span, span), (f(span) - 0.05, f(-span) + 0.05), "log Q", "E (V)")
    g.line(X(-span), Y(f(-span)), X(span), Y(f(span)), BLUE, 2.2)
    g.circle(X(lq), Y(f(lq)), 6, RED, RED)
    g.line(X(0), 40, X(0), 250, SOFT, 1, dash=True)
    g.text(240, 300, f"E = {E0v:g} − (0.059/{n}) log({sci(Q)}) = {f(lq):.3f} V", 13, RED, weight=700)
    _m(g).update({"E": f(lq)})


def _key(sp: str):
    on, _, x = oxidation_numbers(sp)
    return x, on[x]


def _onchange(g: Svg, s: dict):
    """A reaction with the oxidation number of each species' key element written above it (NCERT rules by code); elements whose O.N.
    rises are oxidised, falls are reduced; one element doing both = disproportionation; no change = not a redox reaction."""
    R, P = s.get("reactants") or ["Zn", "Cu²⁺"], s.get("products") or ["Zn²⁺", "Cu"]
    sp = [(t, "R") for t in R] + [(t, "P") for t in P]
    n = len(sp)
    xs = [50 + k * (380 / max(1, n - 1)) for k in range(n)] if n > 1 else [240]
    info = {}
    for (t, side), x in zip(sp, xs):
        el, v = _key(t)
        info.setdefault(el, {"R": [], "P": []})[side].append(v)
        disp = re.sub(r"(\d+)", lambda mm: mm.group(1).translate(SUB), re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]$", "", t)) + (re.search(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]$", t).group(0) if re.search(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]$", t) else "")
        g.text(x, 150, disp, 15, INK, weight=700), g.text(x, 118, _frac(v) if v else "0", 12, BLUE, weight=700)
    g.text((xs[len(R) - 1] + xs[len(R)]) / 2 if len(R) < n else 240, 150, "→", 18, INK, weight=700)
    lines, kinds = [], set()
    for el, d in info.items():
        if not d["R"] or not d["P"]:
            continue
        r0 = d["R"][0]
        ups = [p for p in d["P"] if p > r0 + 1e-9]
        dns = [p for p in d["P"] if p < r0 - 1e-9]
        if ups and dns:
            kinds.add("disp")
            lines.append(f"{el}: {_frac(r0)} → {_frac(ups[0])} and {_frac(dns[0])} (disproportionation)")
        elif ups:
            kinds.add("ox")
            lines.append(f"{el}: {_frac(r0)} → {_frac(ups[0])}, O.N. rises: oxidised (reducing agent)")
        elif dns:
            kinds.add("red")
            lines.append(f"{el}: {_frac(r0)} → {_frac(dns[0])}, O.N. falls: reduced (oxidising agent)")
    for k, ln in enumerate(lines[:3]):
        g.text(240, 200 + k * 24, ln, 12, RED if "oxidised" in ln else BLUE if "reduced" in ln else ORANGE, weight=700)
    verdict = "disproportionation (redox)" if "disp" in kinds else "redox reaction" if kinds else "no oxidation number changes: not a redox reaction"
    g.text(240, 60, "oxidation numbers above each species", 12, SOFT)
    g.text(240, 296, verdict, 14, INK, weight=700)
    _m(g).update({"redox": bool(kinds), "kinds": sorted(kinds)})


NEW = {"onchange": _onchange, "oxnum": _oxnum, "eseries": _eseries, "halfrxn": _halfrxn, "inductive": _inductive, "cstab": _cstab, "cleave": _cleave,
       "newman": _newman, "alkanebp": _alkanebp, "raoult": _raoult, "henry": _henry, "osmosis": _osmosis, "molarcond": _molarcond,
       "nernst": _nernst}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
