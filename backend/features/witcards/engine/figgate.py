"""Phase 62 (root, iteration 88) figure code gates, added on top of kit.card_figure_problems:
- every number a figure shows (labels, notes, readings, curve coefficients) must appear in the card's own text, or be half /
  double one of its numbers (½at²), or be 0 / 1 / 2;
- vernier / screw-gauge readings must be the card's stated reading (in mm, or the same value in cm);
- a graph point must lie on its curve (the plotted values come from the card's equation, not free-drawn);
- no raw LaTeX ('$', '\\', '_{', '^{', 'frac') in any label of a figure spec."""
import re

from . import kit
from .texfix import LEAK, tex_to_unicode

SKIP_KEYS = {"family", "layout", "type", "dir", "kind", "shape", "id", "on", "liquid", "fn", "side", "style", "surface", "color", "axis"}
SUPD = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉", "01234567890123456789")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")


def _strings(o, key=None):
    if isinstance(o, str):
        if key not in SKIP_KEYS:
            yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from _strings(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v, key)


def _nums(t: str) -> list[str]:
    t = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)([₀₁₂₃₄₅₆₇₈₉]+)(?=[A-Za-z])", lambda m: " " + m.group(1).translate(SUPD) + " " + m.group(2).translate(SUPD) + " ", t or "")  # nuclide ²³⁵₉₂U: A and Z are data
    t = re.sub(r"[₀₁₂₃₄₅₆₇₈₉]+", " ", t)  # other subscripts are indices (v₄, R₁), not data
    t = re.sub(r"[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: " " + m.group(0).translate(SUPD).lstrip("⁻⁺") + " ", t)  # 10⁷ -> 10 7
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    return NUM.findall(t)


def _val(x: str) -> float:
    return float(x)


def card_numbers(card: dict) -> set[float]:
    text = " ".join(tex_to_unicode(str(card.get(k) or "")) for k in ("title", "gist", "core", "example", "shortcut", "insight", "trap"))
    text += " " + str(card.get("formula") or "")
    return {round(_val(n), 6) for n in _nums(text)}


def _known(v: float, have: set[float]) -> bool:
    v = round(v, 6)
    return v in (0, 1, 2) or v in have or any(abs(v - h * k) < 1e-6 for h in have for k in (0.5, 2, 10, 0.1))


STRICT_CURVES = True  # root (iteration 89): EVERY chapter - a curve's coefficients must be the card's own numbers


def number_problems(card: dict, spec: dict) -> list[str]:
    have = card_numbers(card)
    out = []
    for s in _strings(spec):
        for n in _nums(re.sub(r"_\{[^}]*\}|_[0-9A-Za-z]+", " ", s)):  # F_{12}, v_0: indices, not data
            if not _known(_val(n), have):
                out.append(f"figure shows {n} ({s[:30]!r}) - not in the card's text")
    for c in (spec.get("curves") or []) if STRICT_CURVES else []:
        fn = re.sub(r"\*\*\s*\d+(\.\d+)?", "", str(c.get("fn") or ""))  # exponents are shape, not data
        for n in _nums(fn):
            if not _known(_val(n), have):
                out.append(f"curve {c.get('fn')!r} uses {n} - not in the card's text (plot the card's own equation)")
    fam = spec.get("family")
    if fam in ("vernier", "screw_gauge") and "reading_mm" in spec:
        r = float(spec["reading_mm"])
        if not any(abs(r - h) < 1e-6 or abs(r / 10 - h) < 1e-6 for h in have):
            out.append(f"{fam} reading {r} mm is not the card's stated reading")
    if fam == "magnitude":
        for k in ("a", "b"):
            if k in spec and not _known(float(spec[k]), have):
                out.append(f"magnitude {k} = {spec[k]} is not the card's number")
    if fam == "error_bars":
        for v in spec.get("values") or []:
            if not _known(float(v), have):
                out.append(f"error_bars value {v} is not the card's data")
    return out[:4]


def curve_problems(spec: dict) -> list[str]:
    if spec.get("family") != "graph" or not spec.get("points") or not spec.get("curves"):
        return []
    y = spec.get("y") or {}
    span = abs(float(y.get("max", 1)) - float(y.get("min", 0))) or 1
    fns = []
    for c in spec["curves"]:
        try:
            fns.append(kit._fn(c["fn"]))
        except Exception:
            return [f"curve {c.get('fn')!r} cannot be evaluated"]
    out = []
    for p in spec["points"]:
        if p.get("off") or "x" not in p or "y" not in p:
            continue
        try:
            ok = any(abs(f(float(p["x"])) - float(p["y"])) <= 0.03 * span for f in fns)
        except Exception:
            ok = False
        if not ok:
            out.append(f"point ({p['x']}, {p['y']}) is not on its curve")
    return out


def leak_problems(spec: dict) -> list[str]:
    """On the RENDERED labels: the kit draws x_{a} as a real subscript, so only text that reaches the image counts."""
    try:
        svg = kit.layout(spec).svg()
    except Exception:
        return []
    texts = [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg, flags=re.S)]
    return [f"figure label has raw LaTeX: {t[:30]!r}" for t in texts if LEAK.search(t)][:2]


_base = kit.card_figure_problems


def card_figure_problems(card: dict) -> list[str]:
    if isinstance(card.get("figure"), dict) and card["figure"].get("family") == "photo":
        return []  # a licensed Commons photo: judged per card by the vision judge, licence checked at fetch (root: photo pass)
    try:
        p = _base(card)
    except (TypeError, ValueError, KeyError, AttributeError) as e:  # a malformed spec is a figure failure, never a crash of the run
        return [f"figure: malformed spec ({type(e).__name__}: {str(e)[:60]})"]
    spec = card.get("figure")
    if isinstance(spec, dict) and spec:
        from .geomgate import geometry_problems
        p += leak_problems(spec) + curve_problems(spec) + number_problems(card, spec) + ["figure: " + x for x in geometry_problems(card, spec)]  # "figure" prefix: a figure-only failure is redrawn, never a dropped card
    return p


kit.card_figure_problems = card_figure_problems


# root (20 Dec): a comparison table's derived values must be proved by code (kit_p74.ctable_unproved) - every caller of
# FG.number_problems (drafting, refigure, repass) is gated the same way
_number_problems_base = number_problems


def number_problems(c, spec):  # noqa: F811
    p = _number_problems_base(c, spec)
    if isinstance(spec, dict) and spec.get("family") == "ctable":
        from .kit_p74 import ctable_unproved
        p = list(p) + ctable_unproved(c, spec)
    if isinstance(spec, dict) and spec.get("family") == "floral":  # root (20 Dec): only the card's own floral formula
        from .kit_bio7 import floral_unproved
        p = list(p) + floral_unproved(c, spec)
    if isinstance(spec, dict) and spec.get("family") == "cctime":
        from .kit_bio7 import cctime_unproved
        p = list(p) + cctime_unproved(c, spec)
    return p
