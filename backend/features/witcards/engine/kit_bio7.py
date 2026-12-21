"""Root (20 Dec): $0 code-drawn Biology kit families - only figures code can draw exactly; anatomy stays with the web ladder.
  floral    - floral formula decoded + floral diagram, from the card's OWN formula (K/C/P/A/G counts, fusion, epipetalous, ovary position)
  inflor    - inflorescence: racemose (axis grows on, flowers acropetal) vs cymose (axis ends in a flower, basipetal)
  aestiv    - aestivation: valvate / twisted / imbricate / vexillary, petal overlaps drawn by rule
  placent   - placentation: marginal / axile / parietal / free central / basal
  phyllo    - phyllotaxy: alternate / opposite / whorled
  venation  - reticulate vs parallel venation
  pollitree - pollination: autogamy / geitonogamy / xenogamy and the agents (abiotic / biotic)
  altgen    - life-cycle patterns: haplontic / diplontic / haplo-diplontic (alternation of generations)
  cctime    - cell-cycle phase timeline, phase lengths from the card's own hours
  haxis     - hypothalamus -> pituitary -> gland hormone axes with negative feedback
NCERT examples are fixed tables; validate() refuses a spec that would draw something wrong (a wrong type, an example of another
type, a malformed formula), and floral_unproved() refuses a formula that is not the card's own."""
import math
import re

from . import kit
from .kit import INK, SOFT, Svg

GREEN, BLUE, AMBER, RED, PALE, PETAL, SEPAL = "#1E7D4F", "#1F5FAD", "#B0610C", "#C0392B", "#EEF2F7", "#F3C6D3", "#BFE0C4"


def _hl(on: bool):
    return RED if on else INK


def _box(g, x, y, w, h, title, sub="", on=False, fill=PALE):
    g.add(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="{"#FDE8E4" if on else fill}" '
          f'stroke="{RED if on else GREEN}" stroke-width="{2.4 if on else 1.6}"/>')
    g.text(x, y - (6 if sub else 0), title, 11, _hl(on), weight=800 if on else 700)
    if sub:
        g.text(x, y + 9, sub, 9, SOFT)


def _frame(g):
    g.add('<rect x="0" y="0" width="480" height="320" fill="none"/>')  # the whole canvas is the frame (no crop)


# ---------------- floral formula + diagram ----------------
WHORL = re.compile(r"([KCPAG])\s*([\d∞()+\s]+)")
GROUP = re.compile(r"\s*(?:\(\s*((?:\d+|∞)(?:\s*\+\s*(?:\d+|∞))*)\s*\)|(\d+|∞))\s*(\+|$)")
NAMES = {"K": ("calyx", "sepals"), "C": ("corolla", "petals"), "P": ("perianth", "tepals"), "A": ("androecium", "stamens"),
         "G": ("gynoecium", "carpels")}


def parse_formula(f: str) -> dict | None:
    """'⊕ ⚥ K(5) C(5) A5 G(2)' -> {"K": [(5, True)], "C": [(5, True)], "A": [(5, False)], "G": [(2, True)]}; None if malformed.
    Each whorl is a list of (count, fused) groups ('C1+2+(2)' -> [(1, F), (2, F), (2, T)]; 'P(3+3)' -> [(3, T), (3, T)]); ∞ is -1."""
    s = str(f or "").replace("G̲", "G").replace("Ḡ", "G").replace("G̅", "G").replace("\u0332", "").replace("\u0305", "")
    out = {}
    for w, body in WHORL.findall(s):
        body = body.strip().rstrip("+").strip()
        groups, pos = [], 0
        while pos < len(body):
            m = GROUP.match(body, pos)
            if not m or m.end() == pos:
                return None
            if m.group(1):
                groups += [(-1 if x.strip() == "∞" else int(x), True) for x in m.group(1).split("+")]
            else:
                groups.append((-1 if m.group(2) == "∞" else int(m.group(2)), False))
            pos = m.end()
        if not groups or w in out:
            return None
        out[w] = groups
    return out or None


def _total(groups) -> int:
    return -1 if any(n < 0 for n, _ in groups) else sum(n for n, _ in groups)


def _desc(w: str, groups) -> str:
    n = _total(groups)
    fused = any(f for _, f in groups)
    cnt = "many (∞)" if n < 0 else str(n)
    if w == "G":
        if n == 1:
            return "1 carpel: monocarpellary"
        return f"{cnt} carpels, {'fused: syncarpous' if fused else 'free: apocarpous'}"
    word = {"K": ("gamosepalous", "polysepalous"), "C": ("gamopetalous", "polypetalous"), "P": ("gamophyllous", "polyphyllous"),
            "A": ("fused (adelphous)", "free")}[w]
    if len(groups) > 1 and all(f for _, f in groups):  # P(3+3): one fused whorl in two series
        return f"{cnt} {NAMES[w][1]} (" + "+".join("∞" if k < 0 else str(k) for k, _ in groups) + f"), {word[0]}"
    if len(groups) > 1:
        return f"{cnt} {NAMES[w][1]} in {len(groups)} groups (" + " + ".join(("(%s)" if f else "%s") % ("∞" if k < 0 else k) for k, f in groups) + ")"
    return f"{cnt} {NAMES[w][1]}, {word[0] if fused else word[1]}"


def _members(g, n, r, cx, cy, kind, fused, off=0.0, sym=False):
    """n members of a whorl on a ring; fused members are joined by a connecting arc (NCERT floral-diagram convention)."""
    k = 12 if n < 0 else n
    col = {"K": SEPAL, "C": PETAL, "P": PETAL, "A": "#F6E27A", "G": "#CDE3F7"}[kind]
    if fused and kind in ("K", "C", "P"):
        g.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{SOFT}" stroke-width="1.2"/>')
    for i in range(k):
        a = -math.pi / 2 + (i + off) * 2 * math.pi / k
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if kind in ("K", "C", "P"):
            w = min(26.0, 2 * math.pi * r / k * 0.42)
            g.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w:.1f}" ry="7" fill="{col}" stroke="{INK}" stroke-width="1.2" '
                  f'transform="rotate({math.degrees(a) + 90:.1f} {x:.1f} {y:.1f})"/>')
        else:  # an anther: two lobes
            g.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{5 if n < 0 else 7}" ry="{3.5 if n < 0 else 5}" fill="{col}" stroke="{INK}" stroke-width="1.1" '
                  f'transform="rotate({math.degrees(a) + 90:.1f} {x:.1f} {y:.1f})"/>')
    return k


def _floral(g: Svg, s: dict):
    """Floral diagram + the formula decoded, from the card's own formula. Counts, fusion, epipetaly and ovary position are exact;
    member positions are schematic (successive whorls alternate)."""
    _frame(g)
    f = parse_formula(s.get("formula"))
    cx, cy = 128, 170
    g.circle(cx, 38, 5, INK, INK, 1)  # the mother axis (NCERT: drawn above the diagram)
    g.text(cx + 12, 38, "mother axis", 9, SOFT, anchor="start")
    rings = [("K", 108), ("C", 84)] if "K" in f else [("P", 96)]
    rings += [("A", 58), ("G", 26)]
    off = 0.0
    for w, r in rings:
        if w not in f:
            continue
        grp = f[w]
        n = _total(grp)
        if w == "G":
            k = max(1, n)
            if k == 1 or not any(fu for _, fu in grp):  # monocarpellary / apocarpous: separate carpels
                for i in range(k):
                    a = -math.pi / 2 + i * 2 * math.pi / k
                    rr = 0 if k == 1 else 14
                    g.add(f'<circle cx="{cx + rr * math.cos(a):.1f}" cy="{cy + rr * math.sin(a):.1f}" r="{12 if k == 1 else 8}" fill="#CDE3F7" stroke="{INK}" stroke-width="1.3"/>')
            else:  # syncarpous: one ovary; septa only when the card's placentation is axile (a unilocular ovary has none)
                g.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#CDE3F7" stroke="{INK}" stroke-width="1.4"/>')
                for i in range(k if s.get("placentation") == "axile" else 0):
                    a = -math.pi / 2 + (i + 0.5) * 2 * math.pi / k
                    g.line(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), INK, 1.0)
            continue
        _members(g, n, r, cx, cy, w, any(fu for _, fu in grp), off)
        off += 0.5
    if s.get("epipetalous") and "A" in f:
        k = 12 if _total(f["A"]) < 0 else _total(f["A"])
        for i in range(k):
            a = -math.pi / 2 + (i + off - 0.5) * 2 * math.pi / k
            g.line(cx + 64 * math.cos(a), cy + 64 * math.sin(a), cx + 78 * math.cos(a), cy + 78 * math.sin(a), RED, 1.4)
    if s.get("symmetry") == "zygomorphic":
        g.line(cx, cy - 122, cx, cy + 122, AMBER, 1.2, dash=True)
    # the formula, decoded line by line
    g.text(258, 40, str(s.get("formula")).strip()[:40], 15, INK, anchor="start", weight=800)
    y = 70
    sym = {"actinomorphic": "⊕ actinomorphic (radial)", "zygomorphic": "% zygomorphic (one plane)"}.get(s.get("symmetry"))
    sex = {"bisexual": "⚥ bisexual", "male": "♂ male (staminate)", "female": "♀ female (pistillate)"}.get(s.get("sex"))
    for t in [x for x in (sym, sex) if x]:
        g.text(258, y, t, 11, SOFT, anchor="start", weight=700)
        y += 20
    for w in ("K", "C", "P", "A", "G"):
        if w in f:
            g.text(258, y, f"{w}: " + _desc(w, f[w]), 11, INK, anchor="start", weight=700)
            y += 20
    if s.get("epipetalous"):
        g.text(258, y, "stamens epitepalous (on the tepals)" if "P" in f else "stamens epipetalous (on the petals)", 11, RED, anchor="start", weight=700)
        y += 20
    ov = {"superior": "ovary superior (hypogynous)", "inferior": "ovary inferior (epigynous)", "half-inferior": "ovary half-inferior (perigynous)"}.get(s.get("ovary"))
    if ov:
        g.text(258, y, ov, 11, BLUE, anchor="start", weight=700)
    if s.get("family_name"):
        g.text(cx, 304, str(s["family_name"])[:40], 12, GREEN, weight=800)
    g.text(258, 304, "schematic; counts + fusion from the formula", 9, SOFT, anchor="start")


# ---------------- inflorescence ----------------
def _flower(g, x, y, r, label, on=False):
    g.circle(x, y, r, PETAL, RED if on else INK, 1.4)
    g.text(x, y, label, 9, INK, weight=800)


def _inflor(g: Svg, s: dict):
    """Racemose: the main axis keeps growing, flowers borne laterally in acropetal order (oldest at the base). Cymose: the main
    axis ends in a flower (the oldest), the next flowers come below it (basipetal)."""
    _frame(g)
    t = s.get("type", "both")
    panels = [("racemose", 120), ("cymose", 360)] if t == "both" else [(t, 240)]
    for kind, x in panels:
        on = t == kind
        g.text(x, 26, kind.capitalize(), 15, RED if on else INK, weight=800)
        if kind == "racemose":
            g.line(x, 290, x, 70, GREEN, 3)
            g.arrow(x, 80, x, 52, GREEN, 3)
            g.text(x + 12, 52, "apex keeps growing", 9, GREEN, anchor="start")
            for i, yy in enumerate((260, 210, 160, 115)):
                side = -1 if i % 2 == 0 else 1
                g.line(x, yy + 8, x + side * 34, yy, GREEN, 2)
                _flower(g, x + side * 46, yy, 12 - i * 1.5, str(i + 1))
            g.text(x, 308, "acropetal: 1 = oldest, at the base", 10, SOFT)
        else:
            g.line(x, 290, x, 84, GREEN, 3)
            _flower(g, x, 70, 14, "1")
            for i, (dx, yy) in enumerate(((-40, 150), (40, 150))):
                g.line(x, yy + 40, x + dx, yy + 6, GREEN, 2)
                _flower(g, x + dx, yy - 6, 11, str(i + 2))
            g.text(x + 20, 46, "axis ends in a flower", 9, GREEN, anchor="start")
            g.text(x, 308, "basipetal: 1 = oldest, at the top", 10, SOFT)


# ---------------- aestivation ----------------
AEST_EX = {"valvate": "Calotropis", "twisted": "china rose, lady's finger, cotton", "imbricate": "Cassia, gulmohur",
           "vexillary": "pea, bean"}


def _petal(g, cx, cy, r, a0, a1, r0, r1, col=PETAL, on=False):
    """A petal as a thick arc from angle a0 to a1; its radius runs r0 -> r1, so an overlapping margin sits outside / inside."""
    pts = []
    for i in range(13):
        t = i / 12
        a = a0 + (a1 - a0) * t
        rr = r0 + (r1 - r0) * t
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    inner = [(cx + (math.hypot(x - cx, y - cy) - 9) * math.cos(math.atan2(y - cy, x - cx)),
              cy + (math.hypot(x - cx, y - cy) - 9) * math.sin(math.atan2(y - cy, x - cx))) for x, y in reversed(pts)]
    g.poly(pts + inner, col, RED if on else INK, 1.4)


def _aest1(g, kind, cx, cy, r, on):
    step = 2 * math.pi / 5
    if kind == "vexillary":  # standard (posterior, outermost) > 2 wings > 2 keel petals (anterior, innermost)
        _petal(g, cx, cy, r, -math.pi / 2 - 1.15, -math.pi / 2 + 1.15, r + 8, r + 8, PETAL, on)
        for sgn in (-1, 1):
            a = -math.pi / 2 + sgn * 1.9
            _petal(g, cx, cy, r, a - 0.62, a + 0.62, r, r, "#F7D9E2", on)
            a = math.pi / 2 + sgn * 0.45
            _petal(g, cx, cy, r, a - 0.5, a + 0.5, r - 9, r - 9, "#FBE9EE", on)
        g.text(cx, cy - r - 22, "standard", 9, SOFT)
        g.text(cx - r - 22, cy - r * 0.35, "wing", 9, SOFT)
        g.text(cx + r + 22, cy - r * 0.35, "wing", 9, SOFT)
        g.text(cx, cy + r + 2, "keel", 9, SOFT)
        return
    ends = {"valvate": [("m", "m")] * 5, "twisted": [("i", "o")] * 5,
            "imbricate": [("o", "o"), ("i", "o"), ("i", "i"), ("o", "i"), ("o", "i")]}[kind]
    rad = {"i": r - 7, "m": r, "o": r + 7}
    span = 0.46 if kind == "valvate" else 0.6
    for i, (e0, e1) in enumerate(ends):
        a = -math.pi / 2 + i * step
        _petal(g, cx, cy, r, a - step * span, a + step * span, rad[e0], rad[e1], PETAL, on)


def _aestiv(g: Svg, s: dict):
    """Aestivation (NCERT): valvate - margins only touch; twisted - each petal overlaps the next, one way round; imbricate - overlaps
    in no single direction (one petal fully outside, one fully inside); vexillary - standard over 2 wings over 2 keel petals."""
    _frame(g)
    t = s.get("type", "all")
    kinds = ["valvate", "twisted", "imbricate", "vexillary"] if t == "all" else [t]
    pos = [(70, 92), (190, 92), (310, 92), (430, 92)] if len(kinds) == 4 else [(150, 160)]
    r = 34 if len(kinds) == 4 else 70
    for k, (x, y) in zip(kinds, pos):
        _aest1(g, k, x, y, r, len(kinds) == 1)
        yy = y + r + 30
        g.text(x, yy, k.capitalize(), 13 if len(kinds) == 4 else 16, INK, weight=800)
        g.text(x, yy + 18, ", ".join(AEST_EX[k].split(", ")[:2]), 9 if len(kinds) == 4 else 11, SOFT)
    if len(kinds) == 1:
        g.text(330, 120, {"valvate": "margins touch, no overlap", "twisted": "each petal overlaps the next",
                          "imbricate": "overlaps in no fixed direction", "vexillary": "standard ⟶ wings ⟶ keel"}[t], 12, INK, anchor="start", weight=700)
        g.text(330, 146, "e.g. " + AEST_EX[t], 11, GREEN, anchor="start", weight=700)


# ---------------- placentation ----------------
PLAC_EX = {"marginal": "pea", "axile": "china rose, tomato, lemon", "parietal": "mustard, Argemone", "free central": "Dianthus, Primrose",
           "basal": "sunflower, marigold"}


def _ovule(g, x, y):
    g.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#FFFFFF" stroke="{GREEN}" stroke-width="1.6"/>')


def _plac1(g, kind, cx, cy, r, on):
    c = RED if on else INK
    if kind == "marginal":  # one carpel: ovules in two rows along the ventral suture
        g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.7:.1f}" ry="{r:.1f}" fill="#CDE3F7" stroke="{c}" stroke-width="1.6"/>')
        for k in (-0.4, 0, 0.4):
            _ovule(g, cx + r * 0.4, cy + k * r)
            _ovule(g, cx + r * 0.22, cy + k * r + 6)
    elif kind == "axile":  # syncarpous, septa meet at the central axis; ovules on the axis in each locule
        g.circle(cx, cy, r, "#CDE3F7", c, 1.6)
        for i in range(3):
            a = -math.pi / 2 + i * 2 * math.pi / 3
            g.line(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), c, 1.4)
            b = a + math.pi / 3
            _ovule(g, cx + 0.32 * r * math.cos(b), cy + 0.32 * r * math.sin(b))
    elif kind == "parietal":  # unilocular; ovules on the ovary wall
        g.circle(cx, cy, r, "#CDE3F7", c, 1.6)
        for i in range(3):
            a = -math.pi / 2 + i * 2 * math.pi / 3
            for d in (-0.22, 0.22):
                _ovule(g, cx + 0.78 * r * math.cos(a + d), cy + 0.78 * r * math.sin(a + d))
    elif kind == "free central":  # unilocular, no septa; ovules on a central column
        g.circle(cx, cy, r, "#CDE3F7", c, 1.6)
        g.circle(cx, cy, r * 0.24, "#E7EEF6", c, 1.2)
        for i in range(6):
            a = i * math.pi / 3
            _ovule(g, cx + 0.42 * r * math.cos(a), cy + 0.42 * r * math.sin(a))
    else:  # basal: one ovule attached at the base (longitudinal section)
        g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.75:.1f}" ry="{r:.1f}" fill="#CDE3F7" stroke="{c}" stroke-width="1.6"/>')
        g.line(cx, cy + r - 2, cx, cy + r * 0.45, GREEN, 1.6)
        g.add(f'<ellipse cx="{cx}" cy="{cy + r * 0.18:.1f}" rx="7" ry="10" fill="#FFFFFF" stroke="{GREEN}" stroke-width="1.6"/>')


def _placent(g: Svg, s: dict):
    """Placentation (NCERT): marginal, axile, parietal, free central (transverse sections) and basal (longitudinal section)."""
    _frame(g)
    t = s.get("type", "all")
    kinds = list(PLAC_EX) if t == "all" else [t]
    if len(kinds) == 1:
        _plac1(g, t, 150, 160, 80, True)
        g.text(290, 130, t.capitalize(), 18, RED, anchor="start", weight=800)
        g.text(290, 160, "e.g. " + PLAC_EX[t], 12, GREEN, anchor="start", weight=700)
        g.text(290, 186, "longitudinal section" if t == "basal" else "transverse section", 10, SOFT, anchor="start")
        return
    for i, k in enumerate(kinds):
        x = 52 + i * 94
        _plac1(g, k, x, 130, 36, False)
        g.text(x, 194, k.capitalize(), 11, INK, weight=800)
        for j, ex in enumerate(PLAC_EX[k].split(", ")[:2]):
            g.text(x, 214 + j * 15, ex, 9, SOFT)


# ---------------- phyllotaxy, venation ----------------
PHYL_EX = {"alternate": "china rose, mustard, sunflower", "opposite": "Calotropis, guava", "whorled": "Alstonia"}


def _leaf(g, x, y, ang, L=34, col="#8CCB8F"):
    a = math.radians(ang)
    tx, ty = x + L * math.cos(a), y + L * math.sin(a)
    nx, ny = -math.sin(a) * L * 0.28, math.cos(a) * L * 0.28
    mx, my = (x + tx) / 2, (y + ty) / 2
    g.path(f"M{x:.1f},{y:.1f} Q{mx + nx:.1f},{my + ny:.1f} {tx:.1f},{ty:.1f} Q{mx - nx:.1f},{my - ny:.1f} {x:.1f},{y:.1f} Z", GREEN, 1.3, col)


def _phyllo(g: Svg, s: dict):
    """Phyllotaxy (NCERT): alternate - one leaf per node, alternating; opposite - a pair per node; whorled - more than two per node."""
    _frame(g)
    t = s.get("type", "all")
    kinds = list(PHYL_EX) if t == "all" else [t]
    for i, k in enumerate(kinds):
        x = 240 if len(kinds) == 1 else 90 + i * 150
        g.line(x, 280, x, 50, "#6B4F2A", 4)
        for j, y in enumerate((240, 175, 110)):
            g.circle(x, y, 3.5, "#6B4F2A", "#6B4F2A", 1)
            if k == "alternate":
                _leaf(g, x, y, -30 if j % 2 == 0 else -150)
            elif k == "opposite":
                _leaf(g, x, y, -20)
                _leaf(g, x, y, -160)
            else:
                for ang in (-20, -160, -90 + (30 if j % 2 else -30), 50 if j % 2 else 130):
                    _leaf(g, x, y, ang, 30)
        on = len(kinds) == 1
        g.text(x, 26, k.capitalize(), 15 if on else 13, RED if on else INK, weight=800)
        g.text(x, 300, PHYL_EX[k], 9 if not on else 11, SOFT)


def _venation(g: Svg, s: dict):
    """Venation (NCERT): reticulate - veinlets form a network (most dicots); parallel - veins run parallel (most monocots)."""
    _frame(g)
    t = s.get("type", "both")
    kinds = ["reticulate", "parallel"] if t == "both" else [t]
    for i, k in enumerate(kinds):
        x = 240 if len(kinds) == 1 else 130 + i * 220
        on = len(kinds) == 1 or t == k
        if k == "reticulate":
            g.path(f"M{x},285 C{x - 85},220 {x - 75},90 {x},40 C{x + 75},90 {x + 85},220 {x},285 Z", GREEN, 1.6, "#CFE9CF")
            g.line(x, 285, x, 44, GREEN, 2.4)
            for j, y in enumerate((240, 200, 160, 120, 85)):
                for sgn in (-1, 1):
                    w = 58 - abs(j - 1.5) * 8
                    g.line(x, y, x + sgn * w, y - 26, GREEN, 1.4)
                    g.line(x + sgn * w * 0.5, y - 13, x + sgn * w * 0.55, y + 14, GREEN, 0.9)
            ex = "most dicots (e.g. china rose)"
        else:
            g.path(f"M{x},285 C{x - 40},230 {x - 40},80 {x},30 C{x + 40},80 {x + 40},230 {x},285 Z", GREEN, 1.6, "#CFE9CF")
            for d in (-24, -12, 0, 12, 24):
                g.path(f"M{x},285 C{x + d * 1.5},230 {x + d * 1.5},80 {x},34", GREEN, 1.3)
            ex = "most monocots (e.g. grasses)"
        g.text(x, 18, k.capitalize(), 15, RED if (on and len(kinds) == 1) else INK, weight=800)
        g.text(x, 304, ex, 10, SOFT)


# ---------------- pollination tree ----------------
def _pollitree(g: Svg, s: dict):
    """Pollination (NCERT): autogamy (same flower), geitonogamy (another flower of the same plant: functionally cross, genetically
    self), xenogamy (another plant: genetically different pollen); agents abiotic (wind, water) and biotic (animals)."""
    _frame(g)
    hl = str(s.get("highlight") or "").lower()
    _box(g, 240, 30, 150, 34, "Pollination", on=hl == "pollination")
    kinds = [("Autogamy", "same flower"), ("Geitonogamy", "other flower, same plant"), ("Xenogamy", "flower of another plant")]
    for i, (k, sub) in enumerate(kinds):
        x = 90 + i * 150
        g.arrow(240, 48, x, 94, SOFT, 1.6)
        _box(g, x, 116, 138, 40, k, sub, on=hl == k.lower())
    g.text(165, 150, "genetically self", 9, AMBER, weight=700)
    g.text(390, 150, "genetically cross", 9, AMBER, weight=700)
    g.text(240, 184, "Agents", 12, INK, weight=800)
    agents = [("Wind", "abiotic"), ("Water", "abiotic"), ("Insects", "biotic"), ("Birds, bats", "biotic")]
    for i, (k, sub) in enumerate(agents):
        x = 66 + i * 116
        g.arrow(240, 194, x, 236, SOFT, 1.4)
        _box(g, x, 258, 104, 38, k, sub, on=hl == k.lower().split(",")[0])
    g.text(240, 304, "wind: light, non-sticky pollen, feathery stigma · water: rare (e.g. Vallisneria, Hydrilla)", 9, SOFT)


# ---------------- life-cycle patterns ----------------
ALT_EX = {"haplontic": ["Volvox", "Spirogyra", "Chlamydomonas"], "diplontic": ["gymnosperms", "angiosperms", "Fucus"],
          "haplo-diplontic": ["bryophytes", "pteridophytes", "Ectocarpus", "Polysiphonia", "kelps"]}


def _altgen(g: Svg, s: dict):
    """Life-cycle patterns (NCERT): haplontic - the free-living gametophyte (n) is dominant, the zygote is the only 2n stage (zygotic
    meiosis); diplontic - the sporophyte (2n) dominates, the gametophyte is reduced; haplo-diplontic - both multicellular
    (bryophytes: gametophyte dominant; pteridophytes: sporophyte dominant)."""
    _frame(g)
    p = s.get("pattern", "haplo-diplontic")
    cx, cy, R = 175, 165, 130
    nodes = [("Gametophyte (n)", -90), ("Gametes (n)", -18), ("Zygote (2n)", 54), ("Sporophyte (2n)", 126), ("Spores (n)", 198)]
    if p == "haplontic":
        nodes = [("Gametophyte (n)", -90), ("Gametes (n)", 0), ("Zygote (2n)", 90), ("Spores (n)", 180)]
    big = {"haplontic": "Gametophyte (n)", "diplontic": "Sporophyte (2n)"}.get(p)
    pts = []
    for name, deg in nodes:
        a = math.radians(deg)
        pts.append((name, cx + R * math.cos(a), cy + R * 0.78 * math.sin(a)))
    edge = {"Gametes (n)": "syngamy", "Spores (n)": "mitosis", "Zygote (2n)": "meiosis" if p == "haplontic" else "mitosis",
            "Sporophyte (2n)": "meiosis", "Gametophyte (n)": "mitosis"}
    for i, (name, x, y) in enumerate(pts):
        nx, ny = pts[(i + 1) % len(pts)][1:]
        d = math.hypot(nx - x, ny - y)
        ux, uy = (nx - x) / d, (ny - y) / d
        hw0, hw1 = (67 if name == big else 56), (67 if pts[(i + 1) % len(pts)][0] == big else 56)  # leave each box at its own edge
        g.arrow(x + ux * hw0, y + uy * 20, nx - ux * hw1, ny - uy * 20, SOFT, 1.8)
        lab = edge[name]
        g.text((x + nx) / 2 + uy * 14, (y + ny) / 2 - ux * 14, lab, 9, RED if lab == "meiosis" else SOFT, weight=700)
    for name, x, y in pts:
        dom = name == big
        w = 126 if dom else 104
        g.add(f'<rect x="{x - w / 2:.1f}" y="{y - 16:.1f}" width="{w}" height="32" rx="8" fill="{"#D6EED8" if "(n)" in name else "#DCE8F7"}" '
              f'stroke="{RED if dom else INK}" stroke-width="{2.6 if dom else 1.3}"/>')
        g.text(x, y, name, 10.5 if dom else 10, INK, weight=800 if dom else 700)
    title = {"haplontic": "Haplontic", "diplontic": "Diplontic", "haplo-diplontic": "Haplo-diplontic"}[p]
    g.text(372, 70, title, 16, INK, anchor="start", weight=800)
    note = {"haplontic": ["gametophyte (n) dominant", "zygote = only 2n stage", "meiosis in the zygote"],
            "diplontic": ["sporophyte (2n) dominant", "gametophyte reduced", "(a few cells)"],
            "haplo-diplontic": ["both phases multicellular", "bryophytes: gametophyte", "pteridophytes: sporophyte"]}[p]
    for i, t in enumerate(note):
        g.text(372, 98 + i * 18, t, 10, SOFT, anchor="start", weight=700)
    ex = [e for e in ALT_EX[p] if not s.get("example") or e.lower() == str(s["example"]).lower()] or ALT_EX[p]
    g.text(372, 230, "e.g. " + ", ".join(ex[:3]), 10, GREEN, anchor="start", weight=700)


# ---------------- cell-cycle timeline ----------------
PHASES = ("G1", "S", "G2", "M")


def _cctime(g: Svg, s: dict):
    """Cell-cycle phases as one timeline, each bar as long as the card's own hours; interphase = G1 + S + G2, total by code."""
    _frame(g)
    ph = [(str(k), float(v)) for k, v in s.get("phases")]
    total = sum(v for _, v in ph)
    x0, wt, y = 30, 420, 130
    cols = {"G1": "#9CCFA0", "S": "#7FB3E0", "G2": "#F2C879", "M": "#E89A9A"}
    names = {"G1": "G₁ (growth)", "S": "S (DNA synthesis)", "G2": "G₂ (growth)", "M": "M (mitosis)"}
    x = x0
    hl = s.get("highlight")
    for k, v in ph:
        w = wt * v / total
        g.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="44" fill="{cols[k]}" stroke="{RED if hl == k else INK}" stroke-width="{2.6 if hl == k else 1.2}"/>')
        g.text(x + w / 2, y + 22, k.replace("1", "₁").replace("2", "₂"), 13, INK, weight=800)
        g.text(x + w / 2, y + 62, f"{v:g} h", 11, INK, weight=700)
        g.text(x + w / 2, y - 14, names[k] if w > 70 else "", 9, SOFT)
        x += w
    inter = sum(v for k, v in ph if k != "M")
    if any(k == "M" for k, _ in ph) and len(ph) > 1:
        g.line(x0, y + 84, x0 + wt * inter / total, y + 84, GREEN, 2)
        g.text(x0 + wt * inter / total / 2, y + 100, f"interphase {inter:g} h ({100 * inter / total:.0f} %)", 11, GREEN, weight=800)
    g.text(240, 60, f"one cell cycle = {total:g} h", 15, INK, weight=800)


# ---------------- hormone axes ----------------
AXES = {  # hypothalamus releasing hormone -> anterior pituitary hormone -> target gland -> its hormone (negative feedback)
    "thyroid": ("TRH", "TSH", "Thyroid", "T₃, T₄ (thyroxine)"),
    "adrenal": ("CRH", "ACTH", "Adrenal cortex", "glucocorticoids (cortisol)"),
    "gonad_male": ("GnRH", "LH, FSH", "Testis", "androgens (testosterone)"),
    "gonad_female": ("GnRH", "FSH, LH", "Ovary", "oestrogen, progesterone"),
    "growth": ("GHRH (somatostatin inhibits)", "GH", "Liver, bones, muscles", "body growth"),
}


def _haxis(g: Svg, s: dict):
    """Hypothalamus -> anterior pituitary -> target gland axis; the gland's hormone feeds back negatively on both (NCERT)."""
    _frame(g)
    rh, ph, gland, out = AXES[s.get("axis", "thyroid")]
    hl = str(s.get("highlight") or "")
    steps = [("Hypothalamus", rh), ("Anterior pituitary", ph), (gland, out)]
    ys = [50, 140, 230]
    for (name, hormone), y in zip(steps, ys):
        _box(g, 170, y, 170, 40, name, on=bool(hl) and hl.lower() in name.lower())
    for i in range(2):
        g.arrow(170, ys[i] + 22, 170, ys[i + 1] - 22, GREEN, 2.4)
        g.text(180, (ys[i] + ys[i + 1]) / 2, steps[i][1], 11, RED if hl and hl in steps[i][1] else GREEN, anchor="start", weight=800)
    g.arrow(170, ys[2] + 22, 170, 286, GREEN, 2.4)
    g.text(170, 300, out, 12, INK, weight=800)
    g.path(f"M260,300 C380,300 380,140 260,140", RED, 1.6)
    g.path(f"M260,300 C430,300 430,50 258,50", RED, 1.6)
    g.arrow(268, 140, 258, 140, RED, 1.6)
    g.arrow(266, 50, 256, 50, RED, 1.6)
    g.text(452, 170, "negative", 11, RED, weight=800)
    g.text(452, 186, "feedback (−)", 11, RED, weight=800)


NEW = {"floral": _floral, "inflor": _inflor, "aestiv": _aestiv, "placent": _placent, "phyllo": _phyllo, "venation": _venation,
       "pollitree": _pollitree, "altgen": _altgen, "cctime": _cctime, "haxis": _haxis}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
_validate = kit.validate


def _ex_type(table: dict, example) -> str | None:
    e = str(example or "").lower().strip()
    for k, v in table.items():
        if any(e and (e == x.lower() or e in x.lower().split(", ")) for x in (v if isinstance(v, list) else v.split(", "))):
            return k
    return None


def validate(spec) -> list:
    errs = _validate(spec)
    if not isinstance(spec, dict):
        return errs
    fam = spec.get("family")
    if fam == "floral":
        f = parse_formula(spec.get("formula"))
        if not f:
            errs.append("floral: the formula does not parse (K/C/P/A/G with counts; brackets = fused)")
        else:
            if "A" not in f and "G" not in f:
                errs.append("floral: a flower needs A or G")
            if "P" in f and ("K" in f or "C" in f):
                errs.append("floral: P (perianth) replaces K and C - not both")
            if "P" not in f and not ("K" in f and "C" in f):
                errs.append("floral: give K and C, or P")
            if spec.get("epipetalous") and not ("A" in f and ("C" in f or "P" in f)):
                errs.append("floral: epipetalous needs both C (or P) and A")
            if spec.get("sex") == "male" and "G" in f or spec.get("sex") == "female" and "A" in f:
                errs.append("floral: a unisexual flower has no " + ("G" if spec.get("sex") == "male" else "A"))
            if spec.get("sex") == "bisexual" and not ("A" in f and "G" in f):
                errs.append("floral: a bisexual flower has both A and G")
        if spec.get("placentation") not in (None,) + tuple(PLAC_EX):
            errs.append("floral placentation must be one of " + " | ".join(PLAC_EX))
        if spec.get("ovary") not in (None, "superior", "inferior", "half-inferior"):
            errs.append("floral ovary must be superior | inferior | half-inferior")
        if spec.get("symmetry") not in (None, "actinomorphic", "zygomorphic"):
            errs.append("floral symmetry must be actinomorphic | zygomorphic")
        if spec.get("sex") not in (None, "bisexual", "male", "female"):
            errs.append("floral sex must be bisexual | male | female")
    if fam == "inflor" and spec.get("type", "both") not in ("racemose", "cymose", "both"):
        errs.append("inflor type must be racemose | cymose | both")
    if fam == "aestiv":
        t = spec.get("type", "all")
        if t not in tuple(AEST_EX) + ("all",):
            errs.append("aestiv type must be valvate | twisted | imbricate | vexillary | all")
        elif spec.get("example") and _ex_type(AEST_EX, spec["example"]) not in (None, t) and t != "all":
            errs.append(f"aestiv: {spec['example']} is {_ex_type(AEST_EX, spec['example'])} (NCERT), not {t}")
    if fam == "placent":
        t = spec.get("type", "all")
        if t not in tuple(PLAC_EX) + ("all",):
            errs.append("placent type must be marginal | axile | parietal | free central | basal | all")
        elif spec.get("example") and _ex_type(PLAC_EX, spec["example"]) not in (None, t) and t != "all":
            errs.append(f"placent: {spec['example']} is {_ex_type(PLAC_EX, spec['example'])} (NCERT), not {t}")
    if fam == "phyllo":
        t = spec.get("type", "all")
        if t not in tuple(PHYL_EX) + ("all",):
            errs.append("phyllo type must be alternate | opposite | whorled | all")
        elif spec.get("example") and _ex_type(PHYL_EX, spec["example"]) not in (None, t) and t != "all":
            errs.append(f"phyllo: {spec['example']} is {_ex_type(PHYL_EX, spec['example'])} (NCERT), not {t}")
    if fam == "venation" and spec.get("type", "both") not in ("reticulate", "parallel", "both"):
        errs.append("venation type must be reticulate | parallel | both")
    if fam == "pollitree" and spec.get("highlight") and str(spec["highlight"]).lower() not in (
            "pollination", "autogamy", "geitonogamy", "xenogamy", "wind", "water", "insects", "birds"):
        errs.append("pollitree highlight must be one of its boxes")
    if fam == "altgen":
        p = spec.get("pattern")
        if p not in ALT_EX:
            errs.append("altgen pattern must be haplontic | diplontic | haplo-diplontic")
        elif spec.get("example") and _ex_type(ALT_EX, spec["example"]) not in (None, p):
            errs.append(f"altgen: {spec['example']} is {_ex_type(ALT_EX, spec['example'])} (NCERT), not {p}")
    if fam == "cctime":
        ph = spec.get("phases")
        try:
            ph = [(str(k), float(v)) for k, v in ph]
        except (TypeError, ValueError):
            ph = None
        if not ph or not (1 <= len(ph) <= 4):
            errs.append("cctime needs phases [[name, hours], ...] (1-4)")
        elif [k for k, _ in ph] != [p for p in PHASES if p in {k for k, _ in ph}] or any(k not in PHASES for k, _ in ph):
            errs.append("cctime phases are G1, S, G2, M in that order")
        elif any(v <= 0 for _, v in ph):
            errs.append("cctime: every phase needs positive hours")
    if fam == "haxis" and spec.get("axis") not in AXES:
        errs.append("haxis axis must be " + " | ".join(AXES))
    return errs


kit.validate = validate


def _norm(t: str) -> str:
    return re.sub(r"\s+", "", str(t or "")).replace("G̲", "G").replace("Ḡ", "G").replace("G̅", "G")


def floral_unproved(card: dict, spec: dict) -> list:
    """Root (20 Dec): the floral figure is drawn from the CARD's own formula - every whorl token must be on the card, and an ovary
    position / symmetry the card states must agree."""
    from .texfix import tex_to_unicode
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example", "shortcut", "insight", "trap"))
    text += " " + tex_to_unicode(str(card.get("formula") or ""))
    text = text.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉₍₎₊", "0123456789()+"))  # NCERT writes K₍₅₎ A₅ G₍₂₎: the same formula as K(5) A5 G(2)
    nt, low = _norm(text), text.lower()
    f = str(spec.get("formula") or "")
    out = [f"floral: {tok.strip()!r} is not the card's formula" for w, b in WHORL.findall(f.replace(" ", ""))
           for tok in [w + b.rstrip("+")] if _norm(tok) not in nt]
    ov = spec.get("ovary")
    if ov == "superior" and "inferior" in low and "superior" not in low or ov == "inferior" and "superior" in low and "inferior" not in low:
        out.append(f"floral: ovary {ov} disagrees with the card")
    if spec.get("symmetry") == "actinomorphic" and "zygomorphic" in low and "actinomorphic" not in low:
        out.append("floral: symmetry disagrees with the card")
    return out


def cctime_unproved(card: dict, spec: dict) -> list:
    """Root (20 Dec): each phase's hours are the card's own numbers (the shared gate reads only the spec's strings)."""
    from .figgate import _known, card_numbers
    have = card_numbers(card)
    out = []
    for k, v in spec.get("phases") or []:
        try:
            ok = _known(float(v), have)
        except (TypeError, ValueError):
            ok = False
        if not ok:
            out.append(f"cctime: {k} = {v} h is not on the card")
    return out
