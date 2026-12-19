"""Chemistry kit 6 (Electrochemistry gaps from the pre-flight): SHE, conductivity cell, Kohlrausch, Faraday, aqueous electrolysis,
batteries / fuel cell, ΔG° = −nFE°. Values computed or from NCERT tables."""
from . import kit
from .kit import INK, SOFT, TONE, Svg
from .kit_mech2 import _m
from .texfix import sci

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]
fmt = lambda x: "0" if abs(x) < 1e-12 else (f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}")
F = 96487.0
LAM = {"H⁺": 349.6, "Na⁺": 50.1, "K⁺": 73.5, "Ca²⁺": 119.0, "Mg²⁺": 106.0, "Cl⁻": 76.3, "Br⁻": 78.1, "CH₃COO⁻": 40.9, "SO₄²⁻": 160.0, "OH⁻": 199.1}


def _beaker(g, x, y, w, h, fill):
    g.add(f'<path d="M {x} {y} L {x} {y + h} L {x + w} {y + h} L {x + w} {y}" fill="none" stroke="{INK}" stroke-width="2"/>')
    g.add(f'<rect x="{x + 2}" y="{y + h * 0.3}" width="{w - 4}" height="{h * 0.7 - 2}" fill="{fill}" fill-opacity="0.18"/>')


def _she(g: Svg, s: dict):
    """Standard hydrogen electrode: Pt (platinised) in 1 M H⁺, H₂ at 1 bar bubbling; E° = 0.00 V by convention."""
    _beaker(g, 150, 110, 180, 150, BLUE)
    g.add('<path d="M 230 40 L 230 200 Q 230 215 240 215 Q 250 215 250 200 L 250 40" fill="none" stroke="#1F2937" stroke-width="2"/>')
    g.add(f'<rect x="232" y="196" width="16" height="30" fill="{SOFT}"/>'), g.text(274, 220, "Pt (platinised)", 11, INK, "start")
    g.arrow(200, 60, 228, 80, BLUE, 2), g.text(196, 56, "H₂ (1 bar)", 12, BLUE, "end", weight=700)
    for k in range(5):
        g.circle(222 - k * 6, 190 - k * 14, 3, "none", BLUE, 1.2)
    g.text(240, 250, "1 M H⁺(aq)", 12, BLUE, weight=700)
    g.text(240, 290, "2H⁺(aq) + 2e⁻ ⇌ H₂(g);  E° = 0.00 V (reference)", 13, RED, weight=700)


def _condcell(g: Svg, s: dict):
    """Conductivity cell: electrodes of area A a distance l apart; cell constant G* = l/A, κ = G*/R, Λm = κ × 1000 / c (S cm² mol⁻¹)."""
    l, A, R, c = float(s.get("l_cm", 1.0)), float(s.get("A_cm2", 1.25)), float(s.get("R_ohm", 1500)), float(s.get("c", 0.01))
    Gs = l / A
    k = Gs / R
    lam = k * 1000 / c
    _beaker(g, 120, 90, 240, 150, GREEN)
    g.add(f'<rect x="180" y="130" width="10" height="80" fill="{INK}"/>'), g.add(f'<rect x="290" y="130" width="10" height="80" fill="{INK}"/>')
    g.arrow(194, 120, 286, 120, ORANGE, 1.6), g.arrow(286, 120, 194, 120, ORANGE, 1.6), g.text(240, 112, f"l = {fmt(l)} cm", 11, ORANGE, weight=700)
    g.text(300, 226, f"A = {fmt(A)} cm²", 11, INK, "start"), g.text(240, 62, f"R = {fmt(R)} Ω, c = {fmt(c)} M (AC source)", 12, INK, weight=700)
    g.text(240, 272, f"G* = l/A = {fmt(Gs)} cm⁻¹;  κ = G*/R = {sci(k)} S cm⁻¹", 12, BLUE, weight=700)
    g.text(240, 296, f"Λm = κ × 1000 / c = {fmt(lam)} S cm² mol⁻¹", 13, RED, weight=700)
    _m(g).update({"kappa": k, "lambda_m": lam})


def _kohlrausch(g: Svg, s: dict):
    """Kohlrausch's law: Λ°m = ν₊λ°₊ + ν₋λ°₋ from NCERT λ° (S cm² mol⁻¹); a weak electrolyte by combining strong ones; α = Λm/Λ°m."""
    ions = s.get("ions") or [["H⁺", 1], ["CH₃COO⁻", 1]]
    parts = [(i, int(n)) for i, n in ions if i in LAM]
    tot = sum(LAM[i] * n for i, n in parts)
    x = 80
    for i, n in parts:
        w = LAM[i] * n * 300 / max(tot, 1)
        g.add(f'<rect x="{x:.1f}" y="120" width="{w:.1f}" height="50" fill="{BLUE if "⁺" in i else RED}" fill-opacity="0.7" stroke="#FFFFFF"/>')
        g.text(x + w / 2, 110, f"{n if n > 1 else ''}λ°({i})", 11, INK, weight=700), g.text(x + w / 2, 190, f"{fmt(LAM[i] * n)}", 11, INK)
        x += w
    g.text(240, 60, "Λ°m = sum of the ions' limiting molar conductivities", 13, INK, weight=700)
    msg = f"Λ°m = {fmt(tot)} S cm² mol⁻¹"
    if s.get("lambda_m"):
        a = float(s["lambda_m"]) / tot
        msg += f";  α = Λm/Λ°m = {fmt(float(s['lambda_m']))}/{fmt(tot)} = {a:.3g}"
        _m(g).update({"alpha": a})
    g.text(240, 260, msg, 13, RED, weight=700)
    _m(g).update({"lambda0": tot})


def _faradaylaw(g: Svg, s: dict):
    """Faraday's laws: Q = I t; moles of e⁻ = Q/F (F = 96487 C mol⁻¹); mass deposited m = (Q / nF) · M for each cell in series."""
    I, t = float(s.get("I", 2.0)), float(s.get("t_s", 965))
    metals = s.get("metals") or [["Cu", 2, 63.5], ["Ag", 1, 108]]
    Q = I * t
    ne = Q / F
    g.text(240, 50, f"Q = I t = {fmt(I)} A × {fmt(t)} s = {fmt(Q)} C → {ne:.4g} mol e⁻", 13, INK, weight=700)
    for k, (m, n, M) in enumerate(metals[:3]):
        x = 90 + k * 150
        _beaker(g, x - 50, 100, 100, 110, BLUE)
        mass = ne / float(n) * float(M)
        g.text(x, 236, f"{m} (n = {n}, M = {fmt(float(M))})", 11, INK, weight=700)
        g.text(x, 256, f"m = {mass:.3g} g", 12, RED, weight=700)
        _m(g).setdefault("mass", {})[m] = mass
        if k:
            g.line(x - 100, 96, x - 50, 96, INK, 1.4)
    g.text(240, 292, "same charge through cells in series: masses ∝ M/n (second law)", 12, SOFT)


ELECTRO = {
    "NaCl(aq)": ("2H₂O + 2e⁻ → H₂ + 2OH⁻ (E° −0.83 V beats Na⁺/Na −2.71 V)", "2Cl⁻ → Cl₂ + 2e⁻ (overpotential of O₂)", "NaOH, H₂, Cl₂"),
    "NaCl(l)": ("Na⁺ + e⁻ → Na", "2Cl⁻ → Cl₂ + 2e⁻", "Na, Cl₂"),
    "H2SO4(dil)": ("2H⁺ + 2e⁻ → H₂", "2H₂O → O₂ + 4H⁺ + 4e⁻", "H₂, O₂"),
    "H2SO4(conc)": ("2H⁺ + 2e⁻ → H₂", "2SO₄²⁻ → S₂O₈²⁻ + 2e⁻", "H₂, S₂O₈²⁻"),
    "CuSO4(Cu)": ("Cu²⁺ + 2e⁻ → Cu", "Cu → Cu²⁺ + 2e⁻ (reactive anode)", "Cu moves anode → cathode"),
    "AgNO3(Ag)": ("Ag⁺ + e⁻ → Ag", "Ag → Ag⁺ + e⁻ (reactive anode)", "Ag moves anode → cathode"),
}


def _electrolysis(g: Svg, s: dict):
    """Products of electrolysis from the NCERT cases (aqueous vs molten, inert vs reactive electrodes)."""
    k = s.get("electrolyte", "NaCl(aq)")
    cat, an, prod = ELECTRO.get(k, ELECTRO["NaCl(aq)"])
    _beaker(g, 140, 80, 200, 140, GREEN)
    g.add(f'<rect x="180" y="60" width="12" height="130" fill="{BLUE}"/>'), g.add(f'<rect x="288" y="60" width="12" height="130" fill="{RED}"/>')
    g.text(186, 52, "cathode (−)", 11, BLUE, weight=700), g.text(294, 52, "anode (+)", 11, RED, weight=700)
    g.text(240, 210, k.replace("2", "₂").replace("4", "₄").replace("3", "₃"), 13, INK, weight=700)
    g.text(240, 246, "cathode: " + cat, 11, BLUE, weight=700), g.text(240, 268, "anode: " + an, 11, RED, weight=700)
    g.text(240, 294, "products: " + prod, 13, INK, weight=700)


BATT = {
    "dry cell": ("Zn → Zn²⁺ + 2e⁻ (Zn container)", "MnO₂ + NH₄⁺ + e⁻ → MnO(OH) + NH₃ (carbon rod)", "≈ 1.5 V, primary (not rechargeable)"),
    "mercury cell": ("Zn(Hg) + 2OH⁻ → ZnO + H₂O + 2e⁻", "HgO + H₂O + 2e⁻ → Hg + 2OH⁻", "1.35 V, constant (no ions change in concentration)"),
    "lead storage": ("Pb + SO₄²⁻ → PbSO₄ + 2e⁻", "PbO₂ + SO₄²⁻ + 4H⁺ + 2e⁻ → PbSO₄ + 2H₂O", "≈ 2 V per cell, secondary (38 % H₂SO₄)"),
    "fuel cell": ("2H₂ + 4OH⁻ → 4H₂O + 4e⁻", "O₂ + 2H₂O + 4e⁻ → 4OH⁻", "overall 2H₂ + O₂ → 2H₂O; porous C with Pt / Pd"),
}


def _battery(g: Svg, s: dict):
    """Commercial cells (NCERT): anode and cathode reactions and the cell's key property, schematic."""
    k = s.get("kind", "lead storage")
    an, ca, note = BATT.get(k, BATT["lead storage"])
    g.add(f'<rect x="150" y="70" width="180" height="120" rx="10" fill="{SOFT}" fill-opacity="0.15" stroke="{INK}" stroke-width="2"/>')
    g.add(f'<rect x="185" y="90" width="14" height="80" fill="{BLUE}"/>'), g.add(f'<rect x="281" y="90" width="14" height="80" fill="{RED}"/>')
    g.text(192, 205, "anode (−)", 11, BLUE, weight=700), g.text(288, 205, "cathode (+)", 11, RED, weight=700)
    g.text(240, 44, k, 15, INK, weight=700)
    g.text(240, 236, "anode: " + an, 11, BLUE, weight=700), g.text(240, 258, "cathode: " + ca, 11, RED, weight=700)
    g.text(240, 290, note, 12, INK, weight=700)


def _dgcell(g: Svg, s: dict):
    """ΔrG° = −nFE°cell (F = 96487 C mol⁻¹): sign of ΔG from E°; a positive E° means a spontaneous cell (and K > 1)."""
    n, E = int(s.get("n", 2)), float(s.get("E0", 1.10))
    G = -n * F * E / 1000
    g.text(240, 60, f"ΔrG° = −nFE°cell = −{n} × 96487 × {fmt(E)}", 14, INK, weight=700)
    hgt = min(150, abs(G) / 3)
    y = 160 if G < 0 else 160 - hgt
    g.add(f'<rect x="200" y="{y:.1f}" width="80" height="{max(3, hgt):.1f}" fill="{GREEN if G < 0 else RED}" fill-opacity="0.8"/>')
    g.line(150, 160, 330, 160, INK, 1.4)
    g.text(300, (y + hgt / 2) if G < 0 else y + hgt / 2, f"{fmt(G)} kJ/mol", 13, GREEN if G < 0 else RED, "start", weight=700)
    g.text(240, 300, "E° > 0 → ΔG° < 0: spontaneous cell reaction" if G < 0 else "E° < 0 → ΔG° > 0: not spontaneous", 13, INK, weight=700)
    _m(g).update({"dG": G})


NEW = {"she": _she, "condcell": _condcell, "kohlrausch": _kohlrausch, "faradaylaw": _faradaylaw, "electrolysis": _electrolysis,
       "battery": _battery, "dgcell": _dgcell}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
