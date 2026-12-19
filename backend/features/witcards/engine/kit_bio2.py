"""Biology kit 2 (root, 18 Dec: so the chapters under 70 % can be drawn exactly). Incomplete dominance / codominance, ABO blood groups,
sex-determination schemes, the replication fork, the central dogma with a real codon table, the lac operon on / off, the cell-cycle wheel
with phase proportions, mitosis / meiosis stage strips with 2n / n and C values, food chains (10 % law) and number pyramids. All ratios,
counts, codons and proportions are computed by code."""
import itertools
import math
import re

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
PINK, PALE = "#E7A1B0", "#F5F1E8"


def _ratio(counts: dict) -> str:
    g = math.gcd(*counts.values()) or 1
    return " : ".join(str(v // g) for v in counts.values())


def _box(g, x, y, w, h, fill="#FFFFFF", c=INK):
    g.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{c}" stroke-width="1.6"/>')


def _dominance(g: Svg, s: dict):
    """Incomplete dominance (RR red × rr white → Rr pink; F₂ 1 RR : 2 Rr : 1 rr = 1 red : 2 pink : 1 white, phenotype ratio = genotype
    ratio) or codominance (IᴬIᴮ shows both; F₂ 1 : 2 : 1). The F₂ square and both ratios by code."""
    kind = s.get("kind", "incomplete")
    a, b = ("R", "r") if kind == "incomplete" else ("A", "B")
    look = {a + a: ("red" if kind == "incomplete" else "A only", RED), a + b: ("pink" if kind == "incomplete" else "A and B", PINK if kind == "incomplete" else ORANGE),
            b + b: ("white" if kind == "incomplete" else "B only", PALE)}
    x0, y0, c = 150, 60, 80
    g.text(x0 + c, y0 - 12, f"F₁ {a}{b} × {a}{b}", 12, INK, weight=700)
    counts: dict = {}
    for i, gi in enumerate((a, b)):
        g.text(x0 - 16, y0 + 18 + c * i + c / 2, gi, 14, BLUE, weight=700)
        g.text(x0 + c * i + c / 2, y0 + 10, gi, 14, BLUE, weight=700)
        for j, gj in enumerate((a, b)):
            geno = "".join(sorted(gi + gj, key=lambda z: (a, b).index(z)))
            name, col = look[geno]
            counts[geno] = counts.get(geno, 0) + 1
            _box(g, x0 + c * j, y0 + 20 + c * i, c, c, col)
            g.text(x0 + c * j + c / 2, y0 + 20 + c * i + c / 2 + 2, geno, 14, INK, weight=800)
            g.text(x0 + c * j + c / 2, y0 + 20 + c * i + c / 2 + 18, name, 10, INK)
    order = [a + a, a + b, b + b]
    g.text(240, 282, "genotypes " + " : ".join(f"{counts[k]} {k}" for k in order) + "   phenotypes " + " : ".join(f"{counts[k]} {look[k][0]}" for k in order), 11, INK, weight=700)
    g.text(240, 304, f"{'incomplete dominance' if kind == 'incomplete' else 'codominance'}: phenotype ratio = genotype ratio = {_ratio({k: counts[k] for k in order})}", 12, RED, weight=700)
    _m(g).update({"ratio": [counts[k] for k in order]})


ABO = {"IAIA": "A", "IAi": "A", "IBIB": "B", "IBi": "B", "IAIB": "AB", "ii": "O"}


def _alleles(geno: str) -> list[str]:
    return re.findall(r"IA|IB|i", geno)


def _abo(g: Svg, s: dict):
    """ABO blood groups (multiple alleles Iᴬ, Iᴮ, i; Iᴬ and Iᴮ codominant, both dominant over i): the cross of the two parents' genotypes,
    every child genotype with its blood group and the group ratio by code."""
    p1, p2 = s.get("p1", "IAi"), s.get("p2", "IBi")
    g1, g2 = _alleles(p1), _alleles(p2)
    x0, y0, c = 150, 60, 80
    pretty = lambda z: z.replace("IA", "Iᴬ").replace("IB", "Iᴮ")  # noqa: E731
    g.text(x0 + c, y0 - 12, f"{pretty(p1)} ({ABO.get(_key(p1), '?')}) × {pretty(p2)} ({ABO.get(_key(p2), '?')})", 12, INK, weight=700)
    tally: dict = {}
    for i, x in enumerate(g1):
        g.text(x0 - 18, y0 + 20 + c * i + c / 2 + 4, pretty(x), 13, BLUE, weight=700)
        for j, y in enumerate(g2):
            if i == 0:
                g.text(x0 + c * j + c / 2, y0 + 10, pretty(y), 13, BLUE, weight=700)
            k = _key(x + y)
            grp = ABO[k]
            tally[grp] = tally.get(grp, 0) + 1
            _box(g, x0 + c * j, y0 + 20 + c * i, c, c, {"A": "#F3D5D1", "B": "#DCEBF7", "AB": "#E9DDF5", "O": PALE}[grp])
            g.text(x0 + c * j + c / 2, y0 + 20 + c * i + c / 2, pretty(k), 13, INK, weight=800)
            g.text(x0 + c * j + c / 2, y0 + 20 + c * i + c / 2 + 18, f"group {grp}", 10, INK)
    tot = sum(tally.values())
    g.text(240, 296, "children: " + ", ".join(f"{k} {v}/{tot}" for k, v in sorted(tally.items())), 13, RED, weight=700)
    _m(g).update({"groups": tally})


def _key(geno: str) -> str:
    al = sorted(re.findall(r"IA|IB|i", geno), key=lambda z: ("IA", "IB", "i").index(z))
    return "".join(al)


def _sexdet(g: Svg, s: dict):
    """Sex determination: XX–XY (humans, Drosophila: male heterogametic), XX–XO (grasshopper), ZW–ZZ (birds: female heterogametic) or
    haplodiploidy (honey bee: fertilised egg 2n → female, unfertilised n → male). Parents, gametes and the offspring ratio by code."""
    kind = s.get("kind", "XY")
    sch = {"XY": (("XX", "female"), ("XY", "male"), ["X"], ["X", "Y"]), "XO": (("XX", "female"), ("XO", "male"), ["X"], ["X", "O"]),
           "ZW": (("ZW", "female"), ("ZZ", "male"), ["Z", "W"], ["Z"])}
    if kind == "haplodiploid":
        _box(g, 60, 60, 150, 50, "#F3D5D1"), g.text(135, 90, "queen 2n = 32", 12, INK, weight=700)
        _box(g, 270, 60, 150, 50, "#DCEBF7"), g.text(345, 90, "drone n = 16", 12, INK, weight=700)
        g.arrow(135, 112, 135, 160, INK, 2), g.arrow(345, 112, 160, 160, INK, 2), g.arrow(150, 112, 330, 160, INK, 2)
        _box(g, 60, 165, 150, 50, "#F3D5D1"), g.text(135, 195, "fertilised egg 2n", 12, INK, weight=700)
        _box(g, 270, 165, 150, 50, "#DCEBF7"), g.text(345, 195, "unfertilised egg n", 12, INK, weight=700)
        g.text(135, 240, "→ female (queen / worker)", 11, RED, weight=700), g.text(345, 240, "→ male (drone, parthenogenesis)", 11, RED, weight=700)
        g.text(240, 296, "haplodiploidy: the number of chromosome sets decides the sex", 12, INK, weight=700)
        _m(g).update({"ratio": None})
        return
    (fg, fs), (mg, ms), fgam, mgam = sch.get(kind, sch["XY"])
    _box(g, 60, 50, 140, 44, "#F3D5D1"), g.text(130, 77, f"{fs} {fg}", 13, INK, weight=700)
    _box(g, 280, 50, 140, 44, "#DCEBF7"), g.text(350, 77, f"{ms} {mg}", 13, INK, weight=700)
    for k, x in enumerate(fgam):
        g.circle(110 + 40 * k, 130, 16, "#FFFFFF", RED, 2), g.text(110 + 40 * k, 135, x, 12, RED, weight=700)
    for k, x in enumerate(mgam):
        g.circle(330 + 40 * k, 130, 16, "#FFFFFF", BLUE, 2), g.text(330 + 40 * k, 135, x, 12, BLUE, weight=700)
    kids = [("".join(sorted(a + b, key=lambda z: "XZWYO".index(z)))) for a, b in itertools.product(fgam, mgam)]
    sexes = [fs if k == fg else ms for k in kids]
    for k, (kid, sx) in enumerate(zip(kids, sexes)):
        x = 240 + (k - (len(kids) - 1) / 2) * 120
        _box(g, x - 50, 180, 100, 46, "#F3D5D1" if sx == fs else "#DCEBF7")
        g.text(x, 202, kid, 13, INK, weight=800), g.text(x, 219, sx, 10, INK)
    het = "male" if kind in ("XY", "XO") else "female"
    nf, nm = sexes.count(fs), sexes.count(ms)
    g.text(240, 270, f"gametes: {fs} {'/'.join(fgam)}, {ms} {'/'.join(mgam)} → offspring {fs} : {ms} = {nf} : {nm}", 12, INK, weight=700)
    g.text(240, 294, f"{kind} type: the {het} is heterogametic and decides the sex of the offspring", 12, RED, weight=700)
    _m(g).update({"ratio": (nf, nm)})


def _repfork(g: Svg, s: dict):
    """DNA replication fork: helicase opens the helix, the leading strand is made continuously towards the fork, the lagging strand
    discontinuously as Okazaki fragments joined by ligase; DNA polymerase works only 5′ → 3′, every new strand is antiparallel."""
    g.line(30, 150, 170, 150, INK, 3), g.line(30, 162, 170, 162, INK, 3)
    g.line(170, 150, 440, 80, BLUE, 3), g.line(170, 162, 440, 232, RED, 3)
    g.circle(172, 156, 14, ORANGE, ORANGE), g.text(172, 128, "helicase", 11, ORANGE, weight=700)
    g.arrow(420, 96, 200, 153, BLUE, 2.4)  # leading: continuous towards the fork
    g.text(330, 64, "3′", 11, BLUE, weight=700), g.text(452, 84, "5′", 11, BLUE, "start", weight=700)
    g.text(300, 108, "leading strand (continuous)", 11, BLUE, weight=700, avoid=True)
    for k in range(3):  # lagging: Okazaki fragments, each made away from the fork
        x1 = 210 + 75 * k
        y1 = 162 + (x1 - 170) * (70 / 270) + 12
        g.arrow(x1, y1, x1 + 55, y1 + 55 * (70 / 270), RED, 2.4)
    g.text(330, 262, "lagging strand: Okazaki fragments, joined by DNA ligase", 11, RED, weight=700)
    g.text(452, 236, "3′", 11, RED, "start", weight=700)
    g.text(100, 138, "parent helix", 11, SOFT, weight=700)
    g.text(240, 300, "DNA polymerase adds nucleotides only 5′ → 3′; replication is semi-conservative", 12, INK, weight=700)
    _m(g).update({})


CODON = {}
_b = "UCAG"
_aa = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
for _i, (_x, _y, _z) in enumerate(itertools.product(_b, _b, _b)):
    CODON[_x + _y + _z] = _aa[_i]
AA3 = {"F": "Phe", "L": "Leu", "S": "Ser", "Y": "Tyr", "*": "Stop", "C": "Cys", "W": "Trp", "P": "Pro", "H": "His", "Q": "Gln", "R": "Arg",
       "I": "Ile", "M": "Met", "T": "Thr", "N": "Asn", "K": "Lys", "V": "Val", "A": "Ala", "D": "Asp", "E": "Glu", "G": "Gly"}


def _dogma(g: Svg, s: dict):
    """The central dogma DNA → (transcription) → mRNA → (translation) → protein. With "coding" (the coding strand 5′→3′) the mRNA (T → U)
    and the amino acids are read from the standard codon table by code (AUG start, UAA / UAG / UGA stop)."""
    coding = "".join(ch for ch in str(s.get("coding") or "ATGTTTGGCTAA").upper() if ch in "ATGC")[:24]
    mrna = coding.replace("T", "U")
    aas = []
    for k in range(0, len(mrna) - 2, 3):
        a = CODON[mrna[k:k + 3]]
        aas.append(AA3[a])
        if a == "*":
            break
    for k, (lab, col) in enumerate((("DNA", BLUE), ("mRNA", ORANGE), ("protein", RED))):
        _box(g, 30 + 160 * k, 50, 100, 44, "#FFFFFF", col)
        g.text(80 + 160 * k, 77, lab, 13, col, weight=800)
        if k < 2:
            g.arrow(132 + 160 * k, 72, 188 + 160 * k, 72, INK, 2)
            g.text(160 + 160 * k, 112, ("transcription", "translation")[k], 10, SOFT, weight=700)
    if s.get("reverse"):
        g.add('<path d="M 190 96 Q 130 140 80 96" fill="none" stroke="#C26A1B" stroke-width="2" stroke-dasharray="5 4"/>')
        g.text(130, 150, "reverse transcription (retroviruses)", 10, ORANGE, weight=700)
    g.text(240, 186, f"coding strand 5′ {coding} 3′", 12, BLUE, weight=700)
    g.text(240, 212, f"mRNA 5′ {mrna} 3′", 12, ORANGE, weight=700)
    g.text(240, 238, "codons " + " ".join(mrna[k:k + 3] for k in range(0, len(aas) * 3, 3)), 12, INK, weight=700)
    g.text(240, 266, "protein " + "–".join(aas), 13, RED, weight=700)
    g.text(240, 300, "mRNA = coding strand with U for T; one codon (3 bases) → one amino acid", 11, SOFT)
    _m(g).update({"mrna": mrna, "aa": aas})


def _lacoperon(g: Svg, s: dict):
    """The lac operon (inducible): i gene makes the repressor; without lactose the repressor sits on the operator and RNA polymerase is
    blocked (off); lactose (allolactose, the inducer) binds the repressor, which leaves the operator, and z, y, a are transcribed (on)."""
    on = bool(s.get("lactose", False))
    genes = [("i", 40, 60), ("p", 110, 40), ("o", 152, 40), ("z", 196, 80), ("y", 280, 70), ("a", 354, 70)]
    g.line(20, 196, 460, 196, INK, 2)  # the DNA under the genes
    for name, x, w in genes:
        _box(g, x, 150, w, 40, "#DCEBF7" if name in "zya" else "#F5F1E8")
        g.text(x + w / 2, 175, name, 14, INK, weight=800)
    g.circle(70, 120, 16, RED, RED), g.text(70, 96, "repressor", 10, RED, weight=700)
    g.arrow(70, 150, 70, 138, RED, 1.6)
    if on:
        g.circle(100, 100, 7, GREEN, GREEN), g.text(118, 96, "lactose (inducer)", 10, GREEN, "start", weight=700)
        g.circle(130, 132, 14, BLUE, BLUE), g.text(130, 118, "RNA pol", 10, BLUE, weight=700)
        g.arrow(160, 214, 420, 214, ORANGE, 2.4), g.text(290, 236, "mRNA: β-galactosidase, permease, transacetylase", 11, ORANGE, weight=700)
        verdict = "lactose present: inducer frees the operator → structural genes ON"
    else:
        g.circle(170, 140, 12, RED, RED)
        g.circle(126, 132, 14, BLUE, BLUE), g.text(126, 108, "RNA pol blocked", 10, BLUE, weight=700)
        g.text(290, 226, "no transcription of z, y, a", 11, SOFT, weight=700)
        verdict = "no lactose: repressor bound to the operator → structural genes OFF"
    g.text(240, 290, verdict, 12, RED, weight=700)
    _m(g).update({"on": on})


def _cellcycle(g: Svg, s: dict):
    """The cell-cycle wheel: G₁, S, G₂ (interphase) and M with their shares of the cycle computed from the card's hours (a human cell in
    culture: 24 h, M ≈ 1 h, i.e. interphase > 95 %); cells leaving G₁ enter the quiescent G₀."""
    ph = s.get("hours") or {"G1": 11, "S": 8, "G2": 4, "M": 1}
    tot = sum(float(v) for v in ph.values())
    cx, cy, r = 170, 160, 110
    a0 = -90.0
    cols = {"G1": "#DCEBF7", "S": "#F3D5D1", "G2": "#E2F0D9", "M": "#F7E3B5"}
    for k, v in ph.items():
        a1 = a0 + 360 * float(v) / tot
        x1, y1 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x2, y2 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        g.add(f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} A {r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {x2:.1f} {y2:.1f} Z" fill="{cols.get(k, "#EEE")}" stroke="#1F2A37" stroke-width="1.5"/>')
        mid = math.radians((a0 + a1) / 2)
        if float(v) / tot > 0.08:
            g.text(cx + 0.62 * r * math.cos(mid), cy + 0.62 * r * math.sin(mid) + 4, k.replace("1", "₁").replace("2", "₂"), 13, INK, weight=800)
        a0 = a1
    y = 70
    for k, v in ph.items():
        g.text(470, y, f"{k.replace('1', '₁').replace('2', '₂')}: {fmt(float(v))} h = {100 * float(v) / tot:.1f} %", 12, INK, "end", weight=700)
        y += 24
    inter = sum(float(v) for k, v in ph.items() if k != "M")
    g.text(470, y + 8, f"interphase {100 * inter / tot:.1f} %", 12, RED, "end", weight=700)
    g.text(240, 300, f"one cycle = {fmt(tot)} h; G₁ cells may leave to G₀ (quiescent)", 12, INK, weight=700)
    _m(g).update({"shares": {k: float(v) / tot for k, v in ph.items()}})


fmt = lambda x: f"{x:.3g}"  # noqa: E731


def _divstrip(g: Svg, s: dict):
    """Mitosis or meiosis as a strip of stages with the chromosome number and the DNA content computed for a cell of 2n (C = DNA of one
    haploid set): mitosis keeps 2n (4C after S → 2C daughters); meiosis I halves 2n → n (reductional), meiosis II separates chromatids."""
    div = s.get("division", "meiosis")
    n2 = int(s.get("n2", 4))
    if div == "mitosis":
        st = [("G₁", n2, 2, 1), ("after S", n2, 4, 2), ("metaphase", n2, 4, 2), ("anaphase", 2 * n2, 4, 1), ("daughters", n2, 2, 1)]
    else:
        st = [("G₁", n2, 2, 1), ("after S", n2, 4, 2), ("meiosis I end", n2 // 2, 2, 2), ("metaphase II", n2 // 2, 2, 2), ("4 gametes", n2 // 2, 1, 1)]
    w = 88
    for k, (lab, chrom, c, ct) in enumerate(st):
        x = 12 + k * (w + 4)
        _box(g, x, 60, w, 130, "#FFFFFF")
        g.text(x + w / 2, 80, lab, 10, INK, weight=700)
        shown = min(chrom, 8)
        for j in range(shown):
            cx, cy = x + 16 + (j % 4) * 19, 110 + (j // 4) * 34
            dbl = ct == 2  # two sister chromatids per chromosome
            g.line(cx, cy - 10, cx, cy + 10, RED if j % 2 else BLUE, 3)
            if dbl:
                g.line(cx + 5, cy - 10, cx + 5, cy + 10, RED if j % 2 else BLUE, 3)
        g.text(x + w / 2, 206, f"{chrom} chr", 11, INK, weight=700)
        g.text(x + w / 2, 222, f"{c}C", 11, ORANGE, weight=700)
    g.text(240, 270, f"{div}: 2n = {n2}", 13, INK, weight=700)
    g.text(240, 294, "chromosome number halves in meiosis I (reductional); meiosis II is like mitosis" if div != "mitosis"
           else "mitosis keeps 2n: each daughter gets one chromatid of every chromosome", 12, RED, weight=700)
    _m(g).update({"stages": [x[:3] for x in st]})


def _foodchain(g: Svg, s: dict):
    """A food chain with the energy at each trophic level by the 10 % law (E₀ at the producers), or a pyramid of numbers from the
    card's counts (upright when numbers fall up the chain, inverted when they rise, e.g. one tree carrying many insects)."""
    kind = s.get("kind", "energy")
    chain = [str(x) for x in (s.get("chain") or ["Grass", "Grasshopper", "Frog", "Snake", "Hawk"])][:5]
    if kind == "number":
        counts = [float(x) for x in (s.get("counts") or [1, 2000, 100, 5])][:5]
        names = chain[:len(counts)]
        lg = [math.log10(max(1, c)) + 1 for c in counts]
        mx = max(lg)
        for k, (nm, c, l) in enumerate(zip(names, counts, lg)):
            w = 60 + 300 * l / mx
            y = 240 - k * 44
            _box(g, 240 - w / 2, y, w, 38, "#E2F0D9" if k == 0 else "#DCEBF7")
            g.text(240, y + 24, f"{nm}: {int(c)}", 12, INK, weight=700)
        dec = all(counts[i] >= counts[i + 1] for i in range(len(counts) - 1))
        inc = all(counts[i] <= counts[i + 1] for i in range(len(counts) - 1))
        shape = "upright" if dec else "inverted" if inc else "spindle-shaped (partly inverted)"
        g.text(240, 300, f"pyramid of numbers: {shape}", 13, RED, weight=700)
        _m(g).update({"shape": shape})
        return
    E0 = float(s.get("E0", 10000))
    gap = 440 / len(chain)
    for k, nm in enumerate(chain):
        x = 20 + gap * k + gap / 2
        e = E0 * 0.1 ** k
        _box(g, x - 40, 110, 80, 54, "#E2F0D9" if k == 0 else "#FFFFFF")
        g.text(x, 134, nm[:11], 11, INK, weight=700)
        g.text(x, 154, f"{e:g} J", 11, RED, weight=700)
        g.text(x, 190, ("producer", "primary", "secondary", "tertiary", "quaternary")[k], 10, SOFT)
        if k < len(chain) - 1:
            g.arrow(x + 42, 137, x + gap - 42, 137, INK, 2)
    g.text(240, 260, f"10 % law: each level passes on ~10 %; top level gets {E0 * 0.1 ** (len(chain) - 1):g} J of {E0:g} J", 12, INK, weight=700)
    g.text(240, 286, "arrows show the direction of energy flow (unidirectional)", 11, SOFT)
    _m(g).update({"energies": [E0 * 0.1 ** k for k in range(len(chain))]})


NEW = {"dominance": _dominance, "abo": _abo, "sexdet": _sexdet, "repfork": _repfork, "dogma": _dogma, "lacoperon": _lacoperon,
       "cellcycle": _cellcycle, "divstrip": _divstrip, "foodchain": _foodchain}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
