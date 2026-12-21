"""Phase 61 Figure Kit: a figure drawn by deterministic code from a small JSON spec that the drafter writes with its card.
The geometry is computed here, never by the model: weight starts at the body's centre and points straight down, the normal
force is perpendicular to the surface it acts from, friction lies along the surface, tension lies along its string. The
model only says *which* forces act and their NCERT labels. Rendered SVG -> PNG (cairosvg) -> WebP on the pearl plate, $0.

Families: mechanics, circle, collision, vectors, graph, molecule (RDKit, SMILES validated), levels, profile, flow, cycle,
compare, tree, timeline, venn. `validate(spec)` lists problems; `render(spec)` returns (webp bytes, w, h)."""
import io
import math
import re
from xml.sax.saxutils import escape

W, H = 480, 320
PLATE = "#F6F9FC"
INK = "#1F2A37"
SOFT = "#5B6776"
HATCH = "#9AA5B1"
TONE = {"force": "#C0392B", "velocity": "#1E7D4F", "accel": "#B0610C", "field": "#1F5FAD", "plain": INK}
FONT = "Geist, DejaVu Sans, sans-serif"
FAMILIES = ("cardface", "movable_pulley", "double_incline", "rope", "rolling", "axes3d", "coin_card", "rocket", "lean", "walk", "conical", "spring", "fluid", "lami", "pair", "atwood", "mechanics", "circle", "collision", "vectors", "graph", "molecule", "levels", "profile", "flow", "cycle", "compare",
            "tree", "timeline", "venn")
DIRS = ("down", "up", "left", "right", "normal", "into", "up_slope", "down_slope", "string", "centre", "tangent", "tangent_back")


TEX = {"\\theta": "θ", "\\Delta": "Δ", "\\delta": "δ", "\\mu": "μ", "\\alpha": "α", "\\beta": "β", "\\omega": "ω", "\\pi": "π",
       "\\lambda": "λ", "\\rho": "ρ", "\\sigma": "σ", "\\tau": "τ", "\\phi": "φ", "\\vec": "", "\\cdot": "·", "\\times": "×",
       "\\rightarrow": "→", "\\to": "→", "\\approx": "≈", "\\leq": "≤", "\\geq": "≥", "\\le": "≤", "\\ge": "≥", "\\sqrt": "√"}
SUB = str.maketrans("0123456789+-", "₀₁₂₃₄₅₆₇₈₉₊₋")
SUP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")


def tidy(s: str) -> list[tuple[str, int]]:
    """A label as (text, shift) runs: LaTeX-ish "F_{AB}", "m_1", "\\theta", "v^2" become real glyphs and lowered / raised runs,
    never raw underscores, braces or backslashes on the figure."""
    s = str(s)
    for k in sorted(TEX, key=len, reverse=True):
        s = s.replace(k, TEX[k])
    s = s.replace("{", "{").replace("\\", "")
    out = []
    for part in re.split(r"(_\{[^}]*\}|_[A-Za-z0-9]+|\^\{[^}]*\}|\^[0-9+-]+)", s):
        if not part:
            continue
        if part[0] in "_^":
            body = part[1:].strip("{}")
            if re.fullmatch(r"[0-9+-]+", body):
                out.append((body.translate(SUB if part[0] == "_" else SUP), 0))
            else:
                out.append((body, 1 if part[0] == "_" else -1))
        else:
            out.append((part.replace("{", "").replace("}", ""), 0))
    merged: list = []
    for t, k in out:
        if merged and merged[-1][1] == k == 0:
            merged[-1] = (merged[-1][0] + t, 0)
        elif merged and merged[-1][1] == k != 0:
            merged[-1] = (merged[-1][0] + " " + t, k)
        else:
            merged.append((t, k))
    return merged


_FONTS = {}


def text_width(s: str, size: float, bold: bool = True) -> float:
    """Rendered width in px with the font cairosvg will use (Geist for Latin-1, DejaVu Sans for Greek / sub- and superscripts)."""
    from PIL import ImageFont
    uni = bool(re.search(r"[^\x00-\xff]", s))
    path = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if uni \
        else ("/root/.fonts/Geist-700.ttf" if bold else "/root/.fonts/Geist-400.ttf")
    key = (path, round(size * 4))
    if key not in _FONTS:
        try:
            _FONTS[key] = ImageFont.truetype(path, max(1, round(size * 4)))
        except OSError:
            _FONTS[key] = None
    f = _FONTS[key]
    return f.getlength(s) / 4 if f else len(s) * size * 0.62


class Svg:
    def __init__(self, w=W, h=H):
        self.w, self.h, self.parts, self.marks = w, h, [], set()
        self.box = [1e9, 1e9, -1e9, -1e9]  # wraps everything drawn (nothing cut at the edge) and nothing else: no empty margins
        self.rects: list = []  # every text box drawn (x0, y0, x1, y1)
        self.solid: list = []  # every body / shape drawn: labels avoid them too (a body's own name is drawn inside it, never nudged)
        self.segs: list = []  # every arrow / line drawn, so labels and notes never sit on one

    def see(self, *xy):
        for x, y in zip(xy[::2], xy[1::2]):
            self.box = [min(self.box[0], x), min(self.box[1], y), max(self.box[2], x), max(self.box[3], y)]

    def add(self, s):
        """Raw shapes added directly (templates' <ellipse>/<circle>/<rect>) widen the frame too (root, iteration 90: g-038 clipped)."""
        m = re.match(r"<(ellipse|circle|rect)\b([^>]*)", s)
        if m:
            a = {k: float(v) for k, v in re.findall(r'\b(cx|cy|rx|ry|r|x|y|width|height)="(-?[\d.]+)"', m.group(2))}
            sw = 2
            if m.group(1) == "ellipse" and {"cx", "cy", "rx", "ry"} <= set(a):
                self.see(a["cx"] - a["rx"] - sw, a["cy"] - a["ry"] - sw, a["cx"] + a["rx"] + sw, a["cy"] + a["ry"] + sw)
            elif m.group(1) == "circle" and {"cx", "cy", "r"} <= set(a):
                self.see(a["cx"] - a["r"] - sw, a["cy"] - a["r"] - sw, a["cx"] + a["r"] + sw, a["cy"] + a["r"] + sw)
            elif m.group(1) == "rect" and {"x", "y", "width", "height"} <= set(a):
                self.see(a["x"] - sw, a["y"] - sw, a["x"] + a["width"] + sw, a["y"] + a["height"] + sw)
        self.parts.append(s)

    def head(self, color):
        self.marks.add(color)
        return f"url(#h{color[1:]})"

    def line(self, x1, y1, x2, y2, c=INK, sw=2.0, dash=False):
        self.see(x1, y1, x2, y2)
        self.segs.append((x1, y1, x2, y2))  # every line (hatching too) is an obstacle for labels
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"'
                 + (' stroke-dasharray="6 5"' if dash else "") + "/>")

    def arrow(self, x1, y1, x2, y2, c, sw=3.0, dash=False):
        self.segs.append((x1, y1, x2, y2))
        self.see(x1 - 8, y1 - 8, x2 + 8, y2 + 8, x1 + 8, y1 + 8, x2 - 8, y2 - 8)
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" '
                 f'marker-end="{self.head(c)}"' + (' stroke-dasharray="7 5"' if dash else "") + "/>")

    def poly(self, pts, fill="none", c=INK, sw=2.0, close=True):
        for x, y in pts:
            self.see(x, y)
        ring = list(pts) + ([pts[0]] if close and pts else [])
        self.segs += [(a[0], a[1], b[0], b[1]) for a, b in zip(ring, ring[1:])]  # curves / outlines are label obstacles too
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        self.add(f'<{tag} points="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round"/>')

    def circle(self, cx, cy, r, fill="none", c=INK, sw=2.0, dash=False):
        self.see(cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2)
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{sw}"' + (' stroke-dasharray="6 5"' if dash else "") + "/>")

    def ellipse(self, cx, cy, rx, ry, c=SOFT, dash=True):
        self.see(cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2)
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{c}" stroke-width="1.6"' + (' stroke-dasharray="6 5"' if dash else "") + "/>")

    def path(self, d, c=INK, sw=2.0, fill="none", op=1.0):
        self.add(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')

    @staticmethod
    def measure(x, y, s, size, anchor):
        half = text_width(str(s), size) / 2  # root (iteration 91): real font metrics, never a per-character guess
        lo = {"middle": half, "start": 0, "end": 2 * half}[anchor]
        return (x - lo - 2, y - size * 0.62, x - lo + 2 * half + 2, y + size * 0.62)

    def clear(self, r) -> bool:
        x0, y0, x1, y1 = r
        for a in self.rects + [(q[0] - 6, q[1] - 6, q[2] + 6, q[3] + 6) for q in self.solid]:  # a body keeps a 6 px margin
            if x0 < a[2] and a[0] < x1 and y0 < a[3] and a[1] < y1:
                return False
        for sx0, sy0, sx1, sy1 in self.segs:
            n = max(2, int(math.hypot(sx1 - sx0, sy1 - sy0) / 3))
            for i in range(n + 1):
                px, py = sx0 + (sx1 - sx0) * i / n, sy0 + (sy1 - sy0) * i / n
                if x0 <= px <= x1 and y0 <= py <= y1:
                    return False
        return True

    def text(self, x, y, s, size=17, c=INK, anchor="middle", weight=600, italic=False, avoid=False):
        """avoid=True: a label or note is nudged to the nearest free spot (no other text, no arrow or line under it)."""
        if avoid:
            for dx, dy in [(0, 0)] + [(r * math.cos(a), r * math.sin(a)) for r in (8, 14, 20, 28, 36, 46, 58, 72) for a in
                                      [k * math.pi / 8 for k in range(16)]]:
                if self.clear(self.measure(x + dx, y + dy, s, size, anchor)):
                    x, y = x + dx, y + dy
                    break
        runs = tidy(s)
        s = "".join(t for t, _ in runs)
        st = ' font-style="italic"' if italic else ""
        r = self.measure(x, y, s, size, anchor)
        self.rects.append(r)
        self.see(r[0] - 2, r[1] - 4, r[2] + 2, r[3] + 4)
        co = getattr(self, "callout", None)
        if co and _cmatch(co, str(s)) and len(str(s)) <= len(co) + 24:  # whole words: "ori" must not light up "EcoRI"  # iteration 96: the card's own structure / phase called out on the shared diagram
            self.add(f'<rect x="{r[0] - 4:.1f}" y="{r[1] - 3:.1f}" width="{r[2] - r[0] + 8:.1f}" height="{r[3] - r[1] + 6:.1f}" rx="5" '
                     f'fill="#FDE68A" stroke="#DC2626" stroke-width="2"/>')
            c, weight = "#B91C1C", 800
            self.called = getattr(self, "called", 0) + 1
            self.called_rect = r
        font = "DejaVu Sans" if re.search(r"[^\x00-\xff]", str(s)) else FONT  # Geist has no Greek, subscript or maths glyphs
        if len(runs) > 1 and anchor != "start":  # cairosvg restarts anchored runs: place mixed runs from their left edge instead
            x, anchor = r[0] + 2, "start"
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{c}" '
                 f'text-anchor="{anchor}" dominant-baseline="central"{st}>{_runs(runs, size)}</text>')

    def svg(self):
        defs = "".join(f'<marker id="h{c[1:]}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto-start-reverse">'
                       f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in sorted(self.marks))
        x0, y0, x1, y1 = self.box if self.box[0] < self.box[2] else (0, 0, self.w, self.h)
        x0, y0, x1, y1 = x0 - 14, y0 - 14, x1 + 14, y1 + 14
        if (x1 - x0) < self.w * 0.45:  # a very small drawing is not blown up past ~2x: the frame grows, never crops (a tall,
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2  # narrow drawing such as a vertical free-body diagram keeps every arrow)
            x0, x1 = min(x0, cx - self.w * 0.225), max(x1, cx + self.w * 0.225)
            y0, y1 = min(y0, cy - self.h * 0.225), max(y1, cy + self.h * 0.225)
        k = max((x1 - x0) / self.w, (y1 - y0) / self.h)  # keep the plate's 3 : 2 shape, centre the drawing
        vw, vh = self.w * k, self.h * k
        vx, vy = (x0 + x1 - vw) / 2, (y0 + y1 - vh) / 2
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}">'
                f'<defs>{defs}</defs><rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="{PLATE}"/>{"".join(self.parts)}</svg>')


def _runs(runs, size) -> str:
    """Lowered / raised runs as tspans (dy shifts; cairosvg draws them), the baseline restored after each."""
    out, cur = [], 0
    for t, k in runs:
        dy = round(k * size * 0.3) - cur
        cur = round(k * size * 0.3)
        fs = f' font-size="{round(size * 0.68)}"' if k else ""
        out.append(f'<tspan dy="{dy}"{fs}>{escape(t)}</tspan>' if (dy or k) else escape(t))
    if cur:
        out.append(f'<tspan dy="{-cur}"></tspan>')
    return "".join(out)


def _wrap(s: str, n: int) -> list[str]:
    out, cur = [], ""
    for w in str(s).split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + ([cur] if cur else [])


LAST_SIDE = [12.0]  # the side offset of the arrow drawn last (set by _apart)


def _label_at(g: Svg, x, y, ux, uy, s, c):
    """A label just past an arrow's tip, pushed along the arrow and to its side (the far side for a side-by-side arrow)."""
    if not s:
        return
    o = LAST_SIDE[0]
    g.text(x + ux * 16 - uy * o, y + uy * 16 + ux * o, s, 18, c, italic=bool(re.fullmatch(r"[A-Za-zθαμ]\S{0,3}", s)), avoid=True)


# ---------------------------------------------------------------- mechanics
def _mechanics(g: Svg, s: dict):
    surf = s.get("surface") or {}
    kind = surf.get("type") or ("floor" if any(b.get("on", "surface") == "surface" for b in s.get("bodies") or []) else "none")
    ang = math.radians(float(surf.get("angle", 30))) if kind == "incline" else 0.0
    rises = surf.get("rises", "right")
    floor_y = 262
    sgn = 1 if rises == "right" else -1
    # surface geometry: a point at fraction t along it, the unit vector up the surface (screen coords) and the outward normal
    if kind == "incline":
        base = min(360.0, 190 / max(math.tan(ang), 0.05))
        x0 = 240 - sgn * base / 2
        x1 = x0 + sgn * base
        top = floor_y - base * math.tan(ang)
        g.poly([(x0, floor_y), (x1, floor_y), (x1, top)], fill="#E6ECF2")
        g.line(30, floor_y, 450, floor_y, HATCH)
        r = 46
        a0 = 0 if sgn == 1 else math.pi
        a1 = -ang if sgn == 1 else math.pi + ang
        g.path(f"M {x0 + r * math.cos(a0):.1f} {floor_y + r * math.sin(a0):.1f} A {r} {r} 0 0 {0 if sgn == 1 else 1} {x0 + r * math.cos(a1):.1f} {floor_y + r * math.sin(a1):.1f}", SOFT, 1.6)
        am = (a0 + a1) / 2  # the arc's own mid-angle, from the incline's real geometry
        g.text(x0 + (r + 16) * math.cos(am), floor_y + (r + 16) * math.sin(am), surf.get("label", "θ"), 17, SOFT, italic=True, avoid=True)
        ux, uy = sgn * math.cos(ang), -math.sin(ang)

        def at(t):
            return x0 + (x1 - x0) * t, floor_y + (top - floor_y) * t
    elif kind == "table":
        g.line(24, 170, 330, 170, INK, 2.4)
        g.line(60, 170, 60, 290, INK, 2.0)
        g.line(300, 170, 300, 290, INK, 2.0)
        ux, uy = 1.0, 0.0

        def at(t):
            return 40 + 240 * t, 170
    elif kind == "floor":
        g.line(20, floor_y, 460, floor_y, INK, 2.2)
        for i in range(24):
            g.line(30 + i * 18, floor_y + 2, 20 + i * 18, floor_y + 12, HATCH, 1.2)
        ux, uy = 1.0, 0.0

        def at(t):
            return 40 + 400 * t, floor_y
    else:
        ux, uy = 1.0, 0.0

        def at(t):
            return 40 + 400 * t, 200
    nx, ny = uy, -ux  # outward normal (rotate the up-surface vector)
    if ny > 0:
        nx, ny = -nx, -ny
    if s.get("ceiling"):
        g.line(60, 34, 420, 34, INK, 2.2)
        for i in range(20):
            g.line(66 + i * 18, 32, 76 + i * 18, 22, HATCH, 1.2)
    if s.get("wall"):
        g.line(34, 60, 34, floor_y, INK, 2.2)
    bodies, centre, size, rots = {}, {}, {}, {}
    pulleys = {}
    for p in s.get("pulleys") or []:
        dx, dy = (346 / W, 154 / H) if kind == "table" else (0.8, 0.25)
        pulleys[p.get("id", "P")] = (float(p.get("x", dx)) * W, float(p.get("y", dy)) * H)
        cx, cy = pulleys[p.get("id", "P")]
        g.circle(cx, cy, 16, "#FFFFFF")
        g.circle(cx, cy, 3, INK)
    for b in s.get("bodies") or []:
        bid, shape = b.get("id", "A"), b.get("shape", "block")
        bw, bh = (64, 44) if shape in ("block", "car") else (40, 40)
        if b.get("on", "surface") == "surface" and kind != "none":
            px, py = at(float(b.get("t", 0.5)))
            cx, cy = px + nx * bh / 2, py + ny * bh / 2
        elif b.get("on") == "hang":
            sx, sy = float(b.get("from_x", 0.5)) * W, 34 if s.get("ceiling") else float(b.get("from_y", 0.1)) * H
            if b.get("pulley") in pulleys:
                sx, sy = pulleys[b["pulley"]]
                sx += 16 * (1 if b.get("side", "right") == "right" else -1)
            a = math.radians(float(b.get("angle", 0)))
            ln = float(b.get("length", 0.5)) * H
            cx, cy = sx + ln * math.sin(a), sy + ln * math.cos(a)
            g.line(sx, sy, cx - (bh / 2) * math.sin(a), cy - (bh / 2) * math.cos(a), INK, 1.8)
            if b.get("angle") and not b.get("pulley"):
                g.line(sx, sy, sx, sy + ln * 0.75, SOFT, 1.2, dash=True)
                g.text(sx + 18 * (1 if a > 0 else -1), sy + 52, b.get("angle_label", "θ"), 16, SOFT, italic=True)
            if b.get("orbit"):
                g.ellipse(sx, cy, abs(cx - sx), 22)
        else:
            cx, cy = float(b.get("x", 0.5)) * W, float(b.get("y", 0.5)) * H
        rot = -math.degrees(math.atan2(uy, ux)) if b.get("on", "surface") == "surface" and kind == "incline" else 0
        fill = "#DCE6F0" if bid == "A" else "#F2E3D3"
        if shape == "ball":
            g.circle(cx, cy, 20, fill)
        elif shape == "car":
            g.add(f'<g transform="rotate({-rot:.1f} {cx:.1f} {cy:.1f})"><rect x="{cx - 34:.1f}" y="{cy - 18:.1f}" width="68" height="28" rx="7" fill="{fill}" stroke="{INK}" stroke-width="2"/>'
                  f'<circle cx="{cx - 20:.1f}" cy="{cy + 14:.1f}" r="7" fill="{INK}"/><circle cx="{cx + 20:.1f}" cy="{cy + 14:.1f}" r="7" fill="{INK}"/></g>')
        else:
            g.add(f'<rect x="{cx - bw / 2:.1f}" y="{cy - bh / 2:.1f}" width="{bw}" height="{bh}" rx="5" fill="{fill}" stroke="{INK}" stroke-width="2" '
                  f'transform="rotate({-rot:.1f} {cx:.1f} {cy:.1f})"/>')
        g.see(cx - bw / 2 - 4, cy - bh / 2 - 4, cx + bw / 2 + 4, cy + bh / 2 + 4)
        rr = math.radians(rot)
        hw, hh = (abs(bw * math.cos(rr)) + abs(bh * math.sin(rr))) / 2, (abs(bw * math.sin(rr)) + abs(bh * math.cos(rr))) / 2
        g.solid.append((cx - hw, cy - hh, cx + hw, cy + hh))  # a body is an obstacle for every label (its own name sits inside it)
        if b.get("label"):
            g.text(cx, cy, b["label"], 16, INK, italic=True)
        bodies[bid], centre[bid], size[bid], rots[bid] = b, (cx, cy), (bw if shape != "ball" else 40, bh), rot
    # strings over pulleys: from the body's edge to the top of the pulley wheel; tension on that body follows this segment
    ties = {}
    for st in s.get("strings") or []:
        a, p = st.get("from"), st.get("over")
        if a in centre and p in pulleys:
            (cx, cy), (px, py) = centre[a], pulleys[p]
            tx, ty = px, py - 16
            ln = math.hypot(tx - cx, ty - cy) or 1
            ex, ey = (tx - cx) / ln, (ty - cy) / ln
            k = min(size[a][0] / 2 / max(abs(ex), 1e-6), size[a][1] / 2 / max(abs(ey), 1e-6))
            g.line(cx + ex * k, cy + ey * k, tx, ty, INK, 1.8)
            ties[a] = (ex, ey)
    for sp in s.get("springs") or []:
        b = sp.get("to")
        if b in centre:
            cx, cy = centre[b]
            if sp.get("from") == "ceiling":
                x1, y1, x2, y2 = cx, 34, cx, cy - size[b][1] / 2
            else:
                x1, y1, x2, y2 = 34, cy, cx - size[b][0] / 2, cy
            n = 10
            pts = []
            for i in range(n + 1):
                t = i / n
                off = 0 if i in (0, n) else (9 if i % 2 else -9)
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                ln = math.hypot(x2 - x1, y2 - y1) or 1
                pts.append((px + off * -(y2 - y1) / ln, py + off * (x2 - x1) / ln))
            g.poly(pts, close=False, sw=1.8)
    used: dict = {}
    for f in s.get("forces") or []:
        b = f.get("on", "A")
        if b not in centre:
            continue
        cx, cy = centre[b]
        comp = is_component(f)
        d, tone = f.get("dir", "down"), SOFT if comp else TONE.get(f.get("kind", "force"), TONE["force"])
        vx, vy = _dir(d, f, ux, uy, nx, ny, b, bodies, centre, pulleys, ties)
        if is_zero(f):
            continue  # a zero quantity gets no arrow
        ln = 78 * float(f.get("len", 1))
        ox, oy = cx, cy
        if f.get("at") == "contact" and abs(vx * nx + vy * ny) < 0.5:  # friction-like forces along the surface sit at the contact
            ox, oy = cx - nx * size[b][1] / 2, cy - ny * size[b][1] / 2
            e = 0.0
        else:  # the line of action passes through the centre, but the arrow starts at the body's edge: the body's label stays clear
            e = _edge(size[b], rots[b], vx, vy, bodies[b].get("shape", "block"))
            ox, oy = cx + vx * e, cy + vy * e
        if str(d).startswith(("toward:", "away:")):
            o = str(d).split(":", 1)[1]
            if o in centre and str(d).startswith("toward:"):  # a pair pointing at each other never meets in the middle
                gap = math.hypot(centre[o][0] - cx, centre[o][1] - cy) - e - _edge(size[o], rots[o], -vx, -vy, bodies[o].get("shape", "block"))
                if gap > 24:
                    ln = min(ln, gap / 2 - 6)
            ox, oy = ox - vy * 7, oy + vx * 7  # opposing pair members sit on their own side of the shared line
        ox, oy = _apart(used.setdefault(b, []), ox, oy, vx, vy)
        g.arrow(ox, oy, ox + vx * ln, oy + vy * ln, tone, 2.0 if comp else 3.0, dash=comp or f.get("kind") in ("velocity", "accel"))
        _label_at(g, ox + vx * ln, oy + vy * ln, vx, vy, f.get("label", ""), tone)
    for t in s.get("notes") or []:
        g.text(float(t.get("x", 0.5)) * W, float(t.get("y", 0.1)) * H, t.get("text", ""), 15, SOFT, weight=500, avoid=True)


def _apart(used: list, ox, oy, vx, vy):
    """Two arrows on one body in (nearly) the same direction are drawn side by side, never on top of each other."""
    k = sum(1 for ux, uy in used if ux * vx + uy * vy > 0.96)
    used.append((vx, vy))
    if not k:
        LAST_SIDE[0] = -14.0  # the first arrow labels on its left
        return ox, oy
    off = 16 * ((k + 1) // 2) * (1 if k % 2 else -1)
    LAST_SIDE[0] = 26.0 if off > 0 else -40.0
    return ox - vy * off, oy + vx * off


ZERO = re.compile(r"^\s*(?:[A-Za-zΔ][\w₀-₉]*\s*=\s*)?0(?:\.0+)?(?:\s*(?:m/s|N|kg m/s|m/s²))?\s*$")


def is_zero(f: dict) -> bool:
    """A zero quantity ("0", "v = 0", len 0) is never drawn as an arrow."""
    return float(f.get("len", 1) or 0) == 0 or bool(ZERO.match(str(f.get("label") or f.get("v") or "")))


def _edge(sz, rot, vx, vy, shape) -> float:
    """Distance from a body's centre to its edge along (vx, vy)."""
    if shape == "ball":
        return 20.0
    a = math.radians(rot)
    bx, by = vx * math.cos(a) - vy * math.sin(a), vx * math.sin(a) + vy * math.cos(a)  # the direction in the body's frame
    return min(sz[0] / 2 / max(abs(bx), 1e-6), sz[1] / 2 / max(abs(by), 1e-6))


def is_component(f: dict) -> bool:
    """A resolved component (mg sin θ, F cos θ ...) is drawn dashed and thin, never as one more solid force."""
    return f.get("kind") == "component" or bool(re.search(r"\b(sin|cos)\b", str(f.get("label", ""))))


def _dir(d, f, ux, uy, nx, ny, b, bodies, centre, pulleys, ties=None):
    if isinstance(d, (int, float)) or re.fullmatch(r"-?\d+(\.\d+)?", str(d)):
        a = math.radians(float(d))
        return math.cos(a), -math.sin(a)  # degrees from +x, anticlockwise (up is 90)
    d = str(d)
    if d.startswith("toward:"):
        o = d.split(":", 1)[1]
        if o in centre:
            (x1, y1), (x2, y2) = centre[b], centre[o]
            ln = math.hypot(x2 - x1, y2 - y1) or 1
            return (x2 - x1) / ln, (y2 - y1) / ln
    if d.startswith("away:"):
        vx, vy = _dir("toward:" + d.split(":", 1)[1], f, ux, uy, nx, ny, b, bodies, centre, pulleys, ties)
        return -vx, -vy
    m = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0), "normal": (nx, ny), "into": (-nx, -ny),
         "up_slope": (ux, uy), "down_slope": (-ux, -uy)}
    if d in m:
        return m[d]
    if d == "string":
        if ties and b in ties:
            return ties[b]
        bb = bodies[b]
        if bb.get("pulley") in pulleys:
            px, py = pulleys[bb["pulley"]]
            px += 16 * (1 if bb.get("side", "right") == "right" else -1)  # the string leaves the wheel's rim, not its centre
            x, y = centre[b]
            ln = math.hypot(px - x, py - y) or 1
            return (px - x) / ln, (py - y) / ln
        a = math.radians(float(bb.get("angle", 0)))
        return -math.sin(a), -math.cos(a)
    return 0, 1


# ---------------------------------------------------------------- circle / collision / vectors
def _circle(g: Svg, s: dict):
    cx, cy, r = 240, 160, 110
    vertical = s.get("plane", "vertical") == "vertical"
    g.circle(cx, cy, r, c=SOFT, sw=1.6, dash=True)
    g.circle(cx, cy, 3.5, INK, INK)
    if s.get("centre_label"):
        g.text(cx + 14, cy + 14, s["centre_label"], 15, SOFT, italic=True)
    for b in s.get("bodies") or []:
        a = math.radians(float(b.get("at_deg", 90)))
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        if s.get("string", vertical):
            g.line(cx, cy, x, y, INK, 1.8)
        g.circle(x, y, 15, "#DCE6F0")
        if b.get("label"):
            g.text(x + 26 * math.cos(a), y - 26 * math.sin(a), b["label"], 15, INK, italic=True)
        used: list = []
        for f in [f for f in s.get("forces") or [] if f.get("on", b.get("id")) == b.get("id")]:
            d = f.get("dir", "centre")
            m = {"centre": (-math.cos(a), math.sin(a)), "out": (math.cos(a), -math.sin(a)), "tangent": (-math.sin(a), -math.cos(a)),
                 "tangent_back": (math.sin(a), math.cos(a)), "down": (0, 1), "up": (0, -1), "string": (-math.cos(a), math.sin(a))}
            vx, vy = m.get(d, (0, 1))
            if is_zero(f):
                continue
            tone = TONE.get(f.get("kind", "force"), TONE["force"])
            ln = 62 * float(f.get("len", 1))
            ox, oy = _apart(used, x + vx * 15, y + vy * 15, vx, vy)
            g.arrow(ox, oy, ox + vx * ln, oy + vy * ln, tone, dash=f.get("kind") in ("velocity", "accel"))
            _label_at(g, ox + vx * ln, oy + vy * ln, vx, vy, f.get("label", ""), tone)
    if s.get("radius_label"):
        g.text(cx - r / 2, cy - 12, s["radius_label"], 15, SOFT, italic=True)


def _collision(g: Svg, s: dict):
    rows = [("before", 95), ("after", 230)]
    for name, y in rows:
        g.text(30, y - 52, s.get(f"{name}_label", name.capitalize()), 15, SOFT, "start", 500)
        g.line(20, y + 26, 460, y + 26, HATCH, 1.4)
        items = list(s.get(name) or [])
        if len(items) == 2 and {i.get("dir", "right") for i in items} == {"left", "right"} and name == "after" and len(s.get("before") or []) == 1:
            items.sort(key=lambda i: i.get("dir", "right") != "left")  # an explosion / recoil: the pieces fly apart, never at each other
        xs = [150, 330] if len(items) == 2 else [240]
        if s.get("stuck") and name == "after" and len(items) == 1:
            xs = [240]
        for x, it in zip(xs, items):
            wdt = max(58 + 18 * float(it.get("size", 1)), 9.6 * len(str(it.get("label", ""))) + 26)  # the box always holds its label
            if it.get("shape") == "ball":
                g.circle(x, y, wdt / 2.6, "#DCE6F0" if x < 240 or len(items) == 1 else "#F2E3D3")
            else:
                g.add(f'<rect x="{x - wdt / 2:.1f}" y="{y - 24:.1f}" width="{wdt:.1f}" height="48" rx="6" fill="{"#DCE6F0" if x < 240 or len(items) == 1 else "#F2E3D3"}" stroke="{INK}" stroke-width="2"/>')
            g.text(x, y, it.get("label", ""), 16, INK, italic=True)
            if it.get("v") and is_zero({"label": it["v"]}):
                g.text(x, y - 40, "at rest", 14, TONE["velocity"], weight=500, avoid=True)
            elif it.get("v"):
                sg = 1 if it.get("dir", "right") == "right" else -1
                g.arrow(x + sg * (wdt / 2 + 6), y - 34, x + sg * (wdt / 2 + 6 + 56 * float(it.get("len", 1))), y - 34, TONE["velocity"])
                g.text(x + sg * (wdt / 2 + 34), y - 50, it["v"], 16, TONE["velocity"], italic=True, avoid=True)


def _vectors(g: Svg, s: dict):
    LAST_SIDE[0] = 12.0
    ox, oy = float(s.get("origin_x", 0.42)) * W, float(s.get("origin_y", 0.62)) * H
    if s.get("axes", True):
        g.arrow(ox - 150, oy, ox + 190, oy, SOFT, 1.4)
        g.arrow(ox, oy + 90, ox, oy - 170, SOFT, 1.4)
        g.text(ox + 196, oy + 14, s.get("x_label", "x"), 15, SOFT, italic=True)
        g.text(ox + 14, oy - 172, s.get("y_label", "y"), 15, SOFT, italic=True)
    tip = [0.0, 0.0]
    chain = bool(s.get("chain"))  # head-to-tail (triangle / polygon law): each vector starts where the last one ended
    for v in s.get("vectors") or []:
        a, ln = math.radians(float(v.get("deg", 0))), 110 * float(v.get("len", 1))
        sx0, sy0 = (ox + tip[0], oy - tip[1]) if chain else (ox, oy)
        x, y = sx0 + ln * math.cos(a), sy0 - ln * math.sin(a)
        tone = TONE.get(v.get("kind", "force"), TONE["force"])
        g.arrow(sx0, sy0, x, y, tone)
        _label_at(g, x, y, math.cos(a), -math.sin(a), v.get("label", ""), tone)
        if v.get("components"):
            g.line(x, y, x, oy, SOFT, 1.4, dash=True)
            g.line(x, y, ox, y, SOFT, 1.4, dash=True)
            if v.get("x_comp"):
                g.text((ox + x) / 2, oy + 18, v["x_comp"], 15, SOFT, italic=True)
            if v.get("y_comp"):
                g.text(ox - 8, (oy + y) / 2, v["y_comp"], 15, SOFT, "end", italic=True)
        tip[0] += ln * math.cos(a)
        tip[1] += ln * math.sin(a)
        if v.get("angle_label"):
            r = 40
            g.path(f"M {ox + r:.1f} {oy:.1f} A {r} {r} 0 0 {0} {ox + r * math.cos(a):.1f} {oy - r * math.sin(a):.1f}", SOFT, 1.4)
            g.text(ox + (r + 16) * math.cos(a / 2), oy - (r + 14) * math.sin(a / 2), v["angle_label"], 15, SOFT, italic=True)
    if s.get("note"):
        g.text(ox + tip[0] / 2 if chain else ox, oy - 190 if not chain else oy + 40, s["note"], 14, SOFT, weight=500, avoid=True)
    if s.get("resultant") and (tip[0] or tip[1]):
        g.arrow(ox, oy, ox + tip[0], oy - tip[1], TONE["field"], 3.2, dash=True)
        ln = math.hypot(*tip)
        _label_at(g, ox + tip[0], oy - tip[1], tip[0] / ln, -tip[1] / ln, s["resultant"], TONE["field"])


# ---------------------------------------------------------------- graph
SAFE = {k: getattr(math, k) for k in ("sin", "cos", "tan", "exp", "log", "sqrt", "pi", "e", "asin", "acos", "atan", "sinh", "cosh")}
SAFE.update({"min": min, "max": max, "abs": abs})


def _fn(expr: str):
    expr = str(expr).replace("^", "**")
    if not re.fullmatch(r"[0-9x\s+\-*/().,a-z_<>=!]*", expr):  # comparisons allowed: piecewise x*(x<7) + 5*(x>=7)
        raise ValueError(f"bad function: {expr}")
    code = compile(expr, "<fn>", "eval")
    for n in code.co_names:
        if n not in SAFE and n != "x":
            raise ValueError(f"unknown name {n}")
    def f(x):
        try:
            return float(eval(code, {"__builtins__": {}, **SAFE}, {"x": x}))
        except (ZeroDivisionError, ValueError, OverflowError, TypeError):  # 1/x at x = 0, √ of a negative: no point there
            return float("nan")
    return f


def _graph(g: Svg, s: dict):
    X, Y = s.get("x") or {}, s.get("y") or {}
    x0, x1 = float(X.get("min", 0)), float(X.get("max", 10))
    y0, y1 = float(Y.get("min", 0)), float(Y.get("max", 10))
    L, R, T, B = 70, 450, 30, 270
    sx = lambda x: L + (x - x0) / (x1 - x0) * (R - L)
    sy = lambda y: B - (y - y0) / (y1 - y0) * (B - T)
    ax_y = sy(0) if y0 <= 0 <= y1 else B
    ax_x = sx(0) if x0 <= 0 <= x1 else L
    if s.get("shade"):
        sh = s["shade"]
        f = _fn(sh.get("fn", "0"))
        a, b = float(sh.get("from", x0)), float(sh.get("to", x1))
        pts = [(sx(x_), sy(max(y0, min(y1, f(x_))))) for x_ in (a + (b - a) * i / 60 for i in range(61)) if math.isfinite(f(x_))]
        d = f"M {sx(a):.1f} {ax_y:.1f} " + " ".join(f"L {x:.1f} {y:.1f}" for x, y in pts) + f" L {sx(b):.1f} {ax_y:.1f} Z"
        g.path(d, "none", 0, "#1F5FAD", 0.16)
        if sh.get("label"):
            mx = (a + b) / 2
            g.text(sx(mx), ((sy(f(mx)) if math.isfinite(f(mx)) else ax_y) + ax_y) / 2 + 6, sh["label"], 15, TONE["field"], weight=600, avoid=True)
    for bar in s.get("bars") or []:
        x, v = float(bar.get("x", 0)), float(bar.get("y", 0))
        g.add(f'<rect x="{sx(x) - 14:.1f}" y="{min(sy(v), ax_y):.1f}" width="28" height="{abs(ax_y - sy(v)):.1f}" fill="#1F5FAD" fill-opacity="0.7"/>')
        if bar.get("label"):
            g.text(sx(x), ax_y + 16, bar["label"], 13, SOFT, weight=500)
    g.arrow(L - 8, ax_y, R + 14, ax_y, INK, 1.8)
    g.arrow(ax_x, B + 8, ax_x, T - 12, INK, 1.8)
    g.text(R + 8, ax_y + 22, X.get("label", "x"), 15, SOFT, "end", 500)
    g.text(ax_x + 8, T - 14, Y.get("label", "y"), 15, SOFT, "start", 500)
    colors = [TONE["force"], TONE["field"], TONE["velocity"], TONE["accel"]]
    later = []  # curve / point labels are placed last, so they avoid every curve, dashed guide and point
    for i, c in enumerate(s.get("curves") or []):
        f = _fn(c.get("fn", "x"))
        lo, hi = float(c.get("from", x0)), float(c.get("to", x1))
        pts = []
        for k in range(121):
            x = lo + (hi - lo) * k / 120
            try:
                y = f(x)
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            if y0 - (y1 - y0) * 0.05 <= y <= y1 + (y1 - y0) * 0.05:
                pts.append((sx(x), sy(y)))
        if len(pts) > 1:
            g.poly(pts, close=False, c=colors[i % 4], sw=3.0)
            if c.get("label"):
                lx, ly = pts[int(len(pts) * 0.6)]
                end = lx > 300  # a label near the right edge grows leftward (never off the plate)
                later.append((lx + (-10 if end else 10), ly - 18, c["label"], 15, colors[i % 4], "end" if end else "start", 600))
    for p in s.get("points") or []:
        x, y = sx(float(p.get("x", 0))), sy(float(p.get("y", 0)))
        g.circle(x, y, 5, INK, INK)
        if p.get("dash", True):
            g.line(x, y, x, ax_y, SOFT, 1.2, dash=True)
            g.line(x, y, ax_x, y, SOFT, 1.2, dash=True)
        if p.get("label"):
            later.append((x + 8, y - 16, p["label"], 14, INK, "start", 600))
    for args in later:
        g.text(*args, avoid=True)
    for t in s.get("ticks_x") or []:
        g.text(sx(float(t)), ax_y + 16, f"{t:g}" if isinstance(t, (int, float)) else t, 12, SOFT, weight=500)
    for t in s.get("ticks_y") or []:
        g.text(ax_x - 10, sy(float(t)), f"{t:g}" if isinstance(t, (int, float)) else t, 12, SOFT, "end", 500)


# ---------------------------------------------------------------- chemistry
def molecule_ok(smiles: str) -> bool:
    from rdkit import Chem
    return Chem.MolFromSmiles(str(smiles)) is not None


def _molecule_png(s: dict) -> bytes:
    from rdkit import Chem
    from rdkit.Chem.Draw import rdMolDraw2D
    mol = Chem.MolFromSmiles(s["smiles"])
    d = rdMolDraw2D.MolDraw2DCairo(W, H)
    o = d.drawOptions()
    o.setBackgroundColour((246 / 255, 249 / 255, 252 / 255, 1))
    o.bondLineWidth = 2
    o.legendFontSize = 20
    d.DrawMolecule(mol, legend=s.get("label", ""))
    d.FinishDrawing()
    return d.GetDrawingText()


def _levels(g: Svg, s: dict):
    lv = s.get("levels") or []
    es = [float(x.get("e", 0)) for x in lv] or [0]
    lo, hi = min(es), max(es)
    for x in lv:
        y = 270 - (float(x.get("e", 0)) - lo) / ((hi - lo) or 1) * 220
        g.line(150, y, 330, y, INK, 2.6)
        g.text(340, y, x.get("label", ""), 15, INK, "start", 600)
    for t in s.get("transitions") or []:
        a, b = lv[int(t.get("from", 0))], lv[int(t.get("to", 0))]
        ya = 270 - (float(a.get("e", 0)) - lo) / ((hi - lo) or 1) * 220
        yb = 270 - (float(b.get("e", 0)) - lo) / ((hi - lo) or 1) * 220
        x = 190 + 30 * (s.get("transitions") or []).index(t)
        g.arrow(x, ya, x, yb, TONE["force"], 2.4)
    g.arrow(110, 285, 110, 30, SOFT, 1.6)
    g.text(100, 20, s.get("axis", "E"), 15, SOFT, "end", 500)


def _profile(g: Svg, s: dict):
    r, ts, p = float(s.get("reactant", 0.4)), float(s.get("peak", 0.9)), float(s.get("product", 0.2))
    sy = lambda v: 270 - v * 220
    d = f"M 70 {sy(r):.1f} C 150 {sy(r):.1f}, 190 {sy(ts):.1f}, 240 {sy(ts):.1f} S 330 {sy(p):.1f}, 420 {sy(p):.1f}"
    g.path(d, TONE["field"], 3)
    g.arrow(50, 285, 50, 24, SOFT, 1.6)
    g.arrow(40, 280, 460, 280, SOFT, 1.6)
    g.text(58, 18, s.get("y_label", "Energy"), 14, SOFT, "start", 500)
    g.text(456, 298, s.get("x_label", "Reaction progress"), 14, SOFT, "end", 500)
    g.text(90, sy(r) - 16, s.get("reactant_label", "Reactants"), 14, INK, "start", 600)
    g.text(400, sy(p) - 16, s.get("product_label", "Products"), 14, INK, "end", 600)
    if s.get("peak_label"):
        g.text(240, sy(ts) - 18, s["peak_label"], 14, INK, weight=600)
    if s.get("ea_label"):
        g.arrow(180, sy(r), 180, sy(ts), TONE["force"], 2)
        g.text(172, (sy(r) + sy(ts)) / 2, s["ea_label"], 14, TONE["force"], "end", 600)


# ---------------------------------------------------------------- general
def _box(g: Svg, x, y, w, h, s, fill="#FFFFFF", size=14, n=18):
    """Text auto-fits its box: wrapped to the box width, the font shrinks (down to 10) until every line fits."""
    g.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" fill="{fill}" stroke="{INK}" stroke-width="1.6"/>')
    g.see(x, y, x + w, y + h)
    while True:
        n = max(4, int((w - 12) / (size * 0.6)))
        lines = _wrap(s, n)
        fits = len(lines) * (size + 3) <= h - 6 and all(text_width(ln, size) <= w - 10 for ln in lines)
        if fits or size <= 10:
            break
        size -= 1
    if not fits:  # root (iteration 90): text cut off in its box is a gate failure, never silently truncated
        g.overflow = getattr(g, "overflow", []) + [f"text does not fit its box ({len(lines)} lines at {size}px in {w:.0f}x{h:.0f}): {s[:40]!r}"]
    for i, ln in enumerate(lines):
        g.text(x + w / 2, y + h / 2 + (i - (len(lines) - 1) / 2) * (size + 3), ln, size, INK, weight=600)


def _flow(g: Svg, s: dict):
    st = (s.get("steps") or [])[:5]
    n = len(st) or 1
    bw = min(150, (440 - (n - 1) * 26) / n) if n > 3 else 120
    if n <= 3:
        for i, t in enumerate(st):
            y = 30 + i * (260 / n)
            _box(g, 120, y, 240, 260 / n - 24, t, n=26)
            if i:
                g.arrow(240, y - 22, 240, y - 4, INK, 2)
    else:
        for i, t in enumerate(st):
            x = 20 + i * (bw + 26)
            _box(g, x, 120, bw, 90, t, size=13, n=int(bw / 8))
            if i:
                g.arrow(x - 24, 165, x - 4, 165, INK, 2)


GLYPH_NAME = {"bio": "BIOLOGY", "chem": "CHEMISTRY", "phy": "PHYSICS", "math": "MATHS"}


def _glyph(g: Svg, x: float, y: float, subj: str):
    """A small subject glyph (leaf, flask, atom, sigma) in a 30 px disc."""
    g.add(f'<circle cx="{x}" cy="{y}" r="15" fill="#EEF2F7" stroke="{SOFT}" stroke-width="1.2"/>')
    if subj == "bio":
        g.add(f'<path d="M{x - 7},{y + 6} C{x - 7},{y - 6} {x + 3},{y - 9} {x + 8},{y - 8} C{x + 8},{y + 2} {x + 1},{y + 8} {x - 7},{y + 6} Z" fill="#16A34A"/>'
              f'<path d="M{x - 6},{y + 5} L{x + 5},{y - 5}" stroke="#FFFFFF" stroke-width="1.3"/>')
    elif subj == "chem":
        g.add(f'<path d="M{x - 3},{y - 9} L{x + 3},{y - 9} L{x + 3},{y - 2} L{x + 8},{y + 8} L{x - 8},{y + 8} L{x - 3},{y - 2} Z" fill="#0EA5E9" stroke="{INK}" stroke-width="1"/>')
    elif subj == "phy":
        g.add(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#7C3AED"/>'
              f'<ellipse cx="{x}" cy="{y}" rx="10" ry="4" fill="none" stroke="#7C3AED" stroke-width="1.3"/>'
              f'<ellipse cx="{x}" cy="{y}" rx="10" ry="4" fill="none" stroke="#7C3AED" stroke-width="1.3" transform="rotate(60 {x} {y})"/>'
              f'<ellipse cx="{x}" cy="{y}" rx="10" ry="4" fill="none" stroke="#7C3AED" stroke-width="1.3" transform="rotate(-60 {x} {y})"/>')
    else:
        g.add(f'<text x="{x}" y="{y + 1}" font-family="DejaVu Sans" font-size="18" font-weight="700" fill="#DC2626" text-anchor="middle" dominant-baseline="central">Σ</text>')


def _keyfact(g: Svg, s: dict):
    """Root (iteration 97): ONE typographic key-fact panel - the key term large, one highlighted chip with the card's key number,
    fact or contrast, and a small subject glyph. Never the title as a box, never a plain core sentence."""
    term, chip, subj = str(s.get("term") or "").strip(), str(s.get("chip") or "").strip(), str(s.get("subject") or "")
    g.add(f'<rect x="40" y="24" width="400" height="292" rx="22" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>')
    g.see(40, 24, 440, 316)
    _glyph(g, 76, 60, subj)
    g.text(98, 60, GLYPH_NAME.get(subj, "KEY IDEA"), 11, SOFT, "start", 800)
    term = re.sub(r"\(([^()]*)\)", lambda m: "(" + m.group(1).replace(" ", "") + ")", term)  # never wrap inside a bracket
    gist = str(s.get("gist") or "").strip()
    if not chip and gist:  # root (iteration 101): no typed chip - the key term large, the WHOLE gist below as wrapped plain text
        size = 28
        while True:
            lines = _wrap(term, max(6, int(340 / (size * 0.58))))
            if (len(lines) <= 2 and all(text_width(ln, size) <= 350 for ln in lines)) or size <= 16:
                break
            size -= 2
        y0 = 112 - (len(lines) - 1) * (size + 6) / 2
        for k, ln in enumerate(lines):
            g.text(240, y0 + k * (size + 6), ln, size, INK, weight=800)
        gs = 16
        while True:
            gl = _wrap(gist, max(10, int(350 / (gs * 0.52))))
            if (all(text_width(ln, gs) <= 350 for ln in gl) and len(gl) * (gs + 6) <= 132) or gs <= 10:
                break
            gs -= 1
        top = 176 + max(0, (132 - len(gl) * (gs + 6)) / 2)
        for k, ln in enumerate(gl):
            g.text(240, top + k * (gs + 6) + gs, ln, gs, INK, weight=500)
        return
    size = 32
    while True:
        lines = _wrap(term, max(6, int(340 / (size * 0.58))))
        if (len(lines) <= (2 if size > 22 else 3) and all(text_width(ln, size) <= 350 for ln in lines)) or size <= 16:
            break
        size -= 2
    y0 = 146 - (len(lines) - 1) * (size + 6) / 2
    for k, ln in enumerate(lines):
        g.text(240, y0 + k * (size + 6), ln, size, INK, weight=800)
    if chip:
        cs = 17
        while text_width(chip, cs) > 330 and cs > 11:
            cs -= 1
        w = min(360, text_width(chip, cs) + 36)
        g.add(f'<rect x="{240 - w / 2:.1f}" y="232" width="{w:.1f}" height="44" rx="22" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>')
        g.text(240, 254, chip, cs, "#92400E", weight=800)


def _cardface(g: Svg, s: dict):
    """Root (iteration 93): the honest last resort - the card's own title in one box (plus its gist when it is a whole phrase).
    Never empty, never cut: the box text wraps with real font metrics."""
    if s.get("term"):
        return _keyfact(g, s)
    t, sub = str(s.get("title") or "").strip(), str(s.get("line") or "").strip()
    if sub:  # root (iteration 96): ONE card face - a tinted title band over the gist, no arrow (it is not a sequence)
        g.add(f'<rect x="50" y="30" width="380" height="286" rx="18" fill="#FFFFFF" stroke="{INK}" stroke-width="2"/>')
        g.see(50, 30, 430, 316)
        _box(g, 64, 44, 352, 104, t, fill="#E8F0FA", size=17)
        _box(g, 64, 160, 352, 142, sub, size=14)
    else:
        _box(g, 60, 90, 360, 160, t, size=18)


def _cycle(g: Svg, s: dict):
    st = (s.get("steps") or [])[:6]
    n = len(st) or 1
    for i, t in enumerate(st):
        a = math.pi / 2 - 2 * math.pi * i / n
        x, y = 240 + 160 * math.cos(a), 160 - 105 * math.sin(a)
        _box(g, x - 66, y - 26, 132, 52, t, size=13, n=17)
        a2 = a - 2 * math.pi / n * 0.5
        g.arrow(240 + 165 * math.cos(a - 0.35), 160 - 110 * math.sin(a - 0.35), 240 + 165 * math.cos(a2 - 0.25), 160 - 110 * math.sin(a2 - 0.25), SOFT, 2)


def _compare(g: Svg, s: dict):
    cols = (s.get("cols") or [])[:3]
    rows = (s.get("rows") or [])[:4]
    nc = len(cols) or 1
    cw = 440 / nc
    for j, c in enumerate(cols):
        _box(g, 20 + j * cw, 18, cw - 8, 44, c, "#DCE6F0", 15, int(cw / 9))
    rh = min(58, 236 / max(1, len(rows)))
    for i, r in enumerate(rows):
        for j in range(nc):
            _box(g, 20 + j * cw, 72 + i * rh, cw - 8, rh - 8, (r + [""] * nc)[j], size=13, n=int(cw / 8))


def _tree(g: Svg, s: dict):
    _box(g, 160, 20, 160, 50, s.get("root", ""), "#DCE6F0", 15)
    kids = (s.get("children") or [])[:4]
    n = len(kids) or 1
    for i, k in enumerate(kids):
        x = 20 + i * (440 / n)
        w = 440 / n - 12
        g.line(240, 70, x + w / 2, 120, SOFT, 1.6)
        _box(g, x, 120, w, 50, k.get("label", "") if isinstance(k, dict) else k, size=13, n=int(w / 8))
        sub = (k.get("children") or [])[:3] if isinstance(k, dict) else []
        for m, c in enumerate(sub):
            g.line(x + w / 2, 170, x + w / 2, 186 + m * 44, SOFT, 1.2)
            _box(g, x + 6, 186 + m * 44, w - 12, 36, c, "#FFFFFF", 12, int(w / 7.5))


def _timeline(g: Svg, s: dict):
    ev = (s.get("events") or [])[:5]
    g.line(30, 160, 450, 160, INK, 2.4)
    n = len(ev) or 1
    for i, e in enumerate(ev):
        x = 50 + i * (380 / max(1, n - 1)) if n > 1 else 240
        g.circle(x, 160, 7, INK, INK)
        g.text(x, 136, e.get("t", ""), 15, TONE["field"], weight=700)
        for k, ln in enumerate(_wrap(e.get("label", ""), 14)[:3]):
            g.text(x, 186 + k * 18, ln, 13, INK, weight=500)


def _venn(g: Svg, s: dict):
    g.circle(185, 160, 115, "#1F5FAD", TONE["field"], 2)
    g.circle(295, 160, 115, "#C0392B", TONE["force"], 2)
    g.parts[-2] = g.parts[-2].replace('fill="#1F5FAD"', 'fill="#1F5FAD" fill-opacity="0.12"')
    g.parts[-1] = g.parts[-1].replace('fill="#C0392B"', 'fill="#C0392B" fill-opacity="0.12"')
    for x, key, n in ((120, "a", 12), (240, "both", 9), (360, "b", 12)):
        for k, ln in enumerate(_wrap(s.get(key, ""), n)[:4]):
            g.text(x, 140 + k * 18, ln, 13, INK, weight=600)
    g.text(150, 30, s.get("a_title", ""), 15, TONE["field"], weight=700)
    g.text(330, 30, s.get("b_title", ""), 15, TONE["force"], weight=700)


def _pair(g: Svg, s: dict):
    """Newton's third law, drawn by code: F_AB acts ON A (by B), F_BA acts ON B (by A); equal, opposite, on different bodies.
    contact / push: an exploded view - each force starts at ITS body's contact face and points away from the other body;
    attract (gravity, magnet, string): each force points toward the other body. stack: A rests on B (vertical contact pair)."""
    kind = s.get("kind", "contact")
    attract = kind in ("attract", "gravity", "magnet", "tension", "string")
    la, lb = s.get("a", "A"), s.get("b", "B")
    if s.get("stack"):
        _ground(g, 60, 420, 290)
        _block(g, 240, 250, 220, 70, "", "#F2E3D3")
        g.text(230, 266, lb, 15, INK)
        _block(g, 240, 185, 150, 60, "", "#DCE6F0")  # resting on B: A's bottom face is B's top face (y = 215)
        g.text(252, 178, la, 15, INK)
        g.arrow(180, 213, 180, 140, TONE["field"])  # on A (top, blue) by B: up, from the contact face, left of A's name
        g.text(120, 150, s.get("label_a", "F_AB"), 16, TONE["field"], avoid=True)
        g.arrow(330, 217, 330, 284, TONE["accel"])  # on B (orange) by A: down, from the contact face, right of B's name
        g.text(400, 250, s.get("label_b", "F_BA"), 16, TONE["accel"], avoid=True)
        g.text(240, 60, s.get("note", "F_AB = −F_BA, on different bodies"), 15, SOFT, weight=500, avoid=True)
        return
    big = kind == "gravity" and s.get("b_big", True)
    ya = 190
    if kind in ("contact", "push"):
        xa, xb = 170, 310  # faces at 214 | 266: a gap shows the two bodies apart (exploded view)
        g.line(20, ya + 32, 460, ya + 32, INK, 2.0)
        for x, lab, fill in ((xa, la, "#DCE6F0"), (xb, lb, "#F2E3D3")):
            g.add(f'<rect x="{x - 44:.1f}" y="{ya - 32:.1f}" width="88" height="64" rx="6" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
            g.see(x - 46, ya - 34, x + 46, ya + 34)
            g.text(x, ya + 14, lab, 14, INK)
        g.line(240, ya - 44, 240, ya + 32, SOFT, 1.2, dash=True)
        g.arrow(xa + 44, ya - 12, xa - 30, ya - 12, TONE["field"])  # on A (blue): from its contact face, away from B
        g.text(xa - 10, ya - 52, s.get("label_a", "F_AB"), 16, TONE["field"], avoid=True)
        g.arrow(xb - 44, ya - 12, xb + 30, ya - 12, TONE["accel"])  # on B (orange): from its contact face, away from A
        g.text(xb + 10, ya - 52, s.get("label_b", "F_BA"), 16, TONE["accel"], avoid=True)
        g.text(240, 70, s.get("note", "F_AB = −F_BA, on different bodies"), 15, SOFT, weight=500, avoid=True)
        return
    xa, xb = 130, 350
    ra, rb = 34, (60 if big else 34)
    g.circle(xa, ya, ra, "#DCE6F0", TONE["field"], 2.2)
    g.text(xa, ya + ra + 34, la, 14, INK)
    g.circle(xb, ya, rb, "#F2E3D3", TONE["accel"], 2.2)
    g.text(xb, ya + rb + 34, lb, 14, INK)
    if kind in ("tension", "string"):
        g.line(xa + ra, ya, xb - rb, ya, INK, 1.8)
    if kind in ("repel", "like"):  # like charges / like poles: each force on its own body, pointing AWAY from the other body
        g.arrow(xa - ra, ya, xa - ra - 70, ya, TONE["field"])
        g.text(xa - ra - 36, ya - 24, s.get("label_a", "F_AB"), 16, TONE["field"], avoid=True)
        g.arrow(xb + rb, ya, xb + rb + 70, ya, TONE["accel"])
        g.text(xb + rb + 36, ya - 24, s.get("label_b", "F_BA"), 16, TONE["accel"], avoid=True)
        g.text(240, 70, s.get("note", "like → repel: F_AB = −F_BA"), 15, SOFT, weight=500, avoid=True)
        return
    # each force drawn ON its own body: tail at that body's centre, in that body's colour, pointing toward the other body
    g.arrow(xa, ya - 10, xa + ra + 56, ya - 10, TONE["field"])
    g.text(xa + ra + 30, ya - 34, s.get("label_a", "F_AB"), 16, TONE["field"], avoid=True)
    g.arrow(xb, ya + 10, xb - rb - 56, ya + 10, TONE["accel"])
    g.text(xb - rb - 30, ya + 34, s.get("label_b", "F_BA"), 16, TONE["accel"], avoid=True)
    g.text(240, 70, s.get("note", "F_AB = −F_BA, on different bodies"), 15, SOFT, weight=500, avoid=True)


def _rope(g: Svg, s: dict):
    """A heavy rope pulled along a smooth floor, drawn by code: F at the front end; at a point P a distance x from the rear end the
    tension T(x) pulls the rear part forward (it is the only horizontal force on it), so T grows from 0 at the rear to F at the front."""
    y = 200
    _ground(g, 40, 440, y + 14)
    g.path(f"M90,{y} C150,{y - 6} 210,{y + 6} 270,{y} S350,{y - 6} 380,{y}", "#8A5A2B", 9)
    g.see(86, y - 10, 384, y + 10)
    g.segs.append((86, y, 384, y))
    g.arrow(390, y, 460, y, TONE["force"])
    g.text(430, y - 24, s.get("force", "F"), 17, TONE["force"], avoid=True)
    px = 90 + 290 * float(s.get("at", 0.5))
    g.circle(px, y, 6, INK, INK)
    g.text(px, y + 34, "P", 15, INK, italic=True)
    g.arrow(px - 4, y - 26, px - 74, y - 26, TONE["field"])  # on the front part at P: backward
    g.arrow(px + 4, y - 50, px + 74, y - 50, TONE["accel"])  # on the rear part at P: forward
    g.text(px - 96, y - 26, s.get("t_front", "T on front"), 13, TONE["field"], avoid=True)
    g.text(px + 104, y - 50, s.get("t_rear", "T on rear"), 13, TONE["accel"], avoid=True)
    g.line(90, y + 52, px, y + 52, SOFT, 1.2)
    g.text((90 + px) / 2, y + 66, "x", 15, SOFT, italic=True, avoid=True)
    g.text(240, 70, s.get("note", "T(x) = (M x / L) a"), 15, SOFT, weight=500, avoid=True)


def _rolling(g: Svg, s: dict):
    """Rolling friction, drawn by code: the ball and floor deform a little, so the normal reaction N acts slightly AHEAD of the
    lowest point; a small rolling friction f_r opposes the motion; v forward, mg down at the centre."""
    cx, cy, r = 220, 170, 60
    y = cy + r
    g.path(f"M40,{y} L{cx - 40},{y} Q{cx},{y + 8} {cx + 40},{y} L440,{y}", INK, 2.2)
    for x in range(46, 440, 18):
        g.line(x, y + 4, x - 10, y + 14, SOFT, 1.2)
    g.circle(cx, cy, r, "#DCE6F0")
    g.solid.append((cx - r, cy - r, cx + r, cy + r))
    g.arrow(cx + r + 10, cy - 30, cx + r + 80, cy - 30, TONE["velocity"], 2.4, dash=True)
    g.text(cx + r + 96, cy - 30, s.get("v", "v"), 16, TONE["velocity"], italic=True, avoid=True)
    g.arrow(cx, cy, cx, cy + r + 54, TONE["force"])
    g.text(cx - 30, cy + r + 50, s.get("weight", "mg"), 16, TONE["force"], avoid=True)
    nx = cx + 22
    g.arrow(nx, y + 2, nx, y - 92, TONE["field"])
    g.text(nx + 22, y - 96, s.get("normal", "N"), 17, TONE["field"], italic=True, avoid=True)
    g.arrow(cx - 6, y + 22, cx - 60, y + 22, TONE["force"], 2.4)
    g.text(cx - 84, y + 26, s.get("friction", "f_r"), 16, TONE["force"], italic=True, avoid=True)
    g.text(240, 60, s.get("note", "N acts slightly ahead of the lowest point"), 14, SOFT, weight=500, avoid=True)


def _axes3d(g: Svg, s: dict):
    """Equilibrium in three dimensions, drawn by code: x, y, z axes (oblique view), a force F with its dashed components Fx, Fy, Fz."""
    ox, oy = 220, 210
    ax = {"x": (-0.7, 0.55), "y": (1.0, 0.0), "z": (0.0, -1.0)}
    for k, (ux, uy) in ax.items():
        g.arrow(ox, oy, ox + ux * 170, oy + uy * 170, SOFT, 1.4)
        g.text(ox + ux * 186, oy + uy * 186, k, 15, SOFT, italic=True)
    fx, fy, fz = (float(v) for v in s.get("f", (0.5, 0.8, 0.7)))
    px, py = ox + (ax["x"][0] * fx + fy) * 120, oy + (ax["x"][1] * fx) * 120
    tx, ty = px, py - fz * 120
    g.line(ox, oy, ox + ax["x"][0] * fx * 120, oy + ax["x"][1] * fx * 120, TONE["field"], 2.2, dash=True)
    g.line(ox + ax["x"][0] * fx * 120, oy + ax["x"][1] * fx * 120, px, py, TONE["field"], 2.2, dash=True)
    g.line(px, py, tx, ty, TONE["field"], 2.2, dash=True)
    g.arrow(ox, oy, tx, ty, TONE["force"], 3.2)
    g.text(tx + 18, ty - 10, s.get("label", "F"), 18, TONE["force"], italic=True, avoid=True)
    g.text(ox + ax["x"][0] * fx * 60 - 22, oy + ax["x"][1] * fx * 60 + 8, "F_x", 15, TONE["field"], avoid=True)
    g.text((ox + ax["x"][0] * fx * 120 + px) / 2, py + 18, "F_y", 15, TONE["field"], avoid=True)
    g.text(px + 26, (py + ty) / 2, "F_z", 15, TONE["field"], avoid=True)
    g.text(240, 40, s.get("note", "ΣF_x = 0, ΣF_y = 0, ΣF_z = 0"), 15, SOFT, weight=500, avoid=True)


def _double_incline(g: Svg, s: dict):
    """Galileo's two inclines, drawn by code: a ball released from height h on one smooth incline rises to the same height h on
    the other; the smaller the second angle θ, the longer the path d = h / sin θ."""
    th = math.radians(float(s.get("angle", 15)))
    y0, h = 260, 110
    _ground(g, 30, 460, y0)
    g.poly([(40, y0 - h), (150, y0), (40, y0)], "#EEF2F6", INK, 2)
    run_ = min(300, h / math.tan(th))
    g.poly([(170, y0), (170 + run_, y0 - h), (170 + run_, y0)], "#EEF2F6", INK, 2)
    g.circle(52, y0 - h - 10, 10, "#DCE6F0")
    g.circle(170 + run_ - 10, y0 - h - 10, 10, "#F2E3D3", SOFT, 1.6, dash=True)
    g.line(30, y0 - h, 470, y0 - h, SOFT, 1.2, dash=True)
    g.line(20, y0 - h, 20, y0, SOFT, 1.4)
    g.text(10, y0 - h / 2, s.get("h", "h"), 16, SOFT, italic=True)
    ux, uy = math.cos(th), -math.sin(th)
    mx, my = 170 + run_ / 2, y0 - h / 2
    g.text(mx - 18 * uy * -1 - 10, my - 22, s.get("d", "d = h / sin θ"), 15, TONE["field"], avoid=True)
    r = 46
    g.path(f"M{170 + r:.1f},{y0:.1f} A{r},{r} 0 0,0 {170 + r * ux:.1f},{y0 + r * uy:.1f}", SOFT, 1.6)
    g.text(170 + (r + 16) * math.cos(th / 2), y0 - (r + 12) * math.sin(th / 2), s.get("theta", "θ"), 16, SOFT, italic=True, avoid=True)
    g.text(240, y0 - h - 34, s.get("note", "same height h on both sides"), 14, SOFT, weight=500, avoid=True)


def _movable_pulley(g: Svg, s: dict):
    """A movable pulley, drawn by code: the string is fixed to the ceiling, passes under the movable pulley (carrying A), over a
    fixed pulley and down to B. Two string segments pull A's pulley up (2T), one pulls B (T); B moves down a, A rises a/2."""
    g.line(110, 30, 360, 30, INK, 2.2)
    for x in range(116, 360, 14):
        g.line(x, 30, x - 8, 21, SOFT, 1.2)
    g.line(300, 30, 300, 62, INK, 1.6)
    g.circle(300, 80, 18, "#DCE6F0")
    g.circle(180, 170, 18, "#DCE6F0")
    g.solid += [(282, 62, 318, 98), (162, 152, 198, 188)]
    g.line(162, 30, 162, 170, INK, 1.8)
    g.line(198, 170, 198, 80, INK, 1.8)
    g.path("M198,80 A51,51 0 0,1 282,80", INK, 1.8)
    g.line(282, 80, 282, 80, INK, 1.8)
    g.line(318, 80, 318, 196, INK, 1.8)
    g.line(180, 188, 180, 206, INK, 1.8)
    g.add(f'<rect x="150" y="206" width="60" height="44" rx="6" fill="#F2E3D3" stroke="{INK}" stroke-width="2"/>')
    g.add(f'<rect x="292" y="196" width="52" height="44" rx="6" fill="#DCE6F0" stroke="{INK}" stroke-width="2"/>')
    g.see(150, 206, 210, 250)
    g.see(292, 196, 344, 240)
    g.solid += [(150, 206, 210, 250), (292, 196, 344, 240)]
    g.text(180, 228, s.get("a", "A"), 15, INK, italic=True)
    g.text(318, 218, s.get("b", "B"), 15, INK, italic=True)
    for x in (162, 198):  # the two segments that hold A's pulley: T each, 2T in all
        g.arrow(x, 146, x, 104, TONE["force"])
    g.text(130, 116, s.get("t2", "2T on A"), 15, TONE["force"], avoid=True)
    g.arrow(180, 252, 180, 302, TONE["force"])
    g.text(214, 296, s.get("wa", "m_A g"), 15, TONE["force"], avoid=True)
    g.arrow(330, 194, 330, 140, TONE["force"])
    g.text(352, 136, "T", 16, TONE["force"], italic=True, avoid=True)
    g.arrow(318, 242, 318, 300, TONE["force"])
    g.text(352, 292, s.get("wb", "m_B g"), 15, TONE["force"], avoid=True)
    g.arrow(372, 200, 372, 250, TONE["velocity"], 2.4, dash=True)
    g.text(400, 228, s.get("acc_b", "a"), 15, TONE["velocity"], italic=True, avoid=True)
    g.arrow(124, 246, 124, 214, TONE["velocity"], 2.4, dash=True)
    g.text(100, 196, s.get("acc_a", "a/2"), 15, TONE["velocity"], italic=True, avoid=True)


def _coin_card(g: Svg, s: dict):
    """Inertia of rest, drawn by code: a card flicked off a glass moves away; the coin on it gets (almost) no horizontal force,
    stays where it was and drops into the glass."""
    g.poly([(190, 300), (290, 300), (304, 150), (176, 150)], "#FFFFFF", INK, 2)  # the glass
    g.line(150, 304, 330, 304, INK, 2)
    g.add('<rect x="250" y="140" width="150" height="8" rx="2" fill="#F2E3D3" stroke="#1F2A37" stroke-width="1.6"/>')  # the card, flicked right
    g.see(250, 138, 402, 150)
    g.solid.append((250, 140, 400, 148))
    g.text(325, 170, s.get("card", "card"), 13, SOFT, weight=500)
    g.arrow(408, 144, 460, 144, TONE["velocity"], 2.4)
    g.text(436, 124, s.get("v", "v_card"), 15, TONE["velocity"], italic=True, avoid=True)
    g.add('<ellipse cx="240" cy="128" rx="22" ry="6" fill="#E8C66A" stroke="#1F2A37" stroke-width="1.6"/>')  # the coin
    g.see(216, 120, 264, 136)
    g.solid.append((218, 122, 262, 134))
    g.text(240, 100, s.get("coin", "coin"), 13, SOFT, weight=500)
    g.arrow(240, 136, 240, 200, TONE["force"])  # weight ON the coin, from the coin
    g.text(262, 196, s.get("weight", "mg"), 16, TONE["force"], avoid=True)
    g.line(222, 140, 222, 240, SOFT, 1.4, dash=True)
    g.text(240, 60, s.get("note", "coin stays at rest, then falls in"), 14, SOFT, weight=500, avoid=True)


def _rocket(g: Svg, s: dict):
    """Rocket propulsion, drawn by code: gas ejected down at v_rel, thrust on the rocket up (F = v_rel dm/dt)."""
    g.path("M240,40 L268,90 L268,220 L212,220 L212,90 Z", INK, 2, "#DCE6F0")
    g.poly([(212, 190), (190, 228), (212, 220)], "#F2E3D3", INK, 1.6)
    g.poly([(268, 190), (290, 228), (268, 220)], "#F2E3D3", INK, 1.6)
    g.see(188, 38, 292, 230)
    g.solid.append((212, 40, 268, 220))
    g.text(240, 150, s.get("mass", "m"), 16, INK, italic=True)
    for dx in (-14, 0, 14):
        g.line(240 + dx, 232, 240 + dx * 1.8, 280, TONE["accel"], 1.6, dash=True)
    g.arrow(310, 236, 310, 300, TONE["velocity"], 2.4)
    g.text(350, 270, s.get("v_rel", "v_rel"), 16, TONE["velocity"], italic=True, avoid=True)
    g.text(150, 270, s.get("gas", "dm/dt ejected"), 14, SOFT, weight=500, avoid=True)
    g.arrow(310, 170, 310, 90, TONE["force"])
    g.text(372, 120, s.get("thrust", "F = v_rel dm/dt"), 16, TONE["force"], avoid=True)
    if s.get("gravity"):
        g.arrow(170, 120, 170, 190, TONE["force"])
        g.text(146, 184, "mg", 16, TONE["force"], avoid=True)


def _lean(g: Svg, s: dict):
    """A cyclist leaning into a turn, drawn by code: the bike + rider lean at θ to the vertical toward the centre; at the contact
    point N acts up and friction f points to the centre; mg acts down at the centre of gravity."""
    th = math.radians(float(s.get("angle", 30)))
    cx, cy = 300, 280
    _ground(g, 80, 440, cy)
    L = 170
    gx, gy = cx - L * math.sin(th), cy - L * math.cos(th)
    g.line(cx, cy, gx, gy, INK, 6)  # the leaning bike + rider
    g.circle(gx, gy, 14, "#DCE6F0")
    g.solid.append((gx - 14, gy - 14, gx + 14, gy + 14))
    g.text(gx - 30, gy - 16, s.get("cg", "G (centre of gravity)"), 13, SOFT, weight=500, avoid=True)
    g.line(cx, cy, cx, cy - 150, SOFT, 1.4, dash=True)
    r = 56
    g.path(f"M{cx:.1f},{cy - r:.1f} A{r},{r} 0 0,0 {cx - r * math.sin(th):.1f},{cy - r * math.cos(th):.1f}", SOFT, 1.6)
    g.text(cx - 84 * math.sin(th / 2), cy - 84 * math.cos(th / 2), s.get("theta", "θ"), 16, SOFT, italic=True, avoid=True)
    g.arrow(cx + 14, cy - 4, cx + 14, cy - 100, TONE["force"])
    g.text(cx + 36, cy - 96, s.get("normal", "N"), 18, TONE["force"], italic=True, avoid=True)
    g.arrow(cx - 4, cy + 14, cx - 96, cy + 14, TONE["force"])
    g.text(cx - 112, cy + 18, s.get("friction", "f"), 18, TONE["force"], italic=True, avoid=True)
    g.arrow(gx, gy + 16, gx, gy + 92, TONE["force"])
    g.text(gx - 30, gy + 86, s.get("weight", "mg"), 17, TONE["force"], avoid=True)
    g.text(120, 70, s.get("centre", "← to centre of turn"), 14, SOFT, weight=500, avoid=True)


def _atwood(g: Svg, s: dict):
    """An Atwood machine drawn by code: one pulley, a mass on each side, T up on both, weights down, accelerations opposite."""
    px, py, r = 240, 70, 44
    g.line(170, 34, 310, 34, INK, 2.2)
    g.line(px, 34, px, py, INK, 1.8)
    g.circle(px, py, r, "#FFFFFF")
    g.circle(px, py, 3, INK, INK)
    m1, m2 = s.get("m1", "m₁"), s.get("m2", "m₂")
    heavy = s.get("heavier", "m2")
    for side, lab, y in ((-1, m1, 220 if heavy == "m2" else 250), (1, m2, 250 if heavy == "m2" else 220)):
        x = px + side * r
        g.line(x, py, x, y - 24, INK, 1.8)
        g.add(f'<rect x="{x - 26:.1f}" y="{y - 24:.1f}" width="52" height="48" rx="5" fill="{"#DCE6F0" if side < 0 else "#F2E3D3"}" stroke="{INK}" stroke-width="2"/>')
        g.see(x - 28, y - 26, x + 28, y + 26)
        g.text(x, y, lab, 15, INK, italic=True)
        g.arrow(x + side * 34, y - 4, x + side * 34, y - 64, TONE["force"])
        g.text(x + side * 50, y - 60, s.get("tension", "T"), 16, TONE["force"], italic=True, avoid=True)
        g.arrow(x + side * 34, y + 8, x + side * 34, y + 70, TONE["force"])
        g.text(x + side * 56, y + 66, f"{lab}g", 16, TONE["force"], avoid=True)
        if s.get("show_a", True):
            down = (side > 0) == (heavy == "m2")
            g.arrow(x + side * 64, y + (-22 if down else 22), x + side * 64, y + (22 if down else -22), TONE["accel"], 2.4, dash=True)
            g.text(x + side * 78, y, "a", 15, TONE["accel"], italic=True, avoid=True)


def _ground(g: Svg, x0, x1, y):
    g.line(x0, y, x1, y, INK, 2.2)
    for x in range(int(x0) + 6, int(x1), 18):
        g.line(x, y + 2, x - 10, y + 12, SOFT, 1.2)


def _block(g: Svg, x, y, w, h, lab, fill="#DCE6F0"):
    g.add(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
    g.see(x - w / 2 - 2, y - h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2)
    g.solid.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    if lab:
        g.text(x, y, lab, 15, INK, italic=bool(re.fullmatch(r"[A-Za-z]\S{0,2}", lab)))


def _walk(g: Svg, s: dict):
    """Walking / friction on a foot, drawn by code: the foot pushes the ground BACK (on the ground), static friction pushes the
    foot FORWARD (on the foot) - a third-law pair on two different bodies; the person moves forward."""
    fwd = 1 if s.get("forward", "right") == "right" else -1
    y = 230
    _ground(g, 40, 440, y)
    g.text(400 if fwd > 0 else 80, y + 30, s.get("ground", "ground"), 14, SOFT, weight=500)
    # a shoe: sole on the ground, toe in the walking direction
    x = 240
    pts = [(x - 70 * fwd, y), (x + 60 * fwd, y), (x + 70 * fwd, y - 12), (x + 40 * fwd, y - 34), (x - 10 * fwd, y - 40),
           (x - 30 * fwd, y - 96), (x - 70 * fwd, y - 96), (x - 70 * fwd, y)]
    g.poly(pts, "#F2E3D3", INK, 2)
    g.solid.append((min(p[0] for p in pts), y - 96, max(p[0] for p in pts), y))
    g.text(x - 50 * fwd, y - 82, s.get("foot", "foot"), 14, INK, weight=500)
    # friction ON the foot: forward, drawn just above the sole; push ON the ground: backward, drawn just below it
    g.arrow(x - 10 * fwd, y - 8, x + 110 * fwd, y - 8, TONE["force"])
    g.text(x + 150 * fwd, y - 26, s.get("label_foot", "f on foot"), 16, TONE["force"], avoid=True)
    g.arrow(x + 10 * fwd, y + 22, x - 110 * fwd, y + 22, TONE["field"])
    g.text(x - 150 * fwd, y + 40, s.get("label_ground", "push on ground"), 16, TONE["field"], avoid=True)
    if s.get("note"):
        g.text(240, y - 190, s["note"], 14, SOFT, weight=500, avoid=True)
    g.arrow(x - 90 * fwd, y - 130, x + 40 * fwd, y - 130, TONE["velocity"], 2.4, dash=True)
    g.text(x + 60 * fwd, y - 146, s.get("motion", "motion"), 14, TONE["velocity"], weight=500, avoid=True)


def _conical(g: Svg, s: dict):
    """A conical pendulum, drawn by code: string at θ to the vertical, bob on a horizontal circle of radius r, tension along the
    string toward the support, weight down; T cos θ balances mg, T sin θ points to the circle's centre."""
    th = math.radians(float(s.get("angle", 30)))
    px, py, L = 240, 30, 190
    g.line(190, py, 290, py, INK, 2.2)
    for x in range(196, 290, 14):
        g.line(x, py, x - 8, py - 9, SOFT, 1.2)
    bx, by = px + L * math.sin(th), py + L * math.cos(th)
    g.line(px, py, px, by + 24, SOFT, 1.4, dash=True)  # the vertical axis
    g.ellipse(px, by, L * math.sin(th), 22)
    g.see(px - L * math.sin(th), by - 22, px + L * math.sin(th), by + 22)
    g.line(px, py, bx, by, INK, 1.8)
    r_ = 26
    g.path(f"M{px:.1f},{py + 40:.1f} A40,40 0 0,0 {px + 40 * math.sin(th):.1f},{py + 40 * math.cos(th):.1f}", SOFT, 1.6)
    g.text(px + 52 * math.sin(th / 2), py + 54 * math.cos(th / 2), s.get("theta", "θ"), 16, SOFT, italic=True, avoid=True)
    g.line(px, by, bx - 14, by, SOFT, 1.2, dash=True)
    g.text((px + bx) / 2, by + 14, s.get("radius", "r"), 15, SOFT, italic=True, avoid=True)
    g.circle(bx, by, 14, "#DCE6F0")
    g.solid.append((bx - 14, by - 14, bx + 14, by + 14))
    ux, uy = (px - bx) / L, (py - by) / L
    g.arrow(bx + ux * 16, by + uy * 16, bx + ux * 96, by + uy * 96, TONE["force"])
    g.text(bx + ux * 96 + 18, by + uy * 96 + 4, s.get("tension", "T"), 18, TONE["force"], italic=True, avoid=True)
    g.arrow(bx, by + 16, bx, by + 86, TONE["force"])
    g.text(bx + 24, by + 84, s.get("weight", "mg"), 17, TONE["force"], avoid=True)
    if s.get("show_a", True):
        g.arrow(bx - 18, by - 22, bx - 78, by - 22, TONE["accel"], 2.4, dash=True)  # toward the circle's centre
        g.text(bx - 100, by - 26, s.get("accel", "a_c"), 15, TONE["accel"], italic=True, avoid=True)


def _spring(g: Svg, s: dict):
    """A block on a spring, drawn by code: wall, spring, block displaced by x from the natural length; the spring force on the
    block points back toward the natural length (F = -kx): left when stretched, right when compressed."""
    stretched = s.get("state", "stretched") != "compressed"
    y = 190
    _ground(g, 30, 450, y + 32)
    g.line(40, 80, 40, y + 32, INK, 3)
    for yy in range(86, y + 32, 16):
        g.line(40, yy, 30, yy + 10, SOFT, 1.2)
    nat, dx = 250, (70 if stretched else -60)
    bx = nat + dx
    n, x0, x1 = 12, 40, bx - 34
    pts = [(x0, y)] + [(x0 + (x1 - x0) * (i + 0.5) / n, y + (12 if i % 2 else -12)) for i in range(n)] + [(x1, y)]
    g.poly(pts, close=False, c=INK, sw=1.8)
    _block(g, bx, y, 68, 56, s.get("mass", "m"))
    g.line(nat, y - 34, nat, y + 40, SOFT, 1.4, dash=True)
    g.text(nat, y - 46, s.get("natural", "natural length"), 13, SOFT, weight=500, avoid=True)
    g.line(nat, y + 50, nat, y + 74, SOFT, 1.4)
    g.arrow(nat, y + 64, nat + dx, y + 64, TONE["velocity"], 2.2)
    g.text(nat + dx / 2, y + 82, s.get("x", "x"), 16, TONE["velocity"], italic=True, avoid=True)
    d = -1 if stretched else 1  # the spring pulls a stretched block back, pushes a compressed one out
    g.arrow(bx, y - 72, bx + d * 90, y - 72, TONE["force"])
    g.text(bx + d * 90 + d * 34, y - 72, s.get("label", "F = −kx"), 16, TONE["force"], avoid=True)


def _fluid(g: Svg, s: dict):
    """A body in a fluid, drawn by code. kind buoyancy: weight down, buoyant force up (equal when floating at rest).
    kind drag: a body moving through the fluid with velocity v; the viscous / drag force opposes v."""
    kind = s.get("kind", "buoyancy")
    g.poly([(110, 60), (110, 280), (370, 280), (370, 60)], "none", INK, 2.2, close=False)
    g.add('<rect x="112" y="110" width="256" height="168" fill="#1F5FAD" fill-opacity="0.10"/>')
    g.line(112, 110, 368, 110, TONE["field"], 1.6)
    g.text(345, 126, s.get("fluid", "fluid"), 13, TONE["field"], weight=500)
    cx, cy = 240, 190
    if kind == "drag":
        g.circle(cx, cy, 20, "#F2E3D3")
        g.solid.append((cx - 20, cy - 20, cx + 20, cy + 20))
        g.arrow(cx - 30, cy + 26, cx - 30, cy + 78, TONE["velocity"], 2.4, dash=True)
        g.text(cx - 48, cy + 70, s.get("v", "v"), 16, TONE["velocity"], italic=True, avoid=True)
        g.arrow(cx, cy - 22, cx, cy - 84, TONE["force"])
        g.text(cx + 28, cy - 78, s.get("drag", "F_v"), 17, TONE["force"], avoid=True)
        g.arrow(cx, cy + 22, cx, cy + 82, TONE["force"])
        g.text(cx + 30, cy + 76, s.get("weight", "mg"), 17, TONE["force"], avoid=True)
    else:
        _block(g, cx, cy, 70, 56, s.get("body", ""), "#F2E3D3")
        g.arrow(cx - 14, cy - 30, cx - 14, cy - 98, TONE["force"])
        g.text(cx - 40, cy - 90, s.get("buoyant", "F_B"), 17, TONE["force"], avoid=True)
        g.arrow(cx + 14, cy + 30, cx + 14, cy + 96, TONE["force"])
        g.text(cx + 44, cy + 88, s.get("weight", "mg"), 17, TONE["force"], avoid=True)


def _lami(g: Svg, s: dict):
    """Three concurrent forces in equilibrium, drawn by code from their directions (degrees, 0 = right, counter-clockwise),
    with the angle between each pair marked opposite the third force (Lami: F1/sin α = F2/sin β = F3/sin γ)."""
    fs = (s.get("forces") or [{"label": "F₁", "angle": 30}, {"label": "F₂", "angle": 150}, {"label": "F₃", "angle": 270}])[:3]
    ox, oy, L = 240, 170, 110
    g.circle(ox, oy, 6, INK, INK)
    angs = []
    for f in fs:
        a = math.radians(float(f.get("angle", 0)))
        angs.append(float(f.get("angle", 0)) % 360)
        ux, uy = math.cos(a), -math.sin(a)
        g.arrow(ox + ux * 8, oy + uy * 8, ox + ux * L, oy + uy * L, TONE["force"])
        g.text(ox + ux * (L + 22), oy + uy * (L + 22), f.get("label", "F"), 17, TONE["force"], avoid=True)
    names = s.get("angle_labels") or ["γ", "α", "β"]
    order = sorted(range(len(angs)), key=lambda i: angs[i])
    for k in range(len(order)):
        a0, a1 = angs[order[k]], angs[order[(k + 1) % len(order)]]
        if a1 <= a0:
            a1 += 360
        r = 40
        p0 = (ox + r * math.cos(math.radians(a0)), oy - r * math.sin(math.radians(a0)))
        p1 = (ox + r * math.cos(math.radians(a1)), oy - r * math.sin(math.radians(a1)))
        g.path(f"M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 {1 if a1 - a0 > 180 else 0},0 {p1[0]:.1f},{p1[1]:.1f}", SOFT, 1.5)
        am = math.radians((a0 + a1) / 2)
        g.text(ox + 62 * math.cos(am), oy - 62 * math.sin(am), names[k % len(names)], 15, SOFT, italic=True, avoid=True)


DRAW = {"movable_pulley": _movable_pulley, "double_incline": _double_incline, "rope": _rope, "rolling": _rolling, "axes3d": _axes3d, "coin_card": _coin_card, "rocket": _rocket, "lean": _lean, "walk": _walk, "conical": _conical, "spring": _spring, "fluid": _fluid, "lami": _lami,"pair": _pair, "atwood": _atwood, "mechanics": _mechanics, "circle": _circle, "collision": _collision, "vectors": _vectors, "graph": _graph, "levels": _levels,
        "profile": _profile, "flow": _flow, "cardface": _cardface, "cycle": _cycle, "compare": _compare, "tree": _tree, "timeline": _timeline, "venn": _venn}


EXTRA_CHECKS: list = []  # family checks registered by kit_physics


def collisions(g: "Svg") -> list[str]:
    """Code gate (root, iteration_87) on the final layout: every label box against every other label, every line / arrow /
    curve / hatching segment and every body. A body's own name inside it is fine; anything else touching is a collision."""
    inside = lambda a, b: a[0] >= b[0] - 1 and a[1] >= b[1] - 1 and a[2] <= b[2] + 1 and a[3] <= b[3] + 1
    hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    out = list(getattr(g, "overflow", []))
    R = g.rects
    # root (iteration 94): a label that sits in a drawn box (its centre inside the rect) must fit in it, by measured width
    frames = []
    for part in g.parts:
        if part.startswith("<rect"):
            v = {k: float(x) for k, x in re.findall(r'(?<![\w-])(x|y|width|height)="(-?[\d.]+)"', part)}
            if {"x", "y", "width", "height"} <= set(v) and v["width"] <= 260 and v["height"] <= 80:  # a text box, not a shaded region / beaker / screen
                frames.append((v["x"], v["y"], v["x"] + v["width"], v["y"] + v["height"]))
    for r in R:
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        for f in frames:
            if f[0] < cx < f[2] and f[1] < cy < f[3] and (r[0] + 2 < f[0] - 1 or r[2] - 2 > f[2] + 1):
                out.append(f"label {tuple(round(v) for v in r)} is wider than its box {tuple(round(v) for v in f)}")
                break
    for i, r in enumerate(R):
        q = (r[0] + 2, r[1] + 2, r[2] - 2, r[3] - 2)  # 2 px of tolerance at the glyph box edge
        for o in R[i + 1:]:
            if hit(q, o) and not inside(r, o) and not inside(o, r):
                out.append(f"label {r} overlaps label {o}")
        for b in g.solid:
            if hit(q, b) and not inside(r, b):
                out.append(f"label {r} overlaps a body {tuple(round(v) for v in b)}")
        for x1, y1, x2, y2 in g.segs:
            n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 2))
            if any(q[0] < x1 + (x2 - x1) * k / n < q[2] and q[1] < y1 + (y2 - y1) * k / n < q[3] for k in range(n + 1)):
                out.append(f"label {tuple(round(v) for v in r)} touches a line")
                break
    return out


def validate(spec) -> list[str]:
    """Problems that make a spec unusable (the checker reviews the physics separately)."""
    if not isinstance(spec, dict):
        return ["figure spec is not an object"]
    fam = spec.get("family")
    if fam not in FAMILIES:
        return [f"unknown family {fam!r}"]
    errs = []
    if fam == "molecule" and not molecule_ok(spec.get("smiles", "")):
        errs.append(f"SMILES does not validate: {spec.get('smiles')!r}")
    if fam == "mechanics":
        ids = {b.get("id", "A") for b in spec.get("bodies") or []}
        if not ids:
            errs.append("mechanics figure without a body")
        for f in spec.get("forces") or []:
            if f.get("on", "A") not in ids:
                errs.append(f"force on unknown body {f.get('on')!r}")
            d = str(f.get("dir", "down"))
            if not (d in DIRS or d.startswith(("toward:", "away:")) or re.fullmatch(r"-?\d+(\.\d+)?", d)):
                errs.append(f"unknown direction {d!r}")
    if fam == "graph":
        for c in (spec.get("curves") or []) + ([spec["shade"]] if spec.get("shade") else []):
            try:
                _fn(c.get("fn", "x"))(1.0)
            except Exception as e:  # noqa: BLE001 -- any bad expression is a spec problem
                errs.append(f"bad curve {c.get('fn')!r}: {e}")
    if fam == "flow":
        st = spec.get("steps") or []
        if not 2 <= len(st) <= 5 or any(len(str(x)) > 60 or "…" in str(x) or "..." in str(x) for x in st):
            errs.append("flow figure: 2-5 short steps (<= 60 chars each, wrapped to fit, no '…'), key quantities / steps only")
    for lab in re.findall(r'"label":\s*"([^"]*)"', str(spec).replace("'", '"')):
        if len(lab) > 40:
            errs.append(f"label too long: {lab[:20]}…")
    for chk in EXTRA_CHECKS:
        try:
            errs += chk(spec)
        except (AttributeError, TypeError, ValueError, KeyError) as e:  # a malformed spec is a figure failure, never a crashed run
            errs.append(f"figure: malformed spec ({type(e).__name__})")
    return errs


def render(spec: dict) -> tuple[bytes, int, int]:
    from PIL import Image
    if spec["family"] == "molecule":
        png = _molecule_png(spec)
    else:
        import cairosvg
        g = Svg()
        draw(g, spec)
        png = cairosvg.svg2png(bytestring=g.svg().encode(), output_width=W * 2, output_height=H * 2)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    out = io.BytesIO()
    im.save(out, "WEBP", quality=88, method=6)
    return out.getvalue(), im.width, im.height


RECOIL = re.compile(r"recoil|\bgun\b|\brifle\b", re.I)
THIRD_LAW = re.compile(r"third law|action[- ]reaction|action and reaction", re.I)


def card_figure_problems(card: dict) -> list[str]:
    """Rules that tie the figure to its card's idea (on top of validate)."""
    f = card.get("figure") or {}
    errs = validate(f)
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist"))  # the card's own idea (a core may mention the third law in passing)
    if f.get("family") == "mechanics":
        on = {x.get("on", "A") for x in f.get("forces") or [] if not is_zero(x)}
        missing = [b.get("id", "A") for b in f.get("bodies") or [] if b.get("id", "A") not in on]
        if missing:
            errs.append(f"free-body figure: body {', '.join(missing)} has no force drawn")
    if RECOIL.search(text):
        bef, aft = f.get("before") or [], f.get("after") or []
        dirs = {a.get("dir", "right") for a in aft if a.get("v") and not is_zero({"label": a["v"]})}
        if f.get("family") != "collision" or len(bef) != 1 or any(b.get("v") and not is_zero({"label": b["v"]}) for b in bef) or len(aft) != 2 or dirs != {"left", "right"}:
            errs.append("recoil card: the figure must show gun + bullet at rest, then moving apart in opposite directions")
    if THIRD_LAW.search(text) and not RECOIL.search(text):  # a recoil card shows its own picture (pieces flying apart)
        on = {x.get("on", "A") for x in f.get("forces") or []}
        if f.get("family") == "pair":
            pass
        elif f.get("family") != "mechanics" or len(f.get("bodies") or []) < 2 or len(on) < 2:
            errs.append("third-law card: the figure must show the force pair acting on two different bodies")
        elif f.get("family") == "mechanics" and not any(str(x.get("dir", "")).startswith(("toward:", "away:")) for x in f.get("forces") or []):
            errs.append("third-law card: each force of the pair must point toward / away from the OTHER body (dir toward:X / away:X)")
    return errs


def layout(spec: dict) -> Svg:
    """The drawing before rasterising (tests and the checker's spec review use it)."""
    g = Svg()
    draw(g, spec)
    return g


_NOTE: dict = {}


def _draws_note(fam: str) -> bool:
    if fam not in _NOTE:
        import inspect
        try:
            _NOTE[fam] = '"note"' in inspect.getsource(DRAW[fam])
        except (OSError, TypeError):
            _NOTE[fam] = True
    return _NOTE[fam]


def _cmatch(co: str, s: str) -> bool:
    """Iteration 98: a callout matches a label as whole words (a plural s/es allowed), never as a substring of another word."""
    return bool(re.search(rf"(?<![a-z0-9]){re.escape(co.strip().lower())}(?:e?s)?(?![a-z0-9])", s.lower()))


LEADER_MAX = 160  # px from the highlighted label to its part's anchor


def anchor(g: "Svg", key: str, ax: float, ay: float):
    """Iteration 98: register a labelled part's anchor for the callout gate when the label sits ON its part or at the end of the arrow
    that points to it (that arrow is the leader); labels drawn away from their part use kit_bio5._leader instead."""
    k = key.strip().lower()
    g.anchors = {**(getattr(g, "anchors", {}) or {}), k: (ax, ay)}
    g.leaders = set(getattr(g, "leaders", set())) | {k}
LABEL_IS_PART = {"gameto", "menstrual", "fertilise"}  # labels written inside the part itself (flow boxes, phase bars): no leader needed


def draw(g: "Svg", spec: dict):
    """Every family's drawing, plus the template-first caption (root): one short line naming THIS card's case, above the figure."""
    g.callout = str(spec.get("callout") or "").strip() or None
    DRAW[spec["family"]](g, spec)
    if spec.get("callout") and not getattr(g, "called", 0):
        g.overflow = list(getattr(g, "overflow", [])) + [f"callout {spec['callout']!r} matches no label on the diagram"]
    elif spec.get("callout") and spec["family"] not in LABEL_IS_PART:
        # root (iteration 97): a highlighted label needs a leader line drawn to ITS part's anchor, within LEADER_MAX px
        co = str(spec["callout"]).lower()
        anc = {k: v for k, v in (getattr(g, "anchors", {}) or {}).items() if _cmatch(k, co) or _cmatch(co, k)}
        led = set(getattr(g, "leaders", set()))
        r = getattr(g, "called_rect", None)
        ok = False
        for k, (ax, ay) in anc.items():
            if k in led and r:
                cx, cy = min(max(ax, r[0]), r[2]), min(max(ay, r[1]), r[3])
                ok = ok or math.hypot(ax - cx, ay - cy) <= LEADER_MAX
        if not ok:
            g.overflow = list(getattr(g, "overflow", [])) + [f"callout {spec['callout']!r}: no leader line to its part within {LEADER_MAX}px"]
    g.callout = None
    if spec.get("note") and not spec.get("caption") and not _draws_note(spec["family"]):  # 18 Dec: the uniqueness line, for every family
        g.text(240, 18, str(spec["note"])[:60], 11, SOFT, weight=700)
    cap = str(spec.get("caption") or "").strip()
    if cap:
        x0, y0, x1, _ = g.box if getattr(g, "box", None) else (0, 0, 480, 320)
        g.text((x0 + x1) / 2, y0 - 14, cap[:70], 13, INK, weight=700)


WEIGHT = re.compile(r"(^|\b)(m\S{0,3}\s?g|w|weight|mg)(\b|$)", re.I)
NO_GRAVITY = re.compile(r"free space|outer space|astronaut|gravity[- ]free|weightless|ignor\w* gravity|zero gravity|horizontal (plane|forces) only", re.I)
_card_figure_problems = card_figure_problems


def card_figure_problems(card: dict) -> list[str]:  # noqa: F811  -- plus the code gates of iteration_87
    if card.get("figure") is not None and not isinstance(card.get("figure"), dict):
        return ["figure: the spec must be a JSON object"]
    p = _card_figure_problems(card)
    spec = card.get("figure") or {}
    if not isinstance(spec, dict) or spec.get("family") != "mechanics":
        return p
    text = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example"))
    fs = [f for f in spec.get("forces") or [] if isinstance(f, dict)]
    for b in spec.get("bodies") or []:
        mine = [f for f in fs if f.get("on") == b.get("id")]
        forces = [f for f in mine if f.get("kind", "force") == "force"]
        vertical = any(f.get("dir") in ("up", "down", "normal", "string", "up_slope", "down_slope") for f in forces) or b.get("on") == "hang"
        if forces and vertical and not any(WEIGHT.search(str(f.get("label") or "")) for f in forces) and not NO_GRAVITY.search(text):
            p.append(f"free-body: body {b.get('id')} has forces but no weight mg (add it, or say the card has no gravity)")
        m = re.search(r"accelerat\w*\s+(?:\w+\s+){0,2}(upward|downward|up|down)", card.get("example") or "", re.I)
        acc = [f for f in mine if f.get("kind") == "accel" and f.get("dir") in ("up", "down")]
        if m and acc:
            want = "up" if m.group(1).lower().startswith("up") else "down"
            if any(f["dir"] != want for f in acc):
                p.append(f"figure: acceleration drawn {acc[0]['dir']} but the example says {want}")
    return p


from . import kit_physics  # noqa: E402,F401  -- registers circuits, optics, waves, fields, P-V, modern physics
from . import kit_measure  # noqa: E402,F401  -- measurement templates (vernier, screw gauge, ...)
from . import kit_mech2  # noqa: E402,F401  -- Phase 62 mechanics / gravitation / elasticity templates
from . import kit_chem  # noqa: E402,F401  -- Chemistry families (RDKit skeletal, schemes, energy, boxes, MO, cells, titration ...)
from . import kit_thermo  # noqa: E402,F401  -- Phase 62 batch 3: fluids, thermal, thermodynamics, kinetic theory, oscillations
from . import kit_p12, kit_chem2, kit_chem3, kit_chem4, kit_math, kit_bio, kit_chem5, kit_chem6, kit_chem7, kit_chem8, kit_chem9, kit_math2, kit_phy10, kit_math3, kit_bio2, kit_bio3, kit_chem10, kit_bio4, kit_bio5, kit_bio6  # noqa: E402,F401  -- Phase 62 template-first: EMI, AC, EM waves, wave optics, atoms, nuclei, semiconductors
from . import kit_p74  # noqa: E402,F401  -- root (20 Dec): ctable, epyramid, biocycle
from . import kit_bio7  # noqa: E402,F401  -- root (20 Dec): $0 Biology kits (floral, inflorescence, aestivation, placentation, ...)
from . import figgate  # noqa: E402,F401  -- Phase 62 figure number / curve / LaTeX-leak gates
from . import geomgate  # noqa: E402,F401  -- Phase 62 geometry gate (root iteration 89): vectors to scale, card-tied geometry
from . import figgate2  # noqa: E402,F401  -- root iteration 90: molecule identity, repel/attract, E vs B field type, sig-fig value
