"""Phase 62 (root: template-first) Class 12 templates for the last Physics chapters - EMI, AC, EM waves, wave optics, atoms,
nuclei, semiconductors. Every direction and every number is computed from the spec by code (Lenz, right-hand rule, phasor sums,
fringe width, Bohr energies, Malus), so the picture is right by construction."""
import math

from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-9 else (f"{x:.0f}" if abs(x) >= 1000 else f"{x:.3g}")


def _motional(g: Svg, s: dict):
    """Rod on rails in a uniform B: ε = Blv, current by F = q v × B (B into the page, v right -> current up the rod)."""
    B, l, v = float(s.get("B", 0.5)), float(s.get("l", 0.2)), float(s.get("v", 4))
    into = s.get("field", "in") == "in"
    for x in range(60, 440, 40):
        for y in (60, 120, 180, 240):
            if into:
                g.line(x - 5, y - 5, x + 5, y + 5, SOFT, 1.4), g.line(x - 5, y + 5, x + 5, y - 5, SOFT, 1.4)
            else:
                g.circle(x, y, 2.5, SOFT, SOFT, 1)
    g.line(40, 40, 440, 40, INK, 3), g.line(40, 260, 440, 260, INK, 3), g.line(40, 40, 40, 260, INK, 3)
    if s.get("R"):
        g.add('<rect x="30" y="120" width="20" height="60" fill="#FFFFFF" stroke="#1F2A37" stroke-width="2"/>')
        g.text(18, 150, f"R = {fmt(float(s['R']))} Ω", 12, INK, "end")
    g.add('<rect x="292" y="34" width="16" height="232" rx="3" fill="#DCE6F0" stroke="#1F2A37" stroke-width="2"/>')
    g.arrow(310, 150, 380, 150, GREEN, 3)
    g.text(392, 136, f"v = {fmt(v)} m/s", 13, GREEN, "start")
    up = into  # v × B: x̂ × (−ẑ) = +ŷ
    g.arrow(300, 200 if up else 100, 300, 100 if up else 200, RED, 2.6)
    g.text(268, 150, "I", 15, RED, weight=700)
    emf = B * l * v
    g.text(240, 296, f"ε = Blv = {fmt(B)} × {fmt(l)} × {fmt(v)} = {fmt(emf)} V" + (f",  I = ε/R = {fmt(emf / float(s['R']))} A" if s.get("R") else ""), 13, INK, weight=700)
    g.text(400, 20, f"B = {fmt(B)} T " + ("(into page)" if into else "(out of page)"), 12, SOFT, avoid=True)
    _m(g).update({"emf": emf, "current_up_rod": up})


def _faraday(g: Svg, s: dict):
    """Magnet moving along a coil's axis: Lenz's law by code - the coil's near face opposes the motion (N approaching -> near
    face N -> anticlockwise as seen from the magnet; moving away -> the opposite)."""
    pole, toward = s.get("pole", "N"), s.get("motion", "toward") == "toward"
    near = pole if toward else ("S" if pole == "N" else "N")
    ccw = near == "N"  # a face is N where the current runs anticlockwise as you look at it
    g.add('<rect x="40" y="135" width="150" height="50" rx="4" fill="#F2E3D3" stroke="#1F2A37" stroke-width="2"/>')
    g.add(f'<rect x="{115 if True else 40}" y="135" width="75" height="50" fill="{RED if pole == "N" else BLUE}" fill-opacity="0.25" stroke="none"/>')
    g.text(170, 160, pole, 18, INK, weight=700)
    g.text(60, 160, "S" if pole == "N" else "N", 18, INK, weight=700)
    g.arrow(110 if toward else 150, 110, 160 if toward else 100, 110, GREEN, 3)
    g.text(130, 88, "toward the coil" if toward else "away from the coil", 12, GREEN)
    g.ellipse(330, 160, 34, 90, INK, dash=False)
    g.ellipse(360, 160, 34, 90, INK, dash=False)
    cx, cy, r = 430, 250, 26  # inset: the near loop as the magnet sees it, current sense drawn on the circle by code
    g.circle(cx, cy, r, "none", INK, 2)
    a0, a1 = (math.radians(-20), math.radians(240)) if ccw else (math.radians(200), math.radians(-60))  # angle up = anticlockwise
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / 30), cy - r * math.sin(a0 + (a1 - a0) * i / 30)) for i in range(31)]
    g.poly(pts[:-3], close=False, c=RED, sw=2.6)
    g.arrow(pts[-4][0], pts[-4][1], pts[-1][0], pts[-1][1], RED, 2.6)
    g.text(cx, cy + r + 16, "seen from magnet", 10, SOFT)
    g.text(250, 250, f"near face: {near} ({'repels' if toward else 'attracts'})", 13, RED, weight=700, avoid=True)
    g.text(330, 34, ("anticlockwise" if ccw else "clockwise") + " current (as seen from the magnet)", 12, RED, avoid=True)
    _m(g).update({"near_face": near, "anticlockwise_from_magnet": ccw})


def _phasor(g: Svg, s: dict):
    """Series LCR phasors to scale: V_R along I, V_L up, V_C down; V = √(V_R² + (V_L − V_C)²), tan φ = (V_L − V_C)/V_R."""
    VR, VL, VC = float(s.get("VR", 3)), float(s.get("VL", 0)), float(s.get("VC", 0))
    V, ph = math.hypot(VR, VL - VC), math.degrees(math.atan2(VL - VC, VR))
    k = 150 / max(VR, VL, VC, V, 1e-9)
    ox, oy = 120, 170
    g.arrow(ox, oy, ox + VR * k, oy, BLUE, 3)
    g.text(ox + VR * k / 2, oy + 22, f"V_R = {fmt(VR)} V", 12, BLUE, avoid=True)
    if VL:
        g.arrow(ox, oy, ox, oy - VL * k, GREEN, 3)
        g.text(ox - 12, oy - VL * k, f"V_L = {fmt(VL)} V", 12, GREEN, "end", avoid=True)
    if VC:
        g.arrow(ox, oy, ox, oy + VC * k, ORANGE, 3)
        g.text(ox - 12, oy + VC * k, f"V_C = {fmt(VC)} V", 12, ORANGE, "end", avoid=True)
    g.arrow(ox, oy, ox + VR * k, oy - (VL - VC) * k, RED, 3.2)
    g.text(ox + VR * k + 10, oy - (VL - VC) * k, f"V = {fmt(V)} V", 13, RED, "start", weight=700, avoid=True)
    g.text(ox + 40, oy - 12 if VL >= VC else oy + 12, f"φ = {ph:.1f}°", 12, INK, avoid=True)
    _m(g).update({"V": V, "phi": ph})


def _emwave(g: Svg, s: dict):
    """A plane EM wave along x: E (vertical) and B (into the page drawn obliquely) in phase, E ⊥ B ⊥ direction of travel."""
    n = float(s.get("cycles", 2))
    x0, x1, y0 = 40, 420, 160
    g.arrow(x0, y0, x1 + 30, y0, SOFT, 1.6)
    g.text(x1 + 40, y0 + 16, "x (c)", 13, SOFT)
    ph = lambda i: math.sin(2 * math.pi * n * i / 120)  # ONE phase for both: E and B peak at the same x (in phase)
    pe = [(x0 + (x1 - x0) * i / 120, y0 - 80 * ph(i)) for i in range(121)]
    pb = [(x0 + (x1 - x0) * i / 120 - 30 * ph(i), y0 + 30 * ph(i)) for i in range(121)]  # same shape, in the oblique (⊥) plane
    for i in range(0, 121, 10):
        x = x0 + (x1 - x0) * i / 120
        g.line(x, y0, x, y0 - 80 * ph(i), BLUE, 0.8)
        g.line(x, y0, x - 30 * ph(i), y0 + 30 * ph(i), RED, 0.8)
    g.poly(pe, close=False, c=BLUE, sw=2.4)
    g.poly(pb, close=False, c=RED, sw=2.4)
    g.text(x0 + 40, 60, "E", 16, BLUE, weight=700)
    g.text(x0 - 6, 220, "B", 16, RED, weight=700)
    g.text(240, 300, s.get("note", "E ⊥ B ⊥ c, in phase; c = E₀/B₀"), 13, INK, avoid=True)


SPEC = [("γ rays", "< 10⁻³ nm"), ("X-rays", "1 nm–10⁻³ nm"), ("UV", "400–1 nm"), ("visible", "700–400 nm"),
        ("infrared", "1 mm–700 nm"), ("microwave", "0.1 m–1 mm"), ("radio", "> 0.1 m")]


def _spectrum(g: Svg, s: dict):
    """The EM spectrum in NCERT order, wavelength ranges by code; one band highlighted."""
    hi = str(s.get("highlight", "")).lower()
    w = 440 / len(SPEC)
    for i, (name, rng) in enumerate(SPEC):
        x = 20 + i * w
        on = hi and hi[:4] in name.lower()
        g.add(f'<rect x="{x:.1f}" y="110" width="{w - 4:.1f}" height="70" rx="6" fill="{"#F6D9A8" if on else "#DCE6F0"}" stroke="#1F2A37" stroke-width="{2.4 if on else 1.4}"/>')
        g.text(x + w / 2 - 2, 135, name, 11, INK, weight=700)
        for j, part in enumerate(rng.replace("–", "–\n").split("\n")):
            g.text(x + w / 2 - 2, 152 + j * 13, part, 9, SOFT)
    g.arrow(20, 210, 460, 210, SOFT, 1.6)
    g.text(240, 230, "wavelength increases →   frequency and photon energy decrease", 11, SOFT)


def _ydse(g: Svg, s: dict):
    """Young's double slit: β = λD/d by code, bright fringes drawn at β spacing on the screen."""
    d, D, lam = float(s.get("d_mm", 0.5)) * 1e-3, float(s.get("D_m", 1)), float(s.get("lambda_nm", 600)) * 1e-9
    beta = lam * D / d
    g.circle(40, 160, 6, ORANGE, ORANGE)
    g.line(140, 40, 140, 140, INK, 4), g.line(140, 150, 140, 170, INK, 4), g.line(140, 180, 140, 280, INK, 4)
    g.text(122, 145, "S₁", 11, INK, "end"), g.text(122, 175, "S₂", 11, INK, "end")
    g.line(380, 30, 380, 290, INK, 3)
    for k in range(-4, 5):
        y = 160 + k * 30
        g.add(f'<rect x="384" y="{y - 6}" width="26" height="12" fill="#E8C66A" stroke="none"/>')
    g.line(150, 160, 380, 160, SOFT, 1.2, dash=True)
    g.text(265, 176, f"D = {fmt(D)} m", 12, SOFT)
    g.text(150, 300, f"d = {fmt(d * 1e3)} mm,  λ = {fmt(lam * 1e9)} nm", 12, INK, "start")
    g.text(440, 175, f"β = λD/d = {fmt(beta * 1e3)} mm", 12, RED, "start", weight=700, avoid=True)
    _m(g).update({"beta_mm": beta * 1e3})


def _singleslit(g: Svg, s: dict):
    """Single-slit intensity I ∝ (sin β / β)²: central maximum twice as wide (2λD/a) as the others, by code."""
    a, D, lam = float(s.get("a_mm", 0.1)) * 1e-3, float(s.get("D_m", 1)), float(s.get("lambda_nm", 500)) * 1e-9
    w = lam * D / a
    pts = []
    for i in range(241):
        u = -4 + 8 * i / 240  # position in units of λD/a
        b = math.pi * u
        I = 1.0 if abs(b) < 1e-9 else (math.sin(b) / b) ** 2
        pts.append((40 + i * 400 / 240, 260 - I * 200))
    g.line(40, 260, 440, 260, SOFT, 1.4)
    g.poly(pts, close=False, c=BLUE, sw=2.4)
    for u in (-1, 1):
        g.line(240 + u * 50, 262, 240 + u * 50, 272, INK, 1.6)
    g.text(240, 290, f"central maximum width 2λD/a = {fmt(2 * w * 1e3)} mm", 12, RED, weight=700)
    g.text(240, 30, f"a = {fmt(a * 1e3)} mm, D = {fmt(D)} m, λ = {fmt(lam * 1e9)} nm", 12, SOFT, avoid=True)
    _m(g).update({"central_mm": 2 * w * 1e3})


def _hlevels(g: Svg, s: dict):
    """Hydrogen levels E_n = −13.6/n² eV by code; each transition labelled with its photon energy and series."""
    ns = [1, 2, 3, 4, 5]
    y = lambda E: 280 - (E + 13.6) / 13.6 * 240
    for n in ns:
        E = -13.6 / n ** 2
        g.line(110, y(E), 330, y(E), INK, 2.2)
        if n <= 4:
            g.text(340, y(E), f"n = {n}: {E:.2f} eV", 11, INK, "start")
        else:
            g.text(100, y(E), f"n = {n}: {E:.2f} eV", 10, SOFT, "end")
    g.line(110, y(0), 330, y(0), SOFT, 1.6, dash=True)
    g.text(340, y(0) - 12, "n = ∞: 0 eV", 11, SOFT, "start")
    series = {1: "Lyman (UV)", 2: "Balmer (visible)", 3: "Paschen (IR)"}
    for j, (ni, nf) in enumerate(s.get("transitions") if s.get("transitions") is not None else [[3, 2]]):
        E = lambda n: 0.0 if str(n).lower() in ("inf", "∞") else -13.6 / int(n) ** 2  # ionization: n = ∞
        Ei, Ef = E(ni), E(nf)
        ni, nf = (99 if Ei == 0 else int(ni)), (99 if Ef == 0 else int(nf))
        x = 140 + j * 50
        g.arrow(x, y(Ei), x, y(Ef), RED if Ei > Ef else BLUE, 2.4)
        g.text(x - 6, (y(Ei) + y(Ef)) / 2, f"{abs(Ei - Ef):.2f} eV", 11, RED, "end", avoid=True)
        if Ei > Ef and nf in series:
            g.text(x, y(Ef) + 16, series[nf], 10, SOFT, avoid=True)


def _band(g: Svg, s: dict):
    """Energy bands: conductor (overlap), semiconductor (small Eg), insulator (large Eg)."""
    kind = s.get("kind", "semiconductor")
    Eg = 0 if kind == "conductor" else float(s.get("Eg", 1.1 if kind == "semiconductor" else 6))
    gap = 0 if kind == "conductor" else (40 if Eg < 3 else 110)
    top = 150 - gap / 2
    g.add(f'<rect x="150" y="{top - 90:.1f}" width="180" height="90" fill="#DCE6F0" stroke="#1F2A37" stroke-width="2"/>')
    g.add(f'<rect x="150" y="{top + gap - (30 if kind == "conductor" else 0):.1f}" width="180" height="90" fill="#9DB9DA" stroke="#1F2A37" stroke-width="2"/>')
    g.text(240, top - 45, "conduction band", 13, INK, weight=700)
    g.text(240, top + gap + 45 - (30 if kind == "conductor" else 0), "valence band", 13, INK, weight=700)
    if gap:
        g.arrow(360, top + gap, 360, top, RED, 2), g.arrow(360, top, 360, top + gap, RED, 2)
        g.text(372, top + gap / 2, f"Eg = {fmt(Eg)} eV", 13, RED, "start", weight=700)
    g.text(240, 300, {"conductor": "conductor: bands overlap", "semiconductor": "semiconductor: Eg < 3 eV",
                      "insulator": "insulator: Eg > 3 eV"}[kind], 13, SOFT)


def _pn(g: Svg, s: dict):
    """A p-n junction: depletion layer narrower in forward bias, wider in reverse; battery + to p in forward bias."""
    bias = s.get("bias", "none")
    w = {"none": 50, "forward": 24, "reverse": 96}[bias]
    g.add(f'<rect x="80" y="100" width="{160 - w / 2:.1f}" height="90" fill="#F2E3D3" stroke="#1F2A37" stroke-width="2"/>')
    g.add(f'<rect x="{240 + w / 2:.1f}" y="100" width="{160 - w / 2:.1f}" height="90" fill="#DCE6F0" stroke="#1F2A37" stroke-width="2"/>')
    g.add(f'<rect x="{240 - w / 2:.1f}" y="100" width="{w:.1f}" height="90" fill="#FFFFFF" stroke="#1F2A37" stroke-width="1.4" stroke-dasharray="5 4"/>')
    g.text(130, 145, "p", 22, INK, weight=700), g.text(350, 145, "n", 22, INK, weight=700)
    g.text(240, 86, f"depletion layer ({bias if bias != 'none' else 'no bias'})", 12, SOFT)
    if bias != "none":
        fwd = bias == "forward"
        g.line(80, 145, 50, 145, INK, 2), g.line(50, 145, 50, 250, INK, 2), g.line(400, 145, 430, 145, INK, 2), g.line(430, 145, 430, 250, INK, 2)
        g.line(50, 250, 225, 250, INK, 2), g.line(255, 250, 430, 250, INK, 2)
        g.line(225, 232, 225, 268, INK, 2.4), g.line(255, 240, 255, 260, INK, 4)
        g.text(225 - 14, 230, "+" if fwd else "−", 16, INK), g.text(255 + 14, 230, "−" if fwd else "+", 16, INK)
        g.text(240, 295, "p to + : forward (barrier lowered)" if fwd else "p to − : reverse (barrier raised)", 12, RED, weight=700)


def _rectifier(g: Svg, s: dict):
    """Input AC and rectified output: half-wave keeps alternate half-cycles, full-wave flips every negative half."""
    full = s.get("kind", "half") == "full"
    for row, (lab, f) in enumerate([("input", lambda t: math.sin(t)), ("output", (lambda t: abs(math.sin(t))) if full else (lambda t: max(0.0, math.sin(t))))]):
        y0 = 90 + row * 140
        g.line(60, y0, 440, y0, SOFT, 1.2)
        g.poly([(60 + i * 380 / 160, y0 - 45 * f(4 * math.pi * i / 160)) for i in range(161)], close=False, c=BLUE if row == 0 else RED, sw=2.4)
        g.text(50, y0, lab, 12, INK, "end")
    g.text(250, 300, "full-wave: output frequency 2ν" if full else "half-wave: output frequency ν", 12, SOFT)


BE = [(2, 1.11), (4, 7.07), (12, 7.68), (16, 7.98), (56, 8.79), (120, 8.5), (208, 7.87), (238, 7.57)]


def _binding(g: Svg, s: dict):
    """Binding energy per nucleon vs mass number (NCERT curve: peak near A = 56, about 8.8 MeV)."""
    sx, sy = (lambda A: 60 + A / 240 * 380), (lambda e: 270 - e / 9.5 * 230)
    g.arrow(60, 270, 450, 270, SOFT, 1.4), g.arrow(60, 270, 60, 30, SOFT, 1.4)
    g.text(450, 290, "A", 13, SOFT), g.text(64, 22, "BE/A (MeV)", 12, SOFT, "start")
    pts = [(sx(a), sy(e)) for a, e in BE]
    g.poly(pts, close=False, c=BLUE, sw=2.4)
    names = {2: "²H", 4: "⁴He", 56: "⁵⁶Fe", 238: "²³⁸U", 12: "¹²C", 16: "¹⁶O"}
    for a, e in BE:
        if a in names and any(str(a) == "".join(ch for ch in str(m) if ch.isdigit()) for m in (s.get("mark") or [2, 4, 56, 238])):
            g.circle(sx(a), sy(e), 4, RED, RED)
            g.text(sx(a) + 6, sy(e) - 14, f"{names[a]} {e}", 11, RED, "start", avoid=True)
    g.text(300, 140, "fusion ← peak (Fe) → fission", 12, SOFT, avoid=True)


def _polar(g: Svg, s: dict):
    """Unpolarised light through a polariser then an analyser at θ: I₁ = I₀/2, I₂ = I₁ cos²θ (Malus), by code."""
    th, I0 = float(s.get("theta", 60)), float(s.get("I0", 1))
    I1, I2 = I0 / 2, I0 / 2 * math.cos(math.radians(th)) ** 2
    g.arrow(20, 160, 460, 160, SOFT, 1.4)
    for x, ang, lab in ((150, 0, "P₁"), (320, th, "P₂")):
        g.add(f'<rect x="{x - 8}" y="70" width="16" height="180" rx="4" fill="#DCE6F0" stroke="#1F2A37" stroke-width="2"/>')
        r = math.radians(ang)
        g.line(x - 40 * math.sin(r), 160 - 40 * math.cos(r), x + 40 * math.sin(r), 160 + 40 * math.cos(r), RED, 2.6)
        g.text(x, 50, f"{lab} ({fmt(ang)}°)", 12, INK)
    g.text(70, 200, f"I₀ = {fmt(I0)}", 12, INK), g.text(235, 200, f"I₀/2 = {fmt(I1)}", 12, INK)
    g.text(400, 200, f"I₀/2·cos²{fmt(th)}° = {fmt(I2)}", 12, RED, weight=700, avoid=True)
    _m(g).update({"I2": I2})


def _transformer(g: Svg, s: dict):
    """Ideal transformer: Vs/Vp = Ns/Np, by code (step-up when Ns > Np)."""
    Np, Ns, Vp = float(s.get("Np", 100)), float(s.get("Ns", 500)), float(s.get("Vp", 220))
    Vs = Vp * Ns / Np
    g.add('<rect x="140" y="60" width="200" height="200" fill="none" stroke="#5B6B7D" stroke-width="22"/>')
    for k in range(int(min(8, max(3, Np / 50)))):
        g.ellipse(140, 90 + k * 18, 18, 7, BLUE, dash=False)
    for k in range(int(min(8, max(3, Ns / 50)))):
        g.ellipse(340, 90 + k * 18, 18, 7, RED, dash=False)
    g.text(80, 160, f"Np = {fmt(Np)}", 12, BLUE, "end"), g.text(80, 180, f"Vp = {fmt(Vp)} V", 12, BLUE, "end")
    g.text(400, 160, f"Ns = {fmt(Ns)}", 12, RED, "start"), g.text(400, 180, f"Vs = {fmt(Vs)} V", 12, RED, "start", weight=700)
    g.text(240, 300, f"Vs/Vp = Ns/Np ({'step-up' if Ns > Np else 'step-down'})", 13, INK)
    _m(g).update({"Vs": Vs})


NEW = {"motional": _motional, "faraday": _faraday, "phasor": _phasor, "emwave": _emwave, "spectrum": _spectrum, "ydse": _ydse,
       "singleslit": _singleslit, "hlevels": _hlevels, "band": _band, "pn": _pn, "rectifier": _rectifier, "binding": _binding,
       "polar": _polar, "transformer": _transformer}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))


def _flux(g: Svg, s: dict):
    """Uniform B through a flat loop whose normal n̂ makes θ with B: Φ = N B A cos θ by code (θ = 0 maximum, 90° zero)."""
    B, A, th, N = float(s.get("B", 0.5)), float(s.get("A", 0.02)), float(s.get("theta", 30)), float(s.get("N", 1))
    for y in range(50, 290, 30):
        g.arrow(30, y, 450, y, BLUE, 1.4)
    g.text(450, 34, f"B = {fmt(B)} T", 12, BLUE, "end")
    r = math.radians(th)
    cx, cy, a, b = 240, 165, 20, 80  # the loop seen nearly edge-on, its plane perpendicular to n̂ (rotated with θ)
    g.see(cx - b, cy - b, cx + b, cy + b)
    g.parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{b}" transform="rotate({-th:.1f} {cx} {cy})" fill="#F2E3D3" fill-opacity="0.7" stroke="#1F2A37" stroke-width="2.4"/>')
    g.arrow(cx, cy, cx + 90 * math.cos(r), cy - 90 * math.sin(r), RED, 3)
    g.text(cx + 100 * math.cos(r), cy - 100 * math.sin(r) - 12, "n̂ (area vector A)", 12, RED, avoid=True)
    g.text(cx + 34, cy - 14, f"θ = {fmt(th)}°", 12, INK, "start", avoid=True)
    phi = N * B * A * math.cos(r)
    g.text(240, 306, f"Φ = {'N' if N != 1 else ''}BA cos θ = {fmt(phi)} Wb" + (f" (N = {fmt(N)})" if N != 1 else ""), 13, INK, weight=700)
    _m(g).update({"flux": phi})


def _generator(g: Svg, s: dict):
    """AC generator: a coil rotating at ω between magnet poles; ε = NBAω sin ωt, peak ε₀ = NBAω when the coil plane is along B."""
    N, B, A, w = float(s.get("N", 100)), float(s.get("B", 0.1)), float(s.get("A", 0.01)), float(s.get("omega", 314))
    e0 = N * B * A * w
    g.add('<rect x="20" y="70" width="60" height="120" rx="6" fill="#E5B5B0" stroke="#1F2A37" stroke-width="2"/>')
    g.add('<rect x="250" y="70" width="60" height="120" rx="6" fill="#B9CBE3" stroke="#1F2A37" stroke-width="2"/>')
    g.text(50, 130, "N", 18, INK, weight=700), g.text(280, 130, "S", 18, INK, weight=700)
    for y in (95, 130, 165):
        g.arrow(84, y, 246, y, BLUE, 1.2)
    g.add('<rect x="135" y="80" width="60" height="100" fill="none" stroke="#B5651D" stroke-width="3"/>')
    g.path("M 165 60 A 30 10 0 1 1 164 60", ORANGE, 2)
    g.text(205, 52, f"ω = {fmt(w)} rad/s", 12, ORANGE, "start", avoid=True)
    pts = [(340 + i * 120 / 60, 130 - 50 * math.sin(2 * math.pi * 2 * i / 60)) for i in range(61)]
    g.line(340, 130, 462, 130, SOFT, 1.2)
    g.poly(pts, close=False, c=RED, sw=2.2)
    g.text(400, 64, "ε = ε₀ sin ωt", 12, RED)
    g.text(165, 220, f"N = {fmt(N)}, B = {fmt(B)} T, A = {fmt(A)} m²", 12, INK)
    g.text(165, 300, f"ε₀ = NBAω = {fmt(e0)} V", 14, RED, weight=700)
    _m(g).update({"emf0": e0})


def _coils(g: Svg, s: dict):
    """Self inductance (one coil, Φ = LI, ε = −L dI/dt) or mutual inductance (coaxial coils, N₂Φ₂ = M I₁, ε₂ = −M dI₁/dt)."""
    mutual = s.get("kind", "self") == "mutual"
    def coil(x0, n, c, lab):
        for k in range(n):
            g.ellipse(x0 + k * 14, 150, 8, 40, c, dash=False)
        g.text(x0 + n * 7, 210, lab, 12, c, weight=700)
    coil(60, 9, BLUE, s.get("label1", "coil 1: I₁" if mutual else "L: current I"))
    g.arrow(30, 150, 52, 150, RED, 2.4), g.text(30, 128, "I", 13, RED)
    if mutual:
        coil(260, 9, RED, s.get("label2", "coil 2: ε₂"))
        for y in (125, 150, 175):
            g.line(70, y, 390, y, SOFT, 1.0, dash=True)
    g.text(240, 290, "N₂Φ₂ = M I₁,  ε₂ = −M dI₁/dt" if mutual else "NΦ = L I,  ε = −L dI/dt (opposes the change in I)", 13, INK, weight=700)
    if s.get("L") or s.get("M"):
        v = float(s.get("M") or s.get("L"))
        dI = float(s.get("dIdt", 0))
        if dI:
            g.text(240, 50, f"{'M' if mutual else 'L'} = {fmt(v)} H, dI/dt = {fmt(dI)} A/s → |ε| = {fmt(v * dI)} V", 12, RED, avoid=True)


kit.DRAW.update({"flux": _flux, "generator": _generator, "coils": _coils})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("flux", "generator", "coils")))


def _acpower(g: Svg, s: dict):
    """AC power by code. kind "waves": v = Vm sin ωt, i = Im sin(ωt − φ), p = v·i and its average P = ½VmIm cos φ (zero for pure L / C);
    kind "triangle": apparent power S = VrmsIrms, true P = S cos φ, reactive Q = S sin φ, power factor cos φ."""
    Vm, Im, ph = float(s.get("Vm", 10)), float(s.get("Im", 2)), float(s.get("phi", 0))
    r = math.radians(ph)
    P = 0.5 * Vm * Im * math.cos(r)
    if s.get("kind", "waves") == "triangle":
        S = 0.5 * Vm * Im
        k = 260 / max(S, 1e-9)
        g.arrow(80, 240, 80 + S * math.cos(r) * k, 240, BLUE, 3)
        g.arrow(80 + S * math.cos(r) * k, 240, 80 + S * math.cos(r) * k, 240 - S * math.sin(r) * k, ORANGE, 3)
        g.arrow(80, 240, 80 + S * math.cos(r) * k, 240 - S * math.sin(r) * k, RED, 3)
        g.text(80 + S * math.cos(r) * k / 2, 262, f"true P = S cos φ = {fmt(P)} W", 12, BLUE)
        g.text(80 + S * math.cos(r) * k + 10, 240 - S * math.sin(r) * k / 2, f"Q = S sin φ = {fmt(S * math.sin(r))} var", 12, ORANGE, "start", avoid=True)
        g.text(80 + S * math.cos(r) * k / 2 - 30, 240 - S * math.sin(r) * k / 2 - 18, f"S = VrmsIrms = {fmt(S)} VA", 12, RED, "end", avoid=True)
        g.text(110, 226, f"φ = {fmt(ph)}°", 11, INK, "start", avoid=True)
        g.text(240, 300, f"power factor cos φ = {math.cos(r):.3g}", 13, INK, weight=700)
        _m(g).update({"P": P})
        return
    T = 2 * math.pi
    xs = lambda t: 50 + t / (2 * T) * 400
    vy = 150 / max(Vm * Im, Vm, 1e-9)
    g.line(50, 160, 460, 160, SOFT, 1.2)
    for lab, f, c, sc in (("v", lambda t: Vm * math.sin(t), BLUE, 60 / Vm), ("i", lambda t: Im * math.sin(t - r), GREEN, 40 / Im),
                          ("p = vi", lambda t: Vm * Im * math.sin(t) * math.sin(t - r), RED, 100 / (Vm * Im))):
        g.poly([(xs(2 * T * j / 160), 160 - f(2 * T * j / 160) * sc) for j in range(161)], close=False, c=c, sw=2.2)
        g.text(462, 160 - f(2 * T) * sc - (14 if lab == "v" else -14 if lab == "i" else 0), lab, 12, c, "start", avoid=True)
    g.line(50, 160 - P * 100 / (Vm * Im), 450, 160 - P * 100 / (Vm * Im), RED, 1.4, dash=True)
    g.text(250, 300, f"φ = {fmt(ph)}°: average P = ½VmIm cos φ = {fmt(P)} W", 13, RED, weight=700)
    del vy
    _m(g).update({"P": P})


kit.DRAW["acpower"] = _acpower
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("acpower",)))


def _reactance(g: Svg, s: dict):
    """By code: kind "xl" X_L = 2πfL (∝ f), "xc" X_C = 1/(2πfC) (∝ 1/f), "z" impedance triangle Z = √(R² + (X_L − X_C)²),
    "resonance" I_rms vs ω for series LCR, peak at ω₀ = 1/√(LC), sharper for larger Q = ω₀L/R."""
    kind = s.get("kind", "xl")
    L, C, R = float(s.get("L", 0.1)), float(s.get("C", 1e-4)), float(s.get("R", 10))
    if kind == "z":
        XL, XC = float(s.get("XL", 40)), float(s.get("XC", 10))
        Z = math.hypot(R, XL - XC)
        k = 220 / max(R, abs(XL - XC), Z, 1e-9)
        g.arrow(90, 240, 90 + R * k, 240, BLUE, 3), g.arrow(90 + R * k, 240, 90 + R * k, 240 - (XL - XC) * k, ORANGE, 3)
        g.arrow(90, 240, 90 + R * k, 240 - (XL - XC) * k, RED, 3)
        g.text(90 + R * k / 2, 262, f"R = {fmt(R)} Ω", 12, BLUE)
        g.text(100 + R * k, 240 - (XL - XC) * k / 2, f"X_L − X_C = {fmt(XL - XC)} Ω", 12, ORANGE, "start", avoid=True)
        g.text(80 + R * k / 2 - 20, 240 - (XL - XC) * k / 2 - 20, f"Z = {fmt(Z)} Ω", 13, RED, "end", weight=700, avoid=True)
        g.text(240, 300, f"tan φ = (X_L − X_C)/R → φ = {math.degrees(math.atan2(XL - XC, R)):.1f}°", 12, INK)
        _m(g).update({"Z": Z})
        return
    g.arrow(60, 260, 450, 260, SOFT, 1.4), g.arrow(60, 260, 60, 30, SOFT, 1.4)
    if kind == "resonance":
        w0 = 1 / math.sqrt(L * C)
        V = float(s.get("V", 10))
        for RR, c in ((R, RED), (R * 3, BLUE)):
            f = lambda w: V / math.hypot(RR, w * L - 1 / (w * C))
            pts = [(60 + 380 * j / 200, 260 - f(w0 * (0.2 + 1.8 * j / 200)) / (V / R) * 210) for j in range(1, 201)]
            g.poly(pts, close=False, c=c, sw=2.2)
            g.text(pts[100][0] + 34, pts[100][1] - 6 if c == RED else pts[100][1] + 12, f"R = {fmt(RR)} Ω (Q = {fmt(w0 * L / RR)})", 11, c, "start", avoid=True)
        g.line(60 + 380 * 0.8 / 1.8, 260, 60 + 380 * 0.8 / 1.8, 40, SOFT, 1.2, dash=True)
        g.text(60 + 380 * 0.8 / 1.8, 280, f"ω₀ = 1/√(LC) = {fmt(w0)} rad/s", 12, INK, weight=700)
        g.text(56, 22, "I_rms", 12, SOFT, "start"), g.text(452, 280, "ω", 12, SOFT)
        _m(g).update({"w0": w0})
        return
    xl = kind == "xl"
    fmax = float(s.get("f_max", 100))
    f = (lambda q: 2 * math.pi * q * L) if xl else (lambda q: 1 / (2 * math.pi * q * C))
    ys = [f(fmax * j / 100) for j in range(1, 101)]
    top = max(ys) if xl else f(fmax * 0.1)
    pts = [(60 + 380 * j / 100, 260 - min(1.0, f(fmax * j / 100) / top) * 210) for j in range(1 if xl else 10, 101)]
    g.poly(pts, close=False, c=ORANGE if xl else GREEN, sw=2.4)
    g.text(452, 280, "f (Hz)", 12, SOFT), g.text(56, 22, "X_L (Ω)" if xl else "X_C (Ω)", 12, SOFT, "start")
    g.text(300, 60, f"X_L = 2πfL ∝ f (L = {fmt(L)} H)" if xl else f"X_C = 1/(2πfC) ∝ 1/f (C = {fmt(C * 1e6)} μF)", 12, ORANGE if xl else GREEN, avoid=True)
    g.text(300, 84, "DC (f = 0): X_L = 0" if xl else "DC (f = 0): X_C → ∞, no steady current", 11, SOFT, avoid=True)


kit.DRAW["reactance"] = _reactance
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("reactance",)))


def _displacement(g: Svg, s: dict):
    """Charging capacitor (Ampere-Maxwell): conduction current i_c in the wires, displacement current i_d = ε₀ dΦ_E/dt between the
    plates (equal to i_c); the loop's flat surface S1 is crossed by i_c, the pot surface S2 passes between the plates (only i_d)."""
    g.line(20, 160, 200, 160, INK, 2.4), g.line(280, 160, 460, 160, INK, 2.4)
    g.line(200, 80, 200, 240, INK, 4), g.line(280, 80, 280, 240, INK, 4)
    g.text(200, 66, "+Q", 13, RED, weight=700), g.text(280, 66, "−Q", 13, BLUE, weight=700)
    g.arrow(60, 160, 120, 160, RED, 3), g.text(90, 140, "i_c", 14, RED, weight=700)
    for y in (110, 140, 180, 210):
        g.arrow(206, y, 274, y, BLUE, 1.6)
    g.text(240, 256, "E rising: i_d = ε₀ dΦ_E/dt", 12, BLUE, weight=700)
    if s.get("surfaces", True):
        g.ellipse(150, 160, 10, 60, ORANGE, dash=True)
        g.text(150, 86, "S1 (i_c)", 11, ORANGE)
        g.path("M 150 100 C 230 100 250 100 250 160 C 250 220 230 220 150 220", ORANGE, 1.8)
        g.text(258, 40, "S2 between the plates (i_d)", 11, ORANGE, avoid=True)
    g.text(240, 300, s.get("note", "∮B·dl = μ₀(i_c + i_d); i_d = i_c"), 13, INK, weight=700)


def _antenna(g: Svg, s: dict):
    """An oscillating charge / dipole antenna (accelerating charges) radiating: E along the dipole, B around it, energy outward at c."""
    f = s.get("f_label", "")
    g.line(80, 90, 80, 230, INK, 3), g.circle(80, 90, 7, RED, RED), g.circle(80, 230, 7, BLUE, BLUE)
    g.arrow(64, 120, 64, 200, ORANGE, 2.2), g.arrow(64, 200, 64, 120, ORANGE, 2.2)
    g.text(40, 160, "charges oscillate", 11, ORANGE, "end")
    g.see(80, -54, 292, 374)
    for r in (60, 110, 160, 210):
        g.path(f"M {80 + r * 0.5:.0f} {160 - r * 0.866:.0f} A {r} {r} 0 0 1 {80 + r * 0.5:.0f} {160 + r * 0.866:.0f}", BLUE, 1.6)
    g.arrow(300, 160, 440, 160, GREEN, 3), g.text(440, 140, "c", 14, GREEN, weight=700)
    g.text(300, 300, s.get("note", "accelerated charges radiate EM waves" + (f" ({f})" if f else "")), 13, INK, weight=700)


kit.DRAW.update({"displacement": _displacement, "antenna": _antenna})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("displacement", "antenna")))


def _lattice2d(g: Svg, s: dict):
    """2D Si lattice with covalent bond pairs. kind intrinsic: one broken bond -> a free electron and a hole; n: a pentavalent donor
    (P / As) with its fifth electron; p: a trivalent acceptor (B / Al) with a hole; n_schematic / p_schematic: fixed ion cores + carriers."""
    kind = s.get("kind", "intrinsic")
    if kind.endswith("schematic"):
        n = kind.startswith("n")
        for i in range(5):
            for j in range(3):
                x, y = 90 + i * 75, 80 + j * 75
                g.circle(x, y, 14, "#FFFFFF", INK, 1.6), g.text(x, y, "⊕" if n else "⊖", 14, RED if n else BLUE)
                g.circle(x + 30, y + 30, 5, BLUE if n else "#FFFFFF", BLUE, 1.6)
        g.text(240, 300, ("n-type: fixed donor ions ⊕, free electrons (majority)" if n else "p-type: fixed acceptor ions ⊖, free holes ○ (majority)"), 12, INK, weight=700)
        return
    dop = {"n": s.get("dopant", "P"), "p": s.get("dopant", "B")}.get(kind)
    for i in range(4):
        for j in range(3):
            x, y = 90 + i * 100, 70 + j * 90
            if i < 3:
                g.line(x + 22, y - 4, x + 78, y - 4, SOFT, 1.4), g.line(x + 22, y + 4, x + 78, y + 4, SOFT, 1.4)
            if j < 2:
                g.line(x - 4, y + 22, x - 4, y + 68, SOFT, 1.4), g.line(x + 4, y + 22, x + 4, y + 68, SOFT, 1.4)
            centre = (i, j) == (1, 1)
            g.circle(x, y, 20, "#F2E3D3" if centre and dop else "#DCE6F0", INK, 1.8)
            g.text(x, y, dop if centre and dop else "Si", 12, INK, weight=700)
    if kind == "intrinsic":
        g.circle(340, 156, 5, "#FFFFFF", RED, 2), g.text(352, 148, "hole", 11, RED, "start", avoid=True)
        g.circle(372, 196, 5, BLUE, BLUE), g.text(384, 214, "free e⁻", 11, BLUE, "start", avoid=True)
        g.text(240, 300, "thermal energy breaks a bond: one free electron + one hole (ne = nh = ni)", 11, INK, weight=700)
    elif kind == "n":
        g.circle(222, 132, 5, BLUE, BLUE), g.text(240, 22, "● 5th electron of the donor, weakly bound", 11, BLUE, avoid=True)
        g.text(240, 300, f"pentavalent donor ({dop}): free electrons are majority carriers", 12, INK, weight=700)
    else:
        g.circle(240, 156, 5, "#FFFFFF", RED, 2), g.text(250, 172, "hole", 11, RED, "start")
        g.text(240, 300, f"trivalent acceptor ({dop}): holes are majority carriers", 12, INK, weight=700)


def _photocell(g: Svg, s: dict):
    """Photoelectric apparatus: light on the emitter C, electrons to the collector A; A at +V accelerates, at −V retards
    (stopping potential V₀ when the photocurrent just becomes zero: eV₀ = K_max)."""
    ret = s.get("mode", "accelerating") == "retarding"
    g.add('<rect x="120" y="60" width="240" height="130" rx="60" fill="#F4F7FA" stroke="#1F2A37" stroke-width="2"/>')
    g.line(160, 85, 160, 165, INK, 5), g.line(320, 85, 320, 165, INK, 5)
    g.text(124, 125, "C", 13, INK, "end", weight=700), g.text(356, 125, "A", 13, INK, "start", weight=700)
    for k in range(3):
        g.arrow(60 + k * 20, 20 + k * 6, 150, 90 + k * 20, ORANGE, 1.8)
    g.text(54, 20, s.get("light", "light ν"), 12, ORANGE, "end")
    for y in (105, 125, 145):
        g.arrow(170, y, 300, y, BLUE, 1.4)
    g.text(240, 98, "e⁻", 12, BLUE)
    g.line(160, 165, 160, 260, INK, 2), g.line(320, 165, 320, 206, INK, 2), g.line(320, 234, 320, 260, INK, 2), g.line(160, 260, 225, 260, INK, 2), g.line(255, 260, 320, 260, INK, 2)
    lx, sx = (225, 255) if ret else (255, 225)  # the long (+) plate on the collector side when accelerating, emitter side when retarding
    g.line(lx, 242, lx, 278, INK, 2.4), g.line(sx, 250, sx, 270, INK, 4)
    g.text(lx, 230, "+", 14, INK), g.text(sx, 230, "−", 14, INK)
    g.circle(320, 220, 14, "#FFFFFF", INK, 2), g.text(320, 220, "μA", 10, INK)
    V = s.get("V")
    g.text(240, 302, (f"A at −{fmt(float(V))} V: retarding" if V else "A negative: retarding (stopping potential V₀)") if ret
           else (f"A at +{fmt(float(V))} V: accelerating" if V else "A positive: accelerating, current saturates"), 12, RED, weight=700)


def _workfn(g: Svg, s: dict):
    """Photon energy vs work function, by code: hν = 1240/λ(nm) eV; K_max = hν − φ₀ (no emission when hν < φ₀); V₀ = K_max/e."""
    phi = float(s.get("phi_eV", 2.0))
    E = float(s["E_eV"]) if s.get("E_eV") else 1240.0 / float(s.get("lambda_nm", 400))
    y = lambda e: 250 - e / max(E, phi) * 190
    g.add('<rect x="60" y="250" width="160" height="40" fill="#C9D3DE" stroke="#1F2A37" stroke-width="2"/>')
    g.text(140, 272, "metal (electrons)", 11, INK)
    g.line(60, y(phi), 420, y(phi), SOFT, 1.4, dash=True), g.text(424, y(phi), f"φ₀ = {fmt(phi)} eV", 12, SOFT, "start")
    g.arrow(140, 250, 140, y(E), ORANGE, 3), g.text(128, (250 + y(E)) / 2, f"hν = {fmt(E)} eV", 12, ORANGE, "end")
    K = E - phi
    if K > 0:
        g.arrow(300, y(phi), 300, y(E), RED, 3)
        g.text(312, (y(phi) + y(E)) / 2, f"K_max = hν − φ₀ = {fmt(K)} eV  (V₀ = {fmt(K)} V)", 12, RED, "start", weight=700, avoid=True)
    else:
        g.text(300, 120, "hν < φ₀: no photoemission (any intensity)", 12, RED, weight=700)
    if s.get("lambda_nm"):
        g.text(240, 30, f"λ = {fmt(float(s['lambda_nm']))} nm → hν = 1240/λ eV", 12, SOFT, avoid=True)
    _m(g).update({"K": K})


def _nucleus(g: Svg, s: dict):
    """A nucleus ᴬ_Z X: Z protons, N = A − Z neutrons (drawn up to 40 nucleons), radius R = R₀A^(1/3), R₀ = 1.2 fm, by code."""
    A, Z, sym = int(s.get("A", 12)), int(s.get("Z", 6)), s.get("symbol", "X")
    N = A - Z
    n = min(A, 40)
    zp = round(n * Z / A)
    for k in range(n):
        r, t = 12 * math.sqrt(k + 0.5), k * 2.4
        g.circle(160 + r * math.cos(t), 160 + r * math.sin(t), 9, RED if k % max(1, round(n / max(zp, 1))) == 0 and zp > 0 else BLUE, INK, 1)
    sup = lambda v, t: "".join(t[int(ch)] for ch in str(v))
    g.text(340, 110, f"{sup(A, '⁰¹²³⁴⁵⁶⁷⁸⁹')}{sym}", 26, INK, weight=700)
    g.text(340, 150, f"Z = {Z} protons, N = {N} neutrons", 12, INK)
    g.text(340, 180, f"R = 1.2 × {A}^(1/3) fm = {1.2 * A ** (1 / 3):.2f} fm", 12, RED, weight=700)
    g.text(160, 300, "red: proton, blue: neutron" + (" (not all drawn)" if A > 40 else ""), 11, SOFT)


MP, MN, MH, U = 1.007276, 1.008665, 1.007825, 931.5


def _massdefect(g: Svg, s: dict):
    """Mass defect and binding energy by code: Δm = Z m_H + N m_n − M(atom); BE = Δm × 931.5 MeV; BE/A."""
    Z, A, M = int(s.get("Z", 8)), int(s.get("A", 16)), float(s.get("M_u", 15.99492))
    N = A - Z
    parts = Z * MH + N * MN
    dm = parts - M
    k = 220 / parts
    g.add(f'<rect x="80" y="{260 - parts * k:.1f}" width="90" height="{parts * k:.1f}" fill="#DCE6F0" stroke="#1F2A37" stroke-width="2"/>')
    g.add(f'<rect x="280" y="{260 - M * k:.1f}" width="90" height="{M * k:.1f}" fill="#F2E3D3" stroke="#1F2A37" stroke-width="2"/>')
    g.text(125, 280, f"Z m_H + N m_n = {parts:.5f} u", 10, INK), g.text(325, 280, f"M = {M:.5f} u", 10, INK)
    g.text(240, 30, f"Δm = {dm:.5f} u → BE = Δm × 931.5 = {dm * U:.2f} MeV ({dm * U / A:.2f} MeV/nucleon)", 12, RED, weight=700, avoid=True)
    _m(g).update({"BE": dm * U})


def _nreaction(g: Svg, s: dict):
    """A nuclear reaction 'A/Z sym' + ... -> ...; code checks that A and Z are conserved (a spec that breaks them is invalid) and
    prints Q when given."""
    def parse(t):  # "3 1/0 n" = three neutrons: the multiplicity is written BEFORE the symbol (3 ¹₀n), never folded into A
        w = str(t).replace("/", " ").split()
        k = int(w.pop(0)) if len(w) == 4 else 1
        a, z, sym = w[:3]
        return int(a), int(z), sym, k
    L, R = [parse(t) for t in s.get("lhs") or []], [parse(t) for t in s.get("rhs") or []]
    sup = lambda v: "".join("⁰¹²³⁴⁵⁶⁷⁸⁹"[int(ch)] for ch in str(v))
    sub = lambda v: "".join("₀₁₂₃₄₅₆₇₈₉"[int(ch)] for ch in str(v)) if v >= 0 else "₋" + "".join("₀₁₂₃₄₅₆₇₈₉"[int(ch)] for ch in str(-v))
    txt = lambda side: " + ".join(f"{str(k) + ' ' if k > 1 else ''}{sup(a)}{sub(z)}{sym}" for a, z, sym, k in side)
    g.text(240, 120, txt(L) + "  →", 18, INK, weight=700)
    g.text(240, 170, txt(R), 18, INK, weight=700)
    SA = lambda side: sum(a * k for a, _, _, k in side)
    SZ = lambda side: sum(z * k for _, z, _, k in side)
    ok = SA(L) == SA(R) and SZ(L) == SZ(R)
    g.text(240, 230, f"A: {SA(L)} = {SA(R)},  Z: {SZ(L)} = {SZ(R)}", 13, GREEN if ok else RED)
    if s.get("Q_MeV") is not None:
        g.text(240, 270, f"Q = {fmt(float(s['Q_MeV']))} MeV released", 14, RED, weight=700)
    if not ok:
        g.overflow = getattr(g, "overflow", []) + ["nreaction: A or Z not conserved"]


def _bohr(g: Svg, s: dict):
    """Bohr orbits r_n = 0.529 n²/Z Å (drawn ∝ n²). With "ni"/"nf": the jump emits / absorbs 13.6 Z²|1/n_f² − 1/n_i²| eV and λ; without
    them: only the orbits with each r_n and E_n = −13.6 Z²/n² eV (nothing the card does not ask for)."""
    Z = int(s.get("Z", 1))
    jump = "ni" in s and "nf" in s
    ni, nf = int(s.get("ni", 3)), int(s.get("nf", 2))
    top = max(ni, nf, 3) if jump else max(3, min(4, int(s.get("n_max", 3))))
    k = 120 / top ** 2
    g.circle(160, 160, 7, RED, RED)
    for n in range(1, top + 1):
        g.circle(160, 160, max(10, k * n * n), "none", SOFT, 1.4)
        g.text(160 + max(10, k * n * n) * 0.707 + 4, 160 - max(10, k * n * n) * 0.707 - 6, f"n={n}", 10, SOFT, "start")
    E = 0.0
    if jump:
        ri, rf = max(10, k * ni * ni), max(10, k * nf * nf)
        g.arrow(160 - ri, 160, 160 - rf, 160, ORANGE, 2.4)
        E = 13.6 * Z * Z * abs(1 / nf ** 2 - 1 / ni ** 2)
        g.text(330, 120, f"r_n = 0.529 n²{'/' + str(Z) if Z > 1 else ''} Å", 12, INK, "start")
        g.text(330, 160, f"{ni} → {nf}: {'emits' if ni > nf else 'absorbs'} {E:.2f} eV", 12, RED, "start", weight=700)
        g.text(330, 190, f"λ = 1240/{E:.2f} = {1240 / E:.0f} nm", 12, RED, "start")
    else:
        for n in range(1, top + 1):
            g.text(330, 90 + n * 34, f"n = {n}: r = {0.529 * n * n / Z:.3g} Å, E = {-13.6 * Z * Z / n ** 2:.3g} eV", 12, INK if n > 1 else RED, "start", weight=700)
        g.text(330, 70, ("H" if Z == 1 else f"Z = {Z} (one electron)") + ": r ∝ n²/Z, E ∝ −Z²/n²", 12, SOFT, "start")
    _m(g).update({"E": E})


kit.DRAW.update({"lattice2d": _lattice2d, "photocell": _photocell, "workfn": _workfn, "nucleus": _nucleus, "massdefect": _massdefect,
                 "nreaction": _nreaction, "bohr": _bohr})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("lattice2d", "photocell", "workfn", "nucleus", "massdefect", "nreaction", "bohr")))


def _phasor_rot(g: Svg, s: dict):
    """A rotating phasor of length Vm at angle ωt; its vertical projection Vm sin ωt traces the sine wave (by code)."""
    Vm, th = float(s.get("Vm", 311)), float(s.get("angle", 60))
    r = math.radians(th)
    ox, oy, R = 130, 160, 90
    g.circle(ox, oy, R, "none", SOFT, 1.2)
    g.line(ox - R - 10, oy, ox + R + 10, oy, SOFT, 1.2)
    tx, ty = ox + R * math.cos(r), oy - R * math.sin(r)
    g.arrow(ox, oy, tx, ty, RED, 3)
    g.text(ox + 30, oy - 8, f"ωt = {fmt(th)}°", 11, INK, "start", avoid=True)
    g.line(tx, ty, 260 + R * th / 360 * 2.2, ty, SOFT, 1.2, dash=True)
    g.poly([(260 + j * 2.2 * R / 100, oy - R * math.sin(2 * math.pi * j / 100)) for j in range(101)], close=False, c=BLUE, sw=2.2)
    g.circle(260 + R * th / 360 * 2.2, ty, 4, RED, RED)
    g.text(330, 290, f"v = Vm sin ωt = {fmt(Vm)} × sin {fmt(th)}° = {fmt(Vm * math.sin(r))} V", 12, RED, weight=700)
    g.text(tx + 8, ty - 14, f"Vm = {fmt(Vm)} V", 12, RED, "start", avoid=True)


_phasor_static = _phasor


def _phasor_any(g: Svg, s: dict):
    (_phasor_rot if s.get("kind") == "rotating" else _phasor_static)(g, s)


def _photons(g: Svg, s: dict):
    """Light as photons by code: E = hc/λ = 1240/λ(nm) eV, p = h/λ; with a power P, photons per second n = P/E."""
    lam = float(s.get("lambda_nm", 500))
    E = 1240 / lam
    p = 6.626e-34 / (lam * 1e-9)
    for row in range(4):
        for k in range(5):
            x, y = 50 + k * 60 + (row % 2) * 30, 70 + row * 50
            g.poly([(x + 3 * j, y - 8 * math.sin(math.pi * j / 4)) for j in range(9)], close=False, c=ORANGE, sw=2)
            g.arrow(x + 26, y, x + 40, y, ORANGE, 1.6)
    g.add('<rect x="400" y="40" width="20" height="220" fill="#C9D3DE" stroke="#1F2A37" stroke-width="2"/>')
    g.text(240, 280, f"each photon: E = hc/λ = {E:.2f} eV, p = h/λ = {sci(p)} kg m/s", 12, INK, weight=700)
    if s.get("P_W"):
        n = float(s["P_W"]) / (E * 1.602e-19)
        g.text(240, 304, f"P = {fmt(float(s['P_W']))} W → n = P/E = {sci(n)} photons/s", 12, RED, weight=700)
    g.text(240, 22, f"λ = {fmt(lam)} nm", 12, SOFT)


def _rutherford(g: Svg, s: dict):
    """α-particle scattering off a gold nucleus: smaller impact parameter b -> larger deflection; head-on (b = 0) bounces back."""
    g.circle(300, 160, 8, RED, RED), g.text(300, 184, "nucleus (+Ze)", 11, RED)
    for b, c in ((80, SOFT), (40, BLUE), (16, GREEN), (0, ORANGE)):  # smooth Coulomb-repulsion paths, integrated by code
        x, y, vx, vy, pts = 46.0, 160.0 - b, 3.0, 0.0, []
        for _ in range(2400):
            dx, dy = x - 300, y - 160
            r3 = max(math.hypot(dx, dy), 6) ** 3
            vx, vy = vx + 400 * dx / r3 * 0.5, vy + 400 * dy / r3 * 0.5
            x, y = x + vx * 0.5, y + vy * 0.5
            pts.append((x, y))
            if not (10 < x < 470 and 10 < y < 310):
                break
        g.poly(pts[::6], close=False, c=c, sw=2)
        g.arrow(pts[-12][0], pts[-12][1], pts[-1][0], pts[-1][1], c, 2)
        g.text(30, 146 - b, "b = 0" if b == 0 else f"b{(80, 40, 16).index(b) + 1}", 10, c, "end")
    g.text(240, 300, "smaller impact parameter b → larger scattering angle θ", 12, INK, weight=700)


kit.DRAW.update({"phasor": _phasor_any, "photons": _photons, "rutherford": _rutherford})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("photons", "rutherford")))


def _lc(g: Svg, s: dict):
    """LC oscillation by code. kind "qt": q = Q₀ cos ω₀t (ω₀ = 1/√(LC)), decaying as e^(−Rt/2L) when R > 0; kind "energy": U_E = q²/2C
    and U_B = Li²/2 trade places while their sum stays Q₀²/2C."""
    L, C, R, Q0 = float(s.get("L", 0.01)), float(s.get("C", 1e-6)), float(s.get("R", 0)), float(s.get("Q0", 1e-4))
    w0 = 1 / math.sqrt(L * C)
    T = 2 * math.pi / w0
    g.line(50, 160, 450, 160, SOFT, 1.2)
    xs = lambda t: 50 + t / (3 * T) * 400
    if s.get("kind", "qt") == "energy":
        UE = lambda t: math.cos(w0 * t) ** 2  # one period T: U_E peaks at t = 0, T/2, T
        g.poly([(xs(3 * T * j / 200 / 3), 260 - UE(T * j / 200) * 200) for j in range(201)], close=False, c=BLUE, sw=2.2)
        g.poly([(xs(3 * T * j / 200 / 3), 260 - (1 - UE(T * j / 200)) * 200) for j in range(201)], close=False, c=RED, sw=2.2)
        g.line(50, 60, 450, 60, INK, 1.4, dash=True)
        g.text(456, 60, "total", 11, INK, "start"), g.text(456, 250, "U_E = q²/2C", 11, BLUE, "start"), g.text(456, 236, "U_B = Li²/2", 11, RED, "start")
        g.line(50, 260, 450, 260, SOFT, 1.2)
    else:
        q = lambda t: math.exp(-R * t / (2 * L)) * math.cos(w0 * t)
        g.poly([(xs(3 * T * j / 300), 160 - q(3 * T * j / 300) * 100) for j in range(301)], close=False, c=BLUE, sw=2.4)
        g.text(456, 160, "t", 12, SOFT, "start"), g.text(54, 46, "q", 12, SOFT, "start")
        if R:
            g.text(330, 50, "damped: amplitude ∝ e^(−Rt/2L)", 12, RED, avoid=True)
    g.text(240, 300, f"ω₀ = 1/√(LC) = {fmt(w0)} rad/s, T = {fmt(T * 1e3)} ms", 13, INK, weight=700)
    _m(g).update({"w0": w0})


def _rms(g: Svg, s: dict):
    """RMS by code: i = I₀ sin ωt heats a resistor like a steady DC I_rms = I₀/√2 (same i² average); V_rms = V₀/√2."""
    I0 = float(s.get("I0", 2))
    Ir = I0 / math.sqrt(2)
    k = 100 / I0
    g.line(50, 160, 450, 160, SOFT, 1.2)
    g.poly([(50 + 400 * j / 200, 160 - I0 * math.sin(4 * math.pi * j / 200) * k) for j in range(201)], close=False, c=BLUE, sw=2.2)
    g.poly([(50 + 400 * j / 200, 160 - (I0 * math.sin(4 * math.pi * j / 200)) ** 2 / I0 * k) for j in range(201)], close=False, c=ORANGE, sw=1.6)
    g.line(50, 160 - Ir * k, 450, 160 - Ir * k, RED, 2, dash=True)
    g.text(456, 160 - Ir * k, f"I_rms = I₀/√2 = {fmt(Ir)} A", 12, RED, "start", weight=700)
    g.text(456, 160 - I0 * k, f"I₀ = {fmt(I0)} A", 11, BLUE, "start")
    g.text(240, 300, "same heating as a steady DC of I_rms (i² averaged, orange)", 12, INK, weight=700)
    _m(g).update({"Irms": Ir})


kit.DRAW.update({"lc": _lc, "rms": _rms})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("lc", "rms")))


def _refraction(g: Svg, s: dict):
    """Refraction by code. kind "snell": n₁ sin i = n₂ sin r at a horizontal interface (bends toward the normal into the denser
    medium); "tir": beyond the critical angle sin c = n₂/n₁ the ray is totally reflected; "slab": a glass slab - emergent ray parallel
    to the incident one, shifted sideways; "depth": apparent depth = real depth / n."""
    kind = s.get("kind", "snell")
    n1, n2, i = float(s.get("n1", 1.0)), float(s.get("n2", 1.5)), float(s.get("i", 40))
    ox, oy, L = 240, 160, 130
    if kind == "depth":
        n = float(s.get("n", 1.33)); d = float(s.get("depth", 12))
        g.add('<rect x="60" y="120" width="360" height="170" fill="#DCEBF7" stroke="none"/>'), g.line(60, 120, 420, 120, INK, 2)
        g.circle(240, 280, 6, INK, INK), g.circle(240, 120 + 160 / n, 6, "none", RED, 2)
        g.line(240, 280, 300, 120, BLUE, 2), g.line(300, 120, 340, 40, BLUE, 2), g.line(300, 120, 240, 120 + 160 / n, SOFT, 1.2, dash=True)
        g.text(150, 280, f"real depth {fmt(d)} cm", 12, INK), g.text(150, 120 + 160 / n, f"apparent {fmt(d / n)} cm", 12, RED, weight=700, avoid=True)
        g.text(240, 306, f"apparent depth = real depth / n = {fmt(d)}/{fmt(n)}", 12, INK, weight=700)
        return
    if kind == "slab":
        t = 90
        g.add(f'<rect x="60" y="{oy - t / 2}" width="360" height="{t}" fill="#DCEBF7" stroke="#1F2A37" stroke-width="2"/>')
        ri = math.radians(i); rr = math.asin(min(1, n1 * math.sin(ri) / n2))
        x0, y0 = 150, oy - t / 2
        x1 = x0 + t * math.tan(rr)
        g.arrow(x0 - 70 * math.tan(ri), y0 - 70, x0, y0, BLUE, 2.4), g.line(x0, y0, x1, oy + t / 2, BLUE, 2.4)
        g.arrow(x1, oy + t / 2, x1 + 70 * math.tan(ri), oy + t / 2 + 70, BLUE, 2.4)
        g.line(x0, y0, x0 + (t + 70) * math.tan(ri), oy + t / 2 + 70, SOFT, 1.2, dash=True)
        shift = t * math.sin(ri - rr) / math.cos(rr)
        g.text(330, 300, f"emergent ray ∥ incident; lateral shift ∝ t sin(i − r)/cos r ({shift / t:.2f} t)", 11, INK, weight=700, avoid=True)
        return
    g.add(f'<rect x="60" y="{oy if n2 >= n1 else oy - 140}" width="360" height="140" fill="#DCEBF7" stroke="none"/>'), g.line(60, oy, 420, oy, INK, 2)  # the denser medium shaded
    g.line(ox, oy - L, ox, oy + L, SOFT, 1.2, dash=True)
    g.text(70, oy - 14, f"n₁ = {fmt(n1)}", 12, INK, "start"), g.text(70, oy + 20, f"n₂ = {fmt(n2)}", 12, INK, "start")
    ri = math.radians(i)
    g.arrow(ox - L * math.sin(ri), oy - L * math.cos(ri), ox, oy, BLUE, 2.6)
    g.text(ox - 30, oy - 70, f"i = {fmt(i)}°", 12, BLUE, avoid=True)
    sr = n1 * math.sin(ri) / n2
    if sr >= 1:  # total internal reflection
        g.arrow(ox, oy, ox + L * math.sin(ri), oy - L * math.cos(ri), RED, 2.6)
        c = math.degrees(math.asin(n2 / n1)) if n1 > n2 else 90
        g.text(240, 306, f"i = {fmt(i)}° > critical angle c = {c:.1f}° (sin c = n₂/n₁): total internal reflection", 11, RED, weight=700)
        return
    rr = math.asin(sr)
    g.arrow(ox, oy, ox + L * math.sin(rr), oy + L * math.cos(rr), RED, 2.6)
    g.text(ox + 40, oy + 80, f"r = {math.degrees(rr):.1f}°", 12, RED, "start", avoid=True)
    g.text(240, 306, f"n₁ sin i = n₂ sin r: {fmt(n1)} sin {fmt(i)}° = {fmt(n2)} sin {math.degrees(rr):.1f}°", 12, INK, weight=700)
    _m(g).update({"r": math.degrees(rr)})


def _mirrorrays(g: Svg, s: dict):
    """A spherical mirror's geometry: pole P, focus F, centre of curvature C (R = 2f) on the principal axis; rays parallel to the axis
    reflect through F (concave) or appear to diverge from F behind the mirror (convex); kind "normal": a ray through C returns on itself."""
    convex = s.get("mirror", "concave") == "convex"
    f = float(s.get("f", 15))
    px, py, fp = 330, 160, 110
    g.line(30, py, 460, py, SOFT, 1.2)
    g.path(f"M {px - (-12 if convex else 12)} 60 Q {px + (-12 if convex else 12)} 160 {px - (-12 if convex else 12)} 260", INK, 3)
    Fx = px + fp if convex else px - fp
    Cx = px + 2 * fp if convex else px - 2 * fp
    for x, lab in ((px, "P"), (Fx, "F"), (Cx, "C")):
        if 20 < x < 470:
            g.circle(x, py, 3, INK, INK), g.text(x, py + 16, lab, 12, INK, weight=700)
    if s.get("kind", "parallel") == "normal":
        g.arrow(Cx, py, px - 4, 110, BLUE, 2.4), g.arrow(px - 4, 110, Cx + 30, py - 7, RED, 2)
    else:
        for y in (110, 135, 185, 210):
            g.arrow(40, y, px - 6, y, BLUE, 2)
            if convex:
                g.arrow(px - 6, y, px - 6 - 120, y + (y - py) * 120 / fp, RED, 2)
                g.line(px - 6, y, Fx, py, SOFT, 1.2, dash=True)
            else:
                g.arrow(px - 6, y, Fx - (px - Fx) * 0.4, py - (y - py) * 0.4, RED, 2)
    g.text(240, 300, f"{'convex' if convex else 'concave'} mirror: f = R/2 = {fmt(f)} cm", 13, INK, weight=700)


kit.DRAW.update({"refraction": _refraction, "mirrorrays": _mirrorrays})
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + ("refraction", "mirrorrays")))
