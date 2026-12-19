"""Biology kit 3 (root, 18 Dec: the families Body Fluids, Molecular Basis and Principles of Inheritance fell back to text boxes for, plus
root's additions). Heart and double circulation, the ECG from the heart rate, the nephron with what happens where, the action potential,
the synapse, the sarcomere relaxed vs contracted (band lengths by code), the alveolus with NCERT partial pressures, the O₂-haemoglobin
curve with its shift (saturations by code), the Z-scheme, the Calvin cycle (ATP / NADPH per CO₂ by code), the respiration ATP tally
(by code), the menstrual cycle (ovulation day from the cycle length), the embryo sac (7 cells, 8 nuclei), the digestive tract with
enzyme sites, the eye, the ear, stomata open / closed, double fertilisation (ploidy by code), the nitrogen cycle, DNA-fingerprint gel
bands (migration from fragment size by code), the PCR cycle (copies 2ⁿ by code), recombinant-DNA steps and the antibody."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
PINK, PALE, CREAM = "#E7A1B0", "#F5F1E8", "#FFF4DC"


def _box(g, x, y, w, h, fill="#FFFFFF", c=INK, rx=6):
    g.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="1.6"/>')


def _ell(g, cx, cy, rx, ry, fill="#FFFFFF", c=INK, sw=1.6):
    g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')


def _hl(name, s):
    return RED if str(s.get("highlight", "")).lower() in name.lower() and s.get("highlight") else INK


def _fit_text(g, x, y, t, size, col, w, weight=600, lo=7.0):
    """Iteration 94: box text measured with the real font - shrink to fit the box (never below `lo` px), else wrap to two lines;
    never spills out of its box."""
    from .kit import text_width
    sz = size
    while sz > lo and text_width(t, sz) > w - 8:
        sz -= 0.5
    if text_width(t, sz) <= w - 8 or " " not in t:
        g.text(x, y, t, sz, col, weight=weight)
        return
    ws = t.split()
    k = min(range(1, len(ws)), key=lambda i: abs(len(" ".join(ws[:i])) - len(" ".join(ws[i:]))))
    a, b = " ".join(ws[:k]), " ".join(ws[k:])
    sz = size
    while sz > lo and max(text_width(a, sz), text_width(b, sz)) > w - 8:
        sz -= 0.5
    g.text(x, y - sz * 0.55, a, sz, col, weight=weight)
    g.text(x, y + sz * 0.55, b, sz, col, weight=weight)


def _chain(g, steps, y=150, hl=None, w=None):
    """Boxes left to right joined by arrows; steps = [(title, sub)]."""
    n = len(steps)
    gap = 460 / n
    w = w or min(96, gap - 14)
    for k, (t, sub) in enumerate(steps):
        x = 10 + gap * k + gap / 2
        col = RED if hl and hl.lower() in t.lower() else INK
        _box(g, x - w / 2, y - 26, w, 52, CREAM if col == RED else "#FFFFFF", col)
        _fit_text(g, x, y - 8, t, 11, col, w, weight=800)
        _fit_text(g, x, y + 12, sub, 9, SOFT, w)
        if k < n - 1:
            g.arrow(x + w / 2 + 2, y, x + gap - w / 2 - 2, y, INK, 2)


def _ring(g, nodes, cx=240, cy=160, r=110, hl=None, edges=None):
    """Nodes on a circle with arrows between neighbours (a cycle); edges = labels on each arrow."""
    pts = []
    n = len(nodes)
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for k, ((t, sub), (x, y)) in enumerate(zip(nodes, pts)):
        col = RED if hl and hl.lower() in t.lower() else INK
        _box(g, x - 52, y - 20, 104, 40, CREAM if col == RED else "#FFFFFF", col)
        _fit_text(g, x, y - 5, t, 11, col, 104, weight=800)
        _fit_text(g, x, y + 11, sub, 9, SOFT, 104)
    for k in range(n):
        (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % n]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        g.arrow(x1 + ux * 40, y1 + uy * 28, x2 - ux * 40, y2 - uy * 28, BLUE, 2)
        if edges and k < len(edges) and edges[k]:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ox, oy = (mx - cx) * 0.22, (my - cy) * 0.22
            g.text(mx + ox, my + oy, edges[k], 9, BLUE, weight=700, avoid=True)


def _heart(g: Svg, s: dict):
    """Four chambers with the valves and the double circulation: body → venae cavae → RA → tricuspid → RV → pulmonary artery → lungs →
    pulmonary veins → LA → bicuspid (mitral) → LV → aorta → body. Deoxygenated blue on the right side, oxygenated red on the left."""
    ch = [("RA", 120, 70, BLUE), ("LA", 260, 70, RED), ("RV", 120, 170, BLUE), ("LV", 260, 170, RED)]
    for nm, x, y, col in ch:
        _box(g, x, y, 120, 90, "#DCEBF7" if col == BLUE else "#F9DADA", _hl(nm, s), 14)
        g.text(x + 60, y + 50, nm, 16, col, weight=800)
    g.line(240, 60, 240, 270, INK, 3)
    g.text(180, 168, "tricuspid", 10, INK, weight=700)
    g.text(320, 168, "bicuspid", 10, INK, weight=700)
    g.arrow(60, 40, 118, 100, BLUE, 2.5)
    g.text(54, 30, "venae cavae (from body)", 10, BLUE, anchor="start", weight=700)
    g.arrow(180, 260, 180, 300, BLUE, 2.5)
    g.text(180, 316, "pulmonary artery → lungs", 10, BLUE, weight=700)
    g.arrow(440, 40, 382, 100, RED, 2.5)
    g.text(446, 30, "pulmonary veins (from lungs)", 10, RED, anchor="end", weight=700)
    g.arrow(320, 260, 320, 300, RED, 2.5)
    g.text(330, 316, "aorta → body", 10, RED, weight=700)
    g.text(240, 344, "double circulation: pulmonary (RV → lungs → LA) + systemic (LV → body → RA)", 11, INK, weight=700)
    from .kit import anchor
    for k, ax, ay in (("RA", 180, 115), ("LA", 320, 115), ("RV", 180, 215), ("LV", 320, 215), ("tricuspid", 180, 165), ("bicuspid", 320, 165),
                      ("venae cavae", 118, 100), ("pulmonary artery", 180, 262), ("pulmonary veins", 382, 100), ("aorta", 320, 262)):
        anchor(g, k, ax, ay)  # chamber / valve labels sit on their part; vessel labels end the arrow that points to the part
    _m(g).update({"path": ["RA", "RV", "lungs", "LA", "LV", "body"]})


def _ecg(g: Svg, s: dict):
    """Two beats of a standard ECG; R-R interval = 60 / heart rate (s). P = atrial depolarisation, QRS = ventricular depolarisation,
    T = ventricular repolarisation; the beats per minute are counted from the QRS complexes."""
    hr = float(s.get("hr", 72))
    rr = 60.0 / hr
    sx = 340 / (2 * rr)
    x0, base = 60, 190
    d = f"M{x0} {base}"
    pts = [(0, 0), (0.05, 0), (0.09, -10), (0.13, 0), (0.18, 0), (0.2, 8), (0.22, -90), (0.25, 22), (0.27, 0), (0.38, 0), (0.46, -24),
           (0.54, 0)]
    for b in range(2):
        for t, v in pts:
            d += f" L{x0 + (b * rr + t) * sx:.1f} {base + v}"
        d += f" L{x0 + ((b + 1) * rr) * sx:.1f} {base}"
    g.path(d, RED, 2.4)
    for b in range(2):
        xb = x0 + b * rr * sx
        g.text(xb + 0.09 * sx, base - 18, "P", 12, INK, weight=800)
        g.text(xb + 0.22 * sx, base - 98, "R", 12, INK, weight=800)
        g.text(xb + 0.46 * sx, base - 32, "T", 12, INK, weight=800)
    g.text(xb + 0.25 * sx + 8, base + 34, "S", 11, INK, weight=800)
    g.text(x0 + 0.2 * sx - 6, base + 22, "Q", 11, INK, weight=800)
    xr1, xr2 = x0 + 0.22 * sx, x0 + (rr + 0.22) * sx
    g.line(xr1, 70, xr2, 70, BLUE, 1.4, dash=True)
    g.text((xr1 + xr2) / 2, 62, f"R-R = 60 / {hr:g} = {rr:.2f} s", 12, BLUE, weight=800)
    g.text(240, 262, "P: atria depolarise · QRS: ventricles depolarise (systole begins) · T: ventricles repolarise", 10, SOFT)
    _m(g).update({"rr": round(rr, 3), "hr": hr})


def _nephron(g: Svg, s: dict):
    """A nephron as one tube from Bowman's capsule to the collecting duct, each part with what happens there (NCERT): glomerulus
    filtration (~180 L/day, ~1.5 L urine), PCT reabsorbs ~70-80 % incl. all glucose / amino acids, descending limb permeable to water,
    ascending limb to ions (not water), DCT conditional Na⁺ / H⁺ / K⁺, collecting duct water under ADH; counter-current in the loop."""
    _ell(g, 70, 80, 34, 30, "#F9DADA", _hl("glomerulus", s))
    g.text(70, 84, "glomerulus", 9, RED, weight=800)
    d = "M100 92 C150 110 150 60 190 80 L200 250 Q215 280 230 250 L240 100 C270 60 300 120 330 90 L400 70 L400 300"
    g.path(d, INK, 3)
    lab = [(70, 132, "Bowman's capsule: filtration", "bowman"), (135, 16, "PCT: nutrients + 70-80 % ions, water back", "pct"),
           (105, 165, "descending limb:", "descending"), (105, 179, "water out", "descending"),
           (300, 165, "ascending limb:", "ascending"), (300, 179, "ions out, no water", "ascending"),
           (330, 34, "DCT: Na⁺, water (conditional); H⁺, K⁺ out", "dct"), (420, 190, "collecting duct", "collecting"),
           (420, 206, "water (ADH)", "collecting")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s) if key != "collecting" else _hl("collecting", s), anchor="start" if x >= 400 else "middle",
               weight=700, avoid=True)
    g.text(215, 300, "loop of Henle (counter-current)", 10, BLUE, weight=700)
    g.arrow(400, 300, 400, 330, INK, 2)
    g.text(400, 346, "urine (~1.5 L/day of ~180 L filtrate)", 10, INK, weight=700)


def _actionpot(g: Svg, s: dict):
    """Membrane potential vs time: resting −70 mV, threshold −55 mV, Na⁺ in → peak +30 mV (depolarisation), K⁺ out → repolarisation,
    undershoot ~−80 mV (hyperpolarisation), Na⁺/K⁺ pump restores. Values on the axis by code."""
    rest, thr, peak, low = float(s.get("rest", -70)), float(s.get("threshold", -55)), float(s.get("peak", 30)), float(s.get("under", -80))
    y = lambda v: 200 - (v + 70) * 1.6  # noqa: E731
    x0 = 70
    g.line(x0, 40, x0, 240, INK, 1.6)
    g.line(x0, 240, 450, 240, INK, 1.6)
    g.text(270, 262, "time (ms)", 11, SOFT)
    for v in (peak, 0, thr, rest, low):
        g.line(x0 - 4, y(v), x0, y(v), INK, 1.4)
        g.text(x0 - 8, y(v) + 4, f"{v:g}", 10, INK, anchor="end", weight=700)
    g.text(26, 30, "mV", 10, SOFT)
    d = (f"M{x0} {y(rest)} L150 {y(rest)} L170 {y(thr)} C185 {y(thr) - 40} 195 {y(peak)} 205 {y(peak)} C215 {y(peak)} 230 {y(rest)}"
         f" 245 {y(low)} C270 {y(low)} 300 {y(rest)} 330 {y(rest)} L440 {y(rest)}")
    g.path(d, RED, 2.6)
    g.line(x0, y(thr), 440, y(thr), BLUE, 1.2, dash=True)
    g.text(300, y(thr) - 6, "threshold", 10, BLUE, weight=700)
    g.text(150, y(peak) - 6, "Na⁺ in: depolarisation", 10, RED, weight=700)
    g.text(320, y(peak) + 30, "K⁺ out: repolarisation", 10, BLUE, weight=700)
    g.text(300, y(low) + 18, "hyperpolarisation", 10, SOFT, weight=700)
    _m(g).update({"amplitude": peak - rest})


def _synapse(g: Svg, s: dict):
    """Chemical synapse: impulse reaches the axon terminal → Ca²⁺ enters → vesicles release neurotransmitter (e.g. acetylcholine) into
    the cleft → it binds receptors on the post-synaptic membrane → ion channels open → new potential. One way only."""
    g.path("M60 60 L250 60 Q300 60 300 150 Q300 240 250 240 L60 240", INK, 2.4)
    g.path("M340 50 Q330 150 340 250 L440 250 L440 50 Z", INK, 2.4, fill="#EEF5E6")
    for i, (x, yy) in enumerate([(230, 110), (255, 150), (230, 190), (200, 140), (205, 95)]):
        g.circle(x, yy, 12, "#DCEBF7", BLUE, 1.6)
    for yy in (100, 130, 160, 190):
        g.circle(316, yy + 4, 2.5, ORANGE, ORANGE, 1)
        _box(g, 336, yy - 4, 10, 16, ORANGE, ORANGE, 2)
    g.text(150, 40, "pre-synaptic knob (axon terminal)", 11, INK, weight=800)
    g.text(400, 36, "post-synaptic membrane", 11, INK, weight=800)
    g.text(322, 280, "synaptic cleft", 10, ORANGE, weight=800)
    g.text(150, 270, "vesicles with neurotransmitter", 10, BLUE, weight=700)
    g.text(390, 160, "receptors →", 10, ORANGE, weight=700)
    g.arrow(20, 150, 70, 150, RED, 2.5)
    g.text(30, 136, "impulse", 10, RED, weight=700)
    g.text(240, 310, "1 impulse arrives → 2 Ca²⁺ in → 3 vesicles fuse, release → 4 binds receptors → 5 ion channels open", 10, INK,
           weight=700)


def _sarcomere(g: Svg, s: dict):
    """One sarcomere (Z to Z) relaxed and contracted. A band (myosin length) stays constant; actin length a = (L − H)/2 stays
    constant; contracted: H = L′ − 2a (≥ 0), I = L′ − A. Lengths in µm by code (sliding filament theory)."""
    L, A, H, Lc = float(s.get("L", 2.5)), float(s.get("A", 1.6)), float(s.get("H", 0.5)), float(s.get("Lc", 2.0))
    a = (L - H) / 2
    out = {}
    for row, (lab, LL) in enumerate((("relaxed", L), ("contracted", Lc))):
        sc = 150
        y = 70 + row * 130
        x0 = 240 - LL * sc / 2
        hh = max(0.0, LL - 2 * a)
        I = LL - A
        out[lab] = {"L": round(LL, 3), "H": round(hh, 3), "I": round(I, 3)}
        g.line(x0, y - 30, x0, y + 30, INK, 3)
        g.line(x0 + LL * sc, y - 30, x0 + LL * sc, y + 30, INK, 3)
        for dy in (-16, 0, 16):
            g.line(x0, y + dy - 6, x0 + a * sc, y + dy - 6, BLUE, 2)
            g.line(x0 + LL * sc, y + dy + 6, x0 + LL * sc - a * sc, y + dy + 6, BLUE, 2)
            g.line(240 - A * sc / 2, y + dy, 240 + A * sc / 2, y + dy, RED, 4)
        g.text(240, y + 46, lab, 11, INK, weight=800)
        g.text(240, y - 40, f"A = {A:g} µm (constant)   H = {hh:.2f} µm   I = {I:.2f} µm   L = {LL:g} µm", 10, INK, weight=700)
    g.text(240, 290, "thick myosin (red) · thin actin (blue) slides inwards: I and H shrink, A stays", 10, SOFT)
    _m(g).update(out)


def _alveolus(g: Svg, s: dict):
    """Gas exchange at an alveolus with NCERT partial pressures (mm Hg): alveolar air pO₂ 104, pCO₂ 40; deoxygenated blood pO₂ 40,
    pCO₂ 45; oxygenated blood pO₂ 95, pCO₂ 40. O₂ diffuses in, CO₂ out, each down its own gradient (computed)."""
    P = {"alv": (104, 40), "deoxy": (40, 45), "oxy": (95, 40)}
    _ell(g, 240, 100, 120, 64, "#EEF5E6")
    g.text(240, 92, "alveolus", 13, INK, weight=800)
    g.text(240, 112, f"pO₂ {P['alv'][0]} · pCO₂ {P['alv'][1]}", 11, INK, weight=700)
    g.path("M40 220 C160 180 320 180 440 220", BLUE, 14, op=0.25)
    g.text(70, 252, f"deoxygenated in: pO₂ {P['deoxy'][0]}, pCO₂ {P['deoxy'][1]}", 10, BLUE, anchor="start", weight=700)
    g.text(440, 270, f"oxygenated out: pO₂ {P['oxy'][0]}, pCO₂ {P['oxy'][1]}", 10, RED, anchor="end", weight=700)
    g.arrow(200, 164, 200, 196, RED, 2.4)
    g.arrow(290, 196, 290, 164, BLUE, 2.4)
    dO2, dC = P["alv"][0] - P["deoxy"][0], P["deoxy"][1] - P["alv"][1]
    g.text(140, 182, f"O₂ in (gradient {dO2})", 10, RED, weight=800)
    g.text(360, 182, f"CO₂ out (gradient {dC})", 10, BLUE, weight=800)
    g.text(240, 296, "pulmonary capillary · all values in mm Hg", 10, SOFT)
    _m(g).update({"dO2": dO2, "dCO2": dC})


def _o2curve(g: Svg, s: dict):
    """Oxygen-haemoglobin dissociation curve (Hill, n = 2.7, P₅₀ = 26.8 mm Hg) and a shifted curve (P₅₀ from the card; right shift =
    high pCO₂, H⁺, temperature, low pH → more O₂ unloaded). Saturation at alveoli (100) and tissues (40) by code."""
    n, p50, p50b = 2.7, 26.8, float(s.get("p50", 32))
    sat = lambda p, h: 100 * p ** n / (p ** n + h ** n)  # noqa: E731
    X = lambda p: 70 + p * 3.6  # noqa: E731
    Y = lambda v: 240 - v * 1.9  # noqa: E731
    g.line(70, 240, 440, 240, INK, 1.6)
    g.line(70, 40, 70, 240, INK, 1.6)
    g.text(255, 266, "pO₂ (mm Hg)", 11, SOFT)
    g.text(40, 30, "% saturation", 10, SOFT, anchor="start")
    for p in (0, 20, 40, 60, 80, 100):
        g.text(X(p), 254, str(p), 9, INK)
    for h, col, lab in ((p50, RED, "normal"), (p50b, BLUE, "right shift" if p50b > p50 else "left shift")):
        d = "M" + " L".join(f"{X(p):.1f} {Y(sat(p, h)):.1f}" for p in range(0, 101, 2))
        g.path(d, col, 2.4)
        g.text(X(100) + 4, Y(sat(100, h)) + (0 if col == RED else 14), lab, 10, col, anchor="start", weight=800)
    a, t = sat(100, p50), sat(40, p50)
    tb = sat(40, p50b)
    g.line(X(40), 240, X(40), Y(t), SOFT, 1.2, dash=True)
    g.text(X(40) + 4, Y(t) - 6, f"tissues: {t:.0f} % (shifted {tb:.0f} %)", 10, INK, anchor="start", weight=700)
    g.text(240, 290, f"unloaded per pass: {a - t:.0f} % normally, {sat(100, p50b) - tb:.0f} % when shifted", 11, INK, weight=800)
    _m(g).update({"sat100": round(a, 1), "sat40": round(t, 1), "sat40_shift": round(tb, 1)})


def _zscheme(g: Svg, s: dict):
    """Non-cyclic photophosphorylation (Z-scheme): H₂O split at PS II (P680) → e⁻ up to the primary acceptor → PQ → cytochrome b₆f
    (ATP made) → PC → PS I (P700) → acceptor → Fd → NADP⁺ reductase → NADPH. Cyclic: PS I only, ATP but no NADPH, no O₂."""
    cyc = s.get("kind") == "cyclic"
    E = lambda v: 260 - v * 34  # noqa: E731
    if not cyc:
        g.text(70, E(0) + 30, "H₂O → 2H⁺ + ½O₂ + 2e⁻", 10, BLUE, weight=700)
        g.arrow(80, E(0) + 14, 100, E(0), BLUE, 2)
        _box(g, 96, E(0) - 14, 72, 28, "#DCEBF7")
        g.text(132, E(0) + 4, "PS II P680", 10, INK, weight=800)
        g.arrow(132, E(0) - 16, 132, E(5) + 14, ORANGE, 2.4)
        g.text(150, E(5) - 2, "acceptor", 10, INK, anchor="start", weight=700)
        pts = [(170, E(4.4), "PQ"), (225, E(3.4), "cyt b₆f"), (280, E(2.4), "PC")]
        prev = (150, E(5) + 6)
        for x, yv, nm in pts:
            g.arrow(prev[0], prev[1], x - 6, yv - 4, INK, 1.8)
            g.text(x + 8, yv - 8, nm, 10, INK, anchor="start", weight=700)
            prev = (x, yv)
        g.text(225, E(3.4) + 30, "ATP made", 10, GREEN, weight=800)
        g.arrow(prev[0], prev[1], 306, E(1.4), INK, 1.8)
    _box(g, 300, E(1.4) - 14, 72, 28, "#F9DADA")
    g.text(336, E(1.4) + 4, "PS I P700", 10, INK, weight=800)
    g.arrow(336, E(1.4) - 16, 336, E(6.2) + 14, ORANGE, 2.4)
    g.text(352, E(6.2), "acceptor → Fd", 10, INK, anchor="start", weight=700)
    if cyc:
        g.path(f"M330 {E(6.2) + 18} C260 {E(4)} 260 {E(2)} 320 {E(1.4) - 16}", GREEN, 2.2)
        g.text(170, E(3.6), "cyclic: e⁻ back via cyt b₆f → ATP only", 10, GREEN, weight=800)
    else:
        g.arrow(400, E(6.2) + 10, 440, E(5), INK, 1.8)
        g.text(440, E(5) + 18, "NADP⁺ → NADPH", 10, RED, anchor="end", weight=800)
    g.text(240, 326, "cyclic photophosphorylation" if cyc else "Z-scheme (non-cyclic): ATP + NADPH + O₂", 12, INK, weight=800)


def _calvin(g: Svg, s: dict):
    """Calvin cycle in 3 stages for n CO₂ fixed: carboxylation (RuBisCO, n RuBP + n CO₂ → 2n PGA), reduction (2n ATP + 2n NADPH),
    regeneration (n ATP). Per CO₂ 3 ATP + 2 NADPH; per glucose (6 turns) 18 ATP + 12 NADPH, by code."""
    n = int(s.get("co2", 6))
    _ring(g, [("Carboxylation", f"{n} CO₂ + {n} RuBP → {2 * n} PGA"), ("Reduction", f"{2 * n} ATP + {2 * n} NADPH used"),
              ("Regeneration", f"{n} ATP: RuBP back")], r=96, hl=s.get("highlight"), edges=["RuBisCO", "G3P out", ""])
    g.text(240, 300, f"{n} CO₂ need {3 * n} ATP + {2 * n} NADPH" + (" = one glucose" if n == 6 else ""), 12, RED, weight=800)
    _m(g).update({"ATP": 3 * n, "NADPH": 2 * n})


def _resp(g: Svg, s: dict):
    """Aerobic respiration ATP tally per glucose (NCERT: NADH = 3 ATP, FADH₂ = 2 ATP): glycolysis 2 ATP + 2 NADH, link reaction 2 NADH,
    Krebs (×2) 2 ATP + 6 NADH + 2 FADH₂; ETS converts the carriers. Net by code (38)."""
    nadh, fadh = float(s.get("nadh", 3)), float(s.get("fadh", 2))
    rows = [("Glycolysis (cytoplasm)", 2, 2, 0), ("Pyruvate → acetyl CoA", 0, 2, 0), ("Krebs cycle (×2)", 2, 6, 2)]
    tot = 0.0
    for k, (nm, atp, nd, fd) in enumerate(rows):
        y = 50 + k * 56
        _box(g, 30, y, 420, 44, "#FFFFFF", _hl(nm.split()[0], s))
        sub = atp + nd * nadh + fd * fadh
        tot += sub
        g.text(40, y + 18, nm, 11, INK, anchor="start", weight=800)
        g.text(40, y + 34, f"{atp} ATP + {nd} NADH + {fd} FADH₂", 10, SOFT, anchor="start")
        g.text(440, y + 28, f"= {sub:g} ATP", 12, RED, anchor="end", weight=800)
    g.text(240, 240, f"net per glucose: {tot:g} ATP (NADH = {nadh:g}, FADH₂ = {fadh:g} via ETS, O₂ final acceptor)", 12, INK, weight=800)
    _m(g).update({"total": tot})


def _menstrual(g: Svg, s: dict):
    """Menstrual cycle of L days (default 28): menstrual phase days 1-5, follicular to ovulation on day L − 14 (LH surge), luteal
    phase (corpus luteum, progesterone) the last 14 days. Hormone curves are schematic; the day numbers are by code."""
    L = int(s.get("days", 28))
    ov = L - 14
    X = lambda d: 50 + (d - 1) * 390 / (L - 1)  # noqa: E731
    g.line(50, 220, 440, 220, INK, 1.6)
    for d in sorted({1, 5, ov, L}):
        g.line(X(d), 216, X(d), 224, INK, 1.4)
        g.text(X(d), 238, f"day {d}", 9, INK, weight=700)
    curves = [("LH", RED, lambda d: 20 + 140 * math.exp(-((d - ov + 0.5) / 1.2) ** 2)),
              ("FSH", ORANGE, lambda d: 30 + 50 * math.exp(-((d - ov + 1) / 2) ** 2) + 10 * math.exp(-((d - 3) / 3) ** 2)),
              ("oestrogen", BLUE, lambda d: 20 + 80 * math.exp(-((d - ov + 1.5) / 2.5) ** 2) + 30 * math.exp(-((d - ov - 7) / 3) ** 2)),
              ("progesterone", GREEN, lambda d: 10 + 90 * math.exp(-((d - ov - 7) / 3.5) ** 2))]
    for k, (nm, col, f) in enumerate(curves):
        d = "M" + " L".join(f"{X(t / 4):.1f} {215 - f(t / 4):.1f}" for t in range(4, 4 * L + 1))
        g.path(d, col, 2)
        g.text(450, 60 + k * 16, nm, 10, col, anchor="start", weight=800)
    for a, b, nm, col in ((1, 5, "menstrual", PINK), (5, ov, "follicular", "#DCEBF7"), (ov, L, "luteal", "#EEF5E6")):
        _box(g, X(a), 250, X(b) - X(a), 22, col, INK, 3)
        g.text((X(a) + X(b)) / 2, 265, nm, 9, INK, weight=800)
    g.text(X(ov), 34, f"ovulation day {ov} (LH surge)", 11, RED, weight=800)
    _m(g).update({"ovulation": ov})


def _embryosac(g: Svg, s: dict):
    """Mature embryo sac (Polygonum type): 3 antipodals at the chalazal end, central cell with 2 polar nuclei, egg apparatus (egg + 2
    synergids with filiform apparatus) at the micropylar end; 7 cells, 8 nuclei (from 1 functional megaspore by 3 mitoses), by code."""
    _ell(g, 240, 160, 90, 140, "#FFFFFF", INK, 2)
    for x in (215, 240, 265):
        g.circle(x, 52, 13, "#EEF5E6", _hl("antipodal", s), 1.6)
    g.circle(228, 160, 9, PALE, _hl("polar", s), 1.6)
    g.circle(252, 160, 9, PALE, _hl("polar", s), 1.6)
    _ell(g, 240, 262, 20, 22, PINK, _hl("egg", s))
    _ell(g, 212, 238, 14, 22, "#DCEBF7", _hl("synergid", s))
    _ell(g, 268, 238, 14, 22, "#DCEBF7", _hl("synergid", s))
    g.text(350, 52, "3 antipodals (chalazal end)", 10, INK, anchor="start", weight=700)
    g.text(350, 160, "central cell: 2 polar nuclei", 10, INK, anchor="start", weight=700)
    g.text(350, 238, "2 synergids (filiform apparatus)", 10, INK, anchor="start", weight=700)
    g.text(350, 266, "egg cell", 10, RED, anchor="start", weight=800)
    g.text(240, 324, "micropylar end", 10, SOFT)
    from .kit import anchor
    from .kit_bio5 import _leader
    for x, y, t, ax, ay in ((350, 52, "3 antipodals (chalazal end)", 279, 52), (350, 160, "central cell: 2 polar nuclei", 262, 160),
                            (350, 238, "2 synergids (filiform apparatus)", 283, 238), (350, 266, "egg cell", 261, 264)):
        from .kit import text_width
        _leader(g, x + text_width(t, 10) / 2, y, t, 10, ax, ay)  # iteration 98: leader from the (left-anchored) label's own edge
    for k in ("antipodal", "polar", "synergid"):
        anchor(g, k, *{"antipodal": (279, 52), "polar": (262, 160), "synergid": (283, 238)}[k])
    anchor(g, "micropylar end", 240, 302)
    cells, nuc = 3 + 1 + 3, 3 + 2 + 3
    g.text(110, 330, f"{cells} cells, {nuc} nuclei", 12, RED, weight=800)
    _m(g).update({"cells": cells, "nuclei": nuc})


def _digestive(g: Svg, s: dict):
    """Digestive tract top to bottom with the enzyme acting at each site (NCERT): mouth salivary amylase (starch → maltose, pH 6.8),
    stomach pepsin + HCl (proteins → peptones, pH 1.8), rennin (infants); duodenum pancreatic amylase, trypsin, lipase + bile
    (emulsifies); small intestine maltase, sucrase, lactase, dipeptidases, absorption; large intestine water absorption."""
    st = [("Mouth", "salivary amylase: starch → maltose (pH 6.8)"), ("Stomach", "pepsin + HCl: proteins → peptones (pH 1.8)"),
          ("Duodenum", "trypsin, pancreatic amylase, lipase; bile emulsifies fats"),
          ("Small intestine", "maltase, sucrase, lactase, dipeptidases; villi absorb"), ("Large intestine", "water + salts absorbed")]
    hl = str(s.get("highlight", "")).lower()
    for k, (site, enz) in enumerate(st):
        y = 30 + k * 56
        col = RED if hl and (hl in site.lower() or hl in enz.lower()) else INK
        _ell(g, 80, y + 20, 56, 22, CREAM if col == RED else "#F9DADA", col)
        g.text(80, y + 24, site, 10, col, weight=800)
        g.text(150, y + 24, enz, 10, col, anchor="start", weight=700)
        if k < len(st) - 1:
            g.arrow(80, y + 43, 80, y + 54, INK, 2)


def _eye(g: Svg, s: dict):
    """Human eye (section): cornea, iris + pupil, lens held by ciliary body / suspensory ligaments, aqueous and vitreous humour, retina
    with the fovea (yellow spot, cones only, sharpest) and the blind spot (optic nerve leaves, no photoreceptors). Light rays focus on
    the retina."""
    g.circle(260, 160, 110, "#FFFFFF", INK, 2.4)
    g.path("M150 110 Q130 160 150 210", BLUE, 3)
    _ell(g, 190, 160, 18, 40, "#DCEBF7", _hl("lens", s))
    g.line(160, 110, 176, 128, ORANGE, 4)
    g.line(160, 210, 176, 192, ORANGE, 4)
    g.path("M300 54 A110 110 0 0 1 300 266", RED, 4)
    g.circle(370, 160, 4, ORANGE, ORANGE, 1)
    g.line(364, 196, 450, 220, INK, 6)
    for dy in (-30, 30):
        g.line(60, 160 + dy, 172, 160 + dy * 0.9, ORANGE, 1.4)
        g.line(208, 160 + dy * 0.8, 368, 160, ORANGE, 1.4)
    lab = [(120, 92, "cornea", "cornea"), (150, 240, "iris / ciliary body", "iris"), (190, 220, "lens", "lens"),
           (270, 120, "vitreous humour", "vitreous"), (340, 40, "retina", "retina"), (420, 150, "fovea", "fovea"),
           (420, 250, "blind spot → optic nerve", "blind")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, avoid=True)


def _ear(g: Svg, s: dict):
    """Human ear: outer (pinna, auditory canal) | tympanic membrane | middle (malleus → incus → stapes, eustachian tube to pharynx) |
    oval window | inner (cochlea with the organ of Corti for hearing; semicircular canals + vestibule for balance)."""
    g.path("M30 90 Q10 160 40 230 Q60 180 50 150 Z", INK, 2, fill="#F9DADA")
    _box(g, 50, 140, 110, 24, PALE, INK, 4)
    g.line(160, 120, 160, 184, _hl("tympan", s), 4)
    for k, nm in enumerate(("malleus", "incus", "stapes")):
        g.circle(180 + k * 26, 152, 9, "#DCEBF7", _hl(nm, s), 1.6)
        g.text(180 + k * 26, 128 - (k % 2) * 14, nm, 9, _hl(nm, s), weight=700)
    g.line(240, 140, 240, 166, INK, 3)
    g.path("M200 168 Q220 230 260 280", BLUE, 6, op=0.5)
    g.path("M300 150 m-40 0 a40 40 0 1 0 80 0 a28 28 0 1 0 -56 0 a16 16 0 1 0 32 0", _hl("cochlea", s), 3)
    for k in range(3):
        g.circle(290 + k * 18, 80, 16, "none", _hl("semicircular", s), 2.4)
    lab = [(100, 128, "auditory canal", "canal"), (160, 206, "tympanic membrane", "tympan"), (248, 196, "oval window", "oval"),
           (240, 296, "eustachian tube", "eustachian"), (380, 200, "cochlea (organ of Corti: hearing)", "cochlea"),
           (390, 60, "semicircular canals (balance)", "semicircular"), (30, 250, "pinna", "pinna")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, avoid=True)
    g.text(240, 330, "outer ear | middle ear (3 ossicles) | inner ear", 11, INK, weight=800)


def _stomata(g: Svg, s: dict):
    """Stoma with two kidney-shaped guard cells, open and closed: K⁺ enters → water potential falls → water in → guard cells turgid,
    thick inner walls bow apart (radial microfibrils) → pore opens; K⁺ out → flaccid → closes (ABA closes stomata)."""
    for col_i, (lab, gap, fill) in enumerate((("open (turgid)", 16, "#EEF5E6"), ("closed (flaccid)", 2, "#F5F1E8"))):
        cx = 130 + col_i * 220
        _ell(g, cx - 22 - gap / 2, 140, 22, 70, fill, GREEN, 2)
        _ell(g, cx + 22 + gap / 2, 140, 22, 70, fill, GREEN, 2)
        _ell(g, cx, 140, max(1, gap / 2), 40, "#FFFFFF", INK, 1.4)
        g.text(cx, 236, lab, 12, INK, weight=800)
        g.text(cx, 256, "K⁺ in → water in" if col_i == 0 else "K⁺ out → water out", 10, BLUE if col_i == 0 else RED, weight=700)
    g.text(240, 60, "guard cells", 11, GREEN, weight=800)
    g.text(240, 290, "thick inner walls + radial microfibrils make turgid guard cells bow apart", 10, SOFT)


def _dblfert(g: Svg, s: dict):
    """Double fertilisation: pollen tube enters a synergid and releases 2 male gametes; one + egg (syngamy) → zygote, the other + 2
    polar nuclei (triple fusion) → primary endosperm nucleus. Ploidy by code from the parent's n (default haploid gametes)."""
    n = 1
    z, pen = 2 * n, 3 * n
    _chain(g, [("Pollen tube", "2 male gametes (n)"), ("Syngamy", "male (n) + egg (n)"), ("Zygote", f"{z}n → embryo")], y=90,
           hl=s.get("highlight"))
    _chain(g, [("2nd male gamete", "n"), ("Triple fusion", "n + 2 polar (n + n)"), ("PEN", f"{pen}n → endosperm")], y=200,
           hl=s.get("highlight"))
    g.text(240, 280, f"two fusions in one embryo sac = double fertilisation (zygote {z}n, PEN {pen}n)", 12, RED, weight=800)
    _m(g).update({"zygote": f"{z}n", "pen": f"{pen}n"})


def _ncycle(g: Svg, s: dict):
    """Nitrogen cycle: N₂ → (fixation: Rhizobium, Azotobacter, lightning) NH₃ → (nitrification: Nitrosomonas → NO₂⁻, Nitrobacter → NO₃⁻)
    → assimilation by plants → organic N → (ammonification by decomposers) NH₃; denitrification (Pseudomonas, Thiobacillus) NO₃⁻ → N₂."""
    _ring(g, [("N₂ (air)", "78 % of air"), ("NH₃ / NH₄⁺", "ammonia"), ("NO₂⁻", "nitrite"), ("NO₃⁻", "nitrate")], r=135,
          hl=s.get("highlight"), edges=["fixation (Rhizobium)", "Nitrosomonas", "Nitrobacter", "denitrification (Pseudomonas)"])
    _box(g, 192, 140, 96, 40, "#EEF5E6", _hl("organic", s))
    g.text(240, 157, "Organic N", 11, _hl("organic", s), weight=800)
    g.text(240, 172, "plants, animals", 9, SOFT)
    g.arrow(158, 160, 190, 160, GREEN, 2)
    g.arrow(290, 160, 322, 160, GREEN, 2)
    g.text(240, 336, "NO₃⁻ → organic N: assimilation by plants · organic N → NH₃: ammonification by decomposers", 10, GREEN, weight=700)


def _gel(g: Svg, s: dict):
    """Agarose gel: DNA (−) moves to the + electrode; smaller fragments travel further, distance ∝ log(size) by code. Lanes from the
    card (e.g. ladder, mother, child, alleged fathers): a child's every band is shared with mother or father (DNA fingerprinting)."""
    lanes = s.get("lanes") or {"Ladder": [5000, 3000, 2000, 1000, 500], "Mother": [3000, 1000], "Child": [3000, 2000],
                               "Father": [2000, 500]}
    names = list(lanes)[:6]
    allsz = [float(v) for n in names for v in lanes[n]]
    hi, lo = math.log10(max(allsz) * 1.2), math.log10(min(allsz) / 1.2)
    Y = lambda sz: 60 + (hi - math.log10(sz)) / (hi - lo) * 200  # noqa: E731
    w = 360 / len(names)
    _box(g, 50, 40, 380, 240, "#EEF2F7", INK, 4)
    for k, nm in enumerate(names):
        x = 60 + w * k + w / 2
        _box(g, x - 20, 44, 40, 8, "#FFFFFF", INK, 2)
        g.text(x, 32, nm[:9], 10, INK, weight=800)
        for sz in lanes[nm]:
            _box(g, x - 20, Y(float(sz)) - 3, 40, 6, BLUE, BLUE, 2)
            if k == 0:
                g.text(46, Y(float(sz)) + 4, f"{sz:g}" if isinstance(sz, float) else str(sz), 9, INK, anchor="end", weight=700)
    g.text(440, 50, "−", 14, INK, weight=800)
    g.text(440, 280, "+", 14, INK, weight=800)
    g.arrow(455, 70, 455, 260, RED, 2)
    g.text(240, 304, "smaller fragments run further (base pairs on the left)", 10, SOFT)
    m = {}
    if {"Mother", "Child"} <= set(lanes):
        others = [n for n in names if n not in ("Ladder", "Mother", "Child")]
        left = [b for b in lanes["Child"] if b not in lanes["Mother"]]
        m = {n: all(b in lanes[n] for b in left) for n in others}
    _m(g).update({"father_match": m})


def _pcr(g: Svg, s: dict):
    """PCR: each cycle = denaturation (~94 °C) → annealing of primers (~50-60 °C) → extension by Taq polymerase (~72 °C); copies double:
    N = N₀ × 2ⁿ after n cycles, by code."""
    n, n0 = int(s.get("cycles", 30)), int(s.get("start", 1))
    _ring(g, [("Denaturation", "~94 °C: strands part"), ("Annealing", "~55 °C: primers bind"), ("Extension", "~72 °C: Taq copies")],
          cx=150, cy=150, r=86, hl=s.get("highlight"))
    for k in range(4):
        y = 70 + k * 40
        cnt = n0 * 2 ** k
        g.text(310, y, f"cycle {k}", 10, SOFT, anchor="start")
        for j in range(min(cnt, 8)):
            g.line(360 + j * 12, y - 4, 368 + j * 12, y - 4, BLUE, 3)
        g.text(470, y, str(cnt), 10, INK, anchor="end", weight=800)
    N = n0 * 2 ** n
    g.text(240, 290, f"after {n} cycles: {n0} × 2^{n} = {N:,} copies", 12, RED, weight=800)
    _m(g).update({"copies": N})


def _rdna(g: Svg, s: dict):
    """Recombinant DNA: isolate DNA → cut vector and gene with the same restriction enzyme (EcoRI at 5′-GAATTC-3′, sticky ends) →
    ligate with DNA ligase → transform a competent host (Ca²⁺ / heat shock) → select on antibiotic (e.g. ampicillin resistance) →
    culture and recover the product."""
    _chain(g, [("Cut", "EcoRI: G↓AATTC"), ("Ligate", "DNA ligase"), ("Transform", "host E. coli"), ("Select", "antibiotic plate"),
               ("Culture", "product")], y=110, hl=s.get("highlight"))
    g.text(240, 180, "5′-G AATTC-3′  sticky ends pair with the gene cut by the same enzyme", 11, INK, weight=700)
    g.text(240, 200, "3′-CTTAA G-5′", 11, INK, weight=700)
    g.text(240, 240, "vector: plasmid with ori + selectable marker + cloning site", 10, SOFT)


def _antibody(g: Svg, s: dict):
    """Antibody (immunoglobulin) H₂L₂: two heavy and two light chains joined by disulfide bonds into a Y; the tips of the arms (variable
    regions) are the two antigen-binding sites. Types IgA, IgM, IgE, IgG, IgD (produced by B cells / plasma cells)."""
    for side in (-1, 1):
        g.line(240, 300, 240 + side * 8, 170, BLUE, 10)
        g.line(240 + side * 8, 170, 240 + side * 90, 60, BLUE, 10)
        g.line(240 + side * 36, 170, 240 + side * 112, 76, ORANGE, 8)
        g.circle(240 + side * 104, 54, 10, "#FFFFFF", RED, 2)
    for y in (200, 220):
        g.line(234, y, 246, y, INK, 2)
    g.line(222, 160, 238, 166, INK, 2)
    g.text(110, 40, "antigen-binding site", 10, RED, weight=800)
    g.text(370, 40, "antigen-binding site", 10, RED, weight=800)
    g.text(330, 250, "heavy chains (2)", 11, BLUE, anchor="start", weight=800)
    g.text(340, 140, "light chains (2)", 11, ORANGE, anchor="start", weight=800)
    g.text(150, 212, "disulfide (S-S) bonds", 10, INK, anchor="end", weight=700)
    g.text(240, 330, "H₂L₂: 2 heavy + 2 light chains", 12, INK, weight=800)


def _neuron(g: Svg, s: dict):
    """Myelinated neuron: dendrites → cyton (cell body with Nissl granules) → axon wrapped in myelin sheath (Schwann cells) with nodes of
    Ranvier → axon terminals with synaptic knobs; impulse jumps node to node (saltatory, faster). "myelinated": false draws a bare axon."""
    my = s.get("myelinated", True) is not False
    g.circle(80, 150, 30, "#F9DADA", _hl("cyton", s) if s.get("highlight") else INK, 2)
    for a in (120, 160, 200, 240):
        x, y = 80 + 30 * math.cos(math.radians(a)), 150 - 30 * math.sin(math.radians(a))
        g.line(x, y, x + 34 * math.cos(math.radians(a)), y - 34 * math.sin(math.radians(a)), INK, 2)
    g.line(110, 150, 400, 150, INK, 3)
    if my:
        for k in range(5):
            _box(g, 130 + k * 54, 140, 44, 20, "#FFF4DC", _hl("myelin", s), 9)
        for k in range(4):
            g.line(179 + k * 54, 128, 179 + k * 54, 136, _hl("ranvier", s), 1.4)
        g.text(206, 118, "node of Ranvier", 10, _hl("ranvier", s), weight=700)
        g.text(250, 186, "myelin sheath (Schwann cells)", 10, _hl("myelin", s), weight=700)
    for dy in (-24, 0, 24):
        g.line(400, 150, 430, 150 + dy, INK, 2)
        g.circle(436, 150 + dy * 1.1, 6, "#DCEBF7", _hl("terminal", s), 1.4)
    g.text(40, 214, "dendrites", 10, INK, weight=700)
    g.text(80, 154, "cyton", 10, _hl("cyton", s), weight=800)
    g.text(436, 206, "axon terminals", 10, _hl("terminal", s), weight=700)
    g.arrow(140, 250, 400, 250, RED, 2)
    g.text(270, 272, "saltatory conduction: node to node (faster)" if my else "non-myelinated: continuous, slower", 11, RED, weight=800)


def _restmem(g: Svg, s: dict):
    """Resting axonal membrane: outside high Na⁺ (+ charge), inside high K⁺ and negative proteins (− charge); membrane more permeable to
    K⁺, nearly impermeable to Na⁺; the Na⁺/K⁺ pump sends 3 Na⁺ out for 2 K⁺ in (by code: net 1 + out per cycle) - resting potential ~ −70 mV."""
    na, k = int(s.get("na", 3)), int(s.get("k", 2))
    _box(g, 30, 70, 420, 34, "#EEF5E6", INK, 4)
    _box(g, 30, 180, 420, 34, "#EEF5E6", INK, 4)
    g.text(240, 50, "outside: Na⁺ high, positive", 12, RED, weight=800)
    g.text(240, 246, "inside (axoplasm): K⁺ high, negative proteins", 12, BLUE, weight=800)
    for x in (70, 150, 230, 310, 390):
        g.text(x, 92, "+", 14, RED, weight=800)
        g.text(x, 202, "−", 14, BLUE, weight=800)
    _box(g, 220, 104, 40, 76, "#F9DADA", ORANGE, 6)
    g.arrow(230, 170, 230, 114, RED, 2)
    g.arrow(250, 114, 250, 170, BLUE, 2)
    g.text(270, 132, f"{na} Na⁺ out", 10, RED, anchor="start", weight=800)
    g.text(270, 160, f"{k} K⁺ in", 10, BLUE, anchor="start", weight=800)
    g.text(210, 146, "Na⁺/K⁺ pump (ATP)", 10, ORANGE, anchor="end", weight=800)
    g.text(240, 286, f"net {na - k} positive charge out per cycle · resting potential ≈ −70 mV", 11, INK, weight=800)
    _m(g).update({"net_out": na - k})


def _brain(g: Svg, s: dict):
    """Human brain in three parts (NCERT): forebrain (cerebrum with cortex and corpus callosum, thalamus, hypothalamus), midbrain (corpora
    quadrigemina), hindbrain (pons, cerebellum, medulla oblongata → spinal cord); brain stem = midbrain + pons + medulla."""
    g.path("M90 170 C70 70 230 30 330 70 C400 100 400 170 350 190 L150 200 Z", INK, 2.4, fill="#F9DADA")
    _ell(g, 345, 220, 46, 28, "#DCEBF7", _hl("cerebellum", s))
    _box(g, 258, 186, 34, 22, "#FFF4DC", _hl("midbrain", s), 6)
    _box(g, 268, 210, 30, 24, "#EEF5E6", _hl("pons", s), 6)
    _box(g, 276, 236, 22, 50, "#EEF5E6", _hl("medulla", s), 6)
    g.line(287, 286, 287, 330, INK, 6)
    _ell(g, 220, 160, 26, 14, "#FFFFFF", _hl("thalamus", s))
    lab = [(200, 70, "cerebrum (forebrain)", "cerebrum"), (150, 160, "thalamus", "thalamus"), (170, 220, "hypothalamus", "hypothalamus"),
           (330, 170, "midbrain", "midbrain"), (420, 262, "cerebellum", "cerebellum"), (230, 232, "pons", "pons"),
           (230, 266, "medulla", "medulla"), (330, 320, "spinal cord", "spinal")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), weight=700, avoid=True)
    g.text(110, 330, "brain stem = midbrain + pons + medulla", 10, SOFT, weight=700)


def _reflexarc(g: Svg, s: dict):
    """Reflex arc (knee jerk): receptor → afferent (sensory) neuron → dorsal root → spinal cord (grey matter; interneuron in polysynaptic
    arcs) → efferent (motor) neuron via ventral root → effector muscle. Involuntary, through the spinal cord without the brain."""
    _chain(g, [("Receptor", "stimulus"), ("Afferent", "sensory neuron"), ("Spinal cord", "grey matter"), ("Efferent", "motor neuron"),
               ("Effector", "muscle responds")], y=140, hl=s.get("highlight"))
    g.text(240, 220, "involuntary, fast: the spinal cord answers without the brain (e.g. knee jerk)", 11, INK, weight=800)


def _resptract(g: Svg, s: dict):
    """Human respiratory tract: external nostrils → nasal chamber → pharynx → larynx (sound box; epiglottis guards it) → trachea → primary,
    secondary, tertiary bronchi → bronchioles → terminal bronchioles → alveoli. Conducting part (nostrils to terminal bronchioles: transport,
    filter, humidify, warm) vs exchange part (alveoli and their ducts); trachea to initial bronchioles held open by incomplete cartilage rings."""
    st = ["Nostrils", "Nasal chamber", "Pharynx", "Larynx", "Trachea", "Bronchi", "Bronchioles", "Alveoli"]
    hl = str(s.get("highlight", "")).lower()
    for k, nm in enumerate(st):
        y = 24 + k * 36
        col = RED if hl and hl in nm.lower() else INK
        _box(g, 150, y, 130, 28, CREAM if col == RED else ("#EEF5E6" if k == 7 else "#FFFFFF"), col)
        g.text(215, y + 18, nm, 11, col, weight=800)
        if k < 7:
            g.arrow(215, y + 29, 215, y + 35, INK, 1.6)
    g.line(120, 28, 120, 270, BLUE, 3)
    g.text(110, 150, "conducting part", 10, BLUE, anchor="end", weight=800)
    g.text(110, 166, "filter, warm, humidify", 9, SOFT, anchor="end")
    g.line(120, 276, 120, 304, RED, 3)
    g.text(110, 294, "exchange part", 10, RED, anchor="end", weight=800)
    g.text(296, 136, "larynx: sound box; epiglottis closes it on swallowing", 9, INK, anchor="start", weight=700)
    g.text(296, 172, "trachea to bronchioles: incomplete cartilage rings", 9, INK, anchor="start", weight=700)


def _breathmech(g: Svg, s: dict):
    """Inspiration vs expiration side by side: diaphragm contracts (flattens) + external intercostals lift ribs and sternum → thoracic and
    pulmonary volume up → intra-pulmonary pressure below atmospheric → air in; relaxation reverses it. Minute volume = TV × rate by code."""
    tv, rate = float(s.get("tv", 500)), float(s.get("rate", 12))
    for col_i, (lab, dome, txt, arr) in enumerate((("Inspiration", 18, ["diaphragm contracts, flattens", "ext. intercostals lift ribs",
                                                                            "volume ↑ → pressure ↓", "air flows IN"], 1),
                                                   ("Expiration", 50, ["diaphragm relaxes, domes up", "ribs return",
                                                                       "volume ↓ → pressure ↑", "air flows OUT"], -1))):
        cx = 120 + col_i * 240
        g.path(f"M{cx - 70} 200 L{cx - 80} 80 Q{cx} 30 {cx + 80} 80 L{cx + 70} 200", INK, 2.4)
        g.path(f"M{cx - 70} 200 Q{cx} {200 - dome * 2} {cx + 70} 200", RED, 3)
        g.text(cx, 24, lab, 13, INK, weight=800)
        if arr > 0:
            g.arrow(cx, 40, cx, 74, BLUE, 2.4)
        else:
            g.arrow(cx, 74, cx, 40, BLUE, 2.4)
        for k, t in enumerate(txt):
            g.text(cx, 230 + k * 16, t, 10, BLUE if k == 3 else INK, weight=700)
    mv = tv * rate
    g.text(240, 312, f"minute volume = TV × rate = {tv:g} mL × {rate:g}/min = {mv:g} mL/min", 11, RED, weight=800)
    _m(g).update({"minute_volume": mv})


def _lungvol(g: Svg, s: dict):
    """Spirogram with NCERT volumes (mL): TV ~500, IRV 2500-3000, ERV 1000-1100, RV 1100-1200; capacities by code: IC = TV + IRV,
    EC = TV + ERV, FRC = ERV + RV, VC = ERV + TV + IRV, TLC = VC + RV."""
    TV, IRV, ERV, RV = (float(s.get(k, d)) for k, d in (("TV", 500), ("IRV", 2750), ("ERV", 1050), ("RV", 1150)))
    tlc = TV + IRV + ERV + RV
    Y = lambda v: 290 - v / tlc * 250  # noqa: E731
    base = RV + ERV
    d = f"M40 {Y(base):.1f}"
    for k in range(3):
        x = 40 + k * 50
        d += f" Q{x + 12} {Y(base + TV) - 10:.1f} {x + 25} {Y(base + TV):.1f} Q{x + 38} {Y(base) + 10:.1f} {x + 50} {Y(base):.1f}"
    d += f" Q205 {Y(base + TV + IRV) - 8:.1f} 220 {Y(base + TV + IRV):.1f} Q240 {Y(RV) + 10:.1f} 260 {Y(RV):.1f} Q280 {Y(base):.1f} 300 {Y(base):.1f}"
    g.path(d, BLUE, 2.2)
    g.line(30, Y(0), 310, Y(0), INK, 1.2)
    rows = [("IRV", base + TV, base + TV + IRV, IRV), ("TV", base, base + TV, TV), ("ERV", RV, base, ERV), ("RV", 0, RV, RV)]
    for nm, a, b, v in rows:
        g.line(330, Y(a), 330, Y(b), RED, 3)
        g.text(338, (Y(a) + Y(b)) / 2 + 4, f"{nm} {v:g}", 10, INK, anchor="start", weight=800)
    cap = {"IC": TV + IRV, "EC": TV + ERV, "FRC": ERV + RV, "VC": ERV + TV + IRV, "TLC": tlc}
    g.text(470, 300, " · ".join(f"{k} {v:g}" for k, v in cap.items()) + " mL", 9, RED, anchor="end", weight=800)
    _m(g).update(cap)


def _gastrans(g: Svg, s: dict):
    """Transport of gases (NCERT): O₂ ~97 % as oxyhaemoglobin in RBCs, ~3 % dissolved in plasma (each Hb carries up to 4 O₂; 100 mL of
    oxygenated blood gives ~5 mL O₂ to tissues); CO₂ ~20-25 % as carbamino-haemoglobin, ~70 % as bicarbonate, ~7 % dissolved. Carbonic
    anhydrase: CO₂ + H₂O ⇌ H₂CO₃ ⇌ HCO₃⁻ + H⁺ - forward at tissues (high pCO₂), reversed at the alveoli."""
    for k, (gas, parts) in enumerate((("O₂", [("oxyhaemoglobin (RBC)", 97, RED), ("dissolved", 3, SOFT)]),
                                      ("CO₂", [("bicarbonate", 70, BLUE), ("carbamino", 23, ORANGE), ("dissolved", 7, SOFT)]))):
        y = 50 + k * 80
        g.text(40, y + 22, gas, 14, INK, anchor="end", weight=800)
        x = 50
        for nm, pc, col in parts:
            w = pc * 4
            g.add(f'<rect x="{x}" y="{y}" width="{w}" height="34" fill="{col}" fill-opacity="0.75" stroke="#FFFFFF"/>')
            if pc >= 20:
                g.text(x + w / 2, y + 21, f"{nm} {pc} %", 10, "#FFFFFF", weight=800)
            x += w
        small = [f"{nm} {pc} %" for nm, pc, _c in parts if pc < 20]
        g.text(456, y + 52, " · ".join(small), 10, SOFT, anchor="end", weight=700)
    g.text(240, 236, "CO₂ + H₂O ⇌ H₂CO₃ ⇌ HCO₃⁻ + H⁺   (carbonic anhydrase)", 12, INK, weight=800)
    g.text(240, 260, "→ at tissues (high pCO₂)     ← at alveoli (low pCO₂)", 10, BLUE, weight=700)
    g.text(240, 290, "each Hb carries up to 4 O₂ · 100 mL blood gives ~5 mL O₂ to tissues", 10, SOFT, weight=700)


def _diffmem(g: Svg, s: dict):
    """The diffusion membrane between alveolar air and blood, three layers: thin squamous alveolar epithelium, basement substance,
    capillary endothelium - total far below 1 mm; O₂ diffuses to blood, CO₂ (20-25 × more soluble) to air."""
    lay = [("alveolar air", "#FFFFFF"), ("squamous epithelium of alveolus", "#EEF5E6"), ("basement substance", "#FFF4DC"),
           ("endothelium of capillary", "#F9DADA"), ("blood (RBC)", "#FFFFFF")]
    for k, (nm, col) in enumerate(lay):
        y = 30 + k * 46
        _box(g, 60, y, 280, 40 if k in (0, 4) else 34, col, INK if k not in (0, 4) else SOFT, 4)
        g.text(200, y + 23, nm, 11, INK, weight=800)
    g.arrow(380, 50, 380, 240, RED, 2.4)
    g.text(392, 140, "O₂", 12, RED, anchor="start", weight=800)
    g.arrow(430, 240, 430, 50, BLUE, 2.4)
    g.text(442, 160, "CO₂", 12, BLUE, anchor="start", weight=800)
    g.text(240, 290, "3 layers, total thickness far below 1 mm", 11, INK, weight=800)


def _kidney(g: Svg, s: dict):
    """Excretory system + kidney L.S.: kidneys (between last thoracic and 3rd lumbar vertebra, 120-170 g) → ureters → urinary bladder →
    urethra; the kidney section: outer capsule, cortex, medulla in pyramids projecting into calyces, columns of Bertini, pelvis, hilum where
    ureter, renal artery and vein enter / leave."""
    g.path("M120 40 C40 40 30 150 60 220 C90 290 190 290 190 210 C170 180 170 120 190 90 C190 60 160 40 120 40 Z", INK, 2.4, fill="#F9DADA")
    g.path("M110 60 C60 70 55 150 75 205 C95 260 165 265 170 215 C155 185 155 120 172 95 C165 70 140 58 110 60 Z", INK, 1.4, fill="#FFF4DC")
    for k, (x, y) in enumerate(((95, 100), (88, 160), (110, 220))):
        g.path(f"M{x - 18} {y - 16} L{x + 26} {y} L{x - 18} {y + 16} Z", INK, 1.4, fill="#F4C7A8")
    for tx, ty in ((129, 100), (122, 160), (144, 220)):  # minor calyces cupping each pyramid's tip, draining to the pelvis
        _ell(g, tx, ty, 7, 11, "#DCEBF7", BLUE, 1.4)
        g.line(tx + 6, ty, 156, 150, BLUE, 1.6)
    g.path("M150 120 Q185 150 150 180 L180 150 Z", INK, 1.6, fill="#DCEBF7")
    g.line(185, 152, 240, 300, ORANGE, 5)
    g.line(186, 136, 250, 120, RED, 4)
    g.line(186, 166, 250, 180, BLUE, 4)
    g.text(98, 51, "cortex", 9, _hl("cortex", s), weight=800)  # iteration 94: inside the organ, in the outer band (capsule → medulla)
    lab = [(30, 30, "capsule", "capsule"), (20, 316, "medulla: pyramids projecting into calyces", "medulla"), (20, 334, "calyces (blue cups) → renal pelvis", "calyx"),
           (210, 205, "pelvis / hilum", "hilum"), (256, 120, "renal artery", "artery"), (256, 184, "renal vein", "vein"),
           (250, 300, "ureter → bladder → urethra", "ureter")]
    for x, y, t, key in lab:
        g.text(x, y, t, 10, _hl(key, s), anchor="start", weight=700, avoid=True)
    g.text(470, 40, "kidney: 120-170 g", 11, INK, anchor="end", weight=800)
    g.text(470, 58, "T12 to L3, retroperitoneal", 10, SOFT, anchor="end")


def _countercurrent(g: Svg, s: dict):
    """Counter-current in the medulla: Henle's loop and the vasa recta run in opposite directions; NaCl out of the ascending limb (and back
    via the ascending vasa recta) plus urea cycling make the interstitium go from 300 mOsmol/L at the cortex to ~1200 mOsmol/L in the
    inner medulla; water leaves the descending limb and the collecting duct (ADH) - concentrated urine (by code: 4× plasma)."""
    top, bot = float(s.get("cortex", 300)), float(s.get("inner", 1200))
    for k in range(5):
        y = 50 + k * 50
        v = top + (bot - top) * k / 4
        g.add(f'<rect x="40" y="{y}" width="400" height="50" fill="{ORANGE}" fill-opacity="{0.08 + 0.12 * k:.2f}"/>')
        g.text(450, y + 30, f"{v:g}", 10, INK, anchor="start", weight=700)
    g.text(450, 40, "mOsmol/L", 9, SOFT, anchor="start")
    g.path("M120 50 L120 290 Q150 320 180 290 L180 50", INK, 3)
    g.path("M250 50 L250 290 Q280 320 310 290 L310 50", RED, 2.4)
    g.line(380, 50, 380, 300, BLUE, 4)
    for y in (110, 170, 230):
        g.arrow(120, y, 96, y, BLUE, 1.6)
        g.arrow(180, y, 204, y, ORANGE, 1.6)
        g.arrow(380, y + 10, 356, y + 10, BLUE, 1.6)
    g.text(100, 70, "H₂O", 9, BLUE, anchor="end", weight=800)
    g.text(206, 70, "NaCl", 9, ORANGE, anchor="start", weight=800)
    g.text(150, 330, "loop of Henle", 10, INK, weight=800)
    g.text(280, 330, "vasa recta", 10, RED, weight=800)
    g.text(380, 316, "collecting duct (ADH)", 9, BLUE, weight=800)
    g.text(240, 24, f"gradient {top:g} → {bot:g} mOsmol/L: urine up to {bot / top:g}× plasma", 11, INK, weight=800)
    _m(g).update({"fold": bot / top})


def _raas(g: Svg, s: dict):
    """Hormonal regulation of kidney function: fall in GFR / blood pressure → JG cells release renin → angiotensinogen → angiotensin I →
    (ACE) angiotensin II → vasoconstriction + adrenal cortex aldosterone → Na⁺ and water reabsorbed in DCT → BP and GFR up (negative
    feedback). Loss of body fluid → hypothalamic osmoreceptors → ADH (neurohypophysis) → water reabsorbed; ANF from the atria opposes."""
    _chain(g, [("GFR falls", "BP / flow ↓"), ("Renin", "JG cells"), ("Angiotensin II", "via angiotensin I"), ("Aldosterone", "adrenal cortex"),
               ("Na⁺, water", "reabsorbed, DCT")], y=70, hl=s.get("highlight"))
    g.path("M420 100 Q420 150 240 150 Q60 150 60 100", GREEN, 2)
    g.text(240, 166, "GFR / BP restored: negative feedback", 10, GREEN, weight=800)
    _chain(g, [("Fluid loss", "osmolarity ↑"), ("Osmoreceptors", "hypothalamus"), ("ADH", "neurohypophysis"),
               ("Water", "reabsorbed, DCT + CD")], y=226, hl=s.get("highlight"))
    g.text(240, 300, "ANF (atria): vasodilation, checks the renin-angiotensin mechanism", 10, RED, weight=700)


def _gfr(g: Svg, s: dict):
    """Filtration arithmetic: GFR ≈ 125 mL/min → 125 × 1440 = 180 L of filtrate a day; ~99 % reabsorbed → ~1.5-1.8 L of urine (by code)."""
    gfr, re_ = float(s.get("gfr", 125)), float(s.get("reabsorbed", 99))
    day = gfr * 1440 / 1000
    urine = day * (100 - re_) / 100
    for k, (nm, v, col) in enumerate((("filtrate / day", day, BLUE), ("reabsorbed", day - urine, GREEN), ("urine / day", urine, RED))):
        y = 60 + k * 64
        w = max(4, v / day * 330)
        g.add(f'<rect x="120" y="{y}" width="{w:.1f}" height="36" fill="{col}" fill-opacity="0.75"/>')
        g.text(112, y + 23, nm, 11, INK, anchor="end", weight=800)
        g.text(126 + w if w < 280 else 116 + w, y + 23, f"{v:.1f} L", 11, INK if w < 280 else "#FFFFFF", anchor="start" if w < 280 else "end", weight=800)
    g.text(240, 280, f"GFR {gfr:g} mL/min × 1440 min = {day:.0f} L/day; {re_:g} % reabsorbed", 11, INK, weight=800)
    _m(g).update({"filtrate_L": round(day, 1), "urine_L": round(urine, 2)})


NEW = {"heart": _heart, "ecg": _ecg, "nephron": _nephron, "actionpot": _actionpot, "synapse": _synapse, "sarcomere": _sarcomere,
       "alveolus": _alveolus, "o2curve": _o2curve, "zscheme": _zscheme, "calvin": _calvin, "resp": _resp, "menstrual": _menstrual,
       "embryosac": _embryosac, "digestive": _digestive, "eye": _eye, "ear": _ear, "stomata": _stomata, "dblfert": _dblfert,
       "ncycle": _ncycle, "gel": _gel, "pcr": _pcr, "rdna": _rdna, "antibody": _antibody, "neuron": _neuron, "restmem": _restmem, "brain": _brain, "reflexarc": _reflexarc, "resptract": _resptract, "breathmech": _breathmech, "lungvol": _lungvol, "gastrans": _gastrans, "diffmem": _diffmem, "kidney": _kidney, "countercurrent": _countercurrent, "raas": _raas, "gfr": _gfr}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
