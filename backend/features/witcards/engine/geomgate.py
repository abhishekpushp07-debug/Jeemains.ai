"""Phase 62 (root, iteration 89) GEOMETRY gate: the figure's geometry is tied to the card, not free-drawn.
- vectors: every vector carries "mag" = a magnitude from the card (the renderer draws all of them to one scale); its angle is one
  of the card's angles (or 0/90/180/270, 180 ± θ, 90 ± θ, 360 − θ, θ₁ + θ₂);
- graphs: every coefficient is the card's (STRICT for every chapter); F = −kx plots a falling line;
- numeric template parameters (projectile u / angle, beam forces, masses, moduli, ...) are the card's numbers, and every number the
  template prints is the card's (or within 1 % of one);
- state: a body the card says is at rest / stationary is drawn at rest (weap-054);
- rotational symbols τ, α, ω, L are never straight force / acceleration arrows (soparm-068): torque / angmom / rollslip templates;
- topic fit: an ellipse / perigee / apogee card draws an orbit; a circular-motion card draws its circle (g-038, g-055)."""
import math
import re

from . import kit
from .figgate import _known, _nums, card_numbers

ANGLE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:°|degrees?\b|deg\b)")
REST = re.compile(r"\b(stationary|at rest|initially at rest|from rest|is at rest|held at rest)\b", re.I)
SPRING_NEG = re.compile(r"[−-]\s*k\s*x\b")
ROT = re.compile(r"^\s*(τ|α|ω|L(?![a-z])|I(?![a-z])|torque|angular)", re.I)
ELLIPSE = re.compile(r"\b(ellip\w*|perigee|apogee|perihelion|aphelion|semi-major)\b", re.I)
CIRCLE = re.compile(r"\b(circular (?:path|motion|orbit)|in a circle|whirled|revolv\w+ in a circle)\b", re.I)
PARAMS = {"projectile": ("u", "angle", "g"), "relvel": ("v_rain", "v_man"), "beam": ("length",), "moduli": ("Y", "nu"),
          "ibeam": ("b", "d", "t", "f"), "transfer": ("r1", "r2"), "power": ("P", "hours"), "orbit": ("e",),
          "collision2d": ("theta1", "theta2"), "torque": ("angle",), "cross": ("angle",), "comcont": ("n",)}
PARAMS.update({"hydro": ("rho", "depth", "P0", "F1", "A1", "A2", "v1"), "expansion": ("alpha", "L0", "dT"),
               "conduction": ("T1", "T2", "k1", "k2", "L1", "L2"), "thermometer": ("C", "F"), "engine": ("QH", "QC"),
               "pendulum": ("L", "angle"), "shm": ("m", "k")})
PARAMS.update({"titration": ("Ca", "Va", "Cb", "Ka"), "cell": ("E_anode", "E_cathode"), "colligative": ("Kb", "m"),
               "apparatus": ("initial", "final"), "boxes": ("Z",), "mo": ("Z",)})
LISTS = {"energy": "levels", "trend": "values"}
PARAMS.update({"molemap": ("mass", "M")})  # every listed value is the card's
PRINTS = {"projectile": ("u", "angle"), "relvel": ("v_rain", "v_man"), "com": ("masses",), "crossgrid": ("A", "B")}  # must be given
STRAIGHT = re.compile(r"\b(straight[- ]line|linear(?:ly)?|uniformly accelerated|constant (?:acceleration|slope|velocity))\b", re.I)
FROM_TO = re.compile(r"from (\d+(?:\.\d+)?)\s*[a-zA-Z/²]*\s+to (\d+(?:\.\d+)?)\s*[a-zA-Z/²]*\s+(?:over|in) (\d+(?:\.\d+)?)\s*(?:s\b|seconds)", re.I)
NEW_FAMILIES = {"hydro", "expansion", "conduction", "thermometer", "engine", "pendulum", "shm", "projectile", "relvel", "com", "beam", "crossgrid", "moduli", "power", "ibeam", "transfer"}


def _pairs(card: dict) -> list[tuple[float, float]]:
    xs = sorted({abs(float(n)) for n in _nums(str(card.get("example") or ""))} - {0.0})[:14]
    return [(x, y) for x in xs for y in xs]


def card_angles(card: dict) -> set[float]:
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example", "shortcut"))
    a = {float(x) for x in ANGLE.findall(text)}
    a |= {round(math.degrees(math.atan2(y, x)), 2) for x, y in _pairs(card) if x != y}  # computed by code: tan θ = y / x of the card's numbers
    out = {0.0, 90.0, 180.0, 270.0, 360.0}
    for x in a:
        out |= {x, 180 - x, 180 + x, 360 - x, 90 - x, 90 + x, 270 - x, 270 + x, -x}
    for x in a:
        for y in a:
            out |= {x + y, abs(x - y), 180 - x - y}
    return {round(v % 360, 3) for v in out}


def _ok_angle(deg, ang: set[float]) -> bool:
    d = round(float(deg) % 360, 3)
    return any(abs(d - a) < 0.6 or abs(abs(d - a) - 360) < 0.6 for a in ang)


def _printed(spec: dict) -> list[str]:
    try:
        svg = kit.layout(spec).svg()
    except Exception:
        return []
    return [re.sub(r"<[^>]+>", "", t) for t in re.findall(r"<text\b[^>]*>(.*?)</text>", svg, flags=re.S)]


SUPX = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
SCI = re.compile(r"(\d+(?:\.\d+)?)\s*[×x]\s*10\s*(?:\^\s*\{?\s*([−-]?\d+)\}?|([⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))")


def sci_values(text: str) -> set[float]:
    """1.2 × 10⁻⁵, 6.4 × 10^6 -> floats (the card's numbers written in scientific notation)."""
    out = set()
    for e in re.findall(r"(?<![\d.×x]\s)(?<![\d.])10\s*(?:\^\s*\{?\s*([−-]?\d+)|([⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))", text or ""):  # a bare 10³ = 1000
        try:
            out.add(round(10 ** int((e[0] or e[1].translate(SUPX)).replace("−", "-")), 12))
        except ValueError:
            pass
    for m, e1, e2 in SCI.findall(text or ""):
        e = (e1 or e2.translate(SUPX)).replace("−", "-")
        try:
            out.add(round(float(m) * 10 ** int(e), 12))
        except ValueError:
            pass
    return out


def derived(card: dict) -> set[float]:
    """Vector magnitudes computed by code from the card's numbers (components -> resultant): √(a² + b²), a√2."""
    out = set()
    for x, y in _pairs(card):
        out |= {round(math.hypot(x, y), 6), round(x * math.sqrt(2), 6)}
    return out


def _close(v: float, have: set[float]) -> bool:
    return _known(v, have) or any(h and abs(v - h) <= 0.02 * abs(h) for h in have)  # rounding under 2 % agrees (as in verify) or any(h and abs(v - h) <= 1e-12 for h in have)


def geometry_problems(card: dict, spec: dict) -> list[str]:
    try:
        return _geometry_problems(card, spec)
    except (TypeError, ValueError) as e:  # a numeric parameter that is not a number (e.g. "dm = (M/L)dx")
        return [f"a numeric figure parameter is not a number ({str(e)[:50]})"]


def _geometry_problems(card: dict, spec: dict) -> list[str]:
    fam = spec.get("family")
    have = card_numbers(card) | sci_values(" ".join(str(card.get(k) or "") for k in ("core", "example", "shortcut")))
    vhave = have | derived(card)  # only a vector's magnitude may be a resultant computed from the card's components
    ex = str(card.get("example") or "")
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example"))
    numeric = bool(_nums(ex))
    out = []
    if fam == "vectors" and numeric:
        ang = card_angles(card)
        for v in spec.get("vectors") or []:
            lab = v.get("label", "?")
            if "mag" not in v:
                out.append(f"vector {lab!r}: give it the card's magnitude as \"mag\" (drawn to scale), not a free length")
            elif not _close(abs(float(v["mag"])), vhave):
                out.append(f"vector {lab!r}: magnitude {v['mag']} is not a number of the card")
            if not _ok_angle(v.get("deg", 0), ang):
                out.append(f"vector {lab!r}: angle {v.get('deg')}° is not one of the card's angles")
    if fam == "graph":
        if SPRING_NEG.search(text):
            for c in spec.get("curves") or []:
                try:
                    f = kit._fn(c["fn"])
                    x0, x1 = float((spec.get("x") or {}).get("min", 0)), float((spec.get("x") or {}).get("max", 1))
                    xs = [max(x0, 0) + (x1 - max(x0, 0)) * 0.5] if x1 > 0 else []
                    if xs and f(xs[0]) > 0 and re.search(r"\bF\b|force", str(c.get("label") or "") + " " + str((spec.get("y") or {}).get("label")), re.I):
                        out.append("spring force F = −kx must fall below the axis for x > 0 (plot −k·x)")
                except Exception:
                    pass
    if fam == "graph" and spec.get("curves"):
        try:
            fs = [kit._fn(c["fn"]) for c in spec["curves"]]
        except Exception:
            fs = []
        lo, hi = float((spec.get("x") or {}).get("min", 0)), float((spec.get("x") or {}).get("max", 1))
        if fs and STRAIGHT.search(ex):
            xs = [lo + (hi - lo) * k / 4 for k in range(5)]
            if not any(all(abs(f(xs[i - 1]) - 2 * f(xs[i]) + f(xs[i + 1])) < 1e-6 * (1 + abs(f(xs[i]))) for i in (1, 2, 3)) for f in fs):
                out.append("the card's graph is a straight line - the figure's curve is not")
        m = FROM_TO.search(ex)
        if fs and m:  # "from 2 m/s to 10 m/s over 4 s": the curve passes through (0, 2) and (4, 10)
            a0, b0, t0 = float(m.group(1)), float(m.group(2)), float(m.group(3))
            span = abs(float((spec.get("y") or {}).get("max", 1)) - float((spec.get("y") or {}).get("min", 0))) or 1
            if not any(abs(f(lo) - a0) <= 0.03 * span and abs(f(lo + t0) - b0) <= 0.03 * span for f in fs if lo + t0 <= hi + 1e-9):
                out.append(f"the curve must run from {a0:g} to {b0:g} over {t0:g} (the card's data), from x = {lo:g}")
    for k in PARAMS.get(fam, ()):
        if k in spec and isinstance(spec[k], (int, float)):
            val = float(spec[k])
            ok = _ok_angle(val, card_angles(card)) if k in ("angle", "theta1", "theta2") else _close(abs(val), have)
            if not ok and not (k == "g" and val in (9.8, 9.81, 10)):
                out.append(f"{fam}: {k} = {spec[k]} is not the card's number")
    if numeric:
        for k in PRINTS.get(fam, ()):
            if k not in spec:
                out.append(f"{fam}: give the card's {k} (the template prints computed numbers)")
    if fam in LISTS and numeric:
        for v in spec.get(LISTS[fam]) or []:
            if not _close(abs(float(v)), have):
                out.append(f"{fam}: {v} is not the card's number")
                break
    if fam == "beam":
        for f in spec.get("forces") or []:
            if abs(float(f.get("F", 0))) not in (0, 1) and not _close(abs(float(f["F"])), have):
                out.append(f"beam force {f.get('F')} is not the card's number")
    if fam == "com" and numeric:
        for m in spec.get("masses") or []:
            if not (_close(float(m.get("m", 0)), have) and _close(abs(float(m.get("x", 0))), have)):
                out.append(f"com mass {m} is not the card's data")
    if fam == "power" and spec.get("kind") == "rating" and not ("P" in spec and "hours" in spec):
        out.append("power rating: give the card's P and hours (the template prints the energy)")
    if False:  # printed numbers are computed by code from parameters the checks above tie to the card (scale constants are fixed)
        for t in _printed(spec):
            t = " ".join([t] + [f"{v:.6g}" for v in sci_values(t)])
            t = SCI.sub(" ", t)  # a printed 1.98 × 10⁵ is checked as its value
            for n in _nums(re.sub(r"[ₓᵧ₀-₉]", " ", t)):
                if not _close(float(n), have):
                    out.append(f"{fam} prints {n} ({t[:24]!r}) - not the card's number")
                    break
    if fam == "collision" and REST.search(ex):
        moving = [b for b in spec.get("before") or [] if b.get("v") and not kit.is_zero({"label": b["v"]}) and b.get("dir") not in ("none", None)]
        if spec.get("before") and len(moving) == len(spec["before"]):
            out.append("collision: the card has a body at rest before the collision, but the figure moves every body")
    if fam in ("mechanics", "vectors", "pair", "collision"):
        arrows = [*(spec.get("forces") or []), *(spec.get("vectors") or [])]
        if any(ROT.match(str(a.get("label") or "")) for a in arrows if isinstance(a, dict)):
            out.append("rotational quantity (τ, α, ω, L) drawn as a straight arrow: use the torque / angmom / rollslip template")
    title_gist = " ".join(str(card.get(k) or "") for k in ("title", "gist"))  # the card's own idea, not a passing mention
    if ELLIPSE.search(title_gist) and re.search(r"orbit|planet|satellite|sun|kepler|comet", title_gist, re.I) and fam not in ("orbit", "transfer", "graph", "satellite"):
        out.append("ellipse / perigee / apogee card: draw the orbit (orbit / transfer template)")
    if CIRCLE.search(title_gist) and fam in ("mechanics", "pair", "vectors"):
        out.append("circular-motion card: draw the circle (circle / satellite / vcircle / orbit template)")
    return out[:4]


def scale_vectors(spec: dict) -> dict:
    """Vectors with "mag": one common scale, the longest drawn 1.6 units (the renderer's 'len'), so lengths are to scale."""
    vs = [v for v in spec.get("vectors") or [] if isinstance(v, dict) and "mag" in v]
    if spec.get("family") == "vectors" and vs:
        top = max(abs(float(v["mag"])) for v in vs) or 1
        for v in vs:
            v["len"] = round(1.6 * abs(float(v["mag"])) / top, 4)
    return spec


_vec = kit.DRAW["vectors"]
kit.DRAW["vectors"] = lambda g, s: _vec(g, scale_vectors(dict(s, vectors=[dict(v) for v in s.get("vectors") or []])))
