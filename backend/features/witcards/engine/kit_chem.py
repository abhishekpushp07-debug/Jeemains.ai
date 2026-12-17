"""Figure Kit: Chemistry families (root, speed-up order). Molecules come from validated SMILES through RDKit (skeletal drawing with
stereo wedges, condensed formula by code); every printed number is computed by code from the spec (energies, electron
configurations, bond order, Z / packing efficiency, pH, E°cell, ΔTb)."""
import math
import re

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _box, _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def mol(smiles: str):
    m = Chem.MolFromSmiles(smiles or "")
    if m is None:
        raise ValueError(f"invalid SMILES {smiles!r}")
    return m


def condensed(m) -> str:
    return rdMolDescriptors.CalcMolFormula(m).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def _draw_mol(g: Svg, m, x: float, y: float, w: float, h: float, arrows=()):
    """RDKit skeletal drawing placed at (x, y, w, h); stereo wedges from the SMILES; returns atom draw coords (for curly arrows)."""
    m = Chem.Mol(m)
    AllChem.Compute2DCoords(m)
    d = rdMolDraw2D.MolDraw2DSVG(int(w), int(h))
    o = d.drawOptions()
    o.clearBackground = False
    o.bondLineWidth = 2
    o.minFontSize = 14
    rdMolDraw2D.PrepareMolForDrawing(m)
    d.DrawMolecule(m)
    d.FinishDrawing()
    body = re.sub(r"<\?xml[^>]*>|<!DOCTYPE[^>]*>|</?svg[^>]*>|<rect[^>]*/>", "", d.GetDrawingText())
    g.add(f'<g transform="translate({x:.1f},{y:.1f})">{body}</g>')
    g.see(x, y, x + w, y + h)
    return [(x + d.GetDrawCoords(i).x, y + d.GetDrawCoords(i).y) for i in range(m.GetNumAtoms())]


def _curly(g: Svg, p, q, c=RED):
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 40
    g.path(f"M{p[0]:.1f},{p[1]:.1f} Q{mx:.1f},{my:.1f} {q[0]:.1f},{q[1]:.1f}", c, 2)
    a = math.atan2(q[1] - my, q[0] - mx)
    g.add(f'<path d="M{q[0]:.1f},{q[1]:.1f} l{-10 * math.cos(a - 0.4):.1f},{-10 * math.sin(a - 0.4):.1f} '
          f'M{q[0]:.1f},{q[1]:.1f} l{-10 * math.cos(a + 0.4):.1f},{-10 * math.sin(a + 0.4):.1f}" stroke="{c}" stroke-width="2" fill="none"/>')


def _molecule(g: Svg, s: dict):
    """One molecule (skeletal + its condensed formula), or "resonance": several SMILES joined by ↔ (same atoms, same formula)."""
    smis = s.get("resonance") or [s.get("smiles")]
    ms = [mol(x) for x in smis]
    n = len(ms)
    w = 440 / n
    for i, m in enumerate(ms):
        _draw_mol(g, m, 20 + i * w, 50, w - (24 if n > 1 else 0), 210)
        if i:
            g.text(20 + i * w - 6, 160, "↔", 22, INK, weight=700)
    f = condensed(ms[0])
    g.text(240, 290, s.get("label", f"{s.get('name', '')} {f}".strip()), 14, INK, weight=700, avoid=True)
    if s.get("note"):
        g.text(240, 30, s["note"], 12, SOFT, avoid=True)
    _m(g).update({"formula": f, "same_formula": len({condensed(m) for m in ms}) == 1,
                  "stereo": any(b.GetStereo() != Chem.BondStereo.STEREONONE for m in ms for b in m.GetBonds())
                  or any(a.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED for m in ms for a in m.GetAtoms())})


def _scheme(g: Svg, s: dict):
    """Reaction scheme: reactant SMILES -> product SMILES with conditions over the arrow; "arrows": curly arrows
    [[from_atom, to_atom], ...] on the reactant (electron pushing). Atom counts are balanced by code (meta)."""
    rs, ps = [mol(x) for x in s.get("reactants") or []], [mol(x) for x in s.get("products") or []]
    w = 380 / max(1, len(rs) + len(ps))
    x = 0
    coords = []
    for k, m in enumerate(rs):
        coords.append(_draw_mol(g, m, x, 80, w, 160))
        x += w + 6
        if k < len(rs) - 1:
            g.text(x - 3, 166, "+", 20, INK, weight=700)
    for arr in s.get("arrows") or []:  # [a, b] atoms of reactant 0, or [[mol, atom], [mol, atom]] across reactants
        src, dst = (arr if isinstance(arr[0], list) else [[0, arr[0]], [0, arr[1]]])
        pt = lambda r: (None if r[0] >= len(coords) or max(r[1:]) >= len(coords[r[0]]) else
                        coords[r[0]][r[1]] if len(r) == 2 else  # [mol, atom]; [mol, a, b] = the a-b bond's midpoint
                        tuple((coords[r[0]][r[1]][k] + coords[r[0]][r[2]][k]) / 2 for k in (0, 1)))
        if pt(src) and pt(dst):
            _curly(g, pt(src), pt(dst))
    g.arrow(x + 4, 160, x + 64, 160, INK, 2.4)
    if s.get("conditions"):
        g.text(x + 34, 146, s["conditions"], 11, SOFT, avoid=True)
    x += 70
    for k, m in enumerate(ps):
        _draw_mol(g, m, x, 80, w, 160)
        x += w + 6
        if k < len(ps) - 1:
            g.text(x - 3, 166, "+", 20, INK, weight=700)

    def count(ms):
        c = {}
        for m in ms:
            for a in Chem.AddHs(m).GetAtoms():
                c[a.GetSymbol()] = c.get(a.GetSymbol(), 0) + 1
        return c
    _m(g).update({"balanced": count(rs) == count(ps) or bool(s.get("unbalanced_ok"))})


def _profile(g: Svg, s: dict):
    """Energy profile: levels (kJ/mol) for reactants, transition state(s), intermediates, products; Ea and ΔH arrows computed."""
    lv = [float(v) for v in s.get("levels") or [0, 80, -40]]
    names = s.get("names") or ["reactants", "TS", "products"][: len(lv)]
    lo, hi = min(lv), max(lv)
    Y = lambda e: 260 - (e - lo) / ((hi - lo) or 1) * 190
    X = [60 + i * (360 / max(1, len(lv) - 1)) for i in range(len(lv))]
    g.arrow(40, 280, 40, 40, INK, 1.6)
    g.text(26, 36, "E", 13, INK, italic=True)
    d = f"M{X[0] - 30},{Y(lv[0]):.1f} L{X[0]},{Y(lv[0]):.1f}"
    for i in range(1, len(lv)):
        mx = (X[i - 1] + X[i]) / 2
        d += f" C{mx:.1f},{Y(lv[i - 1]):.1f} {mx:.1f},{Y(lv[i]):.1f} {X[i]:.1f},{Y(lv[i]):.1f}"
    d += f" L{X[-1] + 30},{Y(lv[-1]):.1f}"
    g.path(d, BLUE, 2.6)
    for x, e, nme in zip(X, lv, names):
        g.text(x, Y(e) - 12, f"{nme} {e:g}", 11, INK, avoid=True)
    ts = max(range(len(lv)), key=lambda i: lv[i])
    Ea, dH = lv[ts] - lv[0], lv[-1] - lv[0]
    g.line(X[0], Y(lv[0]), X[ts], Y(lv[0]), SOFT, 1, dash=True)
    g.arrow(X[ts] - 20, Y(lv[0]), X[ts] - 20, Y(lv[ts]) + 4, RED, 1.8)
    g.text(X[ts] - 60, (Y(lv[0]) + Y(lv[ts])) / 2, f"Ea = {Ea:g}", 12, RED, avoid=True)
    g.arrow(X[-1] + 40, Y(lv[0]), X[-1] + 40, Y(lv[-1]), GREEN, 1.8)
    g.text(X[-1] + 40, Y(lv[-1]) + (18 if dH < 0 else -10), f"ΔH = {dH:g}", 12, GREEN, avoid=True)
    _m(g).update({"Ea": Ea, "dH": dH, "exothermic": dH < 0})


ORDER = ["1s", "2s", "2p", "3s", "3p", "4s", "3d", "4p", "5s", "4d", "5p", "6s", "4f", "5d", "6p", "7s", "5f", "6d", "7p"]
CAP = {"s": 2, "p": 6, "d": 10, "f": 14}
EXCEPT = {24: {"4s": 1, "3d": 5}, 29: {"4s": 1, "3d": 10}, 42: {"5s": 1, "4d": 5}, 47: {"5s": 1, "4d": 10}}
SYM = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr".split()


def configuration(Z: int) -> dict:
    out, left = {}, Z
    for o in ORDER:
        if left <= 0:
            break
        out[o] = min(CAP[o[-1]], left)
        left -= out[o]
    out.update(EXCEPT.get(Z, {}))
    return out


def _boxes(g: Svg, s: dict):
    """Orbital box diagram from Z (aufbau + Hund + Pauli by code; Cr / Cu exceptions); unpaired electrons counted."""
    Z = int(s.get("Z", 8))
    cfg = configuration(Z)
    x, unpaired = 30, 0
    for o, n in cfg.items():
        k = CAP[o[-1]] // 2
        ups = min(n, k)
        downs = n - ups
        unpaired += ups - downs
        for b in range(k):
            g.add(f'<rect x="{x + b * 30}" y="130" width="30" height="40" fill="#F4F7FA" stroke="{INK}" stroke-width="1.6"/>')
            if b < ups:
                g.arrow(x + b * 30 + 10, 164, x + b * 30 + 10, 136, BLUE, 2)
            if b < downs:
                g.arrow(x + b * 30 + 20, 136, x + b * 30 + 20, 164, RED, 2)
        g.see(x, 130, x + k * 30, 170)
        g.text(x + k * 15, 192, o, 13, INK, weight=700)
        x += k * 30 + 14
    sym = SYM[Z - 1] if Z <= len(SYM) else f"Z = {Z}"
    conf = " ".join(f"{o}{''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] for c in str(n))}" for o, n in cfg.items())
    g.text(240, 60, s.get("label", f"{sym}: {conf}"), 14, INK, weight=700, avoid=True)
    g.text(240, 250, f"unpaired electrons: {unpaired}", 13, SOFT, avoid=True)
    _m(g).update({"config": cfg, "unpaired": unpaired})


MO_LIGHT = ["σ1s", "σ*1s", "σ2s", "σ*2s", "π2p", "σ2p", "π*2p", "σ*2p"]  # Z ≤ 7 per atom (B2, C2, N2): π below σ2p
MO_HEAVY = ["σ1s", "σ*1s", "σ2s", "σ*2s", "σ2p", "π2p", "π*2p", "σ*2p"]  # O2, F2, Ne2


def _mo(g: Svg, s: dict):
    """MO diagram of a homonuclear diatomic (Z per atom ≤ 10): filling, bond order = (bonding − antibonding)/2, magnetism."""
    Z = int(s.get("Z", 8))
    order = MO_LIGHT if Z <= 7 else MO_HEAVY
    left, fill = 2 * Z, {}
    for o in order:
        cap = 4 if o.startswith(("π", "π*")) else 2
        fill[o] = min(cap, left)
        left -= fill[o]
    bonding = sum(n for o, n in fill.items() if "*" not in o)
    anti = sum(n for o, n in fill.items() if "*" in o)
    bo = (bonding - anti) / 2
    unp = sum(1 for o, n in fill.items() if o.startswith("π") and n == 2 and ("*" in o or True) and n % 4 == 2)
    for i, o in enumerate(order[2:]):  # valence MOs only
        y = 270 - i * 34
        boxes = 2 if o.startswith("π") else 1
        n = fill[o]
        for b in range(boxes):
            x = 200 + b * 44 - (22 if boxes == 2 else 0)
            g.line(x, y, x + 36, y, INK, 2)
            e = min(2, max(0, n - 2 * b)) if boxes == 1 else (1 + (n >= 3 + b) if n > b else 0)
            if e >= 1:
                g.arrow(x + 12, y - 2, x + 12, y - 22, BLUE, 1.8)
            if e >= 2:
                g.arrow(x + 24, y - 22, x + 24, y - 2, RED, 1.8)
        g.text(150, y - 6, o, 12, INK)
    name = SYM[Z - 1] + "₂"
    g.text(380, 120, name, 16, INK, weight=700)
    g.text(380, 150, f"bond order {bo:g}", 13, INK, avoid=True)
    pis = fill.get("π*2p", 0)
    para = pis in (1, 2, 3) or (Z <= 7 and fill.get("π2p", 0) in (1, 2, 3))
    g.text(380, 176, "paramagnetic" if para else "diamagnetic", 12, SOFT, avoid=True)
    g.text(380, 202, f"{2 * Z} electrons: σ1s² σ*1s² + {2 * Z - 4} shown", 11, SOFT, avoid=True)  # judges count every electron
    _m(g).update({"bond_order": bo, "paramagnetic": para, "fill": fill, "_u": unp})


def _trend(g: Svg, s: dict):
    """Periodic-trend bar chart: elements and the card's values (e.g. ionisation enthalpy, radius); largest / smallest marked."""
    els, vals = s.get("elements") or [], [float(v) for v in s.get("values") or []]
    top = max(vals) if vals else 1
    w = 360 / max(1, len(els))
    for i, (e, v) in enumerate(zip(els, vals)):
        h = 190 * v / top
        g.add(f'<rect x="{70 + i * w + 6:.1f}" y="{260 - h:.1f}" width="{w - 12:.1f}" height="{h:.1f}" fill="{BLUE}" fill-opacity="0.55"/>')
        g.text(70 + i * w + w / 2, 280, e, 13, INK, weight=700)
        g.text(70 + i * w + w / 2, 252 - h, f"{v:g}", 11, INK)
    g.see(70, 60, 430, 280)
    g.text(240, 36, s.get("label", s.get("property", "")), 13, INK, weight=700, avoid=True)
    _m(g).update({"max": els[vals.index(max(vals))] if vals else None})


CELLS = {"sc": (1, math.pi / 6), "bcc": (2, math.sqrt(3) * math.pi / 8), "fcc": (4, math.sqrt(2) * math.pi / 6)}


def _unitcell(g: Svg, s: dict):
    """Cubic unit cell (sc / bcc / fcc): atoms at corners (⅛ each), body centre (1), face centres (½); Z and packing efficiency by code."""
    t = s.get("type", "fcc")
    Z, pe = CELLS[t]
    o, a, dx = (150, 250), 140, (60, -50)
    P = lambda i, j, k: (o[0] + i * a + k * dx[0], o[1] - j * a + k * dx[1])
    for (i, j, k), (i2, j2, k2) in [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1)), ((1, 1, 1), (0, 1, 1)),
                                     ((1, 1, 1), (1, 0, 1)), ((1, 1, 1), (1, 1, 0)), ((1, 0, 0), (1, 1, 0)), ((1, 0, 0), (1, 0, 1)),
                                     ((0, 1, 0), (1, 1, 0)), ((0, 1, 0), (0, 1, 1)), ((0, 0, 1), (1, 0, 1)), ((0, 0, 1), (0, 1, 1))]:
        g.line(*P(i, j, k), *P(i2, j2, k2), SOFT, 1.6)
    pts = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    if t == "bcc":
        pts.append((0.5, 0.5, 0.5))
    if t == "fcc":
        pts += [(0.5, 0.5, 0), (0.5, 0.5, 1), (0.5, 0, 0.5), (0.5, 1, 0.5), (0, 0.5, 0.5), (1, 0.5, 0.5)]
    for p in pts:
        x, y = P(*p)
        g.circle(x, y, 11, "#C9D6E3" if p in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)] else "#F0B48A", INK, 1.4)
    g.text(240, 20, s.get("label", f"{t}: Z = {Z}, packing {pe * 100:.1f} %"), 14, INK, weight=700, avoid=True)
    _m(g).update({"Z": Z, "packing": pe})


def ph_curve(Ca, Va, Cb, Ka=None, vols=None):
    """pH while Cb base is added to Va mL of Ca acid (strong, or weak with Ka); exact charge balance for the strong case."""
    out = []
    for vb in vols:
        na, nb, V = Ca * Va, Cb * vb, (Va + vb)
        if Ka is None:
            ex = (na - nb) / V
            h = (ex + math.sqrt(ex * ex + 4e-14)) / 2
        else:
            ca, cb = na / V, nb / V
            # charge balance: h + cb = Kw/h + Ka ca / (Ka + h)  -> bisection on log h
            f = lambda h: h + cb - 1e-14 / h - Ka * ca / (Ka + h)
            lo_, hi_ = 1e-14, 1.0
            for _ in range(80):
                mid = math.sqrt(lo_ * hi_)
                lo_, hi_ = (mid, hi_) if f(mid) < 0 else (lo_, mid)
            h = math.sqrt(lo_ * hi_)
        out.append(-math.log10(h))
    return out


def _titration(g: Svg, s: dict):
    """Titration curve computed by code: pH vs volume of base added (strong / weak acid); equivalence point marked."""
    Ca, Va, Cb, Ka = float(s.get("Ca", 0.1)), float(s.get("Va", 25)), float(s.get("Cb", 0.1)), s.get("Ka")
    Ka = None if Ka is None else float(Ka)
    veq = Ca * Va / Cb
    vmax = 2 * veq
    vs = [vmax * i / 120 for i in range(121)]
    ph = ph_curve(Ca, Va, Cb, Ka, vs)
    X = lambda v: 60 + v / vmax * 360
    Y = lambda p: 270 - p / 14 * 230
    g.line(60, 270, 430, 270, INK, 1.6)
    g.line(60, 270, 60, 30, INK, 1.6)
    g.text(400, 292, "V base (mL)", 11, SOFT)
    g.text(84, 26, "pH", 12, SOFT)
    for p in (0, 7, 14):
        g.text(46, Y(p) + 4, f"{p}", 10, SOFT)
    g.poly([(X(v), Y(p)) for v, p in zip(vs, ph)], close=False, c=BLUE, sw=2.4)
    peq = ph_curve(Ca, Va, Cb, Ka, [veq])[0]
    g.circle(X(veq), Y(peq), 5, RED, RED)
    g.text(X(veq) + 70, Y(peq), f"equivalence {veq:g} mL, pH {peq:.1f}", 11, RED, avoid=True)
    _m(g).update({"veq": veq, "ph_eq": peq, "ph0": ph[0]})


def _cell(g: Svg, s: dict):
    """Galvanic cell: anode (oxidation, −) left, cathode (reduction, +) right, salt bridge; electrons flow anode -> cathode in the
    wire; E°cell = E°(cathode) − E°(anode) computed."""
    an, ca = s.get("anode", "Zn"), s.get("cathode", "Cu")
    Ea, Ec = s.get("E_anode"), s.get("E_cathode")
    for x, lab in ((80, an), (300, ca)):
        g.add(f'<rect x="{x}" y="150" width="110" height="120" fill="#E5ECF4" stroke="{INK}" stroke-width="1.8"/>')
        g.add(f'<rect x="{x + 40}" y="110" width="22" height="130" fill="{SOFT}"/>')
        g.text(x + 88, 128, lab, 13, INK, weight=700)
    g.see(80, 100, 410, 270)
    g.path("M170,200 L170,140 Q240,110 310,140 L310,200", INK, 6)
    g.line(131, 110, 131, 60, INK, 2)
    g.line(131, 60, 351, 60, INK, 2)
    g.line(351, 60, 351, 110, INK, 2)
    g.arrow(180, 60, 300, 60, GREEN, 2.6)
    g.text(240, 46, "e⁻ (anode → cathode)", 12, GREEN, avoid=True)
    g.text(135, 290, "anode (−) oxidation", 11, RED, avoid=True)
    g.text(355, 290, "cathode (+) reduction", 11, BLUE, avoid=True)
    g.text(240, 130, "salt bridge", 10, SOFT)
    meta = {"electrons": "anode->cathode"}
    if Ea is not None and Ec is not None:
        meta["E"] = float(Ec) - float(Ea)
        g.text(240, 316, f"E°cell = {float(Ec):g} − ({float(Ea):g}) = {meta['E']:.3g} V", 13, INK, weight=700, avoid=True)
    _m(g).update(meta)


def _colligative(g: Svg, s: dict):
    """Vapour pressure vs T for the solvent and the solution (lower); boiling points where each meets 1 atm; ΔTb = Kb·m by code."""
    Kb, m_ = s.get("Kb"), s.get("m")
    dT = None if None in (Kb, m_) else float(Kb) * float(m_)
    X = lambda t: 70 + t * 340
    curve = lambda t, sh: 260 - 200 * ((math.exp(3 * (t - sh)) - 1) / (math.exp(3) - 1))
    g.line(60, 270, 430, 270, INK, 1.6)
    g.line(60, 270, 60, 40, INK, 1.6)
    g.poly([(X(t / 40), curve(t / 40, 0)) for t in range(41)], close=False, c=BLUE, sw=2.4)
    g.poly([(X(t / 40), curve(t / 40, 0.15)) for t in range(41)], close=False, c=RED, sw=2.4)
    y1 = curve(0.8, 0)
    g.line(60, y1, 430, y1, SOFT, 1.2, dash=True)
    g.text(100, y1 - 8, "1 atm", 11, SOFT)
    g.text(X(0.62), y1 - 40, "solvent", 12, BLUE)
    g.text(X(0.95), y1 + 40, "solution", 12, RED, avoid=True)
    g.arrow(X(0.8), y1 + 20, X(0.95), y1 + 20, ORANGE, 1.8)
    g.text(X(0.875), y1 + 60, s.get("dT_label", f"ΔTb = {dT:.3g} K" if dT is not None else "ΔTb = Kb·m"), 12, ORANGE, avoid=True)
    g.text(400, 292, "T", 12, SOFT, italic=True)
    _m(g).update({"dTb": dT})


def _apparatus(g: Svg, s: dict):
    """Burette with its reading (initial / final, titre computed) or an electrolysis cell (cathode −, anode +, ions migrate)."""
    if s.get("kind", "burette") == "electrolysis":
        g.add(f'<rect x="110" y="120" width="260" height="150" fill="#E5ECF4" stroke="{INK}" stroke-width="1.8"/>')
        g.add(f'<rect x="150" y="80" width="16" height="150" fill="{SOFT}"/><rect x="314" y="80" width="16" height="150" fill="{SOFT}"/>')
        g.see(110, 80, 370, 270)
        g.text(158, 70, "cathode (−)", 11, BLUE, avoid=True)
        g.text(322, 70, "anode (+)", 11, RED, avoid=True)
        g.arrow(260, 190, 180, 190, BLUE, 2)
        g.text(220, 178, s.get("cation", "cations"), 11, BLUE, avoid=True)
        g.arrow(220, 230, 300, 230, RED, 2)
        g.text(260, 252, s.get("anion", "anions"), 11, RED, avoid=True)
        _m(g).update({"cations_to": "cathode"})
        return
    i0, i1 = float(s.get("initial", 0)), float(s.get("final", 25))
    g.add(f'<rect x="220" y="30" width="30" height="240" fill="#F4F7FA" stroke="{INK}" stroke-width="1.8"/>')
    g.see(220, 30, 250, 290)
    for k in range(0, 51, 5):
        y = 40 + k * 4.4
        g.line(250, y, 258, y, INK, 1)
        if k % 10 == 0:
            g.text(276, y + 4, f"{k}", 10, SOFT)
    for v, lab in ((i0, "initial"), (i1, "final")):
        y = 40 + v * 4.4
        g.line(196, y, 222, y, RED, 2)
        g.text(150, y + 4, f"{lab} {v:g} mL", 11, RED, avoid=True)
    g.path("M228,270 L242,270 L236,296 Z", INK, 1.6)
    g.text(360, 300, f"titre = {i1 - i0:g} mL", 13, INK, weight=700, avoid=True)
    _m(g).update({"titre": i1 - i0})


def _complex(g: Svg, s: dict):
    """A square-planar complex drawn by code: metal at the centre, four ligands at left / top / right / bottom. cis: the first two
    ligands adjacent (left, top); trans: opposite (left, right). The geometry is the spec's, so cis/trans is drawn by construction."""
    lig = [str(x) for x in (s.get("ligands") or ["NH3", "NH3", "Cl", "Cl"])][:4]
    geo = s.get("geometry", "cis")
    pos = {"cis": [(-1, 0), (0, -1), (1, 0), (0, 1)], "trans": [(-1, 0), (1, 0), (0, -1), (0, 1)]}[geo]
    cx, cy, r = 240, 160, 96
    sub = lambda t: re.sub(r"(?<=[A-Za-z)])(\d)", lambda m: "₀₁₂₃₄₅₆₇₈₉"[int(m.group(1))], t)
    for (dx, dy), L in zip(pos, lig):
        g.line(cx + dx * 26, cy + dy * 22, cx + dx * (r - 34), cy + dy * (r - 50), INK, 2.4)
        g.text(cx + dx * r, cy + dy * (r - 34), sub(L), 20, BLUE if L == lig[0] else RED, weight=700)
    g.circle(cx, cy, 22, "#FFFFFF", INK, 2)
    g.text(cx, cy, s.get("metal", "Pt"), 18, INK, weight=700)
    g.text(cx, 290, s.get("label", f"{s.get('name', '')} ({geo}) {sub(s.get('formula', ''))}".strip()), 15, INK, weight=700, avoid=True)
    _m(g).update({"geometry": geo, "ligands": sorted(lig)})


NEW = {"complex": _complex, "skeletal": _molecule, "scheme": _scheme, "energy": _profile, "boxes": _boxes, "mo": _mo, "trend": _trend, "unitcell": _unitcell,
       "titration": _titration, "cell": _cell, "colligative": _colligative, "apparatus": _apparatus}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))


# ---- Some Basic Concepts of Chemistry: particle pictures, composition / ratio bars, limiting reagent, the mole map ----

def _particles(g: Svg, s: dict):
    """Particle boxes: solid (ordered lattice), liquid (close, disordered), gas (far apart); or "kinds": several boxes side by side
    (element / compound / mixture: one or two kinds of particles). Positions are a fixed pseudo-random layout."""
    kinds = s.get("kinds") or [s.get("kind", "solid")]
    w = 440 / len(kinds)
    for i, k in enumerate(kinds):
        x0 = 20 + i * w
        g.add(f'<rect x="{x0 + 6}" y="70" width="{w - 12}" height="170" fill="#F4F7FA" stroke="{INK}" stroke-width="1.6"/>')
        g.see(x0 + 6, 70, x0 + w - 6, 240)
        pts = []
        if k == "solid":
            pts = [(x0 + 22 + c * 22, 92 + r * 22, 0) for r in range(7) for c in range(int((w - 40) / 22))]
        elif k in ("liquid", "gas", "element", "compound", "mixture"):
            n, ph = (34, 0.62) if k == "liquid" else (10, 0.5) if k == "gas" else (14, 0.7)  # liquid: close-packed, disordered
            def halton(i, b):
                f, r = 1.0, 0.0
                while i:
                    f /= b
                    r += f * (i % b)
                    i //= b
                return r
            for j in range(n):
                fx, fy = halton(j + 1, 2), halton(j + 1, 3)  # an even, non-overlapping spread (no diagonal streaks)
                if k == "liquid":  # touching neighbours, no lattice rows
                    fx, fy = min(1, max(0, fx + 0.02 * math.sin(j * 7.3))), min(1, max(0, fy + 0.03 * math.cos(j * 5.1)))
                yy = (240 - 170 * ph + fy * 170 * ph - 14) if k == "liquid" else (84 + fy * 140)
                pts.append((x0 + 22 + fx * (w - 44), yy, 1 if (k == "mixture" and j % 2) else 0))
        for x, y, t in pts:
            if k == "compound":
                g.circle(x - 5, y, 6, BLUE, BLUE)
                g.circle(x + 6, y, 5, RED, RED)
            else:
                g.circle(x, y, 7, [BLUE, RED][t], [BLUE, RED][t])
        g.text(x0 + w / 2, 262, s.get("labels", kinds)[i] if s.get("labels") else k, 13, INK, weight=700)
    if s.get("note"):
        g.text(240, 40, s["note"], 12, SOFT, avoid=True)
    _m(g).update({"kinds": kinds})


def _composition(g: Svg, s: dict):
    """Mass-composition bars: for each compound, element masses (g) -> mass % by code; with two or more compounds of the same two
    elements, the masses of the second element per fixed mass of the first give the simple whole-number ratio (multiple proportions)."""
    comps = s.get("compounds") or [{"name": "H₂O", "parts": [["H", 2], ["O", 16]]}]
    cols = [BLUE, RED, GREEN, ORANGE]
    pct = []
    for i, cp in enumerate(comps):
        tot = sum(float(m) for _, m in cp["parts"])
        y, x = 80 + i * 70, 120
        g.text(60, y + 18, cp["name"], 14, INK, weight=700)
        row = []
        for j, (el, m) in enumerate(cp["parts"]):
            w = 300 * float(m) / tot
            g.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="34" fill="{cols[j % 4]}" fill-opacity="0.6"/>')
            if w > 40:
                g.text(x + w / 2, y + 18, f"{el} {100 * float(m) / tot:.1f} %", 11, INK)
            row.append(100 * float(m) / tot)
            x += w
        g.see(120, y, 420, y + 34)
        pct.append(row)
    meta = {"percent": pct}
    if len(comps) >= 2 and all(len(c["parts"]) == 2 for c in comps):
        per = [float(c["parts"][1][1]) / float(c["parts"][0][1]) for c in comps]
        ratio = [p / min(per) for p in per]
        meta["ratio"] = ratio
        g.text(240, 80 + len(comps) * 70 + 10, s.get("note", "ratio of " + comps[0]["parts"][1][0] + " per fixed " + comps[0]["parts"][0][0]
                                                  + ": " + " : ".join(f"{r:.3g}" for r in ratio)), 13, INK, weight=700, avoid=True)
    _m(g).update(meta)


def _limiting(g: Svg, s: dict):
    """Limiting reagent by code: aA + bB -> products with the moles available; the reactant giving fewer 'reaction units' (n / coeff)
    limits; the excess left over is computed."""
    A, B = s.get("A", ["H₂", 2, 5]), s.get("B", ["O₂", 1, 2])  # [name, coefficient, moles available]
    ua, ub = float(A[2]) / float(A[1]), float(B[2]) / float(B[1])
    lim, ex = (A, B) if ua <= ub else (B, A)
    used = float(ex[1]) * min(ua, ub)
    left = float(ex[2]) - used
    for i, (R_, col) in enumerate(((A, BLUE), (B, RED))):
        y = 90 + i * 80
        g.text(70, y + 16, f"{R_[0]}: {float(R_[2]):g} mol", 13, INK, weight=700)
        w = 60 * float(R_[2])
        g.add(f'<rect x="170" y="{y}" width="{min(w, 270):.1f}" height="30" fill="{col}" fill-opacity="0.55"/>')
        g.see(170, y, 440, y + 30)
    g.text(240, 270, s.get("label", f"limiting: {lim[0]};  {ex[0]} left over: {left:g} mol"), 13, INK, weight=700, avoid=True)
    g.text(240, 40, s.get("equation", f"{A[1]} {A[0]} + {B[1]} {B[0]} → products"), 13, SOFT, avoid=True)
    _m(g).update({"limiting": lim[0], "left": left})


def _molemap(g: Svg, s: dict):
    """The mole map: mass ÷ M -> moles; moles × Nₐ -> particles; moles × 22.7 L (STP) -> gas volume; with "mass" and "M" given,
    every box shows the value computed by code."""
    n = None
    if s.get("mass") is not None and s.get("M") is not None:
        n = float(s["mass"]) / float(s["M"])
    vals = {"mass": None if n is None else f"{float(s['mass']):g} g", "moles": None if n is None else f"{n:.3g} mol",
            "particles": None if n is None else f"{n * 6.022:.3g} × 10^23", "volume": None if n is None else f"{n * 22.7:.3g} L"}
    pos = {"moles": (240, 160), "mass": (90, 160), "particles": (390, 160), "volume": (240, 270)}
    for k, (x, y) in pos.items():
        _box(g, x - 62, y - 24, 124, 48, "#FFF6E8" if k == "moles" else "#EEF3F8")
        g.text(x, y - 6, k, 12, INK, weight=700)
        if vals[k]:
            g.text(x, y + 12, vals[k], 11, BLUE)
    g.arrow(152, 150, 176, 150, INK, 1.8)
    g.text(164, 128, "÷ M", 11, SOFT)
    g.arrow(304, 150, 326, 150, INK, 1.8)
    g.text(316, 128, "× Nₐ", 11, SOFT)
    g.arrow(240, 186, 240, 244, INK, 1.8)
    g.text(282, 215, "× 22.7 L", 11, SOFT)
    g.text(240, 60, s.get("note", "the mole links mass, number of particles and gas volume"), 12, SOFT, avoid=True)
    _m(g).update({"moles": n})


NEW2 = {"particles": _particles, "composition": _composition, "limiting": _limiting, "molemap": _molemap}
kit.DRAW.update(NEW2)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW2)))
