"""Root (20 Dec): $0 code-drawn kit families for the two face-heavy gaps - Chemistry comparisons and Ecosystem.
  ctable    - a comparison table drawn as a figure (header band, row bands, the column's max / min marked), values from the card
  epyramid  - an ecological pyramid of number / biomass / energy from the card's own values; upright or inverted by the DATA
  biocycle  - the carbon or phosphorus cycle as NCERT draws it (fixed, checked reservoirs and processes; one process highlighted)
validate() refuses a spec that would draw something wrong (an honest card face is better than a wrong diagram)."""
import math

from . import kit
from .kit import INK, SOFT, Svg

GREEN, BLUE, AMBER, RED, PALE = "#1E7D4F", "#1F5FAD", "#B0610C", "#C0392B", "#EEF2F7"


def _num(x):
    try:
        return float(str(x).replace(",", "").split()[0])
    except (ValueError, IndexError):
        return None


def _ctable(g: Svg, s: dict):
    """Comparison table as a figure: up to 4 value columns x 6 rows; "mark" max|min outlines that cell in each numeric column."""
    g.add('<rect x="0" y="0" width="480" height="320" fill="none"/>')  # the whole canvas is the frame (no crop)
    cols = [str(c) for c in (s.get("columns") or [])][:5]
    rows = [[str(v) for v in r][:len(cols)] for r in (s.get("rows") or [])][:6]
    title = str(s.get("title") or "")
    x0, y0, wt = 20, 52 if title else 24, 440
    cw = wt / max(1, len(cols))
    rh = min(40, (300 - y0) / max(1, len(rows) + 1))
    if title:
        g.text(240, 30, title[:60], 16, INK, weight=700)
    g.add(f'<rect x="{x0}" y="{y0}" width="{wt}" height="{rh}" fill="{BLUE}" rx="6"/>')
    for j, c in enumerate(cols):
        g.text(x0 + cw * (j + .5), y0 + rh * .65, c[:18], 13, "#FFFFFF", weight=700)
    best = {}
    mark = s.get("mark")
    if mark in ("max", "min"):
        for j in range(1, len(cols)):
            vals = [(_num(r[j]), i) for i, r in enumerate(rows) if j < len(r) and _num(r[j]) is not None]
            if len(vals) >= 2:
                best[j] = (max if mark == "max" else min)(vals)[1]
    for i, r in enumerate(rows):
        y = y0 + rh * (i + 1)
        g.add(f'<rect x="{x0}" y="{y}" width="{wt}" height="{rh}" fill="{PALE if i % 2 == 0 else "#FFFFFF"}" stroke="#D5DCE5" stroke-width="1"/>')
        for j, v in enumerate(r):
            hit = best.get(j) == i
            if hit:
                g.add(f'<rect x="{x0 + cw * j + 3}" y="{y + 3}" width="{cw - 6}" height="{rh - 6}" fill="none" stroke="{AMBER}" stroke-width="2.4" rx="5"/>')
            g.text(x0 + cw * (j + .5), y + rh * .65, v[:20], 13, AMBER if hit else INK, weight=700 if (j == 0 or hit) else 500)
    if best:
        g.text(240, min(312, y0 + rh * (len(rows) + 1) + 18), f"outlined: the {'highest' if mark == 'max' else 'lowest'} value in each column", 11, SOFT)


def _epyramid(g: Svg, s: dict):
    """Pyramid of number / biomass / energy from the card's values, bottom (producers) first. Bar width follows the value (log
    scale when values span > 30x), so the shape is upright or inverted by the data itself; the unit is printed on every bar."""
    g.add('<rect x="0" y="0" width="480" height="320" fill="none"/>')  # the whole canvas is the frame (no crop)
    kind = s.get("kind", "energy")
    lv = [str(x) for x in s.get("levels") or []][:5]
    vals = [_num(v) for v in (s.get("values") or [])][:len(lv)]
    unit = str(s.get("unit") or {"energy": "kJ m⁻² yr⁻¹", "biomass": "g m⁻²", "number": "individuals"}.get(kind, ""))
    span = max(vals) / max(1e-9, min(vals))
    f = (lambda v: math.log10(v) + 1) if span > 30 else (lambda v: v)
    mx = max(f(v) for v in vals)
    n = len(lv)
    bh = min(48, 250 / n)
    top = 44 + (250 - bh * n) / 2  # the pyramid sits in the middle of the frame
    g.text(240, 26, f"Pyramid of {kind}" + (" (inverted)" if vals[-1] > vals[0] else ""), 16, INK, weight=700)
    for k, (name, v) in enumerate(zip(lv, vals)):
        w = 170 + 250 * f(v) / mx  # 170..420 px: the smallest bar still holds its label
        y = top + (n - 1 - k) * bh
        g.add(f'<rect x="{240 - w / 2}" y="{y}" width="{w}" height="{bh - 4}" fill="{GREEN}" fill-opacity="{0.85 - k * 0.13:.2f}" stroke="{INK}" stroke-width="1.2" rx="3"/>')
        g.text(240, y + bh * .42, name[:26], 12, "#FFFFFF" if k < 2 else INK, weight=700)
        g.text(240, y + bh * .78, f"{v:,.0f} {unit}" if v >= 100 and v == int(v) else f"{v:g} {unit}", 11, "#FFFFFF" if k < 2 else INK)


CYCLES = {  # NCERT Class 12 Ch 12 (Ecosystem), Figs 12.x: reservoirs and the processes between them
    "carbon": {"nodes": {"ocean": ("Oceans (dissolved CO₂)", 72, 56), "atm": ("CO₂ in atmosphere", 240, 56), "fossil": ("Fossil fuels", 408, 56),
                         "plants": ("Producers (plants)", 72, 236), "animals": ("Consumers", 240, 236), "decomp": ("Decomposers", 408, 236)},
               "edges": [("atm", "plants", "photosynthesis"), ("plants", "atm", "respiration"), ("plants", "animals", "feeding"),
                         ("animals", "atm", "respiration"), ("animals", "decomp", "death, excretion"), ("decomp", "atm", "decomposition"),
                         ("decomp", "fossil", "fossilisation"), ("fossil", "atm", "combustion"), ("atm", "ocean", "dissolves"), ("ocean", "atm", "releases")],
               "note": "carbon cycle: a gaseous cycle - the atmosphere is the main reservoir", "box": 124},
    "phosphorus": {"nodes": {"rocks": ("Rocks (phosphates)", 90, 60), "soil": ("Soil phosphate", 240, 150), "plants": ("Producers (plants)", 390, 60),
                             "animals": ("Consumers", 390, 240), "decomp": ("Decomposers", 240, 280), "sed": ("Sediments", 90, 240)},
                   "edges": [("rocks", "soil", "weathering"), ("soil", "plants", "uptake by roots"), ("plants", "animals", "feeding"),
                             ("animals", "decomp", "death, wastes"), ("decomp", "soil", "decomposition"), ("soil", "sed", "run-off"), ("sed", "rocks", "uplift")],
                   "note": "phosphorus cycle: sedimentary - no gaseous phase; rocks are the reservoir"},
}


def _biocycle(g: Svg, s: dict):
    """Carbon or phosphorus cycle (NCERT): fixed reservoirs + processes; "highlight" names one process to draw in red."""
    g.add('<rect x="0" y="0" width="480" height="320" fill="none"/>')  # the whole canvas is the frame (no crop)
    c = CYCLES[s.get("cycle", "carbon")]
    hl = str(s.get("highlight") or "").lower()
    nodes = c["nodes"]
    labels, hw = [], c.get("box", 144) / 2
    for a, b, lab in c["edges"]:
        (_, x1, y1), (_, x2, y2) = nodes[a], nodes[b]
        back = any(e[0] == b and e[1] == a for e in c["edges"])
        off = 10 if back else 0
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d * off, dx / d * off
        t = min((hw + 4) / abs(dx) if dx else 9e9, 21 / abs(dy) if dy else 9e9)  # leave each box at its edge (+4 px), so heads show
        sx, sy, ex, ey = x1 + dx * t + nx, y1 + dy * t + ny, x2 - dx * t + nx, y2 - dy * t + ny
        on = hl and hl in lab
        g.arrow(sx, sy, ex, ey, RED if on else SOFT, sw=3.0 if on else 1.8)
        lx, ly = (sx + ex) / 2 + nx * 1.6, (sy + ey) / 2 + ny * 1.6
        if abs(dy) < abs(dx) * 0.3:  # a short side-by-side arrow: its name sits above / below the line, never on a box
            ly = (sy + ey) / 2 + (-14 if ny <= 0 else 16)
        labels.append((lx, ly, lab, on))
    for name, x, y in nodes.values():
        g.add(f'<rect x="{x - hw}" y="{y - 17}" width="{2 * hw}" height="34" rx="9" fill="{PALE}" stroke="{GREEN}" stroke-width="1.6"/>')
        g.text(x, y + 5, name, 10 if hw < 70 else 11, INK, weight=700)
    for lx, ly, lab, on in labels:  # process names on a white chip, drawn last, so no arrow or box runs through them
        w = 6.2 * len(lab) + 10
        g.add(f'<rect x="{lx - w / 2}" y="{ly - 10}" width="{w}" height="15" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>')
        g.text(lx, ly + 1, lab, 10, RED if on else SOFT, weight=700 if on else 600)
    g.text(240, 314, c["note"], 11, GREEN, weight=700)


NEW = {"ctable": _ctable, "epyramid": _epyramid, "biocycle": _biocycle}
kit.DRAW.update(NEW)
kit.FAMILIES = tuple(dict.fromkeys(kit.FAMILIES + tuple(NEW)))
_validate = kit.validate


def validate(spec) -> list:
    errs = _validate(spec)
    if not isinstance(spec, dict):
        return errs
    fam = spec.get("family")
    if fam == "ctable":
        cols, rows = spec.get("columns") or [], spec.get("rows") or []
        if not (2 <= len(cols) <= 5 and 2 <= len(rows) <= 6):
            errs.append("ctable needs 2-5 columns and 2-6 rows")
        elif any(not isinstance(r, list) or len(r) != len(cols) or any(str(v).strip().lower() in ("", "?", "none", "n/a", "na", "-", "—", "–") for v in r) for r in rows):  # N/A = no value
            errs.append("ctable: every row needs one non-empty value per column")
    if fam == "epyramid":
        lv, vals = spec.get("levels") or [], [_num(v) for v in spec.get("values") or []]
        if spec.get("kind") not in ("number", "biomass", "energy"):
            errs.append("epyramid kind must be number | biomass | energy")
        elif not (2 <= len(lv) <= 5) or len(vals) != len(lv) or any(v is None or v <= 0 for v in vals):
            errs.append("epyramid needs 2-5 levels with one positive value each")
        elif spec["kind"] == "energy" and any(b >= a for a, b in zip(vals, vals[1:])):
            errs.append("a pyramid of energy is always upright: energy must fall at every level")
    if fam == "biocycle":
        c = spec.get("cycle")
        if c not in CYCLES:
            errs.append("biocycle cycle must be carbon | phosphorus")
        elif spec.get("highlight") and not any(str(spec["highlight"]).lower() in e[2] for e in CYCLES[c]["edges"]):
            errs.append(f"biocycle: {spec['highlight']!r} is not a process of the {c} cycle")
    return errs


kit.validate = validate


# ---------- root (20 Dec): a ctable value not stated on the card must be PROVED by code ----------
import re as _re  # noqa: E402

_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789" + "0123456789" + "+-")
_FORMULA = _re.compile(r"(?<![A-Za-z0-9])(?:\(?[A-Z][a-z]?[0-9₀-₉]*\)?[0-9₀-₉]*)+(?:[·.][0-9]*(?:[A-Z][a-z]?[0-9₀-₉]*)+)?(?![a-z])")
_NUM = _re.compile(r"(?<![A-Za-z])-?\d+(?:[.,]\d+)*(?:\.\d+)?")


def _numbers(text: str) -> list:
    out = []
    for m in _NUM.findall(text):
        try:
            out.append(float(m.replace(",", "")))
        except ValueError:
            pass
    return out


def _card_text(c: dict) -> str:
    return " ".join(str(c.get(k) or "") for k in ("title", "gist", "core", "example", "shortcut", "insight", "trap", "formula", "worked"))


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= max(1e-9, 0.005 * max(abs(a), abs(b)))


def proved(v: float, nums: list) -> bool:
    """v is on the card, or one + - x / of two numbers the card states (no outside constant, no model step)."""
    if any(_close(v, n) for n in nums):
        return True
    ns = list(dict.fromkeys(nums))[:40]
    for i, a in enumerate(ns):
        for b in ns[i:]:
            for r in (a + b, a - b, b - a, a * b) + ((a / b,) if b else ()) + ((b / a,) if a else ()):
                if _close(v, r):
                    return True
    return False


def _atoms(f: str) -> tuple:
    """Element counts and charge of one species, e.g. 'Fe2(SO4)3', 'Cu(NH3)4^2+', 'e-'. Raises ValueError if unparseable."""
    f = f.translate(_SUB).replace(" ", "")
    m = _re.fullmatch(r"(\d*)(.*?)(?:\^?(\d*)([+-]))?", f)
    coef, body, qn, qs = int(m.group(1) or 1), m.group(2), m.group(3), m.group(4)
    q = (int(qn) if qn else 1) * (1 if qs == "+" else -1) if qs else 0
    if body == "e":
        return coef, {}, q * coef
    counts: dict = {}

    def parse(s: str, mult: int):
        i = 0
        while i < len(s):
            if s[i] == "(":
                depth, j = 1, i + 1
                while depth:
                    depth += {"(": 1, ")": -1}.get(s[j], 0)
                    j += 1
                k = j
                while k < len(s) and s[k].isdigit():
                    k += 1
                parse(s[i + 1:j - 1], mult * int(s[j:k] or 1))
                i = k
            elif s[i] in "·.*":
                k = i + 1
                while k < len(s) and s[k].isdigit():
                    k += 1
                parse(s[k:], mult * int(s[i + 1:k] or 1))
                return
            else:
                m2 = _re.match(r"([A-Z][a-z]?)(\d*)", s[i:])
                if not m2:
                    raise ValueError(s)
                counts[m2.group(1)] = counts.get(m2.group(1), 0) + mult * int(m2.group(2) or 1)
                i += len(m2.group(0))
    parse(body, 1)
    if not counts:
        raise ValueError(f)
    return coef, counts, q * coef


def balanced(eq: str) -> bool:
    """Atom and charge balance of 'A + B -> C + D' (arrows → ⟶ = ⇌ ->). False when either side cannot be parsed."""
    parts = _re.split(r"\s*(?:→|⟶|⇌|->|=)\s*", _re.sub(r"\(\s*(?:s|l|g|aq)\s*\)", "", eq))
    if len(parts) != 2:
        return False
    tot = []
    try:
        for side in parts:
            atoms, charge = {}, 0
            for term in _re.split(r"\s\+\s|\s\+(?=\d*[A-Z(e])", side.strip()):
                term = term.strip()
                if not term:
                    continue
                k, cnt, q = _atoms(term)
                for el, n in cnt.items():
                    atoms[el] = atoms.get(el, 0) + k * n
                charge += q
            tot.append((atoms, charge))
    except (ValueError, AttributeError, IndexError):
        return False
    return tot[0] == tot[1]


def ctable_unproved(c: dict, spec: dict) -> list:
    """Problems for figgate.number_problems: an equation cell that does not balance, or a number neither on the card nor
    recomputable from the card's own numbers."""
    nums = _numbers(_card_text(c).translate(_SUB))
    out = []
    for row in spec.get("rows") or []:
        for cell in row:
            s = str(cell)
            if _re.search(r"→|⟶|⇌|->", s):
                if not balanced(s):
                    out.append(f"ctable equation does not balance (atoms/charge): {s[:60]}")
                continue
            for v in _numbers(_FORMULA.sub(" ", s)):
                if not proved(v, nums):
                    out.append(f"ctable value {v:g} ({s[:30]}) is not on the card and not recomputable from its numbers")
    return out
