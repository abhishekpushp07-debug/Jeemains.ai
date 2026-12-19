"""Biology kit 6 ($0, 18 Dec, built from the NCERT section lists before the paid preflights): Biotechnology (restriction site and sticky
ends by code, competent host, downstream processing, Bt toxin, RNAi, ADA gene therapy, ELISA), Evolution (Miller's apparatus, homologous
vs analogous organs, industrial melanism, hominid brain sizes), Cell (mitochondrion, endomembrane route, nucleus, centromere positions by
arm ratio, ribosome subunits), Excretion (nitrogenous wastes, dialysis, micturition), Respiration (amphibolic pathway) and Biomolecules
(acid-soluble vs retentate, polysaccharides, nucleotide)."""
from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_bio3 import CREAM, PINK, _box, _chain, _ell, _hl
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}


def _restriction(g: Svg, s: dict):
    """Restriction site by code: the recognition sequence (a palindrome: reads the same 5′→3′ on both strands), the cut after position k on
    each strand (EcoRI G↓AATTC, k = 1) and the sticky ends it leaves (overhang = len − 2k bases); same enzyme on vector and gene → the ends
    pair, DNA ligase seals."""
    site = str(s.get("site", "GAATTC")).upper()
    k = int(s.get("cut", 1))
    name = s.get("enzyme", "EcoRI")
    bot = "".join(COMP.get(c, "N") for c in site)
    pal = site == bot[::-1]
    flank = "GT", "CA"
    top = flank[0] + site + flank[1]
    btm = "".join(COMP[c] for c in top)
    x0 = 70
    for i, (a, b) in enumerate(zip(top, btm)):
        x = x0 + i * 30
        inside = 2 <= i < 2 + len(site)
        g.text(x, 80, a, 16, RED if inside else INK, weight=800)
        g.text(x, 130, b, 16, RED if inside else INK, weight=800)
    g.text(40, 80, "5′", 11, SOFT)
    g.text(40, 130, "3′", 11, SOFT)
    ct, cb = x0 + (2 + k) * 30 - 15, x0 + (2 + len(site) - k) * 30 - 15
    g.line(ct, 56, ct, 96, BLUE, 2.4)
    g.line(cb, 114, cb, 150, BLUE, 2.4)
    g.line(ct, 96, cb, 114, BLUE, 1.2)
    over = len(site) - 2 * k
    g.text(240, 30, f"{name}: 5′-{site[:k]}↓{site[k:]}-3′" + (" (palindrome)" if pal else ""), 13, INK, weight=800)
    g.text(240, 190, f"sticky ends: {abs(over)}-base single-stranded overhangs ({site[k:len(site) - k] if over > 0 else 'blunt'})", 11, BLUE, weight=800)
    g.text(240, 214, "same enzyme on vector and gene → ends pair → DNA ligase seals", 10, SOFT, weight=700)
    _m(g).update({"palindrome": pal, "overhang": over})


def _competent(g: Svg, s: dict):
    """Making a host competent and transforming it: treat E. coli with divalent Ca²⁺ (more pores in the wall) → incubate the recombinant DNA
    on ice → heat shock at 42 °C → back on ice → cells take up the DNA; alternatives: micro-injection (animal nucleus), biolistics / gene gun
    (plants), disarmed pathogen vectors."""
    _chain(g, [("Ca²⁺", "cell more permeable"), ("Ice + DNA", "rDNA added"), ("42 °C", "heat shock"), ("Ice", "back to cold"),
               ("Uptake", "transformed")], y=90, hl=s.get("highlight"))
    g.text(240, 170, "other ways in: micro-injection (animal nucleus) · gene gun (plants) · disarmed pathogens", 10, INK, weight=700)


def _downstream(g: Svg, s: dict):
    """From gene to product: rDNA expressed in a host → large-scale culture in a bioreactor → downstream processing (separation and
    purification of the product) → formulation with preservatives → clinical trials and quality control before marketing."""
    _chain(g, [("Expression", "host makes protein"), ("Bioreactor", "large-scale culture"), ("Separation", "+ purification"),
               ("Formulation", "+ preservatives"), ("Trials + QC", "then market")], y=100, hl=s.get("highlight"))
    g.text(240, 180, "downstream processing = separation, purification, formulation", 11, RED, weight=800)


def _bttoxin(g: Svg, s: dict):
    """Bt toxin (Bacillus thuringiensis cry genes, e.g. cryIAc / cryIIAb for cotton bollworm, cryIAb for corn borer): an inactive
    protoxin crystal → the insect gut's alkaline pH dissolves and activates it → it binds the midgut epithelium → pores → cells swell and
    lyse → the insect dies; the bacterium is unharmed because the toxin is inactive inside it."""
    _chain(g, [("Protoxin", "inactive crystal"), ("Alkaline gut", "solubilised, active"), ("Binds midgut", "epithelial cells"),
               ("Pores", "swelling, lysis"), ("Insect dies", "")], y=90, hl=s.get("highlight"))
    g.text(240, 170, "cry genes: cryIAc, cryIIAb (cotton bollworm) · cryIAb (corn borer)", 11, INK, weight=700)
    g.text(240, 192, "inactive inside the bacterium, so Bacillus is not harmed", 10, SOFT, weight=700)


def _rnai(g: Svg, s: dict):
    """RNA interference against the nematode Meloidogyne incognita in tobacco roots: nematode-specific genes introduced with Agrobacterium
    make sense + antisense RNA → dsRNA → it silences the parasite's matching mRNA → the parasite cannot survive in the transgenic host."""
    _chain(g, [("Agrobacterium", "nematode genes"), ("Sense + antisense", "RNA made in host"), ("dsRNA", "forms"),
               ("mRNA silenced", "in the nematode"), ("Parasite dies", "host protected")], y=90, hl=s.get("highlight"))
    g.text(240, 170, "RNAi: complementary dsRNA binds and blocks translation of the target mRNA", 11, INK, weight=700)


def _genetherapy(g: Svg, s: dict):
    """First gene therapy (1990, a 4-year-old with ADA deficiency): lymphocytes from the patient's blood grown in culture → functional ADA
    cDNA put in with a retroviral vector → cells returned to the patient; not permanent (periodic infusions); a permanent cure needs the
    gene in early-embryo / bone-marrow cells."""
    _chain(g, [("Lymphocytes", "from patient"), ("Culture", "outside body"), ("ADA cDNA", "retroviral vector"), ("Re-infuse", "into patient")],
           y=90, hl=s.get("highlight"))
    g.text(240, 170, "ADA deficiency (immune) · 1990 · repeated infusions needed", 11, INK, weight=700)
    g.text(240, 192, "permanent: gene into bone-marrow cells at an early stage", 10, SOFT, weight=700)


def _elisa(g: Svg, s: dict):
    """Molecular diagnosis: PCR finds a pathogen's DNA at very low copy number (HIV in suspected AIDS, cancer mutations); ELISA (antigen-
    antibody interaction) detects antigens or the antibodies made against them; a radioactive probe finds a mutated gene by
    autoradiography (the mutant does not appear)."""
    g.path("M80 80 L80 200 Q80 230 110 230 L370 230 Q400 230 400 200 L400 80", INK, 2.4)
    for k, x in enumerate((140, 240, 340)):
        g.line(x, 230, x, 206, INK, 2)
        g.path(f"M{x - 10} 196 L{x} 206 L{x + 10} 196", BLUE, 2.4)
        g.circle(x, 186, 8, "#F9DADA", RED, 1.4)
        g.path(f"M{x - 10} 166 L{x} 176 L{x + 10} 166", ORANGE, 2.4)
        g.circle(x, 152, 6, "#FFF4DC", GREEN, 1.4)
    g.text(470, 214, "capture antibody", 10, BLUE, anchor="end", weight=700)
    g.text(470, 189, "antigen", 10, RED, anchor="end", weight=700)
    g.text(470, 164, "enzyme-linked antibody", 10, ORANGE, anchor="end", weight=700)
    g.text(470, 139, "colour = positive", 10, GREEN, anchor="end", weight=700)
    g.text(240, 40, "ELISA: antigen-antibody interaction", 13, INK, weight=800)
    g.text(240, 270, "PCR: pathogen DNA at very low numbers · probes + autoradiography: mutant genes", 10, SOFT, weight=700)


def _miller(g: Svg, s: dict):
    """Miller's experiment (1953): CH₄, NH₃, H₂ and water vapour in a closed flask at 800 °C with electric sparks (lightning) → condenser
    → the trap collects amino acids (and other organic molecules) after a week - chemical evolution of the first organic molecules."""
    g.circle(120, 220, 50, "#DCEBF7", BLUE, 2.4)
    g.text(120, 226, "boiling water", 10, BLUE, weight=800)
    g.line(120, 170, 120, 90, INK, 3)
    g.circle(300, 90, 60, "#FFF4DC", INK, 2.4)
    g.line(120, 90, 240, 90, INK, 3)
    g.text(300, 80, "CH₄ · NH₃ · H₂", 11, INK, weight=800)
    g.text(300, 98, "+ H₂O vapour", 10, INK, weight=700)
    g.path("M290 40 L300 56 L292 60 L304 78", ORANGE, 2.4)
    g.text(380, 40, "electric sparks", 10, ORANGE, anchor="start", weight=800)
    g.line(340, 140, 340, 230, INK, 3)
    _box(g, 326, 160, 28, 50, "#EEF5E6", GREEN, 6)
    g.text(368, 190, "condenser", 10, GREEN, anchor="start", weight=700)
    _ell(g, 300, 260, 34, 18, "#F9DADA", RED)
    g.line(340, 230, 320, 248, INK, 2)
    g.text(300, 300, "trap: amino acids formed", 11, RED, weight=800)
    g.line(266, 260, 170, 236, INK, 2)
    g.text(240, 330, "Miller 1953: 800 °C, closed flask - chemical evolution", 10, SOFT, weight=700)


def _homology(g: Svg, s: dict):
    """Homologous organs - same structure and origin, different functions (forelimbs of whale, bat, cheetah, human: humerus, radius-ulna,
    carpals, metacarpals, phalanges) → divergent evolution; analogous organs - different structure, same function (wings of butterfly and
    bird; eye of octopus and mammal; sweet potato root vs potato stem) → convergent evolution."""
    for k, nm in enumerate(("human", "bat", "whale", "cheetah")):
        x = 60 + k * 100
        _box(g, x - 8, 40, 16, 60, "#FFF4DC", ORANGE, 4)
        _box(g, x - 12, 104, 10, 50, "#DCEBF7", BLUE, 3)
        _box(g, x + 2, 104, 10, 50, "#DCEBF7", BLUE, 3)
        for j in range(5):
            ln = (40, 70, 22, 28)[k]
            g.line(x - 10 + j * 5, 160, x - 20 + j * 10, 160 + ln, GREEN, 2)
        g.text(x, 250, nm, 11, INK, weight=800)
    g.text(120, 24, "humerus", 10, ORANGE, weight=800)
    g.text(240, 24, "radius + ulna", 10, BLUE, weight=800)
    g.text(370, 24, "carpals → phalanges", 10, GREEN, weight=800)
    g.text(240, 280, "homologous: same plan, different jobs → divergent evolution", 11, RED, weight=800)
    g.text(240, 300, "analogous (bird vs butterfly wing): same job, different plan → convergent", 10, SOFT, weight=700)


def _melanism(g: Svg, s: dict):
    """Industrial melanism (England, peppered moth): before industrialisation (1850) white-winged moths outnumbered dark ones on lichen-
    covered trees; after (1920), soot killed the lichens and darkened the bark, predators picked off the visible white moths and dark moths
    dominated. Percentages by the card; the direction is selection, not mutation."""
    before, after = float(s.get("dark_before", 10)), float(s.get("dark_after", 90))
    for k, (era, dark) in enumerate((("before (lichen bark)", before), ("after (soot bark)", after))):
        x = 90 + k * 220
        h1, h2 = (100 - dark) * 2, dark * 2
        g.add(f'<rect x="{x}" y="{250 - h1}" width="60" height="{h1}" fill="#EDEDED" stroke="{INK}"/>')
        g.add(f'<rect x="{x + 70}" y="{250 - h2}" width="60" height="{h2}" fill="#3B3B3B" stroke="{INK}"/>')
        g.text(x + 30, 244 - h1, f"{100 - dark:g} %", 10, INK, weight=800)
        g.text(x + 100, 244 - h2, f"{dark:g} %", 10, INK, weight=800)
        g.text(x + 65, 274, era, 11, INK, weight=800)
    g.text(240, 300, "white vs dark moths · predators find the moth that stands out", 10, SOFT, weight=700)


def _hominid(g: Svg, s: dict):
    """Human evolution with brain capacity (NCERT): Dryopithecus / Ramapithecus (~15 mya), Australopithecines (~2 mya), Homo habilis
    650-800 cc, Homo erectus ~900 cc (~1.5 mya), Neanderthal ~1400 cc (100 000-40 000 yrs), Homo sapiens (75 000-10 000 yrs, Africa);
    bars by code."""
    rows = [("H. habilis", 725), ("H. erectus", 900), ("Neanderthal", 1400), ("H. sapiens", 1350)]
    for k, (nm, cc) in enumerate(rows):
        y = 60 + k * 54
        w = cc / 1400 * 300
        g.add(f'<rect x="130" y="{y}" width="{w:.0f}" height="32" fill="{BLUE}" fill-opacity="0.75"/>')
        g.text(122, y + 21, nm, 11, INK, anchor="end", weight=800)
        g.text(136 + w, y + 21, f"{cc} cc", 10, INK, anchor="start", weight=700)
    g.text(240, 30, "brain capacity across Homo", 12, INK, weight=800)
    g.text(240, 300, "habilis 650-800 cc · erectus 900 cc (1.5 mya) · Neanderthal 1400 cc", 10, SOFT, weight=700)


def _mito(g: Svg, s: dict):
    """Mitochondrion: double membrane - outer smooth, inner folded into cristae (more area; ETS and ATP synthase / F₁ particles); the matrix
    holds Krebs-cycle enzymes, circular DNA, 70S ribosomes; site of aerobic respiration (powerhouse); divides by fission."""
    _ell(g, 240, 160, 190, 100, "#F9DADA", INK, 2.4)
    _ell(g, 240, 160, 176, 88, "#FFF4DC", RED, 1.6)
    for k in range(6):
        x = 110 + k * 52
        top = k % 2 == 0
        y0 = 72 if top else 248
        g.path(f"M{x - 10} {y0} L{x - 10} {160 + (20 if top else -20)} Q{x} {160 + (36 if top else -36)} {x + 10} {160 + (20 if top else -20)} L{x + 10} {y0}", RED, 1.6)
    g.circle(150, 160, 10, "none", BLUE, 2)
    for x, y in ((300, 140), (330, 180), (200, 186)):
        g.circle(x, y, 3, INK, INK, 1)
    lab = [(240, 40, "outer membrane", "outer"), (420, 230, "inner membrane → cristae", "crist"), (240, 290, "matrix: Krebs enzymes", "matrix"),
           (150, 196, "DNA", "dna")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, avoid=True)


def _endomem(g: Svg, s: dict):
    """Endomembrane system (functions coordinated): RER (ribosomes, protein synthesis) → vesicles → Golgi cis (forming) face → trans
    (maturing) face, packaging / glycoproteins → lysosomes (hydrolases, acidic) and secretory vesicles; SER makes lipids / steroids;
    vacuoles (tonoplast). Mitochondria, chloroplasts and peroxisomes are not part of it."""
    _chain(g, [("Nucleus", "envelope ↔ ER"), ("RER", "proteins"), ("Vesicles", "transport"), ("Golgi", "cis → trans"),
               ("Lysosome", "hydrolases"), ("Secretion", "vesicles out")], y=90, hl=s.get("highlight"))
    g.text(240, 160, "SER: lipids and steroids · vacuole: tonoplast", 11, INK, weight=700)
    g.text(240, 182, "not endomembrane: mitochondria, chloroplasts, peroxisomes", 10, SOFT, weight=700)


def _nucleus(g: Svg, s: dict):
    """Interphase nucleus: double nuclear envelope with a perinuclear space (10-50 nm) and nuclear pores; nucleoplasm with nucleolus (rRNA
    synthesis, no membrane) and chromatin (DNA + histones); the outer membrane is continuous with the ER."""
    g.circle(220, 160, 120, "#DCEBF7", INK, 2.4)
    g.circle(220, 160, 110, "none", INK, 1.6)
    for a in range(0, 360, 45):
        import math as _mm
        x, y = 220 + 115 * _mm.cos(_mm.radians(a)), 160 + 115 * _mm.sin(_mm.radians(a))
        g.circle(x, y, 5, "#FFFFFF", ORANGE, 2)
    g.circle(250, 150, 30, "#F9DADA", RED, 1.6)
    g.path("M150 200 C170 170 180 230 200 200 C220 170 230 230 250 220", BLUE, 2)
    lab = [(400, 60, "nuclear envelope (2 membranes)", "envelope"), (400, 100, "nuclear pore", "pore"), (250, 196, "nucleolus (rRNA)", "nucleolus"),
           (170, 236, "chromatin", "chromatin")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), anchor="start" if x > 280 else "middle", weight=700, avoid=True)


def _centromere(g: Svg, s: dict):
    """Chromosome types by centromere position, classified by code from the arm ratio q/p: metacentric (middle, ≈ 1, equal arms),
    sub-metacentric (slightly off, < 3), acrocentric (near an end, very short p arm), telocentric (terminal, no p arm)."""
    types = [("metacentric", 1.0), ("sub-metacentric", 2.0), ("acrocentric", 6.0), ("telocentric", 99)]
    for k, (nm, r) in enumerate(types):
        x = 70 + k * 110
        L = 170
        p = 0 if r >= 99 else L / (1 + r)
        top = 60
        for dx in (-7, 7):
            _box(g, x + dx - 6, top, 12, L, "#DCEBF7", BLUE, 6)
        g.circle(x, top + p, 9, "#F9DADA", RED, 1.6)
        g.text(x, 260, nm, 10, _hl(nm, s) if s.get("highlight") else INK, weight=800)
        g.text(x, 276, "q/p ≈ 1" if r == 1 else "no p arm" if r >= 99 else f"q/p ≈ {r:g}", 9, SOFT)
    g.text(240, 34, "centromere position (red) sets the arm lengths", 12, INK, weight=800)


def _ribosome(g: Svg, s: dict):
    """Ribosome subunits in Svedberg units (S = sedimentation, not additive): prokaryotic 70S = 50S + 30S, eukaryotic 80S = 60S + 40S
    (also 70S in mitochondria and chloroplasts); no membrane; sites of protein synthesis; polysome = many ribosomes on one mRNA."""
    for k, (tot, big, small, who) in enumerate(((70, 50, 30, "prokaryote · mitochondria · plastids"), (80, 60, 40, "eukaryote cytoplasm"))):
        cx = 130 + k * 220
        _ell(g, cx, 130, 70, 46, "#DCEBF7", BLUE)
        _ell(g, cx, 200, 54, 30, "#F9DADA", RED)
        g.text(cx, 134, f"{big}S", 14, BLUE, weight=800)
        g.text(cx, 204, f"{small}S", 13, RED, weight=800)
        g.text(cx, 60, f"{tot}S", 18, INK, weight=800)
        g.text(cx, 258, who, 9, SOFT, weight=700)
    g.text(240, 296, "S (Svedberg) measures sedimentation: 50S + 30S = 70S, not 80S", 11, INK, weight=800)


def _nitrowaste(g: Svg, s: dict):
    """Nitrogenous wastes: ammonia (most toxic, needs most water; ammonotelic - bony fish, aquatic amphibians and insects), urea (less toxic,
    made in the liver; ureotelic - mammals, many terrestrial amphibians, marine fish), uric acid (least toxic, pellet / paste, least water;
    uricotelic - reptiles, birds, land snails, insects)."""
    rows = [("Ammonia", "ammonotelic", "bony fish, aquatic amphibians", 3, 3), ("Urea", "ureotelic", "mammals, marine fish", 2, 2),
            ("Uric acid", "uricotelic", "reptiles, birds, insects", 1, 1)]
    hl = str(s.get("highlight", "")).lower()
    for k, (nm, kind, who, tox, water) in enumerate(rows):
        y = 40 + k * 76
        _box(g, 20, y, 440, 60, CREAM if hl and hl in nm.lower() else "#FFFFFF", INK)
        g.text(36, y + 24, nm, 13, INK, anchor="start", weight=800)
        g.text(36, y + 44, f"{kind}: {who}", 10, SOFT, anchor="start", weight=700)
        g.text(330, y + 24, "toxicity " + "●" * tox, 10, RED, anchor="start", weight=800)
        g.text(330, y + 44, "water " + "●" * water, 10, BLUE, anchor="start", weight=800)


def _dialysis(g: Svg, s: dict):
    """Haemodialysis (artificial kidney): blood from an artery + heparin (anticoagulant) → coiled cellophane tube bathed in dialysing fluid
    of the same composition as plasma minus nitrogenous wastes → urea and other wastes diffuse out down their gradient → anti-heparin added
    → blood back to a vein."""
    g.arrow(30, 80, 110, 80, RED, 2.4)
    g.text(84, 66, "artery + heparin", 10, RED, weight=800)
    _box(g, 110, 50, 260, 180, "#DCEBF7", BLUE, 10)
    g.path("M130 80 " + " ".join(f"Q{150 + k * 40} {60 if k % 2 else 110} {170 + k * 40} 80" for k in range(5)) + " L350 120 " +
           " ".join(f"Q{330 - k * 40} {100 if k % 2 else 150} {310 - k * 40} 130" for k in range(5)), RED, 3)
    for x, y in ((200, 180), (260, 200), (300, 170)):
        g.text(x, y, "urea →", 9, ORANGE, weight=800)
    g.arrow(370, 200, 450, 200, BLUE, 2.4)
    g.text(410, 186, "+ anti-heparin → vein", 10, BLUE, weight=800)
    g.text(240, 260, "dialysing fluid = plasma minus nitrogenous wastes", 11, INK, weight=800)
    g.text(240, 280, "wastes diffuse out down the concentration gradient", 10, SOFT, weight=700)


def _amphibolic(g: Svg, s: dict):
    """Respiration as an amphibolic pathway: carbohydrates → glucose → glycolysis; fats → glycerol (enters as PGAL) + fatty acids (→ acetyl
    CoA); proteins → amino acids (deaminated; enter as pyruvate, acetyl CoA or Krebs intermediates) - catabolic and, in reverse (fatty acids
    from acetyl CoA), anabolic too."""
    nodes = [("Carbohydrates", 80, 40), ("Fats", 240, 40), ("Proteins", 400, 40), ("Glucose", 80, 110), ("Glycerol → PGAL", 200, 110),
             ("Fatty acids", 300, 110), ("Amino acids", 400, 110), ("Pyruvate", 120, 190), ("Acetyl CoA", 270, 190), ("Krebs cycle", 270, 260)]
    pos = {}
    for nm, x, y in nodes:
        _box(g, x - 54, y - 16, 108, 32, CREAM if str(s.get("highlight", "")).lower() in nm.lower() and s.get("highlight") else "#FFFFFF", INK)
        g.text(x, y + 4, nm, 10, INK, weight=800)
        pos[nm] = (x, y)
    for a, b in (("Carbohydrates", "Glucose"), ("Fats", "Glycerol → PGAL"), ("Fats", "Fatty acids"), ("Proteins", "Amino acids"),
                 ("Glucose", "Pyruvate"), ("Glycerol → PGAL", "Pyruvate"), ("Fatty acids", "Acetyl CoA"), ("Pyruvate", "Acetyl CoA"),
                 ("Acetyl CoA", "Krebs cycle"), ("Amino acids", "Krebs cycle")):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        g.arrow(x1, y1 + 17, x2, y2 - 17, BLUE, 1.4)
    g.text(420, 300, "catabolic + anabolic = amphibolic", 10, RED, anchor="end", weight=800)


def _acidsol(g: Svg, s: dict):
    """Chemical analysis of living tissue: grind in trichloroacetic acid (Cl₃CCOOH) → filter → acid-soluble filtrate (micromolecules,
    MW < 1000 Da: amino acids, sugars, nucleotides) and acid-insoluble retentate (macromolecules: proteins, nucleic acids, polysaccharides;
    lipids appear here as membrane fragments though their MW < 800 Da)."""
    g.text(240, 30, "tissue + trichloroacetic acid → grind → filter", 12, INK, weight=800)
    g.path("M180 50 L300 50 L250 130 L230 130 Z", INK, 2, fill="#FFF4DC")
    g.arrow(240, 132, 240, 200, BLUE, 2)
    _box(g, 20, 60, 150, 110, "#FFFFFF", ORANGE)
    g.text(95, 84, "retentate", 12, ORANGE, weight=800)
    for k, t in enumerate(("proteins", "nucleic acids", "polysaccharides", "lipids (membranes)")):
        g.text(95, 106 + k * 16, t, 9, INK, weight=700)
    _box(g, 160, 200, 160, 100, "#DCEBF7", BLUE)
    g.text(240, 222, "acid-soluble filtrate", 12, BLUE, weight=800)
    for k, t in enumerate(("amino acids, sugars", "nucleotides", "MW < 1000 Da")):
        g.text(240, 244 + k * 16, t, 9, INK, weight=700)
    g.text(400, 120, "retentate = macromolecules", 10, ORANGE, weight=800)


def _polysacch(g: Svg, s: dict):
    """Polysaccharides: cellulose (homopolymer of glucose, unbranched, plant cell walls, no blue with iodine), starch (helical; holds I₂ →
    blue), glycogen (animal store, highly branched), inulin (fructose polymer), chitin (N-acetyl-glucosamine, exoskeletons); the right end
    is reducing, the left non-reducing."""
    rows = [("Cellulose", "straight chain", "no colour with I₂", "plant walls"), ("Starch", "helix", "blue with I₂", "plant store"),
            ("Glycogen", "highly branched", "", "animal store")]
    for k, (nm, shape, i2, use) in enumerate(rows):
        y = 50 + k * 80
        g.text(20, y + 4, nm, 12, INK, anchor="start", weight=800)
        g.text(20, y + 22, use, 9, SOFT, anchor="start")
        for j in range(9):
            x = 130 + j * 26
            yy = y + (0 if nm != "Starch" else (8 if j % 2 else -8))
            g.circle(x, yy, 8, "#FFF4DC", ORANGE, 1.4)
            if nm == "Glycogen" and j in (2, 5):
                g.line(x, yy + 8, x + 10, yy + 26, INK, 1.4)
                g.circle(x + 14, yy + 32, 7, "#FFF4DC", ORANGE, 1.2)
        g.text(130, y + 30 if nm != "Glycogen" else y - 16, f"{shape}{' · ' + i2 if i2 else ''}", 9, BLUE, anchor="start", weight=800)
    g.text(240, 300, "all three are glucose polymers; inulin = fructose, chitin = amino-sugar", 10, INK, weight=700)


def _nucleotide(g: Svg, s: dict):
    """Nucleoside vs nucleotide: a nitrogenous base (adenine, guanine - purines; cytosine, uracil, thymine - pyrimidines) + a pentose
    (ribose / deoxyribose) = nucleoside (e.g. adenosine); + phosphate on the sugar = nucleotide (e.g. adenylic acid); nucleotides joined by
    phosphodiester bonds form nucleic acids."""
    _box(g, 50, 110, 80, 50, "#DCEBF7", BLUE, 8)
    g.text(90, 140, "phosphate", 10, BLUE, weight=800)
    g.path("M180 110 L230 100 L250 140 L215 170 L170 150 Z", INK, 2, fill="#FFF4DC")
    g.text(212, 140, "sugar", 10, INK, weight=800)
    _box(g, 300, 90, 110, 60, "#F9DADA", RED, 8)
    g.text(355, 116, "base", 11, RED, weight=800)
    g.text(355, 134, "A, G, C, U / T", 9, INK, weight=700)
    g.line(130, 135, 170, 140, INK, 2)
    g.line(240, 120, 300, 120, INK, 2)
    g.path("M160 200 L420 200", ORANGE, 2)
    g.text(290, 220, "nucleoside = base + sugar (adenosine)", 11, ORANGE, weight=800)
    g.path("M40 250 L420 250", GREEN, 2)
    g.text(230, 270, "nucleotide = base + sugar + phosphate (adenylic acid)", 11, GREEN, weight=800)


def _semtubule(g: Svg, s: dict):
    """Seminiferous tubule section (testis: 250 lobules, 1-3 tubules each; testis 4-5 cm × 2-3 cm): from the wall inward spermatogonia (2n)
    → primary spermatocytes → secondary spermatocytes → spermatids → sperms in the lumen; Sertoli cells nurse them; Leydig (interstitial)
    cells outside the tubules make androgens (testosterone)."""
    import math as _mm
    g.circle(200, 160, 120, "#FFF4DC", INK, 2.4)
    g.circle(200, 160, 40, "#FFFFFF", INK, 1.4)
    rings = [(108, "#DCEBF7", "spermatogonia (2n)"), (88, "#E6EEF8", "primary spermatocytes"), (70, "#F9DADA", "secondary spermatocytes"),
             (54, "#FCE8E8", "spermatids")]
    for r, col, _nm in rings:
        for a in range(0, 360, 30):
            g.circle(200 + r * _mm.cos(_mm.radians(a)), 160 + r * _mm.sin(_mm.radians(a)), 7, col, BLUE, 1)
    for a in range(0, 360, 45):
        x, y = 200 + 34 * _mm.cos(_mm.radians(a)), 160 + 34 * _mm.sin(_mm.radians(a))
        g.line(x, y, 200 + 18 * _mm.cos(_mm.radians(a + 20)), 160 + 18 * _mm.sin(_mm.radians(a + 20)), INK, 1.4)
    for k, (_r, _c, nm) in enumerate(rings):
        g.text(340, 70 + k * 28, f"{k + 1}. {nm}", 10, INK, anchor="start", weight=700)
    g.text(340, 70 + 4 * 28, "5. sperms in the lumen", 10, RED, anchor="start", weight=800)
    g.text(340, 210, "Sertoli cells: nurse", 10, GREEN, anchor="start", weight=700)
    g.text(340, 236, "Leydig cells (outside): androgens", 10, ORANGE, anchor="start", weight=700)
    g.circle(328, 232, 6, "#FFE2B8", ORANGE, 1.4)


def _follicle(g: Svg, s: dict):
    """Follicle development in the ovary: primary follicle (primary oocyte + 1 layer of granulosa cells; ~60 000-80 000 left at puberty)
    → secondary (more granulosa layers + theca) → tertiary (fluid-filled antrum; meiosis I completes → secondary oocyte + 1st polar body)
    → Graafian follicle → ovulation (LH surge) → corpus luteum (progesterone) → corpus albicans if no pregnancy."""
    st = [("Primary", 1, False), ("Secondary", 3, False), ("Tertiary", 4, True), ("Graafian", 5, True)]
    for k, (nm, layers, antrum) in enumerate(st):
        cx, r = 60 + k * 100, 22 + layers * 5
        g.circle(cx, 120, r, "#FFF4DC", ORANGE, 1.6)
        if antrum:
            _ell(g, cx + 6, 120, r * 0.55, r * 0.45, "#DCEBF7", BLUE, 1)
        g.circle(cx - (r * 0.35 if antrum else 0), 120, 9, PINK, RED, 1.4)
        g.text(cx, 190, nm, 11, _hl(nm, s) if s.get("highlight") else INK, weight=800)
        from .kit_bio5 import _leader
        _leader(g, cx, 190, nm, 11, cx, 120 + r)  # iteration 98: stage label -> its follicle (highlight callouts)
        if k < 3:
            g.arrow(cx + r + 4, 120, cx + 100 - 30, 120, INK, 1.4)
    _box(g, 400, 220, 70, 36, "#FFE2B8", ORANGE, 8)
    g.text(435, 243, "corpus luteum", 8, INK, weight=800)
    from .kit import anchor
    anchor(g, "corpus luteum", 435, 238)  # the label sits in its box
    g.arrow(400, 150, 430, 216, RED, 1.6)
    g.text(320, 210, "ovulation (LH surge)", 10, RED, weight=800)
    g.text(220, 280, "antrum appears in the tertiary follicle; meiosis I completes there", 10, SOFT, weight=700)
    g.text(220, 300, "corpus luteum → progesterone; no pregnancy → corpus albicans", 10, SOFT, weight=700)


def _mammary(g: Svg, s: dict):
    """Mammary gland milk route: 15-20 lobes, each with clusters of alveoli (milk secreted, stored in their lumens) → mammary tubules →
    mammary duct → mammary ampulla → lactiferous duct → nipple."""
    _chain(g, [("Alveoli", "secrete milk"), ("Tubules", "mammary"), ("Duct", "mammary"), ("Ampulla", "mammary"), ("Lactiferous", "duct"),
               ("Nipple", "milk out")], y=90, hl=s.get("highlight"))
    g.text(240, 170, "15-20 lobes per breast · alveoli in each lobe", 11, INK, weight=700)


def _fertilise(g: Svg, s: dict):
    """Fertilisation to implantation: sperm reaches the ampullary-isthmic junction → contact with the zona pellucida → acrosome reaction
    (enzymes) → entry; zona changes block polyspermy → secondary oocyte completes meiosis II (ovum + 2nd polar body) → zygote (2n) →
    cleavage (2, 4, 8, 16 blastomeres; 8-16 = morula) → blastocyst (trophoblast + inner cell mass) → implantation in the endometrium."""
    _chain(g, [("Zona contact", "ampullary-isthmic"), ("Acrosome", "enzymes, entry"), ("Block", "no polyspermy"), ("Meiosis II", "ovum + polar body"),
               ("Zygote", "2n")], y=70, hl=s.get("highlight"))
    _chain(g, [("Cleavage", "2 → 4 → 8 cells"), ("Morula", "8-16 blastomeres"), ("Blastocyst", "trophoblast + ICM"), ("Implantation", "endometrium")],
           y=190, hl=s.get("highlight"))
    g.text(240, 130, "↓ mitotic divisions in the oviduct", 10, SOFT, weight=700)
    g.text(240, 264, "inner cell mass → embryo · trophoblast → placenta (with the uterus)", 10, INK, weight=700)


def _placenta(g: Svg, s: dict):
    """Placenta: chorionic villi interdigitate with the uterine tissue; supplies O₂ and nutrients, removes CO₂ and wastes; joined to the
    embryo by the umbilical cord; endocrine - hCG, hPL, oestrogens, progestogens (and relaxin, from the ovary late in pregnancy)."""
    _box(g, 30, 60, 420, 60, "#F9DADA", RED, 8)
    for k in range(10):
        x = 60 + k * 38
        g.path(f"M{x} 120 Q{x + 6} 150 {x + 12} 120", RED, 2)
    g.text(240, 92, "maternal side: uterine tissue", 11, INK, weight=800)
    g.text(240, 170, "chorionic villi (foetal)", 10, RED, weight=700)
    g.line(240, 180, 240, 240, BLUE, 6)
    g.text(256, 220, "umbilical cord", 10, BLUE, anchor="start", weight=700)
    g.text(240, 270, "O₂ + nutrients → foetus · CO₂ + wastes → mother", 11, INK, weight=800)
    g.text(240, 292, "hormones: hCG, hPL, oestrogens, progestogens (relaxin: ovary)", 10, ORANGE, weight=700)
    from .kit import anchor
    from .kit_bio5 import _leader
    for k, ax, ay in (("maternal side", 240, 100), ("umbilical cord", 240, 220)):
        anchor(g, k, ax, ay)  # on its part / beside the cord
    _leader(g, 240, 170, "chorionic villi (foetal)", 10, 256, 136)  # the label sits below the villi: a leader to a villus tip


def _gonadaxis(g: Svg, s: dict):
    """Hormonal control of the male (and female) gonads: hypothalamus GnRH → anterior pituitary LH + FSH; male - LH → Leydig cells →
    androgens (spermatogenesis, secondary characters), FSH → Sertoli cells → factors for spermiogenesis; female - FSH grows follicles
    (oestrogen), LH surge → ovulation, corpus luteum (progesterone)."""
    _box(g, 170, 20, 140, 36, "#FFF4DC", INK)
    g.text(240, 43, "Hypothalamus: GnRH", 11, INK, weight=800)
    g.arrow(240, 58, 240, 86, INK, 2)
    _box(g, 160, 88, 160, 36, "#FFF4DC", INK)
    g.text(240, 111, "Ant. pituitary: LH + FSH", 11, INK, weight=800)
    for x, top, bot in ((110, "LH → Leydig cells", "androgens"), (370, "FSH → Sertoli cells", "spermiogenesis factors")):
        g.arrow(240, 126, x, 170, BLUE, 1.8)
        _box(g, x - 80, 172, 160, 50, "#DCEBF7", BLUE)
        g.text(x, 192, top, 10, INK, weight=800)
        g.text(x, 210, bot, 9, SOFT)
    g.text(240, 262, "female: FSH → follicles (oestrogen) · LH surge → ovulation", 10, RED, weight=700)


def _dnacontent(g: Svg, s: dict):
    """DNA content (C) and chromosome number through the cell cycle and meiosis, by code from the card's 2n (default 46): G₁ 2C / 2n →
    S doubles DNA 4C (chromosome number unchanged 2n) → G₂ 4C → mitosis: two cells 2C / 2n; meiosis I → n chromosomes, 2C each cell →
    meiosis II → 1C / n. The step down in chromosome number happens at meiosis I (reductional)."""
    n2 = int(s.get("diploid", 46))
    st = [("G₁", 2, n2), ("S", 4, n2), ("G₂", 4, n2), ("after meiosis I", 2, n2 // 2), ("after meiosis II", 1, n2 // 2)]
    X = lambda k: 60 + k * 84  # noqa: E731
    Y = lambda c: 240 - c * 40  # noqa: E731
    g.line(50, 240, 460, 240, INK, 1.4)
    g.line(50, 60, 50, 240, INK, 1.4)
    for c in (1, 2, 4):
        g.text(44, Y(c) + 4, f"{c}C", 10, INK, anchor="end", weight=700)
    d = "M" + " L".join(f"{X(k) + d_:.0f} {Y(c)}" for k, (_n, c, _ch) in enumerate(st) for d_ in (0, 60))
    g.path(d, BLUE, 2.6)
    for k, (nm, c, ch) in enumerate(st):
        g.text(X(k) + 30, Y(c) - 10, f"{ch}", 10, RED, weight=800)
        g.text(X(k) + 30, 258 + (k % 2) * 14, nm, 9, INK, weight=700)
    g.text(250, 40, f"DNA content (blue) and chromosome number (red), 2n = {n2}", 11, INK, weight=800)
    g.text(250, 300, f"mitosis instead: G₂ 4C → two cells 2C, still {n2} · S doubles DNA, not the number", 10, SOFT, weight=700)
    _m(g).update({"after_meiosis": n2 // 2})


def _prophase1(g: Svg, s: dict):
    """Prophase I of meiosis in five sub-stages: leptotene (chromosomes condense), zygotene (synapsis of homologues, synaptonemal complex,
    bivalents / tetrads), pachytene (crossing over at recombination nodules, recombinase), diplotene (synaptonemal complex dissolves,
    chiasmata visible; may last months / years in oocytes), diakinesis (terminalisation of chiasmata, spindle forms, nuclear envelope
    and nucleolus disappear)."""
    _chain(g, [("Leptotene", "condensing"), ("Zygotene", "synapsis, bivalent"), ("Pachytene", "crossing over"), ("Diplotene", "chiasmata"),
               ("Diakinesis", "terminalisation")], y=110, hl=s.get("highlight"))
    g.text(240, 40, "prophase I sub-stages (meiosis I)", 12, INK, weight=800)
    g.text(240, 190, "synaptonemal complex forms in zygotene, dissolves in diplotene", 10, SOFT, weight=700)
    g.text(240, 210, "recombination nodules + recombinase: crossing over in pachytene", 10, SOFT, weight=700)


def _cytokinesis(g: Svg, s: dict):
    """Cytokinesis: animal cells - a furrow in the plasma membrane deepens until the cell is pinched in two; plant cells (rigid wall) - a cell
    plate (future middle lamella) forms in the centre from vesicles and grows outward to the walls. Karyokinesis without cytokinesis gives a
    multinucleate syncytium (liquid endosperm of coconut)."""
    _ell(g, 120, 150, 90, 70, "#F9DADA", INK, 2)
    g.path("M120 80 Q100 150 120 220", INK, 0)
    g.path("M110 80 Q130 150 110 220", RED, 0)
    g.path("M120 80 L112 110 M120 220 L112 190", RED, 3)
    g.circle(80, 150, 16, "#DCEBF7", BLUE, 1.4)
    g.circle(160, 150, 16, "#DCEBF7", BLUE, 1.4)
    g.text(120, 260, "animal: furrow pinches in", 11, RED, weight=800)
    _box(g, 270, 80, 180, 140, "#EEF5E6", GREEN, 2)
    g.line(360, 110, 360, 190, GREEN, 4)
    for y in (100, 200):
        g.circle(360, y, 4, "#FFFFFF", GREEN, 1.4)
    g.circle(310, 150, 16, "#DCEBF7", BLUE, 1.4)
    g.circle(410, 150, 16, "#DCEBF7", BLUE, 1.4)
    g.text(360, 260, "plant: cell plate grows outward", 11, GREEN, weight=800)
    g.text(240, 300, "no cytokinesis after karyokinesis → syncytium (coconut endosperm)", 10, SOFT, weight=700)


NEW = {"restriction": _restriction, "competent": _competent, "downstream": _downstream, "bttoxin": _bttoxin, "rnai": _rnai,
       "genetherapy": _genetherapy, "elisa": _elisa, "miller": _miller, "homology": _homology, "melanism": _melanism, "hominid": _hominid,
       "mito": _mito, "endomem": _endomem, "nucleus": _nucleus, "centromere": _centromere, "ribosome": _ribosome, "nitrowaste": _nitrowaste,
       "dialysis": _dialysis, "amphibolic": _amphibolic, "acidsol": _acidsol, "polysacch": _polysacch, "nucleotide": _nucleotide, "semtubule": _semtubule, "follicle": _follicle, "mammary": _mammary, "fertilise": _fertilise, "placenta": _placenta, "gonadaxis": _gonadaxis, "dnacontent": _dnacontent, "prophase1": _prophase1, "cytokinesis": _cytokinesis}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
