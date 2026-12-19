"""Chemistry kit 10 (root, 18 Dec: Amines and p-Block, $0). Amine basicity bars from NCERT pKb (order by code), diazotisation with the
Sandmeyer / Gattermann / coupling branches, the Hinsberg test (1° / 2° / 3°), group 15-18 trend charts from the NCERT tables (anomalies
flagged by code), oxoacid structures (P, S, Cl, N) with basicity and oxidation state by code, and interhalogen / xenon shapes by VSEPR
(square pyramidal BrF₅ / IF₅, pentagonal bipyramidal IF₇ added)."""
import math

from . import kit, kit_chem2
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
kit_chem2.SHAPES.update({(5, 1): ("square pyramidal", "< 90°", [90, 0, 180, 225, 315]),
                         (7, 0): ("pentagonal bipyramidal", "72°, 90°", [90, 270, 0, 47, 166, 194, 313])})

PKB = {"NH₃": 4.75, "CH₃NH₂": 3.38, "(CH₃)₂NH": 3.27, "(CH₃)₃N": 4.22, "C₂H₅NH₂": 3.29, "(C₂H₅)₂NH": 3.00, "(C₂H₅)₃N": 3.25,
       "C₆H₅NH₂": 9.38, "C₆H₅CH₂NH₂": 4.70, "C₆H₅NHCH₃": 9.30, "C₆H₅N(CH₃)₂": 8.92}  # NCERT XII Table 13.3 (aqueous pKb)


def _bars(g, names, vals, unit, hl=None, y0=240, h=170):
    lo, hi = min(0, min(vals)), max(vals)
    sc = h / ((hi - lo) or 1)
    bw = min(56, 380 / len(names) * 0.7)
    for k, (n, v) in enumerate(zip(names, vals)):
        x = 60 + (k + 0.5) * 380 / len(names)
        col = RED if hl and n == hl else BLUE
        top = y0 - (v - lo) * sc
        g.add(f'<rect x="{x - bw / 2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(1, (v - lo) * sc):.1f}" fill="{col}" fill-opacity="0.8"/>')
        g.text(x, top - 6, f"{v:g}", 10, INK, weight=700)
        g.text(x, y0 + 16, n, 9 if len(n) > 7 else 11, INK, weight=700)
    g.line(50, y0, 450, y0, INK, 1.4)
    g.text(40, 40, unit, 10, SOFT, anchor="start")


def _basicity(g: Svg, s: dict):
    """Aqueous pKb bars from NCERT (lower pKb = stronger base) for the card's amines; the basicity order is sorted by code
    (e.g. (C₂H₅)₂NH > (C₂H₅)₃N > C₂H₅NH₂ > NH₃ - solvation + inductive effect; aryl amines far weaker by resonance)."""
    names = [n for n in (s.get("amines") or ["(C₂H₅)₂NH", "(C₂H₅)₃N", "C₂H₅NH₂", "NH₃", "C₆H₅NH₂"]) if n in PKB][:7]
    vals = [PKB[n] for n in names]
    _bars(g, names, vals, "pKb (aqueous, NCERT)", s.get("highlight"))
    order = sorted(names, key=lambda n: PKB[n])
    g.text(250, 290, "basic strength: " + " > ".join(order), 11, RED, weight=800)
    g.text(250, 308, "lower pKb = stronger base", 10, SOFT)
    _m(g).update({"order": order})


SANDMEYER = [("CuCl / HCl", "ArCl"), ("CuBr / HBr", "ArBr"), ("CuCN / KCN", "ArCN"), ("KI", "ArI"), ("HBF₄, Δ", "ArF"),
             ("H₃PO₂ / H₂O", "ArH"), ("H₂O, warm", "ArOH"), ("phenol, OH⁻", "p-hydroxyazobenzene (orange)"),
             ("aniline, H⁺", "p-aminoazobenzene (yellow)")]


def _diazo(g: Svg, s: dict):
    """Diazotisation: ArNH₂ + NaNO₂ + 2HCl at 273-278 K → ArN₂⁺Cl⁻ (benzenediazonium chloride); its replacements (N₂ lost: Sandmeyer
    CuX, KI, HBF₄ Balz-Schiemann, H₃PO₂ reduction, warm water) and coupling (N₂ kept: azo dyes with phenol / aniline)."""
    hl = str(s.get("reagent") or s.get("highlight") or "")
    g.text(70, 40, "C₆H₅NH₂", 13, INK, weight=800)
    g.arrow(110, 50, 110, 92, INK, 2)
    g.text(104, 66, "NaNO₂ + HCl", 10, BLUE, anchor="end", weight=700)
    g.text(104, 82, "273-278 K", 10, BLUE, anchor="end", weight=700)
    g.text(110, 112, "C₆H₅N₂⁺Cl⁻", 13, RED, weight=800)
    for k, (rg, pr) in enumerate(SANDMEYER):
        y = 40 + k * 30
        col = RED if hl and (hl.lower() in rg.lower() or hl.lower() in pr.lower()) else INK
        g.line(168, 108, 196, y - 4, SOFT, 1)
        g.text(200, y, rg, 10, BLUE if col == INK else col, anchor="start", weight=700)
        g.text(462, y, pr, 9, col, anchor="end", weight=800)
    g.text(110, 306, "N₂ lost: replacement", 10, SOFT, weight=700)
    g.text(110, 322, "N₂ kept: coupling (azo dyes)", 10, SOFT, weight=700)


def _hinsberg(g: Svg, s: dict):
    """Hinsberg test with benzenesulphonyl chloride (C₆H₅SO₂Cl): 1° amine → N-alkylbenzenesulphonamide with an acidic N-H, soluble in
    alkali; 2° → N,N-dialkyl sulphonamide, no N-H, insoluble in alkali; 3° → no reaction (no N-H)."""
    rows = [("1° RNH₂", "C₆H₅SO₂NHR", "soluble in KOH (acidic N-H)"), ("2° R₂NH", "C₆H₅SO₂NR₂", "insoluble in KOH (no N-H)"),
            ("3° R₃N", "no reaction", "no H on N")]
    hl = str(s.get("amine", ""))
    g.text(240, 34, "+ C₆H₅SO₂Cl (Hinsberg's reagent)", 12, INK, weight=800)
    for k, (a, p, r) in enumerate(rows):
        y = 70 + k * 70
        col = RED if hl and a.startswith(hl.replace("°", "") + "°") else INK
        g.add(f'<rect x="20" y="{y}" width="100" height="40" rx="6" fill="#FFFFFF" stroke="{col}" stroke-width="1.6"/>')
        g.text(70, y + 25, a, 12, col, weight=800)
        g.arrow(124, y + 20, 186, y + 20, INK, 2)
        g.text(250, y + 25, p, 12, col, weight=800)
        g.text(456, y + 25, r, 10, GREEN if k == 0 else SOFT, anchor="end", weight=700)


GT = {  # NCERT XII Unit 7 (pre-2023) tables
    "radius": {"N": 70, "P": 110, "As": 120, "Sb": 140, "Bi": 150, "O": 66, "S": 104, "Se": 117, "Te": 137, "Po": 146, "F": 64, "Cl": 99,
               "Br": 114, "I": 133},
    "IE1": {"N": 1402, "P": 1012, "As": 947, "Sb": 834, "Bi": 703, "O": 1314, "S": 1000, "Se": 941, "Te": 869, "Po": 813, "F": 1680,
            "Cl": 1256, "Br": 1142, "I": 1008, "He": 2372, "Ne": 2080, "Ar": 1520, "Kr": 1351, "Xe": 1170, "Rn": 1037},
    "EN": {"N": 3.0, "P": 2.1, "As": 2.0, "Sb": 1.9, "Bi": 1.9, "O": 3.5, "S": 2.44, "Se": 2.48, "Te": 2.01, "Po": 1.76, "F": 4.0, "Cl": 3.2,
           "Br": 3.0, "I": 2.7},
    "egain": {"F": -333, "Cl": -349, "Br": -325, "I": -296, "O": -141, "S": -200, "Se": -195, "Te": -190},
    "bde": {"F₂": 158.8, "Cl₂": 242.6, "Br₂": 192.8, "I₂": 151.1},
    "angle": {"NH₃": 107.8, "PH₃": 93.6, "AsH₃": 91.8, "SbH₃": 91.3, "BiH₃": 90.0, "H₂O": 104.5, "H₂S": 92.1, "H₂Se": 91.0, "H₂Te": 90.0},
    "hbp": {"NH₃": 238.5, "PH₃": 185.5, "AsH₃": 210.6, "SbH₃": 254.6, "BiH₃": 290.0},
}
GUNIT = {"radius": "covalent radius (pm)", "IE1": "ΔiH₁ (kJ mol⁻¹)", "EN": "electronegativity", "egain": "ΔegH (kJ mol⁻¹)",
         "bde": "X-X bond enthalpy (kJ mol⁻¹)", "angle": "H-E-H angle (°)", "hbp": "boiling point of EH₃ (K)"}
GROUPS = {"15": ["N", "P", "As", "Sb", "Bi"], "16": ["O", "S", "Se", "Te", "Po"], "17": ["F", "Cl", "Br", "I"],
          "18": ["He", "Ne", "Ar", "Kr", "Xe", "Rn"], "15H": ["NH₃", "PH₃", "AsH₃", "SbH₃", "BiH₃"], "16H": ["H₂O", "H₂S", "H₂Se", "H₂Te"],
          "17X": ["F₂", "Cl₂", "Br₂", "I₂"]}


def _grouptrend(g: Svg, s: dict):
    """Group 15-18 trend chart from the NCERT tables: "property" radius | IE1 | EN | egain | bde | angle | hbp and "group" 15 | 16 | 17 | 18
    (hydrides 15H / 16H, halogens 17X). A break in the monotone trend (Cl's ΔegH more negative than F's, F₂'s low bond enthalpy, NH₃'s
    high boiling point from H-bonding) is found and flagged by code."""
    p = s.get("property") if s.get("property") in GT else "IE1"
    grp = str(s.get("group", "15"))
    if p in ("bde",):
        grp = "17X"
    elif p in ("angle", "hbp") and grp not in ("15H", "16H"):
        grp = "15H" if p == "hbp" or grp == "15" else "16H"
    els = [e for e in GROUPS.get(grp, GROUPS["15"]) if e in GT[p]]
    vals = [GT[p][e] for e in els]
    mag = [abs(v) for v in vals]
    _bars(g, els, mag if p == "egain" else vals, GUNIT[p] + (" (magnitude)" if p == "egain" else ""), s.get("highlight"))
    br = [els[k] for k in range(1, len(mag) - 1) if (mag[k] - mag[k - 1]) * (mag[k + 1] - mag[k]) < 0]
    if mag and mag.index(max(mag)) not in (0, len(mag) - 1):
        br = br or [els[mag.index(max(mag))]]
    note = f"anomaly at {', '.join(br)}" if br else "smooth trend down the group"
    g.text(250, 290, note, 12, RED if br else INK, weight=800)
    _m(g).update({"breaks": br})


OXO = {  # central atom: (=O count, -OH count, -H on centre count, central atom, bridge)
    "H₃PO₄": (1, 3, 0, "P"), "H₃PO₃": (1, 2, 1, "P"), "H₃PO₂": (1, 1, 2, "P"), "H₂SO₄": (2, 2, 0, "S"), "H₂SO₃": (1, 2, 0, "S"),
    "HClO₄": (3, 1, 0, "Cl"), "HClO₃": (2, 1, 0, "Cl"), "HClO₂": (1, 1, 0, "Cl"), "HOCl": (0, 1, 0, "Cl"), "HNO₃": (2, 1, 0, "N"),
    "HNO₂": (1, 1, 0, "N")}


def _oxoacid(g: Svg, s: dict):
    """Oxoacid structure for one acid (H₃PO₄, H₃PO₃, H₃PO₂, H₂SO₄, H₂SO₃, HClO₄ … HOCl, HNO₃, HNO₂): the central atom with its =O, -OH and
    -H; basicity = number of ionisable O-H, oxidation state = 2·(O) − (H) by code (H₃PO₃ dibasic +3, H₃PO₂ monobasic +1, reducing P-H)."""
    acid = s.get("acid") if s.get("acid") in OXO else "H₃PO₃"
    nd, noh, nh, A = OXO[acid]
    on = 2 * (nd + noh) - (noh + nh)
    cx, cy = 190, 160
    subs = ["=O"] * nd + ["OH"] * noh + ["H"] * nh
    n = len(subs)
    for k, sb in enumerate(subs):
        a = math.radians(90 - 360 * k / n)
        x, y = cx + 95 * math.cos(a), cy - 95 * math.sin(a)
        ux, uy = math.cos(a), -math.sin(a)
        if sb == "=O":
            for off in (-3.5, 3.5):
                g.line(cx + 20 * ux - off * uy, cy + 20 * uy + off * ux, x - 18 * ux - off * uy, y - 18 * uy + off * ux, INK, 2)
        else:
            g.line(cx + 20 * ux, cy + 20 * uy, x - 18 * ux, y - 18 * uy, INK, 2)
        lab = sb.lstrip("=")
        g.text(x, y + 5, lab, 14, RED if sb == "H" else BLUE if sb == "OH" else INK, weight=800)
    g.circle(cx, cy, 18, "#F2E3D3", INK, 2)
    g.text(cx, cy + 5, A, 14, INK, weight=800)
    g.text(330, 90, acid, 18, INK, anchor="start", weight=800)
    g.text(330, 130, f"basicity {noh} (ionisable O-H)", 12, BLUE, anchor="start", weight=700)
    g.text(330, 156, f"O.S. of {A}: {on:+d}", 12, RED, anchor="start", weight=700)
    if nh:
        g.text(330, 182, f"{nh} {A}-H: not ionisable, reducing", 11, RED, anchor="start", weight=700)
    _m(g).update({"basicity": noh, "os": on})


NEW = {"basicity": _basicity, "diazo": _diazo, "hinsberg": _hinsberg, "grouptrend": _grouptrend, "oxoacid": _oxoacid}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
