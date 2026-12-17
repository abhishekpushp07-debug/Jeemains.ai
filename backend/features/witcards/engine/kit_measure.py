"""Figure Kit: measurement templates for non-visual chapters (Phase 62, root): vernier caliper and screw gauge with readable
readings, parallax, measuring cylinder meniscus, error bars, a number-line rounding strip and dimension blocks. All drawn by
code; readings are computed from the spec (main scale + coincident vernier division x least count) and recorded on g.meta."""
import math
import re

from . import kit
from .kit import INK, SOFT, TONE, Svg

RED, BLUE, ORANGE, GREEN = TONE["force"], TONE["field"], TONE["accel"], TONE["velocity"]


def _m(g):
    if not hasattr(g, "meta"):
        g.meta = {}
    return g.meta


def _vernier(g: Svg, s: dict):
    """Main scale in mm, vernier of n divisions (= n-1 mm); zero of the vernier at `reading_mm`; the coincident division is
    found by code. Reading = main scale reading + coincident division x least count (1/n mm)."""
    n = int(s.get("divisions", 10))
    lc = 1.0 / n
    r = round(float(s.get("reading_mm", 23.4)) / lc) * lc
    msr, k = math.floor(r + 1e-9), round((r - math.floor(r + 1e-9)) / lc)
    px = 11.0  # px per mm
    x0 = 40 - (msr - 6) * px if msr > 6 else 40.0
    y = 150
    g.add(f'<rect x="20" y="{y - 40}" width="440" height="40" fill="#EEF2F6" stroke="{INK}" stroke-width="1.6"/>')
    for mm in range(0, 60):
        x = x0 + mm * px
        if 24 <= x <= 456:
            h = 18 if mm % 10 == 0 else (12 if mm % 5 == 0 else 8)
            g.line(x, y, x, y - h, INK, 1.2)
            if mm % 10 == 0:
                g.text(x, y - 28, str(mm // 10), 12, INK)
    vz = x0 + r * px  # the vernier zero
    vw = n * (1 - lc) * px
    g.add(f'<rect x="{vz - 6:.1f}" y="{y}" width="{vw + 12:.1f}" height="34" fill="#F2E3D3" stroke="{INK}" stroke-width="1.6"/>')
    for i in range(n + 1):
        x = vz + i * (1 - lc) * px
        g.line(x, y, x, y + (14 if i % 5 == 0 else 9), RED if i == k else INK, 2.2 if i == k else 1.1)
    g.text(vz + k * (1 - lc) * px, y + 26, str(k), 12, RED, weight=700)
    g.text(vz, y + 48, "0", 12, INK)
    g.text(120, 56, s.get("title", "main scale (cm)"), 13, SOFT, weight=500)
    txt = f"{msr} mm + {k} × {lc:g} mm = {r:.{max(1, len(str(lc)) - 2)}f} mm"
    g.text(240, 250, s.get("note", txt), 15, INK, weight=600)
    g.text(240, 276, f"least count = 1 mm / {n} = {lc:g} mm", 13, SOFT)
    _m(g).update({"reading": r, "msr": msr, "coincident": k, "lc": lc})


def _screw(g: Svg, s: dict):
    """Screw gauge: pitch p, circular scale of N divisions; least count p/N; reading = sleeve reading + division x LC."""
    p, N = float(s.get("pitch", 0.5)), int(s.get("divisions", 50))
    lc = p / N
    r = round(float(s.get("reading_mm", 3.27)) / lc) * lc
    sleeve = math.floor(r / p + 1e-9) * p
    k = round((r - sleeve) / lc)
    g.add(f'<rect x="40" y="130" width="230" height="40" fill="#EEF2F6" stroke="{INK}" stroke-width="1.6"/>')
    g.line(40, 150, 270, 150, INK, 1.4)
    px = 200 / max(1.0, sleeve + 2 * p)
    for i in range(int((sleeve + p / 2) / (p / 2)) + 1):
        x = 50 + i * (p / 2) * px
        up = i % 2 == 0
        g.line(x, 150, x, 150 - 12 if up else 150 + 12, INK, 1.2)
    g.add(f'<rect x="270" y="90" width="90" height="120" rx="6" fill="#F2E3D3" stroke="{INK}" stroke-width="1.8"/>')
    for j in range(-3, 4):
        v = (k + j) % N
        yy = 150 - j * 16
        g.line(270, yy, 286, yy, RED if j == 0 else INK, 2 if j == 0 else 1.1)
        g.text(304, yy, str(v), 12, RED if j == 0 else INK, weight=700 if j == 0 else 400)
    g.text(150, 100, "sleeve (mm)", 13, SOFT, weight=500)
    g.text(240, 250, s.get("note", f"{sleeve:g} mm + {k} × {lc:g} mm = {r:g} mm"), 15, INK, weight=600)
    g.text(240, 276, f"least count = pitch / divisions = {p:g} / {N} = {lc:g} mm", 13, SOFT)
    _m(g).update({"reading": r, "sleeve": sleeve, "division": k, "lc": lc})


def _parallax(g: Svg, s: dict):
    """Parallax: a far object seen from two points a distance b apart subtends θ; distance D = b / θ (θ in radians)."""
    a_, b_ = (100, 260), (380, 260)
    o = (240, 50)
    g.line(*a_, *b_, INK, 2)
    for p in (a_, b_):
        g.circle(*p, 6, INK, INK)
        g.line(*p, *o, BLUE, 1.8)
    g.circle(*o, 8, "#F2E3D3")
    g.text(240, 280, s.get("baseline", "b (basis)"), 14, INK, italic=True)
    g.text(268, 40, s.get("object", "distant object"), 13, SOFT, "start", 500)
    g.path(f"M{240 - 18:.1f},{50 + 40:.1f} A44,44 0 0,0 {240 + 18:.1f},{50 + 40:.1f}", SOFT, 1.6)
    g.text(262, 104, s.get("theta", "θ"), 16, SOFT, italic=True, avoid=True)
    g.line(240, 60, 240, 255, SOFT, 1.2, dash=True)
    g.text(256, 190, s.get("distance", "D"), 15, SOFT, "start", italic=True)
    g.text(240, 306, s.get("note", "D = b / θ  (θ in radians)"), 14, INK, weight=600)


def _meniscus(g: Svg, s: dict):
    """Reading a measuring cylinder: eye level with the bottom of a concave meniscus (water) or the top of a convex one."""
    concave = s.get("liquid", "water") != "mercury"
    g.path("M180,40 L180,280 Q180,292 192,292 L288,292 Q300,292 300,280 L300,40", INK, 2.2)
    level = 170
    for i in range(0, 13):
        y = 270 - i * 18
        g.line(180, y, 194 if i % 5 else 204, y, INK, 1.2)
        if i % 5 == 0:
            g.text(160, y, str(int(s.get("start", 0)) + i * int(s.get("step", 2))), 12, INK, "end")
    sag = 10 if concave else -10
    g.path(f"M181,{level - sag} Q240,{level + sag} 299,{level - sag} L299,288 L181,288 Z", BLUE, 1.6, "#1F5FAD", 0.15)
    read = level + sag / 2  # the curve's lowest (water) / highest (mercury) point
    g.line(320, read, 440, read, RED, 1.6, dash=True)
    g.circle(446, read, 7, "#FFFFFF", INK, 1.6)
    g.text(400, read - 16, "eye level", 13, RED, weight=500)
    g.text(240, 22, s.get("note", "read the bottom of the meniscus" if concave else "read the top of the meniscus"), 14, INK, weight=600)
    _m(g).update({"read_y": read, "concave": concave})


def _error_bars(g: Svg, s: dict):
    """Repeated readings with their mean and the mean absolute error band (Δa_mean)."""
    vals = [float(v) for v in s.get("values") or [2.63, 2.56, 2.42, 2.71, 2.80]]
    mean = sum(vals) / len(vals)
    dmean = sum(abs(v - mean) for v in vals) / len(vals)
    lo, hi = min(vals + [mean - dmean]) - 0.05, max(vals + [mean + dmean]) + 0.05
    Y = lambda v: 260 - (v - lo) / (hi - lo) * 200
    g.arrow(60, 270, 450, 270, SOFT, 1.2)
    g.add(f'<rect x="60" y="{Y(mean + dmean):.1f}" width="380" height="{Y(mean - dmean) - Y(mean + dmean):.1f}" fill="{BLUE}" fill-opacity="0.10"/>')
    g.line(60, Y(mean), 440, Y(mean), BLUE, 2)
    g.text(444, Y(mean), "mean", 13, BLUE, "start", 600)
    for i, v in enumerate(vals):
        x = 100 + i * (320 / max(1, len(vals) - 1))
        g.circle(x, Y(v), 5, RED, RED)
        g.text(x, Y(v) - 16, f"{v:g}", 12, INK)
    unit = s.get("unit", "s")
    g.text(240, 300, s.get("note", f"a = {mean:.2f} ± {dmean:.2f} {unit}"), 15, INK, weight=600)
    _m(g).update({"mean": mean, "dmean": dmean})


def _rounding(g: Svg, s: dict):
    """A number-line strip: the value between its two neighbours at the kept digit, the halfway mark, and where it rounds."""
    v = str(s.get("value", "2.746"))
    keep = int(s.get("keep", 2))  # decimal places kept
    if s.get("note"):
        g.text(240, 30, s["note"], 13, INK, weight=600)
    x = float(v)
    step = 10 ** -keep
    lo = math.floor(x / step) * step
    hi = lo + step
    half = lo + step / 2
    to = round(lo if x < half or (abs(x - half) < 1e-12 and round(lo / step) % 2 == 0) else hi, keep)
    X = lambda t: 80 + (t - lo) / step * 320
    g.line(60, 170, 420, 170, INK, 2)
    for t, lab in ((lo, f"{lo:.{keep}f}"), (hi, f"{hi:.{keep}f}")):
        g.line(X(t), 158, X(t), 182, INK, 2)
        g.text(X(t), 200, lab, 14, INK, weight=600)
    g.line(X(half), 162, X(half), 178, SOFT, 1.4, dash=True)
    g.text(X(half), 140, "halfway", 12, SOFT)
    g.circle(X(x), 170, 6, RED, RED)
    g.text(X(x), 116, v, 15, RED, weight=700)
    g.arrow(X(x), 186, X(to) + (6 if X(to) < X(x) else -6), 230, ORANGE, 2)
    g.text(X(to), 254, f"rounds to {to:.{keep}f}", 14, ORANGE, weight=600)
    _m(g).update({"rounded": to})


def _dims(g: Svg, s: dict):
    """Dimensions as blocks: each quantity's exponents of M, L, T shown as stacked blocks, checked to balance on both sides."""
    terms = s.get("terms") or [{"name": "F", "M": 1, "L": 1, "T": -2}, {"name": "m a", "M": 1, "L": 1, "T": -2}]
    xs = [120 + i * (240 / max(1, len(terms) - 1)) for i in range(len(terms))]
    for x, t in zip(xs, terms):
        for j, d in enumerate(("M", "L", "T")):
            e = int(t.get(d, 0))
            y = 90 + j * 56
            g.text(x - 70, y + 14, d, 15, SOFT, weight=600)
            for q in range(abs(e)):
                g.add(f'<rect x="{x - 40 + q * 26:.1f}" y="{y}" width="22" height="28" rx="4" fill="{BLUE if e > 0 else ORANGE}" fill-opacity="0.75"/>')
            g.text(x + 50, y + 14, f"{e:+d}" if e else "0", 13, INK)
        g.text(x, 60, t.get("name", ""), 16, INK, weight=700)
    ok = all(all(int(t.get(d, 0)) == int(terms[0].get(d, 0)) for d in "MLT") for t in terms)
    g.text(240, 290, s.get("note", "dimensions balance ✓" if ok else "dimensions do NOT balance ✗"), 15, GREEN if ok else RED, weight=700)
    _m(g).update({"balanced": ok})


def sig_digits(v: str) -> list[bool]:
    """NCERT rules, per character of the number's mantissa: True = significant digit (non-digits are skipped by the caller)."""
    m = re.split(r"\s*[×x]\s*10", v)[0].strip().lstrip("+-")
    digits = [ch for ch in m if ch.isdigit()]
    has_point = "." in m
    first = next((i for i, d in enumerate(digits) if d != "0"), len(digits))
    last = len(digits) - 1 if has_point else max((i for i, d in enumerate(digits) if d != "0"), default=-1)
    return [first <= i <= last for i in range(len(digits))]


def _sigfig(g: Svg, s: dict):
    """A number as digit tiles: significant digits blue, the others grey, counted by the NCERT rules (leading zeros never;
    trailing zeros only with a decimal point; in a × 10ᵇ only a counts)."""
    v = str(s.get("value", "0.002308"))
    mant = re.split(r"\s*[×x]\s*10", v)[0].strip()
    flags = sig_digits(v)
    chars = list(mant)
    w = min(46, 400 / max(1, len(chars)))
    x0 = 240 - w * len(chars) / 2
    k = 0
    for i, ch in enumerate(chars):
        x = x0 + i * w
        if ch.isdigit():
            on = flags[k]
            k += 1
            g.add(f'<rect x="{x + 2:.1f}" y="120" width="{w - 4:.1f}" height="56" rx="6" fill="{BLUE if on else "#E5E9EE"}" fill-opacity="{0.85 if on else 1}"/>')
            g.text(x + w / 2, 148, ch, 24, "#FFFFFF" if on else SOFT, weight=700)
        else:
            g.text(x + w / 2, 152, ch, 26, INK, weight=700)
    if mant != v:
        g.text(240, 210, v[len(mant):].strip(), 18, SOFT)
    n = sum(flags)
    g.text(240, 84, s.get("title", v), 16, INK, weight=600)
    g.text(240, 250, s.get("note", f"{n} significant figure{'s' if n != 1 else ''}"), 17, BLUE, weight=700)
    g.add(f'<rect x="150" y="276" width="14" height="14" rx="3" fill="{BLUE}"/>')
    g.text(170, 283, "significant", 12, SOFT, "start")
    g.add('<rect x="270" y="276" width="14" height="14" rx="3" fill="#E5E9EE"/>')
    g.text(290, 283, "not significant", 12, SOFT, "start")
    _m(g).update({"count": n})


def _magnitude(g: Svg, s: dict):
    """Order of magnitude on a power-of-ten line: a × 10ᵇ goes to 10ᵇ if a ≤ 5, to 10ᵇ⁺¹ if a > 5 (NCERT)."""
    a, b = float(s.get("a", 4.7)), int(s.get("b", 3))
    order = b if a <= 5 else b + 1
    X = lambda e: 70 + (e - (b - 1)) * 170
    g.line(50, 170, 430, 170, INK, 2)
    for e in (b - 1, b, b + 1):
        g.line(X(e), 156, X(e), 184, INK, 2)
        g.text(X(e), 140, f"10^{e}", 15, INK, weight=600)
    xa = X(b) + math.log10(a) * 170
    g.line(X(b) + math.log10(5) * 170, 160, X(b) + math.log10(5) * 170, 180, SOFT, 1.4, dash=True)
    g.text(240, 292, f"dashed mark: 5 × 10^{b}   (a ≤ 5 → 10^{b},  a > 5 → 10^{b + 1})", 12, SOFT)
    g.circle(xa, 170, 6, RED, RED)
    g.text(xa, 96, f"{a:g} × 10^{b}", 15, RED, weight=700)
    g.arrow(xa, 186, X(order) + (6 if X(order) < xa else -6), 234, ORANGE, 2)
    g.text(X(order), 256, f"order of magnitude: {order}", 14, ORANGE, weight=600)
    _m(g).update({"order": order})


DRAW = {"sigfig": _sigfig, "magnitude": _magnitude, "vernier": _vernier, "screw_gauge": _screw, "parallax": _parallax, "meniscus": _meniscus, "error_bars": _error_bars,
        "rounding": _rounding, "dims": _dims}
kit.DRAW.update(DRAW)
kit.FAMILIES = kit.FAMILIES + tuple(DRAW)
