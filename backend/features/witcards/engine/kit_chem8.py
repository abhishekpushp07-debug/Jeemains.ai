"""Chemistry kit 8 (root, 17 Dec: blocked Class XII descriptive chapters). Coordination compounds (Werner entity + AgNO₃ test, IUPAC
name built by code, VBT geometry + hybrid boxes, cis/trans, fac/mer, optical, structural isomer pairs, spectrochemical series, stepwise
/ overall stability, synergic bonding), d- and f-block (3d trend charts from NCERT data, configurations incl. Cr / Cu, oxidising
agents by medium, chromate / dichromate, Ln vs An oxidation states) and haloalkanes (curly-arrow SN1 / SN2 (Walden) / E1 / E2,
ordered property bars, aryl-halide resonance). Every number is computed or taken from the NCERT tables below."""
import math
import re

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
SUBS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUPS = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
sub = lambda t: re.sub(r"(?<=[A-Za-z)\]])(\d+)", lambda m: m.group(1).translate(SUBS), str(t))  # noqa: E731
ROMAN = {0: "0", 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII"}

# ligand: (name in a complex, charge, denticity, needs bis/tris prefixes)
LIG = {"NH3": ("ammine", 0, 1, False), "H2O": ("aqua", 0, 1, False), "CO": ("carbonyl", 0, 1, False), "NO": ("nitrosyl", 0, 1, False),
       "Cl": ("chlorido", -1, 1, False), "Br": ("bromido", -1, 1, False), "F": ("fluorido", -1, 1, False), "I": ("iodido", -1, 1, False),
       "CN": ("cyanido", -1, 1, False), "OH": ("hydroxido", -1, 1, False), "NO2": ("nitrito-N", -1, 1, False), "ONO": ("nitrito-O", -1, 1, False),
       "SCN": ("thiocyanato-S", -1, 1, False), "NCS": ("thiocyanato-N", -1, 1, False), "C2O4": ("oxalato", -2, 2, True),
       "en": ("ethane-1,2-diamine", 0, 2, True), "EDTA": ("ethylenediaminetetraacetato", -4, 6, True), "py": ("pyridine", 0, 1, False),
       "PPh3": ("triphenylphosphine", 0, 1, True)}
METAL = {"Co": ("cobalt", "cobaltate"), "Fe": ("iron", "ferrate"), "Cu": ("copper", "cuprate"), "Ag": ("silver", "argentate"), "Au": ("gold", "aurate"),
         "Pt": ("platinum", "platinate"), "Ni": ("nickel", "nickelate"), "Cr": ("chromium", "chromate"), "Mn": ("manganese", "manganate"),
         "Zn": ("zinc", "zincate"), "Al": ("aluminium", "aluminate"), "Rh": ("rhodium", "rhodate"), "Pd": ("palladium", "palladate"), "Ti": ("titanium", "titanate")}
SIMPLE, CPLX = ["", "", "di", "tri", "tetra", "penta", "hexa"], ["", "", "bis", "tris", "tetrakis"]
COUNTER = {"Cl": -1, "Br": -1, "NO3": -1, "SO4": -2, "K": 1, "Na": 1, "NH4": 1}


def _ligs(s: dict) -> list[tuple[str, int]]:
    return [(str(x.get("L")), int(x.get("n", 1))) for x in (s.get("ligands") or [{"L": "NH3", "n": 6}])]


def complex_charge(s: dict) -> int:
    """The entity's charge from the counter ions (outside the brackets) — or the spec's 'charge'."""
    if "charge" in s:
        return int(s["charge"])
    c = s.get("counter") or {}
    return -sum(COUNTER.get(str(k), 0) * int(v) for k, v in c.items())


def ox_state(s: dict) -> int:
    return complex_charge(s) - sum(LIG.get(L, ("", 0))[1] * n for L, n in _ligs(s))


def iupac(s: dict) -> str:
    q, m = complex_charge(s), s.get("metal", "Co")
    parts = []
    for L, n in sorted(_ligs(s), key=lambda x: LIG.get(x[0], (x[0],))[0].lstrip("(").lower()):
        name, _, _, cx = LIG.get(L, (L, 0, 1, False))
        parts.append((CPLX[n] + "(" + name + ")" if cx and n > 1 else (SIMPLE[n] if n > 1 else "") + name))
    metal = METAL.get(m, (m.lower(), m.lower() + "ate"))[1 if q < 0 else 0]
    ent = "".join(parts) + metal + f"({ROMAN.get(ox_state(s), ox_state(s))})"
    counter = s.get("counter") or {}
    if q > 0 and counter:
        an = {"Cl": "chloride", "Br": "bromide", "NO3": "nitrate", "SO4": "sulfate"}
        return f"{ent} {an.get(next(iter(counter)), next(iter(counter)))}"
    if q < 0 and counter:
        cat = {"K": "potassium", "Na": "sodium", "NH4": "ammonium"}
        return f"{cat.get(next(iter(counter)), next(iter(counter)))} {ent}"
    return ent


def formula(s: dict) -> str:
    """[M(ligands)]counter with ligands alphabetical by symbol, polyatomic ligands in parentheses."""
    lig = "".join((f"({sub(L)})" if len(re.findall(r"[A-Z]", L)) > 1 or L.islower() else sub(L)) + (str(n).translate(SUBS) if n > 1 else "")
                  for L, n in sorted(_ligs(s), key=lambda x: x[0].lower()))
    q = complex_charge(s)
    ent = f"[{s.get('metal', 'Co')}{lig}]"
    c = s.get("counter") or {}
    cs = "".join((f"({sub(k)})" if len(k) > 2 and k not in ("Cl", "Br") else sub(k)) + (str(v).translate(SUBS) if int(v) > 1 else "") for k, v in c.items())
    if not c and q:
        ent += (str(abs(q)) if abs(q) > 1 else "").translate(SUPS) + ("+" if q > 0 else "-").translate(SUPS)
    return (cs + ent) if q < 0 else (ent + cs)


def _werner(g: Svg, s: dict):
    """Werner: the coordination entity in brackets (secondary valence = CN, non-ionisable), the counter ions outside (primary valence,
    ionisable). AgNO₃ precipitates only the chloride outside: mol AgCl per mol computed; ions in solution counted."""
    counter = s.get("counter") or {"Cl": 3}
    cn = sum(LIG.get(L, ("", 0, 1))[2] * n for L, n in _ligs(s))
    agcl = int(counter.get("Cl", 0))
    ions = 1 + sum(int(v) for v in counter.values())
    g.text(240, 40, formula(s), 24, INK, weight=700)
    g.add('<rect x="96" y="64" width="190" height="120" rx="14" fill="none" stroke="#2563EB" stroke-width="2.4"/>')
    g.text(191, 92, "coordination entity", 12, BLUE, weight=700)
    g.text(191, 120, f"CN = {cn} (secondary valence)", 12, INK)
    g.text(191, 146, f"oxidation state {ox_state({**s, 'counter': counter}):+d}", 12, INK)
    g.text(191, 170, "non-ionisable", 11, SOFT)
    g.add('<rect x="306" y="64" width="110" height="120" rx="14" fill="none" stroke="#DC2626" stroke-width="2.4" stroke-dasharray="6 4"/>')
    g.text(361, 100, "counter ions", 12, RED, weight=700)
    g.text(361, 128, ", ".join(f"{v} {sub(k)}" for k, v in counter.items()), 12, INK)
    g.text(361, 154, "primary valence", 11, SOFT), g.text(361, 170, "ionisable", 11, SOFT)
    g.text(240, 226, f"+ AgNO₃ (excess) → {agcl} mol AgCl per mol of complex", 14, RED, weight=700)
    g.text(240, 254, f"{ions} ions per formula unit in water (conductivity)", 12, INK)
    g.text(240, 282, iupac({**s, "counter": counter}), 12, SOFT)
    _m(g).update({"cn": cn, "agcl": agcl, "ions": ions, "ox": ox_state({**s, "counter": counter})})


def _cname(g: Svg, s: dict):
    """IUPAC name built by code: ligands alphabetically (prefixes ignored), di / tri or bis / tris, anionic ligands -ido / -ato, the metal
    with -ate (Latin stems) in an anion, its oxidation state in Roman numerals from charge balance."""
    q, ox = complex_charge(s), ox_state(s)
    g.text(240, 40, formula(s), 24, INK, weight=700)
    terms = " + ".join(f"{n}×({LIG.get(L, ('', 0))[1]})" for L, n in _ligs(s))
    steps = ["ligands, alphabetical: " + ", ".join(LIG.get(L, (L,))[0] for L, _ in sorted(_ligs(s), key=lambda x: LIG.get(x[0], (x[0],))[0].lower())),
             f"charge balance: x + ({terms}) = {q:+d}  →  x = {ox:+d}",
             ("entity is an anion → metal ends in -ate: " + METAL.get(s.get("metal", "Co"), ("", "?"))[1]) if q < 0 else
             ("entity is a cation → cation named first" if q > 0 else "neutral entity: one word")]
    for k, t in enumerate(steps):
        g.text(60, 92 + 36 * k, f"{k + 1}. {t}", 12, INK, "start")
    name = iupac(s)
    g.text(240, 240, name if len(name) <= 52 else name[:52], 15, RED, weight=700)
    if len(name) > 52:
        g.text(240, 262, name[52:104], 15, RED, weight=700)
    _m(g).update({"name": name, "ox": ox})


GEO = {"octahedral": ([(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)]),
       "tetrahedral": ([(0, -1, 0), (-0.94, 0.45, 0), (0.6, 0.45, 0.6), (0.5, 0.3, -0.9)]),
       "square planar": ([(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0)]), "linear": ([(-1, 0, 0), (1, 0, 0)])}


def _bond(g: Svg, x1, y1, x2, y2, r1=19, r2=16, dash=False, sw=2.2):
    """A bond drawn between two atom circles / labels, stopping at their edges (labels never touch a line)."""
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    g.line(x1 + ux * r1, y1 + uy * r1, x2 - ux * r2, y2 - uy * r2, INK, sw, dash=dash)


def _proj(x, y, z, cx=240, cy=150, r=86):
    return cx + r * (x + 0.45 * z), cy + r * (y - 0.3 * z)


def _poly_draw(g: Svg, geo: str, labels: list, metal: str, cx=240, cy=150, r=86, colors=None):
    pts = GEO[geo]
    for k, (x, y, z) in enumerate(pts):
        px, py = _proj(x, y, z, cx, cy, r)
        _bond(g, cx, cy, px, py, 19, 16, dash=z < -0.2)
        lab = labels[k % len(labels)] if labels else "L"
        g.circle(px, py, 15, "#FFFFFF", (colors or {}).get(lab, BLUE), 2)
        g.text(px, py + 1, sub(lab), 11, (colors or {}).get(lab, BLUE), weight=700)
    g.circle(cx, cy, 18, "#FFFFFF", INK, 2.2)
    g.text(cx, cy + 1, metal, 13, INK, weight=700)


def _geometry(g: Svg, s: dict):
    """VBT: CN and the ligand field decide the hybrid: CN 2 sp (linear), CN 4 sp³ tetrahedral (weak field / d¹⁰) or dsp² square planar
    (d⁸ + strong field), CN 6 d²sp³ inner orbital (strong field, pairs) or sp³d² outer orbital (weak). Boxes filled by code."""
    geo, d, strong = s.get("geometry", "octahedral"), int(s.get("d", 6)), bool(s.get("strong_field", True))
    metal, L = s.get("metal", "Co"), s.get("ligand", "NH3")
    hyb = {"linear": "sp", "tetrahedral": "sp³", "square planar": "dsp²"}.get(geo, "d²sp³ (inner orbital)" if strong else "sp³d² (outer orbital)")
    _poly_draw(g, geo, [L], metal, 150, 140, 80)
    # 3d boxes: strong field pairs first when the hybrid needs inner d orbitals
    inner = 2 if hyb.startswith("d²") else 1 if hyb == "dsp²" else 0
    free = 5 - inner
    boxes = [0] * free
    for e in range(min(d, 2 * free)):
        if strong and inner:
            boxes[e // 2 if e < 2 * free else e % free] += 1
        else:
            boxes[e % free if e < free else e - free] += 1
    unpaired = sum(1 for b in boxes if b == 1)
    x0 = 286
    g.text(x0 + 70, 52, f"{metal} d{str(d).translate(SUPS)} · {hyb}", 12, INK, weight=700)
    for k in range(5):
        x = x0 + k * 28
        g.add(f'<rect x="{x}" y="70" width="26" height="30" fill="{"#FDE68A" if k >= free else "#FFFFFF"}" stroke="#1F2937" stroke-width="1.4"/>')
        n = boxes[k] if k < free else 0
        if n:
            g.text(x + 13, 90, "↑↓" if n == 2 else "↑", 13, RED, weight=700)
    g.text(x0 + 70, 120, "3d (yellow = used by the hybrid)", 10, SOFT)
    g.text(150, 262, f"{geo}, CN {len(GEO[geo])}", 13, INK, weight=700)
    g.text(356, 160, f"{unpaired} unpaired e⁻", 13, RED, weight=700)
    g.text(356, 184, "paramagnetic" if unpaired else "diamagnetic", 12, INK)
    g.text(356, 208, f"μ = √(n(n+2)) = {math.sqrt(unpaired * (unpaired + 2)):.2f} BM", 12, INK)
    _m(g).update({"unpaired": unpaired, "hybrid": hyb})


def _isomers(g: Svg, s: dict):
    """Stereo-isomers drawn by construction: 'cis-trans' (square planar MA₂B₂ or octahedral MA₄B₂), 'fac-mer' (MA₃B₃), 'optical'
    (non-superimposable mirror images, [M(en)₂B₂] cis or a chiral C). Structural pairs ('ionisation', 'linkage', 'hydrate',
    'coordination') are shown as the two formulas with the test that tells them apart."""
    kind, M, A, B = s.get("kind", "cis-trans"), s.get("metal", "Co"), s.get("a", "NH3"), s.get("b", "Cl")
    col = {A: BLUE, B: RED}
    if kind == "cis-trans":
        geo = s.get("geometry", "square planar")
        if geo == "square planar":
            sets = ([A, B, B, A], [A, A, B, B])  # order: left, right, top, bottom → cis: B right + top; trans: B top + bottom
        else:
            sets = ([A, B, B, A, A, A], [A, A, B, B, A, A])  # cis: B right + top (90°); trans: B top + bottom (180°)
        for j, (lab, labs) in enumerate((("cis", sets[0]), ("trans", sets[1]))):
            cx = 130 + j * 220
            pts = GEO[geo]
            for k, (x, y, z) in enumerate(pts):
                px, py = _proj(x, y, z, cx, 150, 70)
                _bond(g, cx, 150, px, py, 17, 15, dash=z < -0.2, sw=2)
                g.circle(px, py, 14, "#FFFFFF", col[labs[k]], 2), g.text(px, py + 1, sub(labs[k]), 10, col[labs[k]], weight=700)
            g.circle(cx, 150, 16, "#FFFFFF", INK, 2), g.text(cx, 151, M, 12, INK, weight=700)
            g.text(cx, 262, lab + (" (B adjacent, 90°)" if lab == "cis" else " (B opposite, 180°)"), 12, INK, weight=700)
        _m(g).update({"isomers": 2})
    elif kind == "fac-mer":
        for j, (lab, labs) in enumerate((("fac", [A, B, A, B, A, B]), ("mer", [A, A, B, B, A, B]))):
            cx = 130 + j * 220
            for k, (x, y, z) in enumerate(GEO["octahedral"]):
                px, py = _proj(x, y, z, cx, 150, 70)
                _bond(g, cx, 150, px, py, 17, 15, dash=z < -0.2, sw=2)
                g.circle(px, py, 14, "#FFFFFF", col[labs[k]], 2), g.text(px, py + 1, sub(labs[k]), 10, col[labs[k]], weight=700)
            g.circle(cx, 150, 16, "#FFFFFF", INK, 2), g.text(cx, 151, M, 12, INK, weight=700)
            g.text(cx, 262, "fac: three A on one face" if lab == "fac" else "mer: three A on a meridian", 12, INK, weight=700)
        _m(g).update({"isomers": 2})
    elif kind == "optical":
        for j in (0, 1):
            cx = 130 + j * 220
            for k, (x, y, z) in enumerate(GEO["octahedral"]):
                x = -x if j else x
                px, py = _proj(x, y, z, cx, 150, 70)
                _bond(g, cx, 150, px, py, 17, 4, dash=z < -0.2, sw=2)
            for a, b in ((0, 2), (4, 1), (5, 3)):  # three chelate rings (en) spanning cis positions
                (xa, ya, za), (xb, yb, zb) = GEO["octahedral"][a], GEO["octahedral"][b]
                xa, xb = (-xa, -xb) if j else (xa, xb)
                pa, pb = _proj(xa, ya, za, cx, 150, 70), _proj(xb, yb, zb, cx, 150, 70)
                mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
                mx, my = mx + (mx - cx) * 0.45, my + (my - 150) * 0.45
                g.path(f"M {pa[0]:.1f} {pa[1]:.1f} Q {mx:.1f} {my:.1f} {pb[0]:.1f} {pb[1]:.1f}", GREEN, 3)
            g.circle(cx, 150, 16, "#FFFFFF", INK, 2), g.text(cx, 151, M, 12, INK, weight=700)
            g.text(cx, 262, "d" if j == 0 else "l", 14, INK, weight=700)
        g.line(240, 60, 240, 240, SOFT, 1.6, dash=True), g.text(240, 52, "mirror", 11, SOFT)
        g.text(240, 290, f"[{M}(en)₃]: non-superimposable mirror images (enantiomers)", 12, RED, weight=700)
        _m(g).update({"isomers": 2, "chiral": True})
    else:
        pairs = {"ionisation": ("[Co(NH₃)₅SO₄]Br", "[Co(NH₃)₅Br]SO₄", "AgNO₃ → AgBr (pale yellow)", "BaCl₂ → BaSO₄ (white)"),
                 "linkage": ("[Co(NH₃)₅(NO₂)]Cl₂", "[Co(NH₃)₅(ONO)]Cl₂", "N-bonded nitrito-N (yellow)", "O-bonded nitrito-O (red)"),
                 "hydrate": ("[Cr(H₂O)₆]Cl₃", "[Cr(H₂O)₅Cl]Cl₂·H₂O", "violet · 3 Cl⁻ precipitate", "grey-green · 2 Cl⁻ precipitate"),
                 "coordination": ("[Co(NH₃)₆][Cr(CN)₆]", "[Cr(NH₃)₆][Co(CN)₆]", "NH₃ on Co, CN⁻ on Cr", "ligands swapped between metals")}[kind]
        for j in (0, 1):
            g.add(f'<rect x="{50 + j * 200}" y="80" width="180" height="140" rx="14" fill="none" stroke="{BLUE if j == 0 else RED}" stroke-width="2.2"/>')
            g.text(140 + j * 200, 126, pairs[j], 14, INK, weight=700), g.text(140 + j * 200, 176, pairs[2 + j], 11, BLUE if j == 0 else RED)
        g.text(240, 52, f"{kind} isomers: same formula, different ions / bonds", 13, INK, weight=700)
        _m(g).update({"isomers": 2})


SPECTRO = ["I⁻", "Br⁻", "SCN⁻", "Cl⁻", "S²⁻", "F⁻", "OH⁻", "C₂O₄²⁻", "H₂O", "NCS⁻", "edta⁴⁻", "NH₃", "en", "CN⁻", "CO"]  # NCERT 5.6


def _spectro(g: Svg, s: dict):
    """The spectrochemical series (NCERT order, Δ increases left → right); the card's ligands are highlighted and compared."""
    pick = [str(x) for x in (s.get("ligands") or ["H₂O", "CN⁻"])]
    norm = lambda t: t.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "01234567890123456789+-")).replace("-", "").lower()
    idx = {norm(x): k for k, x in enumerate(SPECTRO)}
    n = len(SPECTRO)
    for k, L in enumerate(SPECTRO):
        x = 30 + k * 28.5
        h = 40 + 9 * k
        on = norm(L) in {norm(p) for p in pick}
        g.add(f'<rect x="{x:.1f}" y="{230 - h}" width="22" height="{h}" fill="{RED if on else BLUE}" fill-opacity="{0.9 if on else 0.3}"/>')
        g.add(f'<text x="{x + 11:.1f}" y="246" font-size="10" fill="#111827" text-anchor="end" transform="rotate(-50 {x + 11:.1f} 246)">{L}</text>')
    g.arrow(40, 40, 440, 40, INK, 2.2), g.text(240, 30, "Δ (field strength) increases →", 12, INK, weight=700)
    g.text(70, 60, "weak field (high spin)", 11, SOFT, "start"), g.text(440, 60, "strong field (low spin)", 11, SOFT, "end")
    ranked = sorted(pick, key=lambda p: idx.get(norm(p), -1))
    g.text(240, 300, " < ".join(ranked) + " (Δ order)", 13, RED, weight=700)
    _m(g).update({"order": ranked, "n": n})


def _stability(g: Svg, s: dict):
    """Stepwise K₁ … Kₙ (usually falling) and the overall βₙ = K₁K₂…Kₙ: log βₙ = Σ log Kᵢ, computed."""
    logk = [float(x) for x in (s.get("logK") or [4.0, 3.3, 2.7, 2.0])]
    lb = sum(logk)
    X, Y = _axes(g, 70, 50, 300, 190, (0, len(logk) + 1.5), (0, max(lb, 1) * 1.1), "", "log K")
    for k, v in enumerate(logk):
        g.add(f'<rect x="{X(k + 0.6):.1f}" y="{Y(v):.1f}" width="{X(1.4) - X(0.6):.1f}" height="{Y(0) - Y(v):.1f}" fill="{BLUE}" fill-opacity="0.7"/>')
        g.text(X(k + 1), Y(v) - 6, f"{v:g}", 11, BLUE, weight=700), g.text(X(k + 1), Y(0) + 16, f"K{str(k + 1).translate(SUBS)}", 11, INK)
    g.add(f'<rect x="{X(len(logk) + 0.6):.1f}" y="{Y(lb):.1f}" width="{X(1.4) - X(0.6):.1f}" height="{Y(0) - Y(lb):.1f}" fill="{RED}" fill-opacity="0.75"/>')
    g.text(X(len(logk) + 1), Y(lb) - 6, f"{lb:.3g}", 11, RED, weight=700), g.text(X(len(logk) + 1), Y(0) + 16, f"β{str(len(logk)).translate(SUBS)}", 11, RED)
    g.text(240, 290, f"log β{str(len(logk)).translate(SUBS)} = Σ log Kᵢ = {lb:.3g} (β = {10 ** lb:.2e})", 12, INK, weight=700)
    _m(g).update({"logbeta": lb})


def _synergic(g: Svg, s: dict):
    """Metal carbonyl bonding: CO's lone pair → empty metal orbital (σ) and filled metal d → empty CO π* (back donation); the M–C bond
    strengthens, C≡O weakens."""
    M = s.get("metal", "Ni")
    g.circle(110, 160, 26, "#FFFFFF", INK, 2.2), g.text(110, 161, M, 15, INK, weight=700)
    g.text(250, 161, "C", 18, INK, weight=700), g.text(350, 161, "O", 18, RED, weight=700)
    g.line(262, 154, 338, 154, INK, 2), g.line(262, 160, 338, 160, INK, 2), g.line(262, 166, 338, 166, INK, 2)
    g.add('<ellipse cx="200" cy="160" rx="34" ry="16" fill="#2563EB" fill-opacity="0.25" stroke="#2563EB"/>')
    g.arrow(225, 140, 140, 140, BLUE, 2.6), g.text(182, 124, "σ: C lone pair → M", 12, BLUE, weight=700)
    g.add('<ellipse cx="150" cy="200" rx="16" ry="26" fill="#DC2626" fill-opacity="0.2" stroke="#DC2626"/>')
    g.add('<ellipse cx="250" cy="205" rx="14" ry="24" fill="#DC2626" fill-opacity="0.2" stroke="#DC2626"/>')
    g.arrow(140, 236, 240, 236, RED, 2.6), g.text(190, 258, "π back-bond: M d → CO π*", 12, RED, weight=700)
    g.text(240, 50, "synergic bonding: σ donation + π back donation", 13, INK, weight=700)
    g.text(240, 292, "M–C bond order ↑ · C–O bond order ↓ (ν(CO) falls)", 12, INK)


# NCERT XII, Unit 4 tables (Sc … Zn)
D3 = ["Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn"]
D3DATA = {"radius": ("metallic radius (pm)", [164, 147, 135, 129, 137, 126, 125, 125, 128, 137]),
          "ie1": ("first ionisation enthalpy (kJ/mol)", [631, 656, 650, 653, 717, 762, 758, 736, 745, 906]),
          "atomisation": ("enthalpy of atomisation (kJ/mol)", [326, 473, 515, 397, 281, 416, 425, 430, 339, 126]),
          "e0": ("E° M²⁺/M (V)", [None, -1.63, -1.18, -0.90, -1.18, -0.44, -0.28, -0.25, 0.34, -0.76]),
          "e0_32": ("E° M³⁺/M²⁺ (V)", [None, -0.37, -0.26, -0.41, 1.57, 0.77, 1.97, None, None, None])}
D3OX = {"Sc": [3], "Ti": [2, 3, 4], "V": [2, 3, 4, 5], "Cr": [2, 3, 4, 5, 6], "Mn": [2, 3, 4, 5, 6, 7], "Fe": [2, 3, 4, 5, 6], "Co": [2, 3, 4],
        "Ni": [2, 3, 4], "Cu": [1, 2], "Zn": [2]}


def _dtrend(g: Svg, s: dict):
    """A 3d-series trend from NCERT's tables: 'radius', 'ie1', 'atomisation', 'e0', 'e0_32' as a line, or 'oxstates' as range bars;
    the card's elements are highlighted."""
    prop, mark = s.get("property", "radius"), set(s.get("highlight") or [])
    if prop == "oxstates":
        X, Y = _axes(g, 60, 40, 380, 210, (0, 10), (0, 8), "", "oxidation state")
        for k, e in enumerate(D3):
            for v in D3OX[e]:
                g.circle(X(k + 0.5), Y(v), 6, RED if e in mark else BLUE, RED if e in mark else BLUE, 1)
            g.line(X(k + 0.5), Y(min(D3OX[e])), X(k + 0.5), Y(max(D3OX[e])), BLUE, 2)
            g.text(X(k + 0.5), Y(0) + 16, e, 11, RED if e in mark else INK, weight=700)
        g.text(240, 296, "maximum state peaks at Mn (+7) = all 3d + 4s electrons; fewer after Mn", 11, INK, weight=700)
        _m(g).update({"max": max(D3, key=lambda e: max(D3OX[e]))})
        return
    lab, vals = D3DATA[prop]
    pts = [(k, v) for k, v in enumerate(vals) if v is not None]
    lo, hi = min(v for _, v in pts), max(v for _, v in pts)
    pad = (hi - lo) * 0.15 or 1
    X, Y = _axes(g, 70, 40, 370, 200, (0, 10), (lo - pad, hi + pad), "", lab)
    g.poly([(X(k + 0.5), Y(v)) for k, v in pts], close=False, c=BLUE, sw=2.2)
    for k, v in pts:
        e = D3[k]
        g.circle(X(k + 0.5), Y(v), 5, RED if e in mark else BLUE, RED if e in mark else BLUE, 1)
        g.text(X(k + 0.5), Y(lo - pad) + 16, e, 11, RED if e in mark else INK, weight=700)
        if e in mark:
            g.text(X(k + 0.5), Y(v) - 10, f"{v:g}", 11, RED, weight=700)
    _m(g).update({"max": D3[max(pts, key=lambda kv: kv[1])[0]], "min": D3[min(pts, key=lambda kv: kv[1])[0]]})


Z3 = {"Sc": 21, "Ti": 22, "V": 23, "Cr": 24, "Mn": 25, "Fe": 26, "Co": 27, "Ni": 28, "Cu": 29, "Zn": 30}


def d_config(el: str, charge: int = 0) -> tuple[int, int]:
    """(3d, 4s) electrons: Cr 3d⁵4s¹ and Cu 3d¹⁰4s¹ (half / fully filled); ions lose 4s first."""
    n = Z3[el] - 18
    d, s4 = (n - 2, 2) if el not in ("Cr", "Cu") else (n - 1, 1)
    take = charge
    lose = min(s4, take)
    s4, take = s4 - lose, take - lose
    return d - take, s4


def _dconfig(g: Svg, s: dict):
    """[Ar] 3dⁿ 4sᵐ boxes for a 3d atom or ion (Cr / Cu anomalies, 4s lost first), Hund's rule, unpaired count and spin-only μ."""
    el, q = s.get("element", "Cr"), int(s.get("charge", 0))
    d, s4 = d_config(el, q)
    boxes = [0] * 5
    for e in range(d):
        boxes[e % 5 if e < 5 else e - 5] += 1
    un = sum(1 for b in boxes if b == 1)
    name = el + (("" if abs(q) == 1 else str(abs(q))) + "+").translate(SUPS) if q else el
    g.text(240, 44, f"{name}: [Ar] 3d{str(d).translate(SUPS)} 4s{str(s4).translate(SUPS)}", 20, INK, weight=700)
    for k in range(5):
        x = 110 + k * 40
        g.add(f'<rect x="{x}" y="100" width="38" height="44" fill="#FFFFFF" stroke="#1F2937" stroke-width="1.6"/>')
        if boxes[k]:
            g.text(x + 19, 128, "↑↓" if boxes[k] == 2 else "↑", 17, RED, weight=700)
    g.text(210, 164, "3d", 13, INK)
    g.add('<rect x="340" y="100" width="38" height="44" fill="#FFFFFF" stroke="#1F2937" stroke-width="1.6"/>')
    if s4:
        g.text(359, 128, "↑↓" if s4 == 2 else "↑", 17, BLUE, weight=700)
    g.text(359, 164, "4s", 13, INK)
    note = {"Cr": "half-filled 3d⁵ is extra stable", "Cu": "fully filled 3d¹⁰ is extra stable"}.get(el, "Aufbau order: 4s fills before 3d")
    g.text(240, 210, note if q == 0 else "an ion loses its 4s electrons first", 12, SOFT)
    g.text(240, 248, f"{un} unpaired e⁻ · μ = √(n(n+2)) = {math.sqrt(un * (un + 2)):.2f} BM", 14, RED, weight=700)
    _m(g).update({"d": d, "s": s4, "unpaired": un})


OXID = {"KMnO4": [("acidic (H⁺)", "Mn²⁺", 5, "purple → colourless"), ("neutral / faintly alkaline", "MnO₂", 3, "purple → brown ppt"),
                  ("strongly alkaline", "MnO₄²⁻", 1, "purple → green")],
        "K2Cr2O7": [("acidic (H⁺)", "Cr³⁺", 6, "orange → green")]}


def _oxidant(g: Svg, s: dict):
    """An oxidising agent by medium: product, electrons gained per formula unit and colour change (NCERT Unit 4)."""
    ag = s.get("agent", "KMnO4")
    rows = OXID[ag]
    g.text(240, 40, f"{sub(ag)} as an oxidising agent", 16, INK, weight=700)
    for k, (med, prod, n, colour) in enumerate(rows):
        y = 90 + k * 64
        g.add(f'<rect x="50" y="{y - 22}" width="380" height="50" rx="10" fill="none" stroke="#2563EB" stroke-width="1.6"/>')
        g.text(62, y, med, 12, INK, "start", weight=700), g.text(62, y + 18, colour, 11, SOFT, "start")
        g.text(418, y, f"→ {prod}", 13, RED, "end", weight=700), g.text(418, y + 18, f"gains {n} e⁻", 11, RED, "end")
    _m(g).update({"electrons": [r[2] for r in rows]})


def _chromate(g: Svg, s: dict):
    """CrO₄²⁻ (tetrahedral, yellow) ⇌ Cr₂O₇²⁻ (two tetrahedra sharing one O, Cr–O–Cr 126°, orange): acid → dichromate, base → chromate."""
    def tet(cx, cy, col, skip=None):
        for k, (dx, dy) in enumerate([(-34, -26), (34, -26), (0, 40), (-6, -44)]):
            if k == skip:
                continue
            _bond(g, cx, cy, cx + dx, cy + dy, 14, 10, sw=2)
            g.circle(cx + dx, cy + dy, 9, "#FFFFFF", RED, 1.6), g.text(cx + dx, cy + dy + 1, "O", 9, RED, weight=700)
        g.circle(cx, cy, 13, "#FFFFFF", col, 2), g.text(cx, cy + 1, "Cr", 10, col, weight=700)
    tet(90, 150, ORANGE)
    g.text(90, 230, "CrO₄²⁻ yellow", 12, INK, weight=700)
    g.text(180, 138, "H⁺ →", 13, INK, weight=700), g.text(180, 168, "← OH⁻", 13, INK, weight=700)
    tet(280, 150, RED, skip=1), tet(380, 150, RED, skip=0)
    _bond(g, 280, 150, 330, 126, 14, 10, sw=2), _bond(g, 380, 150, 330, 126, 14, 10, sw=2)
    g.circle(330, 126, 9, "#FFFFFF", RED, 1.6), g.text(330, 127, "O", 9, RED, weight=700)
    g.text(330, 230, "Cr₂O₇²⁻ orange (Cr–O–Cr 126°)", 12, INK, weight=700)
    g.text(240, 280, "2CrO₄²⁻ + 2H⁺ ⇌ Cr₂O₇²⁻ + H₂O (Cr stays +6)", 13, RED, weight=700)


LNOX = {"La": [3], "Ce": [3, 4], "Pr": [3, 4], "Nd": [2, 3, 4], "Pm": [3], "Sm": [2, 3], "Eu": [2, 3], "Gd": [3], "Tb": [3, 4], "Dy": [3, 4],
        "Ho": [3], "Er": [3], "Tm": [2, 3], "Yb": [2, 3], "Lu": [3]}
ANOX = {"Ac": [3], "Th": [3, 4], "Pa": [3, 4, 5], "U": [3, 4, 5, 6], "Np": [3, 4, 5, 6, 7], "Pu": [3, 4, 5, 6, 7], "Am": [3, 4, 5, 6], "Cm": [3, 4],
        "Bk": [3, 4], "Cf": [3], "Es": [3], "Fm": [3], "Md": [2, 3], "No": [2, 3], "Lr": [3]}


def _lnan(g: Svg, s: dict):
    """Oxidation states of the lanthanoids (mostly +3) against the actinoids (+3 to +7 early in the series: 5f, 6d, 7s close)."""
    for row, (name, tab, col) in enumerate((("lanthanoids", LNOX, BLUE), ("actinoids", ANOX, RED))):
        X, Y = _axes(g, 50, 30 + row * 145, 400, 100, (0, 15), (1.5, 7.5), "", "ox. state", ticks=False)
        for k, (e, vs) in enumerate(tab.items()):
            g.line(X(k + 0.5), Y(min(vs)), X(k + 0.5), Y(max(vs)), col, 2.4)
            for v in vs:
                g.circle(X(k + 0.5), Y(v), 4, col, col, 1)
            g.text(X(k + 0.5), Y(1.5) + 13, e, 9, INK)
        g.text(450, 30 + row * 145 + 12, name, 12, col, "end", weight=700)
    _m(g).update({"ln_max": max(max(v) for v in LNOX.values()), "an_max": max(max(v) for v in ANOX.values())})


def _curly_arrow(g: Svg, x1, y1, x2, y2, bend=-40, c=None):
    c = c or RED
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bend
    g.path(f"M {x1:.1f} {y1:.1f} Q {mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}", c, 2)
    ang = math.atan2(y2 - my, x2 - mx)
    p = [(x2, y2), (x2 - 9 * math.cos(ang - 0.4), y2 - 9 * math.sin(ang - 0.4)), (x2 - 9 * math.cos(ang + 0.4), y2 - 9 * math.sin(ang + 0.4))]
    g.poly(p, fill=c, c=c, sw=1)


def _carbon(g: Svg, cx, cy, groups, flip=False, X=None):
    """An sp³ carbon: three groups as an umbrella (wedge / dash), the fourth bond to X (left or right)."""
    sgn = -1 if flip else 1
    for (dx, dy), lab in zip([(sgn * -26, -34), (sgn * -26, 34), (sgn * -40, 0)], groups):
        _bond(g, cx, cy, cx + dx, cy + dy, 11, 0, sw=2)
        g.text(cx + dx * 1.45, cy + dy * 1.3 + 4, sub(lab), 11, INK, weight=700)
    g.text(cx, cy + 4, "C", 14, INK, weight=700)


def _curly(g: Svg, s: dict):
    """Curly-arrow mechanisms drawn by code. SN2: Nu⁻ attacks from the back, one step, Walden inversion (umbrella flips). SN1: C–X
    ionises (slow) to a planar carbocation, Nu⁻ attacks either face (racemisation). E2: base takes the anti β-H as X leaves (one
    step). E1: carbocation first, then loss of β-H. Rate laws printed."""
    mech, nu, X = s.get("mech", "SN2"), s.get("nu", "OH⁻"), s.get("lg", "Br")
    grp = [str(x) for x in (s.get("groups") or ["H", "H", "CH3"])]
    if mech == "SN2":
        _carbon(g, 120, 140, grp)
        _bond(g, 120, 140, 190, 140, 12, 14, sw=2), g.text(190, 144, X, 14, RED, weight=700)
        g.text(36, 104, nu, 14, BLUE, weight=700)
        _curly_arrow(g, 48, 112, 104, 132, -30, BLUE), _curly_arrow(g, 150, 136, 188, 128, -26, RED)
        g.text(260, 144, "→", 20, INK, weight=700)
        _carbon(g, 380, 140, grp, flip=True)
        _bond(g, 380, 140, 312, 140, 12, 16, sw=2), g.text(312, 144, sub(nu.rstrip("⁻")), 14, BLUE, weight=700)
        g.text(260, 176, f"+ {X}⁻", 13, RED, weight=700)
        g.text(240, 240, "one step · backside attack · Walden inversion", 13, INK, weight=700)
        g.text(240, 268, "rate = k[RX][Nu⁻] (2nd order) · 1° > 2° > 3°", 12, RED, weight=700)
    elif mech == "SN1":
        _carbon(g, 90, 140, grp), _bond(g, 90, 140, 152, 140, 12, 14, sw=2), g.text(152, 144, X, 13, RED, weight=700)
        _curly_arrow(g, 118, 136, 154, 128, -24, RED)
        g.text(196, 144, "slow →", 12, INK, weight=700)
        g.text(270, 144, "C⁺", 16, ORANGE, weight=700), g.text(270, 172, "planar carbocation", 10, SOFT)
        g.text(330, 144, "fast →", 12, INK, weight=700)
        g.text(410, 124, f"{sub(nu.rstrip('⁻'))}–C (inverted)", 11, BLUE, weight=700), g.text(410, 164, f"C–{sub(nu.rstrip('⁻'))} (retained)", 11, BLUE, weight=700)
        g.text(240, 240, "two steps · Nu⁻ attacks either face → racemic mixture", 13, INK, weight=700)
        g.text(240, 268, "rate = k[RX] (1st order) · 3° > 2° > 1° (allylic, benzylic fast)", 12, RED, weight=700)
    else:
        g.text(150, 120, "H", 14, INK, weight=700), g.text(150, 196, "C", 14, INK, weight=700), g.text(250, 196, "C", 14, INK, weight=700)
        _bond(g, 150, 116, 150, 192, 12, 13, sw=2), _bond(g, 150, 192, 250, 192, 12, 12, sw=2), _bond(g, 250, 192, 250, 252, 13, 13, sw=2)
        g.text(250, 256, X, 14, RED, weight=700), g.text(64, 100, s.get("base", "OH⁻") if mech == "E2" else "B:", 13, BLUE, weight=700)
        _curly_arrow(g, 80, 104, 140, 114, -24, BLUE)
        _curly_arrow(g, 156, 160, 196, 188, -14, RED)
        _curly_arrow(g, 254, 214, 262, 240, 14, RED)
        g.text(372, 170, "C=C + H–B + X⁻", 14, INK, weight=700)
        g.text(240, 286, ("E2: one step, anti-periplanar β-H · rate = k[RX][B⁻]" if mech == "E2" else
                          "E1: C–X ionises first (carbocation), then β-H lost · rate = k[RX]"), 12, RED, weight=700)
        g.text(372, 196, "more substituted alkene (Saytzeff)", 10, SOFT)
    _m(g).update({"mech": mech, "order": 2 if mech in ("SN2", "E2") else 1})


ORDERS = {"dipole_ch3x": ("dipole moment (D)", {"CH₃F": 1.847, "CH₃Cl": 1.860, "CH₃Br": 1.830, "CH₃I": 1.636}),
          "bond_cx": ("C–X bond enthalpy (kJ/mol)", {"C–F": 452, "C–Cl": 351, "C–Br": 293, "C–I": 234}),
          "bondlen_cx": ("C–X bond length (pm)", {"C–F": 139, "C–Cl": 178, "C–Br": 193, "C–I": 214}),
          "bp_ch3x": ("boiling point (K)", {"CH₃F": 195, "CH₃Cl": 249, "CH₃Br": 277, "CH₃I": 316}),
          "density_cl": ("density (g/mL)", {"CH₂Cl₂": 1.336, "CHCl₃": 1.489, "CCl₄": 1.595}),
          "carbocation": ("relative stability", {"CH₃⁺": 1, "1° RCH₂⁺": 2, "2° R₂CH⁺": 3, "3° R₃C⁺": 4, "benzyl / allyl": 4.5}),
          "leaving": ("leaving-group ability", {"F⁻": 1, "Cl⁻": 2, "Br⁻": 3, "I⁻": 4}),
          "hx_alcohol": ("reactivity with HX", {"1° ROH": 1, "2° ROH": 2, "3° ROH": 3})}


def _orderbar(g: Svg, s: dict):
    """An NCERT property order as bars (data in ORDERS, or the card's own 'values'); the computed order is printed, highest first."""
    key = s.get("dataset", "dipole_ch3x")
    lab, vals = ORDERS.get(key, (s.get("label", "value"), {}))
    vals = {str(k): float(v) for k, v in (s.get("values") or vals).items()}
    hi = max(vals.values())
    n = len(vals)
    w = 320 / n
    for k, (name, v) in enumerate(vals.items()):
        h = 160 * v / hi
        x = 80 + k * w
        g.add(f'<rect x="{x + w * 0.15:.1f}" y="{240 - h:.1f}" width="{w * 0.7:.1f}" height="{h:.1f}" fill="{BLUE}" fill-opacity="0.7"/>')
        g.text(x + w / 2, 232 - h, f"{v:g}" if key not in ("carbocation", "leaving", "hx_alcohol") else "", 11, BLUE, weight=700)
        g.text(x + w / 2, 258, name, 11, INK, weight=700)
    g.text(240, 40, lab, 13, INK, weight=700)
    order = sorted(vals, key=lambda k: -vals[k])
    g.text(240, 290, " > ".join(order), 13, RED, weight=700)
    _m(g).update({"order": order})


def _arylres(g: Svg, s: dict):
    """Chlorobenzene: the Cl lone pair delocalises into the ring (resonance), so C–Cl has partial double-bond character (169 pm vs 177 pm
    in CH₃Cl) and resists SN1 / SN2."""
    X = s.get("x", "Cl")
    for j in range(3):
        cx = 90 + j * 150
        pts = [(cx + 34 * math.cos(math.pi / 6 + k * math.pi / 3), 160 + 34 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
        g.poly(pts, c=INK, sw=2)
        top = (cx, 160 - 34)
        g.line(top[0], top[1], top[0], top[1] - 32, INK, 2)
        if j:
            g.line(top[0] - 4, top[1], top[0] - 4, top[1] - 32, INK, 2)
        g.text(cx, 160 - 34 - 44, (X + ("⁺" if j else "")), 14, RED, weight=700)
        neg = [None, (cx - 34 * math.cos(math.pi / 6), 160 - 17), (cx, 194)][j]
        if neg:
            g.text(neg[0] - (10 if j == 1 else 0), neg[1] + (14 if j == 2 else 0), "⁻", 18, BLUE, weight=700)
        if j < 2:
            g.text(cx + 75, 164, "↔", 18, INK, weight=700)
    g.text(240, 250, f"C–{X} gets partial double-bond character (shorter, stronger)", 12, INK, weight=700)
    g.text(240, 276, "sp² C, unstable phenyl cation, ring repels Nu⁻ → aryl halides resist substitution", 11, RED)


NEW = {"werner": _werner, "cname": _cname, "geometry": _geometry, "isomers": _isomers, "spectro": _spectro, "stability": _stability,
       "synergic": _synergic, "dtrend": _dtrend, "dconfig": _dconfig, "oxidant": _oxidant, "chromate": _chromate, "lnan": _lnan,
       "curly": _curly, "walden": lambda g, s: _curly(g, {**s, "mech": "SN2"}), "orderbar": _orderbar, "arylres": _arylres}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
