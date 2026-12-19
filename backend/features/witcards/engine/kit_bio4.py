"""Biology kit 4 ($0, 18 Dec): Locomotion (skeleton counts, joints, muscle hierarchy, cross-bridge cycle), Photosynthesis (chloroplast,
C₄ / Kranz, photorespiration, chemiosmosis, absorption vs action spectrum) and Respiration in Plants (glycolysis, Krebs cycle, ETS,
RQ by code, fermentation). Counts and ratios are computed in code from the card's numbers."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_bio3 import CREAM, PINK, _box, _chain, _ell, _fit_text, _hl, _ring
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _skeleton(g: Svg, s: dict):
    """Human skeleton counts (NCERT): axial 80 (skull 29 incl. 8 cranial + 14 facial + hyoid + 6 ear ossicles, vertebral column 26,
    sternum 1, ribs 24) + appendicular 126 (limbs 60 + 60, pectoral girdle 4, pelvic girdle 2) = 206, totals by code."""
    ax = {"skull": 29, "vertebrae": 26, "sternum": 1, "ribs": 24}
    ap = {"fore limbs": 60, "hind limbs": 60, "pectoral girdles": 4, "pelvic girdles": 2}
    A, P = sum(ax.values()), sum(ap.values())
    for col, (nm, d, tot, c) in enumerate((("Axial", ax, A, BLUE), ("Appendicular", ap, P, ORANGE))):
        x = 30 + col * 230
        _box(g, x, 40, 200, 40, CREAM if str(s.get("highlight", "")).lower() == nm.lower() else "#FFFFFF", c)
        g.text(x + 100, 66, f"{nm}: {tot}", 14, c, weight=800)
        for k, (part, n) in enumerate(d.items()):
            y = 110 + k * 36
            g.add(f'<rect x="{x}" y="{y}" width="{n * 3:.0f}" height="24" fill="{c}" fill-opacity="0.7"/>')
            g.text(x + n * 3 + 6, y + 17, f"{part} {n}", 10, INK, anchor="start", weight=700)
    g.text(240, 290, f"total = {A} + {P} = {A + P} bones", 13, RED, weight=800)
    g.text(240, 310, "skull 29 = 8 cranial + 14 facial + 1 hyoid + 6 ear ossicles", 10, SOFT)
    _m(g).update({"axial": A, "appendicular": P, "total": A + P})


def _joints(g: Svg, s: dict):
    """Joints by movement (NCERT): fibrous (no movement: skull sutures), cartilaginous (limited: between vertebrae), synovial (fluid-filled
    cavity, free movement): ball and socket (humerus-pectoral girdle), hinge (knee), pivot (atlas-axis), gliding (carpals), saddle (carpal
    -metacarpal of thumb)."""
    _chain(g, [("Fibrous", "sutures: none"), ("Cartilaginous", "vertebrae: little"), ("Synovial", "free, fluid cavity")], y=60, hl=s.get("highlight"))
    syn = [("Ball & socket", "shoulder"), ("Hinge", "knee"), ("Pivot", "atlas-axis"), ("Gliding", "carpals"), ("Saddle", "thumb")]
    hl = str(s.get("highlight", "")).lower()
    for k, (nm, ex) in enumerate(syn):
        x = 52 + k * 94
        col = RED if hl and hl in nm.lower() else INK
        g.line(386, 88, x, 168, SOFT, 1)
        _box(g, x - 44, 170, 88, 50, CREAM if col == RED else "#EEF5E6", col)
        g.text(x, 192, nm, 10, col, weight=800)
        g.text(x, 210, ex, 9, SOFT)
    g.text(240, 270, "movement: fibrous none → cartilaginous limited → synovial free", 11, INK, weight=800)


def _musclehier(g: Svg, s: dict):
    """Skeletal muscle hierarchy: muscle (fascia) → fascicles → muscle fibre (sarcolemma, sarcoplasm, many nuclei, sarcoplasmic reticulum
    Ca²⁺ store) → myofibrils (light I and dark A bands) → sarcomere (Z to Z), the functional unit → actin (thin) + myosin (thick)."""
    _chain(g, [("Muscle", "fascia"), ("Fascicle", "bundle"), ("Fibre", "syncytium"), ("Myofibril", "A / I bands"), ("Sarcomere", "Z to Z"),
               ("Filaments", "actin, myosin")], y=110, hl=s.get("highlight"))
    g.text(240, 190, "fibre: sarcolemma, many nuclei, sarcoplasmic reticulum stores Ca²⁺", 11, INK, weight=700)
    g.text(240, 214, "sarcomere = functional unit of contraction", 11, RED, weight=800)


def _crossbridge(g: Svg, s: dict):
    """Sliding-filament cross-bridge cycle: motor neuron signal → acetylcholine → action potential → Ca²⁺ from the sarcoplasmic reticulum
    binds troponin, exposing myosin sites on actin → myosin head (ADP + Pi, energised by ATP hydrolysis) binds = cross-bridge → power
    stroke pulls actin to the M line, ADP + Pi released → new ATP detaches the head → cycle repeats while Ca²⁺ stays."""
    _ring(g, [("Ca²⁺ binds troponin", "sites on actin open"), ("Cross-bridge", "myosin head binds"), ("Power stroke", "actin slides, ADP + Pi off"),
              ("ATP binds", "head detaches"), ("ATP → ADP + Pi", "head re-cocked")], r=118, hl=s.get("highlight"))
    g.text(240, 166, "Ca²⁺ pumped back", 9, SOFT, weight=700)
    g.text(240, 180, "→ relaxation", 9, SOFT, weight=700)


def _chloroplast(g: Svg, s: dict):
    """Chloroplast: double membrane; stroma (dark reactions: Calvin cycle enzymes, RuBisCO); grana = stacks of thylakoids joined by stroma
    lamellae (light reactions: pigments, PS I / II, ETS, ATP synthase); own DNA and 70S ribosomes."""
    _ell(g, 240, 160, 200, 110, "#EEF5E6", INK, 2.4)
    _ell(g, 240, 160, 190, 100, "#F5FAEF", INK, 1.2)
    for gx in (130, 220, 310):
        for k in range(5):
            g.add(f'<rect x="{gx - 22}" y="{120 + k * 14}" width="44" height="11" rx="5" fill="{GREEN}" fill-opacity="0.8"/>')
    for a, b in ((152, 198), (242, 288)):
        g.line(a, 155, b, 162, GREEN, 3)
    lab = [(130, 100, "granum (thylakoid stack)", "grana"), (265, 206, "stroma lamella", "lamella"), (360, 230, "stroma", "stroma"),
           (240, 34, "outer + inner membrane", "membrane")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, avoid=True)
    g.text(240, 300, "light reactions in the grana · Calvin cycle (RuBisCO) in the stroma", 11, INK, weight=800)


def _c4(g: Svg, s: dict):
    """Hatch-Slack (C₄) pathway with Kranz anatomy: mesophyll - CO₂ + PEP (3C) → OAA (4C) by PEP case (no RuBisCO here) → malate / aspartate
    → bundle sheath - decarboxylated, CO₂ released → Calvin cycle (RuBisCO, no photorespiration) → pyruvate (3C) back to mesophyll → PEP
    (uses ATP). Bundle sheath: thick walls, many large chloroplasts, no intercellular spaces."""
    _box(g, 20, 40, 200, 230, "#F5FAEF", GREEN)
    _box(g, 260, 40, 200, 230, "#FFF4DC", ORANGE)
    g.text(120, 30, "mesophyll cell", 12, GREEN, weight=800)
    g.text(360, 30, "bundle sheath cell", 12, ORANGE, weight=800)
    steps = [(120, 80, "CO₂ + PEP (3C)"), (120, 150, "OAA (4C)"), (120, 220, "malate (4C)"), (360, 246, "malate → CO₂ + pyruvate"),
             (360, 120, "CO₂ → Calvin cycle"), (360, 80, "sugars (RuBisCO)")]
    for x, y, t in steps:
        g.text(x, y, t, 11, _hl(t.split()[0], s) if s.get("highlight") else INK, weight=800)
    g.arrow(120, 90, 120, 136, INK, 2)
    g.text(128, 116, "PEP case", 9, BLUE, anchor="start", weight=700)
    g.arrow(120, 160, 120, 206, INK, 2)
    g.arrow(184, 216, 286, 216, INK, 2)
    g.arrow(360, 206, 360, 134, INK, 2)
    g.path("M300 256 Q240 300 160 240", BLUE, 1.8)
    g.text(240, 296, "pyruvate back → PEP (ATP)", 9, BLUE, weight=700)
    g.text(240, 324, "Kranz anatomy: no RuBisCO in mesophyll, no photorespiration", 10, SOFT, weight=700)


def _photoresp(g: Svg, s: dict):
    """Photorespiration (C₃ plants): RuBisCO binds O₂ instead of CO₂ when O₂ is high: RuBP + O₂ → 1 PGA + 1 phosphoglycolate; no sugar,
    no ATP / NADPH made - energy wasted; RuBisCO's affinity for CO₂ exceeds O₂, so the CO₂:O₂ ratio decides. Absent in C₄ plants."""
    _box(g, 170, 40, 140, 44, "#FFF4DC", INK)
    g.text(240, 67, "RuBisCO + RuBP", 12, INK, weight=800)
    g.arrow(200, 86, 110, 150, GREEN, 2.4)
    g.arrow(280, 86, 370, 150, RED, 2.4)
    g.text(120, 116, "+ CO₂ (carboxylation)", 10, GREEN, anchor="end", weight=800)
    g.text(360, 116, "+ O₂ (oxygenation)", 10, RED, anchor="start", weight=800)
    g.text(100, 172, "2 PGA → Calvin → sugar", 11, GREEN, weight=800)
    g.text(380, 172, "1 PGA + 1 phosphoglycolate", 11, RED, weight=800)
    g.text(380, 192, "no sugar, no ATP / NADPH", 10, RED, weight=700)
    g.text(240, 260, "high O₂ : CO₂ favours oxygenation · C₄ plants avoid it by concentrating CO₂", 10, INK, weight=700)


def _chemiosmosis(g: Svg, s: dict):
    """Chemiosmotic ATP synthesis across the thylakoid membrane: water splitting (lumen side) and PQ moving H⁺ inward, NADP⁺ reductase
    removing H⁺ from the stroma → proton gradient (lumen high H⁺) → H⁺ flows out through ATP synthase (CF₀ channel, CF₁ head on the
    stroma side) → ATP. In mitochondria the same with F₀-F₁ and H⁺ in the intermembrane space."""
    _box(g, 30, 140, 420, 40, "#EEF5E6", GREEN, 4)
    g.text(240, 110, "stroma (low H⁺)", 12, INK, weight=800)
    g.text(240, 240, "lumen (high H⁺)", 12, RED, weight=800)
    for x in (80, 150, 300):
        g.arrow(x, 120, x, 196, RED, 1.8)
    g.text(80, 216, "H⁺", 10, RED, weight=800)
    _box(g, 370, 130, 36, 60, "#DCEBF7", BLUE, 6)
    g.circle(388, 112, 20, "#DCEBF7", BLUE, 2)
    g.arrow(388, 220, 388, 92, BLUE, 2.4)
    g.text(420, 100, "ATP synthase (CF₁)", 10, BLUE, anchor="start", weight=800)
    g.text(420, 210, "CF₀ channel", 10, BLUE, anchor="start", weight=700)
    g.text(388, 70, "ADP + Pi → ATP", 11, GREEN, weight=800)
    g.text(150, 280, "H₂O splitting + PQ + NADP⁺ reductase build the gradient", 10, SOFT, weight=700)


def _spectrum(g: Svg, s: dict):
    """Absorption spectra of chlorophyll a (peaks ~430, 662 nm), chlorophyll b (~453, 642 nm) and carotenoids (~450-480 nm) with the action
    spectrum of photosynthesis closely matching chlorophyll a - most photosynthesis in blue and red light, little in green."""
    X = lambda nm: 50 + (nm - 400) * 1.3  # noqa: E731
    Y = lambda v: 250 - v * 190  # noqa: E731
    pk = lambda nm, c, w: math.exp(-((nm - c) / w) ** 2)  # noqa: E731
    cur = {"chlorophyll a": (BLUE, lambda n: 0.95 * pk(n, 430, 18) + 0.7 * pk(n, 662, 14)),
           "chlorophyll b": (GREEN, lambda n: 0.85 * pk(n, 453, 16) + 0.5 * pk(n, 642, 12)),
           "carotenoids": (ORANGE, lambda n: 0.6 * pk(n, 465, 26)),
           "action spectrum": (RED, lambda n: 0.9 * pk(n, 440, 30) + 0.75 * pk(n, 665, 22) + 0.08)}
    g.line(50, 250, 440, 250, INK, 1.4)
    g.line(50, 50, 50, 250, INK, 1.4)
    for nm in (400, 500, 600, 700):
        g.text(X(nm), 266, str(nm), 9, INK)
    g.text(245, 284, "wavelength (nm)", 10, SOFT)
    for k, (nm, (col, f)) in enumerate(cur.items()):
        d = "M" + " L".join(f"{X(n):.1f} {Y(f(n)):.1f}" for n in range(400, 701, 4))
        g.path(d, col, 2.2)
        g.text(452, 60 + k * 16, nm, 9, col, anchor="end", weight=800)
    g.text(X(430), Y(0.95) - 8, "430", 9, BLUE, weight=700)
    g.text(X(662), Y(0.7) - 8, "662", 9, BLUE, weight=700)
    g.text(245, 310, "action spectrum follows chlorophyll a: blue and red drive photosynthesis", 10, INK, weight=700)


def _glycolysis(g: Svg, s: dict):
    """Glycolysis (EMP) in the cytoplasm: glucose → glucose-6-P (ATP used) → fructose-6-P → fructose-1,6-bisP (ATP used) → 2 × G3P (PGAL)
    → 2 × 1,3-bisPGA (2 NADH) → 2 × 3-PGA (2 ATP) → 2 × PEP → 2 pyruvate (2 ATP). Net 2 ATP + 2 NADH per glucose (tally by code)."""
    st = [("glucose", 0, 0), ("glucose-6-P", -1, 0), ("fructose-6-P", 0, 0), ("fructose-1,6-bisP", -1, 0), ("2 G3P (PGAL)", 0, 0),
          ("2 BPGA", 0, 2), ("2 PGA", 2, 0), ("2 PEP", 0, 0), ("2 pyruvate", 2, 0)]
    atp = nadh = 0
    for k, (nm, a, n) in enumerate(st):
        y = 24 + k * 32
        atp += a
        nadh += n
        g.text(160, y + 4, nm, 11, _hl(nm, s) if s.get("highlight") else INK, weight=800)
        if a or n:
            t = (f"{a:+d} ATP" if a else "") + ("  " if a and n else "") + (f"+{n} NADH" if n else "")
            g.text(260, y - 10, t, 9, RED if a < 0 else GREEN, anchor="start", weight=800)
        if k < len(st) - 1:
            g.arrow(160, y + 9, 160, y + 22, INK, 1.4)
    g.text(400, 150, f"net {atp} ATP", 14, RED, weight=800)
    g.text(400, 172, f"+ {nadh} NADH", 14, BLUE, weight=800)
    g.text(400, 196, "cytoplasm, no O₂ needed", 10, SOFT)
    _m(g).update({"net_atp": atp, "nadh": nadh})


def _krebs(g: Svg, s: dict):
    """Krebs (TCA) cycle in the mitochondrial matrix, one turn: acetyl CoA (2C) + OAA (4C) → citrate (6C) → α-ketoglutarate (5C, CO₂ +
    NADH) → succinyl CoA (4C, CO₂ + NADH) → succinate (GTP / ATP) → fumarate (FADH₂) → malate → OAA (NADH). Per turn 2 CO₂, 3 NADH,
    1 FADH₂, 1 ATP; per glucose ×2 (by code)."""
    turns = int(s.get("turns", 1))
    _ring(g, [("Citrate", "6C"), ("α-Ketoglutarate", "5C · CO₂, NADH"), ("Succinyl CoA", "4C · CO₂, NADH"), ("Succinate", "GTP → ATP"),
              ("Fumarate", "FADH₂"), ("Malate", "4C"), ("OAA", "4C · NADH")], r=120, hl=s.get("highlight"))
    g.text(240, 154, "acetyl CoA (2C)", 10, RED, weight=800)
    g.text(240, 170, "joins OAA", 10, RED, weight=700)
    tot = {k: v * turns for k, v in (("CO2", 2), ("NADH", 3), ("FADH2", 1), ("ATP", 1))}
    g.text(240, 318, f"{turns} turn{'s' if turns > 1 else ''}: {tot['CO2']} CO₂ · {tot['NADH']} NADH · {tot['FADH2']} FADH₂ · {tot['ATP']} ATP",
           11, INK, weight=800)
    _m(g).update(tot)


def _ets(g: Svg, s: dict):
    """Electron transport system (inner mitochondrial membrane): NADH → complex I (NADH dehydrogenase) → ubiquinone → complex III (cyt bc₁)
    → cytochrome c → complex IV (cyt a-a₃, Cu) → O₂ + 4H⁺ → 2H₂O; FADH₂ enters at complex II. Complex V (F₀-F₁ ATP synthase) uses the
    H⁺ gradient: 1 NADH → 3 ATP, 1 FADH₂ → 2 ATP (NCERT), by code for the card's counts."""
    nadh, fadh = int(s.get("nadh", 1)), int(s.get("fadh", 0))
    _chain(g, [("Complex I", "NADH in"), ("UQ", "ubiquinone"), ("Complex III", "cyt bc₁"), ("Cyt c", "mobile"), ("Complex IV", "cyt a-a₃"),
               ("O₂ → H₂O", "final acceptor")], y=90, hl=s.get("highlight"))
    g.text(120, 150, "FADH₂ → complex II → UQ", 10, BLUE, weight=700)
    _box(g, 330, 160, 130, 44, "#DCEBF7", BLUE)
    g.text(395, 186, "Complex V: ATP synthase", 9, BLUE, weight=800)
    atp = 3 * nadh + 2 * fadh
    g.text(240, 250, f"{nadh} NADH × 3 + {fadh} FADH₂ × 2 = {atp} ATP", 13, RED, weight=800)
    _m(g).update({"atp": atp})


RQS = {"carbohydrate": (6, 6, "C₆H₁₂O₆ + 6O₂ → 6CO₂ + 6H₂O"), "fat": (102, 145, "2C₅₁H₉₈O₆ + 145O₂ → 102CO₂ + 98H₂O"),
       "protein": (9, 10, "≈ 0.9"), "organic acid": (4, 1, "malic acid: RQ > 1")}


def _rq(g: Svg, s: dict):
    """Respiratory quotient RQ = CO₂ evolved / O₂ consumed, by code from the substrate's equation: carbohydrate 6/6 = 1, fat (tripalmitin)
    102/145 ≈ 0.7, protein ≈ 0.9, organic acids > 1; anaerobic respiration (no O₂) infinite."""
    names = [n for n in (s.get("substrates") or list(RQS)) if n in RQS]
    rq = {n: RQS[n][0] / RQS[n][1] for n in names}
    for k, n in enumerate(names):
        y = 50 + k * 56
        w = min(rq[n], 4.2) * 70
        g.text(130, y + 22, n, 11, INK, anchor="end", weight=800)
        g.add(f'<rect x="140" y="{y}" width="{w:.1f}" height="32" fill="{RED if n == s.get("highlight") else BLUE}" fill-opacity="0.75"/>')
        g.text(146 + w, y + 21, f"RQ {RQS[n][0]}/{RQS[n][1]} = {rq[n]:.2f}", 10, INK, anchor="start", weight=800)
        g.text(146 + w, y + 36, RQS[n][2], 8, SOFT, anchor="start")
    g.text(240, 300, "RQ = volume of CO₂ evolved / volume of O₂ consumed", 11, INK, weight=800)
    _m(g).update({k: round(v, 2) for k, v in rq.items()})


def _ferment(g: Svg, s: dict):
    """Fate of pyruvate: aerobic (mitochondria: pyruvate → acetyl CoA + CO₂ + NADH → Krebs, ETS) vs anaerobic in the cytoplasm - alcoholic
    fermentation (yeast: pyruvate → acetaldehyde + CO₂ → ethanol, NADH re-oxidised, pyruvic decarboxylase + alcohol dehydrogenase) or
    lactic acid (muscle, bacteria: lactate dehydrogenase). Fermentation nets only the 2 ATP of glycolysis; yeast die at ~13 % ethanol."""
    g.text(240, 40, "glucose → 2 pyruvate (glycolysis, 2 ATP net)", 12, INK, weight=800)
    for k, (t, sub, col) in enumerate((("Aerobic", "acetyl CoA → Krebs + ETS (O₂)", GREEN), ("Alcoholic", "ethanol + CO₂ (yeast)", ORANGE),
                                       ("Lactic acid", "lactate (muscle, bacteria)", RED))):
        x = 90 + k * 150
        g.arrow(240, 52, x, 112, INK, 1.8)
        _box(g, x - 66, 116, 132, 56, CREAM if str(s.get("highlight", "")).lower() in t.lower() and s.get("highlight") else "#FFFFFF", col)
        _fit_text(g, x, 140, t, 12, col, 132, weight=800)  # iteration 94: fitted with real font metrics
        _fit_text(g, x, 158, sub, 9, SOFT, 132)
    g.text(240, 220, "anaerobic: NADH re-oxidised to NAD⁺, only 2 ATP per glucose", 11, INK, weight=700)
    g.text(240, 242, "yeast poison themselves at ~13 % alcohol", 10, SOFT)


def _enzyme(g: Svg, s: dict):
    """Enzyme activity: "kind" mm (Michaelis-Menten v = Vmax·[S] / (Km + [S]); Km = [S] at Vmax / 2 read off by code; a competitive
    inhibitor raises Km, Vmax unchanged), "temp" (optimum ~37 °C, denatured above) or "ph" (pepsin ~2, trypsin ~8 optima)."""
    kind = s.get("kind", "mm")
    X0, Y0 = 60, 250
    g.line(X0, Y0, 440, Y0, INK, 1.4)
    g.line(X0, 40, X0, Y0, INK, 1.4)
    g.text(30, 34, "rate", 10, SOFT, anchor="start")
    if kind == "mm":
        vmax, km = float(s.get("vmax", 1)), float(s.get("km", 2))
        kmi = float(s.get("km_inhibited", km * 3))
        X = lambda x: X0 + x * 18  # noqa: E731
        Y = lambda v: Y0 - v / vmax * 170  # noqa: E731
        for k_, col, lab in ((km, BLUE, "no inhibitor"), (kmi, RED, "competitive inhibitor")):
            d = "M" + " L".join(f"{X(x / 4):.1f} {Y(vmax * (x / 4) / (k_ + x / 4)):.1f}" for x in range(0, 85))
            g.path(d, col, 2.4)
            g.text(X(21) - 4, Y(vmax * 21 / (k_ + 21)) - 8, lab, 9, col, anchor="end", weight=800)
        g.line(X0, Y(vmax), 440, Y(vmax), SOFT, 1.2)
        g.text(446, Y(vmax) + 4, "Vmax", 10, INK, anchor="start", weight=700)
        g.line(X0, Y(vmax / 2), X(km), Y(vmax / 2), BLUE, 1.2)
        g.line(X(km), Y(vmax / 2), X(km), Y0, BLUE, 1.2)
        g.text(X(km), Y0 + 16, f"Km = {km:g}", 10, BLUE, weight=800)
        g.text(X0 - 4, Y(vmax / 2) + 4, "Vmax/2", 9, INK, anchor="end", weight=700)
        g.text(330, Y0 + 30, "substrate concentration [S]", 10, SOFT)
        _m(g).update({"km": km, "km_inhibited": kmi})
    else:
        opt = {"temp": [("enzyme", float(s.get("opt", 37)), 0, 80, " °C")], "ph": [("pepsin", 2.0, 0, 14, ""), ("trypsin", 8.0, 0, 14, "")]}[
            "temp" if kind == "temp" else "ph"]
        lo, hi = opt[0][2], opt[0][3]
        X = lambda x: X0 + (x - lo) / (hi - lo) * 370  # noqa: E731
        for k, (nm, o, _a, _b, unit) in enumerate(opt):
            w = (hi - lo) / (5 if kind == "ph" else 4)
            d = "M" + " L".join(f"{X(lo + i * (hi - lo) / 100):.1f} {Y0 - 170 * math.exp(-(((lo + i * (hi - lo) / 100) - o) / (w / 2)) ** 2):.1f}" for i in range(101))
            col = (BLUE, RED)[k]
            g.path(d, col, 2.4)
            g.text(X(o), Y0 - 180, f"{nm}: optimum {o:g}{unit}", 10, col, weight=800)
        for v in range(int(lo), int(hi) + 1, 10 if kind == "temp" else 2):
            g.text(X(v), Y0 + 16, str(v), 9, INK)
        g.text(250, Y0 + 34, "temperature (°C)" if kind == "temp" else "pH", 10, SOFT)


def _protein4(g: Svg, s: dict):
    """Protein structure levels: primary (amino-acid sequence, N- to C-terminus, peptide bonds), secondary (α-helix right-handed / β-sheet,
    H-bonds), tertiary (the folded 3-D chain), quaternary (several subunits, e.g. haemoglobin 2α + 2β)."""
    _chain(g, [("Primary", "sequence"), ("Secondary", "α-helix / β-sheet"), ("Tertiary", "3-D fold"),
               ("Quaternary", "Hb: 2α + 2β")], y=80, hl=s.get("highlight"))
    for k in range(8):
        g.circle(60 + k * 22, 170, 9, "#DCEBF7", BLUE, 1.4)
    g.text(60, 196, "N-terminus", 9, SOFT, anchor="start")
    d = "M200 200 " + " ".join(f"Q{210 + k * 12} {150 if k % 2 else 210} {216 + k * 12} 180" for k in range(6))
    g.path(d, RED, 2)
    g.path("M300 170 C330 140 360 220 330 200 C300 180 360 150 380 190", GREEN, 3)
    for dx, dy in ((0, 0), (36, 0), (0, 34), (36, 34)):
        g.circle(410 + dx, 160 + dy, 14, ORANGE if dx else PINK, INK, 1.4)
    g.text(240, 270, "shape decides function; denaturing destroys 2°-4° but not the primary sequence", 10, INK, weight=700)


NEW = {"skeleton": _skeleton, "joints": _joints, "musclehier": _musclehier, "crossbridge": _crossbridge, "chloroplast": _chloroplast, "c4": _c4,
       "photoresp": _photoresp, "chemiosmosis": _chemiosmosis, "spectrum": _spectrum, "glycolysis": _glycolysis, "krebs": _krebs, "ets": _ets,
       "rq": _rq, "ferment": _ferment, "enzyme": _enzyme, "protein4": _protein4}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
