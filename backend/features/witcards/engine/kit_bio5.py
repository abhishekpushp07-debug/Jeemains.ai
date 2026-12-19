"""Biology kit 5 ($0, 18 Dec): Human Reproduction (gametogenesis with ploidy and counts by code, male and female systems, sperm),
Biotechnology (pBR322 with insertional inactivation, the stirred-tank bioreactor, insulin A / B chains), Evolution (the three kinds of
natural selection) and Cell (fluid mosaic membrane, 9 + 2 axoneme, prokaryotic vs eukaryotic cell)."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_bio3 import CREAM, PINK, _box, _ell, _hl
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _gameto(g: Svg, s: dict):
    """Spermatogenesis vs oogenesis with ploidy (by code from 2n = 46): spermatogonium (2n) → primary spermatocyte (2n) → meiosis I → 2
    secondary spermatocytes (n) → meiosis II → 4 spermatids (n) → 4 sperms; oogonium (2n) → primary oocyte (2n, arrested in prophase I
    before birth) → secondary oocyte (n) + 1st polar body → (meiosis II only on sperm entry) ovum (n) + 2nd polar body: 1 ovum per oocyte."""
    n2 = int(s.get("diploid", 46))
    n = n2 // 2
    rows = [("spermatogonium", "oogonium", f"2n = {n2}"), ("primary spermatocyte", "primary oocyte", f"2n = {n2}"),
            ("2 secondary spermatocytes", "secondary oocyte + 1st polar body", f"n = {n}"), ("4 spermatids → 4 sperms", "ovum + 2nd polar body", f"n = {n}")]
    g.text(130, 28, "Spermatogenesis (testis)", 12, BLUE, weight=800)
    g.text(350, 28, "Oogenesis (ovary)", 12, RED, weight=800)
    for k, (a, b, p) in enumerate(rows):
        y = 60 + k * 62
        _box(g, 20, y, 186, 34, "#DCEBF7", BLUE)
        _box(g, 274, y, 196, 34, "#F9DADA", RED)
        g.text(113, y + 22, a, 10, INK, weight=800)
        g.text(372, y + 22, b, 9, INK, weight=800)
        g.text(240, y + 22, p, 9, ORANGE, weight=800)
        if k < 3:
            g.arrow(113, y + 36, 113, y + 60, INK, 1.6)
            g.arrow(372, y + 36, 372, y + 60, INK, 1.6)
    for k, t in ((1, "growth"), (2, "meiosis I"), (3, "meiosis II")):
        g.text(240, 60 + k * 62 - 12, t, 9, SOFT)
    g.text(240, 318, "one primary spermatocyte → 4 sperms; one primary oocyte → 1 ovum", 11, INK, weight=800)
    _m(g).update({"sperm_per": 4, "ova_per": 1, "n": n})


def _malerep(g: Svg, s: dict):
    """Male reproductive path: seminiferous tubules (in testis lobules; Sertoli cells nurse, Leydig cells make androgens) → rete testis →
    vasa efferentia → epididymis → vas deferens → ejaculatory duct (joined by the seminal vesicle) → urethra; accessory glands: seminal
    vesicles, prostate, bulbourethral."""
    st = [("Seminiferous tubules", "sperms made; Sertoli, Leydig"), ("Rete testis", ""), ("Vasa efferentia", ""), ("Epididymis", "sperms mature"),
          ("Vas deferens", ""), ("Ejaculatory duct", "+ seminal vesicle"), ("Urethra", "+ prostate, bulbourethral")]
    hl = str(s.get("highlight", "")).lower()
    for k, (nm, sub) in enumerate(st):
        y = 22 + k * 42
        col = RED if hl and hl in nm.lower() else INK
        _box(g, 120, y, 160, 30, CREAM if col == RED else "#DCEBF7", col)
        g.text(200, y + 20, nm, 11, col, weight=800)
        if sub:
            g.text(292, y + 20, sub, 9, SOFT, anchor="start", weight=700)
        if k < len(st) - 1:
            g.arrow(200, y + 31, 200, y + 41, INK, 1.4)
    g.text(60, 120, "testis", 11, BLUE, anchor="middle", weight=800)
    g.line(100, 22, 100, 150, BLUE, 3)


def _leader(g: Svg, x: float, y: float, t: str, size: float, ax: float, ay: float):
    """A thin leader from the label's near edge to its part's anchor (dot), registered for the callout gate."""
    from .kit import text_width
    w = text_width(t, size) / 2 + 4
    if ax < x - w or ax > x + w:
        ex, ey = (x - w if ax < x else x + w), y
    else:  # the part is below / above the label: leave from the label's bottom / top edge
        ex, ey = min(max(ax, x - w + 4), x + w - 4), (y + size + 2 if ay > y else y - size - 2)
    g.line(ex, ey, ax, ay, "#94A3B8", 1.2)
    g.circle(ax, ay, 2.6, "#94A3B8", "#94A3B8", 1)
    key = t.split(":")[0].strip().lower()
    g.anchors = {**(getattr(g, "anchors", {}) or {}), key: (ax, ay)}
    g.leaders = set(getattr(g, "leaders", set())) | {key}


def _femalerep(g: Svg, s: dict):
    """Female reproductive system (front view): ovaries → fimbriae → infundibulum → ampulla (fertilisation) → isthmus → uterus (perimetrium,
    myometrium, endometrium) → cervix → vagina."""
    g.path("M200 110 L280 110 L270 210 Q240 240 210 210 Z", INK, 2.4, fill="#F9DADA")
    g.path("M215 125 L265 125 L258 200 Q240 220 222 200 Z", INK, 1.2, fill="#FFF4DC")
    g.line(240, 232, 240, 300, INK, 8)
    for side in (-1, 1):
        x0 = 240 + side * 40
        g.path(f"M{x0} 115 Q{240 + side * 110} 70 {240 + side * 170} 110", INK, 4)
        _ell(g, 240 + side * 150, 150, 24, 14, PINK, _hl("ovary", s))
        for k in range(4):
            g.line(240 + side * 170, 110, 240 + side * (178 + k * 6), 124 + k * 4, INK, 1.4)
    # iteration 97: every label sits beside its part with a leader line to the part's anchor (no floating labels)
    lab = [(96, 66, "isthmus", "isthmus", 172, 100), (330, 46, "ampulla: fertilisation", "ampulla", 360, 92),
           (446, 84, "fimbriae", "fimbriae", 418, 118), (436, 196, "ovary", "ovary", 398, 160),
           (360, 172, "endometrium", "endometrium", 261, 170), (128, 204, "myometrium", "myometrium", 210, 176),
           (330, 244, "cervix", "cervix", 243, 244), (330, 290, "vagina", "vagina", 243, 290)]
    for x, y, t, key, ax, ay in lab:
        _leader(g, x, y, t, 10, ax, ay)
        g.text(x, y, t, 10, _hl(key, s), weight=700)


def _sperm(g: Svg, s: dict):
    """Human sperm: head (haploid nucleus + acrosome with enzymes for fertilisation), neck, middle piece (mitochondria: energy for motility),
    tail; ~200-300 million per ejaculation, ≥60 % normal shape and ≥40 % vigorous motility for fertility."""
    _ell(g, 90, 150, 40, 26, "#DCEBF7", INK)
    g.path("M52 140 Q56 120 80 124", RED, 4)
    _box(g, 130, 140, 16, 20, "#FFFFFF", INK, 4)
    _box(g, 146, 138, 90, 24, "#FFF4DC", ORANGE, 8)
    for k in range(6):
        g.circle(156 + k * 14, 150, 4, ORANGE, ORANGE, 1)
    g.path("M236 150 C270 120 300 180 330 150 C360 120 390 180 440 150", INK, 2.4)
    lab = [(70, 106, "acrosome", "acrosome", 62, 130), (72, 196, "head: n nucleus", "head", 90, 166), (138, 186, "neck", "neck", 138, 158),
           (190, 116, "middle piece: mitochondria", "middle", 190, 140), (380, 196, "tail", "tail", 380, 158)]
    for x, y, t, key, ax, ay in lab:  # iteration 98: each label has a leader to its part (callout gate)
        g.text(x, y, t, 10, _hl(key, s), weight=700)
        _leader(g, x, y, t, 10, ax, ay)
    g.text(240, 260, "200-300 million per ejaculate · ≥ 60 % normal · ≥ 40 % motile", 11, INK, weight=800)


def _plasmid(g: Svg, s: dict):
    """pBR322 cloning vector: ori (replication), rop, selectable markers ampR and tetR, restriction sites (EcoRI, HindIII, ClaI, PvuI, PstI;
    BamHI and SalI inside tetR, PstI and PvuI inside ampR). Inserting the gene at BamHI inactivates tetR (insertional inactivation): recombinants
    grow on ampicillin, not on tetracycline. Alternative: β-galactosidase blue-white screening."""
    from .kit import anchor
    site = s.get("site", "BamHI")
    cx, cy, r = 220, 160, 100
    g.circle(cx, cy, r, "none", INK, 3)
    arcs = [("ampR", 200, 280, ORANGE), ("tetR", 20, 110, BLUE), ("ori", 300, 330, GREEN), ("rop", 340, 355, SOFT)]
    for nm, a1, a2, col in arcs:
        p1 = (cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1)))
        p2 = (cx + r * math.cos(math.radians(a2)), cy - r * math.sin(math.radians(a2)))
        g.path(f"M{p1[0]:.1f} {p1[1]:.1f} A{r} {r} 0 0 0 {p2[0]:.1f} {p2[1]:.1f}", col, 9)
        am = math.radians((a1 + a2) / 2)
        g.text(cx + 66 * math.cos(am), cy - 66 * math.sin(am) + 4, nm, 11, col, weight=800)
        g.line(cx + 78 * math.cos(am), cy - 78 * math.sin(am), cx + 93 * math.cos(am), cy - 93 * math.sin(am), col, 1.4)  # leader to its arc
        anchor(g, nm, cx + r * math.cos(am), cy - r * math.sin(am))
    sites = {"EcoRI": 90 + 0, "HindIII": 10, "BamHI": 60, "SalI": 85, "ClaI": 5, "PstI": 245, "PvuI": 230}
    sites["EcoRI"] = 120
    for nm, a in sites.items():
        x, y = cx + (r + 8) * math.cos(math.radians(a)), cy - (r + 8) * math.sin(math.radians(a))
        x2, y2 = cx + (r + 22) * math.cos(math.radians(a)), cy - (r + 22) * math.sin(math.radians(a))
        g.line(x, y, x2, y2, RED if nm == site else INK, 1.6)
        anchor(g, nm, x, y)  # the tick is the site label's leader
        g.text(cx + (r + 30) * math.cos(math.radians(a)), cy - (r + 30) * math.sin(math.radians(a)) + 4, nm, 9, RED if nm == site else INK,
               anchor="start" if math.cos(math.radians(a)) > 0.2 else "end" if math.cos(math.radians(a)) < -0.2 else "middle", weight=800)
    g.text(cx, cy + 4, "pBR322", 13, INK, weight=800)
    lost = "tetR" if site in ("BamHI", "SalI") else "ampR" if site in ("PstI", "PvuI") else None
    keep = {"tetR": "ampicillin", "ampR": "tetracycline"}.get(lost)
    msg = f"insert at {site}: {lost} inactivated → recombinants grow on {keep} only" if lost else f"insert at {site}: both markers kept"
    g.text(240, 320, msg, 11, RED, weight=800)
    _m(g).update({"inactivated": lost})


def _bioreactor(g: Svg, s: dict):
    """Stirred-tank bioreactor: a curved-base vessel with an agitator (stirrer), sparger bubbling sterile air, and the control systems -
    temperature, pH, foam control, sampling ports and the feed / product outlets; keeps conditions optimal for large-scale culture."""
    g.path("M150 60 L150 250 Q240 300 330 250 L330 60 Z", INK, 2.6, fill="#EEF5E6")
    g.line(240, 30, 240, 230, INK, 2.4)
    for y in (150, 220):
        g.line(210, y, 270, y, INK, 5)
    for k in range(8):
        g.circle(200 + k * 12, 260 - (k % 3) * 18, 4, "#FFFFFF", BLUE, 1.2)
    g.line(120, 274, 200, 274, BLUE, 3)
    lab = [(240, 22, "motor + agitator (stirrer)", "agitator"), (100, 290, "sparger: sterile air in", "sparger"),
           (380, 80, "pH / temperature probes", "probe"), (380, 120, "foam control", "foam"), (380, 160, "sampling port", "sampling"),
           (380, 200, "feed in · product out", "feed")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), anchor="middle" if x != 380 else "start", weight=700, avoid=True)
    g.text(240, 324, "stirred-tank bioreactor: mixes and oxygenates the culture", 11, INK, weight=800)


def _insulin(g: Svg, s: dict):
    """Human insulin: chain A (21 amino acids) and chain B (30) linked by 2 interchain disulfide bridges (A has 1 intrachain bridge).
    Made in the body as pro-insulin with an extra C-peptide removed on maturation; Eli Lilly (1983) made A and B chains separately in
    E. coli and joined them by disulfide bonds."""
    na, nb = int(s.get("a", 21)), int(s.get("b", 30))
    for k in range(na):
        g.circle(40 + k * 13, 110, 6, "#DCEBF7", BLUE, 1)
    for k in range(nb):
        g.circle(40 + k * 13, 200, 6, "#F9DADA", RED, 1)
    for a, b in ((7, 7), (20, 19)):
        g.line(40 + (a - 1) * 13, 117, 40 + (b - 1) * 13, 193, ORANGE, 2.4)
        g.text(44 + (a - 1) * 13, 158, "S-S", 9, ORANGE, anchor="start", weight=800)
    g.path(f"M{40 + 5 * 13} 102 Q{40 + 8 * 13} 80 {40 + 10 * 13} 102", ORANGE, 2)
    g.text(40, 90, f"chain A: {na} amino acids", 11, BLUE, anchor="start", weight=800)
    g.text(40, 232, f"chain B: {nb} amino acids", 11, RED, anchor="start", weight=800)
    g.text(240, 280, f"{na + nb} amino acids · 2 interchain + 1 intrachain disulfide · C-peptide removed from pro-insulin", 10, INK, weight=700)
    _m(g).update({"total": na + nb})


def _selection(g: Svg, s: dict):
    """Natural selection on a trait's bell curve: stabilising (more individuals at the mean, both extremes lost), directional (the peak
    shifts one way) and disruptive (both extremes favoured, two peaks). Grey = before, red = after."""
    hl = str(s.get("kind", "")).lower()
    bell = lambda x, m, w: math.exp(-((x - m) / w) ** 2)  # noqa: E731
    kinds = [("stabilising", lambda x: 1.15 * bell(x, 0, 0.7)), ("directional", lambda x: bell(x, 1.0, 1.0)),
             ("disruptive", lambda x: 0.8 * bell(x, -1.4, 0.6) + 0.8 * bell(x, 1.4, 0.6))]
    for k, (nm, f) in enumerate(kinds):
        x0 = 20 + k * 155
        X = lambda x: x0 + 70 + x * 26  # noqa: E731
        d0 = "M" + " L".join(f"{X(x / 10):.1f} {200 - 110 * bell(x / 10, 0, 1):.1f}" for x in range(-25, 26))
        d1 = "M" + " L".join(f"{X(x / 10):.1f} {200 - 110 * f(x / 10):.1f}" for x in range(-25, 26))
        g.path(d0, SOFT, 1.8)
        g.path(d1, RED, 2.4)
        g.line(x0 + 4, 200, x0 + 136, 200, INK, 1.2)
        g.text(x0 + 70, 230, nm, 12, RED if hl and hl in nm else INK, weight=800)
    g.text(240, 270, "grey: before selection · red: after", 10, SOFT, weight=700)
    g.text(240, 40, "natural selection on a trait (frequency vs trait value)", 11, INK, weight=800)


def _fluidmosaic(g: Svg, s: dict):
    """Fluid mosaic model (Singer and Nicolson, 1972): a lipid bilayer (hydrophilic heads out, hydrophobic tails in) with peripheral and
    integral proteins floating in it, glycoproteins / glycolipids on the outer face, cholesterol in the bilayer; quasi-fluid - lateral
    movement of proteins; human RBC membrane ~52 % protein, 40 % lipid."""
    for row, y in ((0, 110), (1, 190)):
        for k in range(15):
            x = 40 + k * 23
            if 150 < x < 210 or 300 < x < 330:
                continue
            g.circle(x, y, 8, "#DCEBF7", BLUE, 1.2)
            dy = 1 if row == 0 else -1
            g.line(x - 3, y + 8 * dy, x - 3, y + 34 * dy, ORANGE, 1.6)
            g.line(x + 3, y + 8 * dy, x + 3, y + 34 * dy, ORANGE, 1.6)
    _ell(g, 180, 150, 30, 60, "#F9DADA", RED)
    _ell(g, 315, 112, 22, 16, "#F9DADA", RED)
    g.path("M180 90 L170 66 M180 90 L192 64 M170 66 L160 50", GREEN, 2)
    lab = [(180, 236, "integral protein", "integral"), (315, 76, "peripheral protein", "peripheral"), (180, 40, "glycoprotein", "glyco"),
           (470, 110, "hydrophilic head", "head"), (470, 156, "hydrophobic tails", "tail")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, anchor="end" if x == 470 else "middle", avoid=True)
    g.text(240, 280, "lipid bilayer with floating proteins: quasi-fluid (Singer-Nicolson, 1972)", 11, INK, weight=800)


def _axoneme(g: Svg, s: dict):
    """Cilium / flagellum cross-section: 9 + 2 array - nine doublets of peripheral microtubules joined by interdoublet bridges and radial
    spokes to a central sheath around two central singlet microtubules; arises from the basal body (centriole-like, 9 triplets, 0 central)."""
    cx, cy = 200, 160
    g.circle(cx, cy, 110, "#FFFFFF", INK, 2)
    for k in range(9):
        a = 2 * math.pi * k / 9
        x, y = cx + 80 * math.cos(a), cy + 80 * math.sin(a)
        g.circle(x - 7 * math.sin(a), y + 7 * math.cos(a), 9, "#DCEBF7", BLUE, 1.4)
        g.circle(x + 7 * math.sin(a), y - 7 * math.cos(a), 9, "#DCEBF7", BLUE, 1.4)
        g.line(cx + 30 * math.cos(a), cy + 30 * math.sin(a), cx + 66 * math.cos(a), cy + 66 * math.sin(a), SOFT, 1.2)
    g.circle(cx - 10, cy, 8, "#F9DADA", RED, 1.4)
    g.circle(cx + 10, cy, 8, "#F9DADA", RED, 1.4)
    g.circle(cx, cy, 24, "none", SOFT, 1)
    g.text(410, 80, "9 peripheral doublets", 11, BLUE, weight=800)
    g.text(410, 150, "2 central singlets", 11, RED, weight=800)
    g.text(410, 220, "radial spokes, central sheath", 10, SOFT, weight=700)
    g.text(240, 300, "9 + 2 axoneme; basal body: 9 triplets + 0 (centriole-like)", 11, INK, weight=800)


def _procyte(g: Svg, s: dict):
    """Prokaryotic vs eukaryotic cell: prokaryote - no nuclear envelope (nucleoid, naked circular DNA), plasmids, 70S ribosomes, cell
    wall (+ capsule), mesosome, no membrane-bound organelles; eukaryote - nucleus with envelope, 80S ribosomes, mitochondria, ER, Golgi,
    lysosomes, vacuoles (plant: chloroplasts, cell wall)."""
    _ell(g, 120, 150, 90, 56, "#EEF5E6", INK)
    g.path("M90 140 C110 120 140 170 160 140 C150 170 110 170 100 150", BLUE, 2)
    g.circle(70, 170, 8, "none", RED, 1.6)
    for x, y in ((60, 130), (150, 180), (170, 130), (90, 185)):
        g.circle(x, y, 2.5, INK, INK, 1)
    g.text(120, 70, "Prokaryotic", 13, INK, weight=800)
    g.circle(350, 150, 100, "#FFF4DC", INK, 2)
    g.circle(350, 140, 36, "#DCEBF7", BLUE, 2)
    _ell(g, 290, 205, 20, 10, "#F9DADA", RED)
    _ell(g, 410, 200, 18, 10, "#F9DADA", RED)
    for k in range(3):
        g.path(f"M{390 + k * 6} 96 q14 10 0 20", ORANGE, 2)
    g.text(350, 40, "Eukaryotic", 13, INK, weight=800)
    g.text(120, 230, "nucleoid · plasmid · 70S", 10, SOFT, weight=700)
    g.text(120, 246, "no membrane-bound organelles", 10, SOFT, weight=700)
    g.text(350, 270, "nucleus · mitochondria · Golgi · 80S", 10, SOFT, weight=700)
    g.text(350, 145, "nucleus", 10, BLUE, weight=800)


def _filaments(g: Svg, s: dict):
    """Contractile proteins: thin filament = 2 F-actin strands (helical polymers of G-actin) + tropomyosin running in the grooves +
    troponin at regular intervals (masks the myosin-binding sites at rest; Ca²⁺ binds troponin to unmask them); thick filament = many
    meromyosins, each a globular head with a short arm (HMM: cross-arm, ATPase, actin-binding site) and a tail (LMM)."""
    for k in range(16):
        g.circle(50 + k * 22, 80, 10, "#DCEBF7", BLUE, 1.2)
        g.circle(61 + k * 22, 96, 10, "#DCEBF7", BLUE, 1.2)
    g.path("M40 88 " + " ".join(f"Q{50 + k * 44} {70 if k % 2 else 106} {72 + k * 44} 88" for k in range(8)), ORANGE, 2.6)
    for k in range(4):
        _box(g, 80 + k * 88, 70, 14, 30, "#F9DADA", RED, 4)
    g.text(240, 40, "thin filament: F-actin (G-actin units) + tropomyosin + troponin", 11, INK, weight=800)
    g.text(120, 128, "troponin (red)", 10, RED, weight=700)
    g.text(330, 128, "tropomyosin (orange)", 10, ORANGE, weight=700)
    g.line(60, 220, 420, 220, INK, 6)
    for k in range(7):
        x = 80 + k * 50
        g.line(x, 220, x + 14, 196, INK, 2.4)
        g.circle(x + 18, 190, 8, "#FFF4DC", ORANGE, 1.6)
    g.text(240, 170, "thick filament: meromyosins", 11, INK, weight=800)
    g.text(150, 252, "LMM tail", 10, SOFT, weight=700)
    g.text(330, 252, "HMM: head + short arm (cross-arm, ATPase)", 10, ORANGE, weight=700)


def _ribcage(g: Svg, s: dict):
    """Rib cage: 12 pairs of bicephalic ribs on the thoracic vertebrae; true ribs 1-7 reach the sternum by their own hyaline cartilage,
    false ribs 8-10 join the 7th rib's cartilage (vertebrochondral), floating ribs 11-12 end free; thoracic vertebrae + ribs + sternum
    = rib cage (counts by code)."""
    true_, false_, floating = 7, 3, 2
    _box(g, 220, 40, 40, 120, "#FFF4DC", INK, 8)
    g.text(240, 24, "sternum", 10, INK, weight=800)
    for k in range(12):
        y = 44 + k * 19
        col = BLUE if k < true_ else ORANGE if k < true_ + false_ else RED
        for side in (-1, 1):
            end = 240 + side * (42 if k < true_ else 90)
            reach = 240 + side * (160 - abs(k - 6) * 6)
            g.path(f"M{240 + side * 4} {y} Q{reach} {y - 10} {reach} {y + 18} Q{reach} {y + 30} {end + side * (0 if k < true_ else 30)} {y + 24}", col, 2)
    g.text(20, 300, f"true ribs 1-{true_}: own cartilage to sternum", 10, BLUE, anchor="start", weight=800)
    g.text(20, 316, f"false {true_ + 1}-{true_ + false_}: via 7th rib's cartilage", 10, ORANGE, anchor="start", weight=800)
    g.text(20, 332, f"floating {true_ + false_ + 1}-12: free ventral ends", 10, RED, anchor="start", weight=800)
    g.text(470, 316, f"{true_ + false_ + floating} pairs = {2 * (true_ + false_ + floating)} ribs", 11, INK, anchor="end", weight=800)
    _m(g).update({"pairs": true_ + false_ + floating})


def _muscletypes(g: Svg, s: dict):
    """Muscle types (NCERT): skeletal (striated, voluntary, attached to bones), visceral (smooth, non-striated, involuntary - gut, blood
    vessels), cardiac (striated, involuntary, branched cells with intercalated discs); fibres: red (myoglobin, many mitochondria, aerobic)
    vs white (little myoglobin, much sarcoplasmic reticulum, anaerobic)."""
    rows = [("Skeletal", "striated · voluntary · on bones", BLUE), ("Visceral", "smooth · involuntary · gut, vessels", GREEN),
            ("Cardiac", "striated · involuntary · branched, intercalated discs", RED)]
    hl = str(s.get("highlight", "")).lower()
    for k, (nm, sub, col) in enumerate(rows):
        y = 30 + k * 70
        _box(g, 20, y, 440, 54, CREAM if hl and hl in nm.lower() else "#FFFFFF", col)
        g.text(36, y + 22, nm, 13, col, anchor="start", weight=800)
        g.text(36, y + 42, sub, 10, SOFT, anchor="start", weight=700)
        for j in range(8):
            x = 300 + j * 18
            if nm == "Visceral":
                _ell(g, x + 6, y + 27, 9, 4, "#EEF5E6", GREEN, 1)
            else:
                g.line(x, y + 12, x, y + 42, col, 2 if j % 2 else 1)
    g.text(240, 262, "red fibres: myoglobin, mitochondria, aerobic", 10, RED, weight=700)
    g.text(240, 280, "white fibres: little myoglobin, more SR, anaerobic", 10, SOFT, weight=700)


def _belljar(g: Svg, s: dict):
    """Priestley's bell-jar experiment (1770): a candle or a mouse in a closed bell jar soon dies out; with a mint plant inside, the candle
    keeps burning and the mouse lives - plants restore the air (later: O₂, discovered by Priestley in 1774). Ingenhousz: only in sunlight
    and only the green parts. "plant": false draws the control jar."""
    for k, (plant, lab) in enumerate(((False, "no plant: candle goes out, mouse dies"), (True, "mint plant: candle burns, mouse lives"))):
        cx = 120 + k * 240
        g.path(f"M{cx - 80} 250 L{cx - 80} 110 Q{cx} 40 {cx + 80} 110 L{cx + 80} 250", INK, 2.4)
        g.line(cx - 96, 250, cx + 96, 250, INK, 3)
        _box(g, cx - 50, 200, 12, 48, "#FFFFFF", INK, 2)
        if plant:
            g.path(f"M{cx - 44} 198 Q{cx - 50} 184 {cx - 44} 172", ORANGE, 3)
            for dx, dy in ((20, 210), (34, 190), (14, 180), (40, 220)):
                _ell(g, cx + dx, dy, 10, 5, "#EEF5E6", GREEN, 1.4)
            g.line(cx + 26, 248, cx + 26, 176, GREEN, 2)
        else:
            g.line(cx - 44, 198, cx - 44, 190, SOFT, 1.4)
        _ell(g, cx + 50 if not plant else cx - 4, 238, 14, 8, "#DDDDDD", INK, 1.4)
        g.text(cx, 280, lab, 10, GREEN if plant else RED, weight=800)
    g.text(240, 24, "bell jar, sealed", 11, SOFT, weight=700)
    g.text(240, 316, "Priestley 1770: plants restore the air that burning candles and breathing animals spoil", 10, INK, weight=700)


def _halfleaf(g: Svg, s: dict):
    """Starch-test experiments on a destarched leaf: half-leaf (Moll's) - half the leaf in a bottle with KOH (absorbs CO₂) shows no starch
    with iodine, the free half turns blue-black (CO₂ is needed); black-paper cover - covered part stays brown (light needed); variegated
    leaf - only green parts turn blue-black (chlorophyll needed)."""
    kinds = [("CO₂ (Moll's half-leaf, KOH)", "KOH side"), ("light (black paper)", "covered"), ("chlorophyll (variegated)", "white patch")]
    for k, (need, part) in enumerate(kinds):
        cx = 85 + k * 155
        g.path(f"M{cx} 60 C{cx + 70} 90 {cx + 70} 200 {cx} 240 C{cx - 70} 200 {cx - 70} 90 {cx} 60 Z", INK, 2, fill="#2E3A59")
        if k == 0:
            g.path(f"M{cx} 60 C{cx + 70} 90 {cx + 70} 200 {cx} 240 Z", INK, 1, fill="#D9C27A")
        elif k == 1:
            _box(g, cx - 40, 120, 80, 50, "#D9C27A", INK, 4)
        else:
            _ell(g, cx - 12, 150, 22, 34, "#D9C27A", INK, 1)
        g.line(cx, 240, cx, 270, INK, 2)
        g.text(cx, 290, f"needs {need.split(' (')[0]}", 11, INK, weight=800)
        g.text(cx, 306, f"({need.split(' (')[1]}", 9, SOFT)
        g.text(cx, 40, f"{part}: no starch", 9, ORANGE, weight=800)
    g.text(240, 330, "iodine test: blue-black = starch made · yellow-brown = none", 10, INK, weight=700)


def _chromato(g: Svg, s: dict):
    """Paper chromatogram of leaf pigments (NCERT order from the solvent front down): carotene (yellow-orange), xanthophyll (yellow),
    chlorophyll a (bright / blue-green), chlorophyll b (yellow-green), from the spot; Rf = pigment distance / solvent distance by code."""
    pig = [("carotene", 0.95, "#F2A33A"), ("xanthophyll", 0.71, "#E8D44D"), ("chlorophyll a", 0.45, "#2E8B57"), ("chlorophyll b", 0.30, "#9ACD32")]
    top, base = 50, 290
    _box(g, 170, 30, 120, 290, "#FBF7EE", INK, 2)
    g.line(170, top, 290, top, BLUE, 1.6)
    g.text(230, 22, "solvent front (top line)", 10, BLUE, weight=700)
    g.line(170, base, 290, base, SOFT, 1.2)
    g.text(300, base + 4, "origin (spot)", 10, SOFT, anchor="start", weight=700)
    rf = {}
    for nm, r, col in pig:
        y = base - r * (base - top)
        _ell(g, 230, y, 30, 9, col, col, 1)
        g.text(160, y + 4, nm, 10, INK, anchor="end", weight=800)
        g.text(300, y + 4, f"Rf {r:.2f}", 10, INK, anchor="start", weight=700)
        rf[nm] = r
    _m(g).update({"order": [p[0] for p in pig]})


NEW = {"gameto": _gameto, "malerep": _malerep, "femalerep": _femalerep, "sperm": _sperm, "plasmid": _plasmid, "bioreactor": _bioreactor,
       "insulin": _insulin, "selection": _selection, "fluidmosaic": _fluidmosaic, "axoneme": _axoneme, "procyte": _procyte, "filaments": _filaments, "ribcage": _ribcage, "muscletypes": _muscletypes, "belljar": _belljar, "halfleaf": _halfleaf, "chromato": _chromato}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
