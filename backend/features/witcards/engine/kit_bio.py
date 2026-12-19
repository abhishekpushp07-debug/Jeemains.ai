"""Biology kit (root: code-drawn Biology families). Clean vector schematics; every ratio, count and curve is computed by code."""
import itertools
import re
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .kit_chem3 import _axes

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _gametes(geno: str) -> list[str]:
    """'AaBb' → ['AB', 'Ab', 'aB', 'ab'] (independent assortment)."""
    pairs = [geno[i:i + 2] for i in range(0, len(geno), 2)]
    return ["".join(t) for t in itertools.product(*[sorted(set(p), key=p.index) if p[0] != p[1] else [p[0]] for p in pairs])]


def _geno(x) -> str:
    """'Tt Rr', 'T t', 'TtRr ' -> 'TtRr' (the spec writer often spaces the allele pairs)."""
    return re.sub(r"[^A-Za-z]", "", str(x or "Aa")) or "Aa"


def _gametes_drawn(geno: str) -> list[str]:
    """Gametes as NCERT draws them: a homozygous pair still gives two (identical) gametes, so a monohybrid square is always 2 x 2."""
    pairs = [geno[i:i + 2] for i in range(0, len(geno) - 1, 2)]
    return ["".join(t) for t in itertools.product(*[[p[0], p[1]] for p in pairs])]


def _lowest(d: dict) -> dict:
    from functools import reduce
    from math import gcd
    k = reduce(gcd, d.values()) if d else 1
    return {a: v // k for a, v in d.items()}


def _norm(g):
    return "".join("".join(sorted(g[i:i + 2], key=lambda ch: (ch.lower(), ch.islower()))) for i in range(0, len(g), 2))


def _punnett(g: Svg, s: dict):
    """Punnett square for a mono- or dihybrid cross ("p1": "Aa", "p2": "Aa"): gametes, offspring genotypes and the phenotype ratio
    (dominant = upper-case allele present) by code."""
    p1, p2 = _geno(s.get("p1", "Aa")), _geno(s.get("p2", "Aa"))
    g1, g2 = _gametes_drawn(p1), _gametes_drawn(p2)  # iteration 98: NCERT draws TT x tt as a 2 x 2 square (T, T / t, t), never 1 x 1
    n1, n2 = len(g1), len(g2)
    cell = min(60, 220 // max(n1, n2))
    x0, y0 = 240 - n2 * cell / 2, 70
    kids = []
    for j, ga in enumerate(g2):
        g.text(x0 + j * cell + cell / 2, y0 - 10, ga, 13, BLUE, weight=700)
    for i, gb in enumerate(g1):
        g.text(x0 - 12, y0 + i * cell + cell / 2 + 5, gb, 13, RED, "end", weight=700)
        for j, ga in enumerate(g2):
            kid = _norm("".join(gb[k] + ga[k] for k in range(len(gb))))
            kids.append(kid)
            g.add(f'<rect x="{x0 + j * cell:.1f}" y="{y0 + i * cell:.1f}" width="{cell}" height="{cell}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
            g.text(x0 + j * cell + cell / 2, y0 + i * cell + cell / 2 + 4, kid, 11 if len(kid) > 2 else 13, INK, weight=700)
    ph = {}
    for k in kids:
        key = "".join(("dom " if any(ch.isupper() for ch in k[i:i + 2]) else "rec ") + k[i].upper() for i in range(0, len(k), 2))
        ph[key] = ph.get(key, 0) + 1
    gt = {}
    for k in kids:
        gt[k] = gt.get(k, 0) + 1
    order = sorted(ph.items(), key=lambda t: (-t[1], t[0]))
    g.text(240, 34, f"{p1} × {p2}", 14, INK, weight=700)
    lo_ph, lo_gt = _lowest(dict(order)), _lowest(gt)
    ratio = " : ".join(str(v) for v in lo_ph.values()) if len(lo_ph) > 1 else "all " + next(iter(lo_ph)).replace("dom ", "dominant ").replace("rec ", "recessive ")
    y = y0 + n1 * cell + 26
    if len(gt) <= 4:
        g.text(240, y, "genotypes " + (" : ".join(f"{v} {k}" for k, v in sorted(lo_gt.items(), key=lambda t: t[0])) if len(lo_gt) > 1
                                       else f"all {next(iter(lo_gt))}"), 12, SOFT)
        y += 22
    g.text(240, y, f"phenotype ratio {ratio}" if len(lo_ph) > 1 else f"phenotype {ratio}", 14, RED, weight=700)
    _m(g).update({"phenotypes": _lowest(dict(order)), "genotypes": _lowest(gt)})  # ratios in lowest terms (drawn cells may repeat)


def _pedigree(g: Svg, s: dict):
    """Pedigree chart: squares = males, circles = females, filled = affected; a mating line and the children of each couple.
    "gens": [[["M", 1], ["F", 0]], [["M", 0], ["F", 1], ["M", 1]]] (first generation is one couple)."""
    gens = s.get("gens") or [[["M", 0], ["F", 0]], [["M", 1], ["F", 0], ["M", 0]]]
    ys = [80, 200]
    pos = []
    for gi, row in enumerate(gens[:2]):
        n = len(row)
        xs = [240 + (k - (n - 1) / 2) * 90 for k in range(n)]
        pos.append(xs)
        for (sex, aff), x in zip(row, xs):
            fill = INK if int(aff) else "#FFFFFF"
            if sex == "M":
                g.add(f'<rect x="{x - 16}" y="{ys[gi] - 16}" width="32" height="32" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
            else:
                g.add(f'<circle cx="{x}" cy="{ys[gi]}" r="17" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
    if len(pos) > 1 and len(pos[0]) >= 2:
        a, b = pos[0][0], pos[0][1]
        g.line(a + 17, ys[0], b - 17, ys[0], INK, 2)
        mid = (a + b) / 2
        g.line(mid, ys[0], mid, 140, INK, 2), g.line(pos[1][0], 140, pos[1][-1], 140, INK, 2)
        for x in pos[1]:
            g.line(x, 140, x, ys[1] - 17, INK, 2)
    g.text(70, 84, "I", 14, SOFT, weight=700), g.text(70, 204, "II", 14, SOFT, weight=700)
    g.text(240, 270, "□ male  ○ female  ■● affected", 12, SOFT)
    par = [int(a) for _, a in gens[0][:2]]
    kids = [int(a) for _, a in gens[1]] if len(gens) > 1 else []
    cap = ("affected child of two unaffected parents → recessive trait" if not any(par) and any(kids) else
           "affected individuals are shaded")  # computed from the chart, never asserted by the drafter
    g.text(240, 296, cap, 12, RED, weight=700)


ORG = {"nucleus": (0.5, 0.5, 34, BLUE), "mitochondrion": (0.25, 0.3, 14, ORANGE), "ribosomes": (0.72, 0.28, 4, INK), "ER": (0.68, 0.62, 12, GREEN),
       "Golgi": (0.3, 0.7, 12, RED), "chloroplast": (0.78, 0.45, 14, GREEN), "vacuole": (0.4, 0.42, 30, BLUE), "lysosome": (0.62, 0.78, 8, RED)}


def _bcell(g: Svg, s: dict):
    """Schematic animal or plant cell (clean vector, not to scale): wall / membrane, nucleus and organelles labelled; the organelle the
    card is about is highlighted. Plant: cell wall, chloroplasts, large central vacuole; animal: no wall, small vacuoles, lysosomes."""
    kind, hl = s.get("kind", "animal"), s.get("highlight")
    x0, y0, W, H = 90, 40, 300, 220
    if kind == "plant":
        g.add(f'<rect x="{x0 - 8}" y="{y0 - 8}" width="{W + 16}" height="{H + 16}" rx="10" fill="none" stroke="{GREEN}" stroke-width="5"/>')
        g.add(f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" rx="8" fill="#F3FAF1" stroke="{INK}" stroke-width="2"/>')
        names = ["vacuole", "nucleus", "chloroplast", "mitochondrion", "ER", "Golgi", "ribosomes"]
    else:
        g.add(f'<ellipse cx="{x0 + W / 2}" cy="{y0 + H / 2}" rx="{W / 2}" ry="{H / 2}" fill="#FBF6EE" stroke="{INK}" stroke-width="2"/>')
        names = ["nucleus", "mitochondrion", "ER", "Golgi", "lysosome", "ribosomes"]
    lab = []
    for nm in names:
        fx, fy, r, c = ORG[nm]
        if kind == "plant":
            fx, fy, r = {"vacuole": (0.55, 0.5, 58), "nucleus": (0.15, 0.72, 24), "mitochondrion": (0.15, 0.24, 12), "chloroplast": (0.88, 0.24, 13),
                         "ER": (0.88, 0.76, 12), "Golgi": (0.35, 0.9, 10), "ribosomes": (0.32, 0.08, 4)}.get(nm, (fx, fy, r))
        cx, cy = x0 + fx * W, y0 + fy * H
        op = 0.55 if nm == hl else 0.25
        if nm == "ribosomes":
            for k in range(6):
                g.circle(cx + (k % 3) * 9, cy + (k // 3) * 9, 2.5, INK, INK)
        elif nm in ("mitochondrion", "chloroplast"):
            g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 1.6}" ry="{r}" fill="{c}" fill-opacity="{op}" stroke="{c}" stroke-width="{3 if nm == hl else 1.6}"/>')
        else:
            g.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" fill-opacity="{op}" stroke="{c}" stroke-width="{3 if nm == hl else 1.6}"/>')
        lab.append((nm, cx, cy, c))
    for k, (nm, cx, cy, c) in enumerate(sorted(lab, key=lambda t: t[2])):
        side = 1 if cx > x0 + W / 2 else -1
        tx = x0 + W + 30 if side > 0 else x0 - 30
        ty = 40 + k * 36
        g.line(cx, cy, tx - side * 4, ty - 4, SOFT, 1)
        g.text(tx, ty, nm, 11, RED if nm == hl else INK, "start" if side > 0 else "end", weight=700 if nm == hl else 500)
    g.text(240, 300, f"{kind} cell (schematic)" + (" — cell wall, chloroplasts, large vacuole" if kind == "plant" else " — no cell wall"), 12, SOFT)


PHASES = ["interphase", "prophase", "metaphase", "anaphase", "telophase"]


def _mitosis(g: Svg, s: dict):
    """Stages of mitosis drawn schematically (2n = 4): chromosomes condense, align at the plate, chromatids separate, two nuclei form;
    the card's stage is outlined."""
    hl = s.get("stage")
    for k, ph in enumerate(PHASES):
        cx, cy = 56 + k * 92, 150
        g.add(f'<circle cx="{cx}" cy="{cy}" r="40" fill="#F6F1E8" stroke="{RED if ph == hl else INK}" stroke-width="{3.5 if ph == hl else 1.6}"/>')
        if ph == "interphase":
            g.circle(cx, cy, 18, "none", BLUE, 1.6), g.path(f"M {cx - 10} {cy} q 5 -8 10 0 t 10 0", BLUE, 1.4)
        elif ph == "prophase":
            for j in range(4):
                g.line(cx - 14 + j * 9, cy - 10, cx - 10 + j * 9, cy + 10, BLUE, 3)
        elif ph == "metaphase":
            g.line(cx, cy - 32, cx, cy + 32, SOFT, 1, dash=True)
            for j in range(4):
                g.line(cx - 6, cy - 18 + j * 12, cx + 6, cy - 18 + j * 12, BLUE, 3)
        elif ph == "anaphase":
            for j in range(4):
                g.line(cx - 22, cy - 15 + j * 10, cx - 12, cy - 15 + j * 10, BLUE, 3), g.line(cx + 12, cy - 15 + j * 10, cx + 22, cy - 15 + j * 10, BLUE, 3)
            g.arrow(cx - 6, cy + 26, cx - 24, cy + 26, ORANGE, 1.6), g.arrow(cx + 6, cy + 26, cx + 24, cy + 26, ORANGE, 1.6)
        else:
            g.line(cx, cy - 40, cx, cy + 40, INK, 1.2, dash=True)
            g.circle(cx - 18, cy, 11, "none", BLUE, 1.6), g.circle(cx + 18, cy, 11, "none", BLUE, 1.6)
        g.text(cx, 212, ph, 11, RED if ph == hl else INK, weight=700 if ph == hl else 500)
    g.text(240, 60, "mitosis: one diploid cell → two identical diploid cells", 13, INK, weight=700)


COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}


def _dnapair(g: Svg, s: dict):
    """DNA base pairing: the complementary strand (A–T two H-bonds, G–C three) and %GC computed from the given 5′→3′ strand."""
    seq = "".join(ch for ch in str(s.get("seq", "ATGCGTAC")).upper() if ch in COMP)[:12] or "ATGC"
    n = len(seq)
    w = min(34, 380 / n)
    for k, b in enumerate(seq):
        x = 240 + (k - (n - 1) / 2) * w
        c = COMP[b]
        g.text(x, 110, b, 16, BLUE, weight=700), g.text(x, 200, c, 16, RED, weight=700)
        for j in range(2 if b in "AT" else 3):
            g.line(x - 4 + j * 4, 122, x - 4 + j * 4, 180, SOFT, 1, dash=True)
    g.text(46, 110, "5′", 12, SOFT, "end"), g.text(434, 110, "3′", 12, SOFT, "start"), g.text(46, 200, "3′", 12, SOFT, "end"), g.text(434, 200, "5′", 12, SOFT, "start")
    gc = 100 * sum(1 for b in seq if b in "GC") / n
    hb = sum(2 if b in "AT" else 3 for b in seq)
    g.text(240, 60, "complementary, antiparallel strands", 14, INK, weight=700)
    g.text(240, 260, f"G + C = {gc:.0f} %, hydrogen bonds = {hb} (A=T: 2, G≡C: 3)", 13, RED, weight=700)
    _m(g).update({"complement": "".join(COMP[b] for b in seq), "gc": gc, "hbonds": hb})


def _pyramid(g: Svg, s: dict):
    """Energy pyramid with the 10 % law: energy at each trophic level computed from the producers' energy."""
    E0 = float(s.get("E0", 10000))
    lv = s.get("levels") or ["producers", "primary consumers", "secondary consumers", "tertiary consumers"]
    for k, name in enumerate(lv):
        e = E0 * 0.1 ** k
        w = 360 - k * 80
        y = 240 - k * 50
        g.add(f'<rect x="{240 - w / 2}" y="{y - 40}" width="{w}" height="44" fill="{GREEN}" fill-opacity="{0.75 - k * 0.15:.2f}" stroke="{INK}" stroke-width="1.2"/>')
        g.text(240, y - 20, name, 11, INK, weight=700), g.text(240, y - 4, f"{e:g} J", 11, INK)
    g.text(240, 290, "10 % law: about 10 % of energy passes to the next level", 13, RED, weight=700)


def _popgrowth(g: Svg, s: dict):
    """Population growth computed: exponential dN/dt = rN (J curve) and logistic dN/dt = rN(1 − N/K) (S curve) from N₀, r, K."""
    N0, r, K = float(s.get("N0", 10)), float(s.get("r", 0.5)), float(s.get("K", 500))
    T = float(s.get("t", 20))
    ts = [T * i / 200 for i in range(201)]
    exp_ = [N0 * math.exp(r * t) for t in ts]
    log_ = [K / (1 + (K - N0) / N0 * math.exp(-r * t)) for t in ts]
    top = K * 1.5
    X, Y = _axes(g, 60, 40, 370, 210, (0, T), (0, top), "time", "N")
    g.poly([(X(t), Y(n)) for t, n in zip(ts, exp_) if n <= top], close=False, c=RED, sw=2.2)
    g.poly([(X(t), Y(n)) for t, n in zip(ts, log_)], close=False, c=BLUE, sw=2.2)
    g.line(60, Y(K), 430, Y(K), SOFT, 1, dash=True), g.text(426, Y(K) - 6, f"K = {K:g}", 11, SOFT, "end")
    g.text(150, 70, "exponential (J)", 12, RED, weight=700), g.text(330, Y(K) + 22, "logistic (S)", 12, BLUE, weight=700)
    g.text(240, 300, f"N₀ = {N0:g}, r = {r:g}: logistic levels off at the carrying capacity K", 12, INK, weight=700)


def _hardy(g: Svg, s: dict):
    """Hardy–Weinberg: from q² (recessive phenotype frequency) or p, the frequencies p², 2pq, q² computed (they sum to 1)."""
    if s.get("q2") is not None:
        q = math.sqrt(float(s["q2"]))
    else:
        q = 1 - float(s.get("p", 0.7))
    p = 1 - q
    vals = [("AA  p²", p * p, BLUE), ("Aa  2pq", 2 * p * q, GREEN), ("aa  q²", q * q, RED)]
    for k, (n, v, c) in enumerate(vals):
        x = 110 + k * 130
        hgt = 180 * v
        g.add(f'<rect x="{x - 32}" y="{240 - hgt:.1f}" width="64" height="{max(2, hgt):.1f}" fill="{c}" fill-opacity="0.8"/>')
        g.text(x, 232 - hgt, f"{v:.3g}", 12, c, weight=700), g.text(x, 262, n, 12, INK, weight=700)
    g.text(240, 40, f"p = {p:.3g}, q = {q:.3g}  (p + q = 1)", 14, INK, weight=700)
    g.text(240, 292, "p² + 2pq + q² = 1", 13, RED, weight=700)
    _m(g).update({"p": p, "q": q, "het": 2 * p * q})


NEW = {"punnett": _punnett, "pedigree": _pedigree, "bcell": _bcell, "mitosis": _mitosis, "dnapair": _dnapair, "pyramid": _pyramid,
       "popgrowth": _popgrowth, "hardy": _hardy}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
