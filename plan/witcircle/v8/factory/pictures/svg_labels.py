"""Biology pictures, pocket 3: a labelled SVG diagram becomes a lettered picture. The labels are the diagram's own
text (in English), so each letter's answer is exactly what its author printed there:
1. render the diagram with every label taken out (the picture students see),
2. render only the labels, each in its own colour, to find exactly where each one sits (whatever the SVG's nesting),
3. put each letter where its label was, at the end its pointer line touches (or on the part, when the label sits on it).
Free: no model is called here (the letters are checked by eye-models later, in run.py).
"""
import io
import re

import numpy as np
import resvg_py
from lxml import etree
from PIL import Image

SVG = "{http://www.w3.org/2000/svg}"
WIDTH = 1100  # rendered width in pixels (saved smaller, at most 900 wide)
SKIP = {f"{SVG}defs", f"{SVG}title", f"{SVG}desc", f"{SVG}metadata"}


def _english(root):
    """Keep, in every <switch>, only the English (or default) branch."""
    for sw in root.iter(f"{SVG}switch"):
        kids = [k for k in sw if isinstance(k.tag, str)]
        pick = next((k for k in kids if "en" in re.split(r"[ ,]+", k.get("systemLanguage", "").lower())), None)
        pick = pick if pick is not None else next((k for k in kids if not k.get("systemLanguage")), None)
        for k in kids:
            if k is not pick:
                sw.remove(k)


def _words(t) -> str:
    """The label's words; a tspan with its own position is a new line or piece, so it gets a space
    ("Vitreous" + "humour" is "Vitreous humour", not "Vitreoushumour")."""
    buf = []
    for e in t.iter():
        if e is not t and e.tag == f"{SVG}tspan" and any(k in e.attrib for k in ("x", "y", "dy")):
            buf.append(" ")
        if e.text:
            buf.append(e.text)
        if e is not t and e.tail:
            buf.append(e.tail)
    return " ".join("".join(buf).split())


def _texts(root) -> list:
    out = []
    for t in root.iter(f"{SVG}text"):
        if any(a.tag in SKIP for a in t.iterancestors()):
            continue
        out.append((t, _words(t)))
    return out


def _render(root, background=None) -> Image.Image:
    data = resvg_py.svg_to_bytes(svg_string=etree.tostring(root, encoding="unicode"), width=WIDTH, background=background, languages=["en"])
    return Image.open(io.BytesIO(bytes(data))).convert("RGBA")


def raster(svg: bytes, width: int = 2000) -> bytes:
    """The SVG drawn as a PNG on white (for OCR when its labels are drawn as shapes, not text); b"" if it cannot be drawn."""
    try:
        root = etree.fromstring(svg, parser=etree.XMLParser(huge_tree=True, recover=True, resolve_entities=False, no_network=True))
        if root is None:
            return b""
        _english(root)
        return bytes(resvg_py.svg_to_bytes(svg_string=etree.tostring(root, encoding="unicode"), width=width, background="white", languages=["en"]))
    except Exception:  # noqa: BLE001
        return b""


def _colour(i: int) -> tuple:
    return (16 + (i * 97) % 224, 16 + (i * 57 + 80) % 224, 16 + (i * 29 + 160) % 224)


def read(svg: bytes) -> dict:
    """{"png": clean picture (RGB), "labels": [{text, box (x0, y0, x1, y1) in pixels}]} or {} when it has no labels."""
    try:
        root = etree.fromstring(svg, parser=etree.XMLParser(huge_tree=True, recover=True, resolve_entities=False, no_network=True))
    except etree.XMLSyntaxError:
        return {}
    if root is None or not str(root.tag).endswith("svg"):
        return {}
    _english(root)
    texts = [(t, w) for t, w in _texts(root) if 2 <= len(w) <= 48 and re.search(r"[A-Za-z]{2}", w)]
    if len(texts) < 4:
        return {}
    # 2: only the labels, each its own colour
    mask = etree.fromstring(etree.tostring(root))
    mask.set("visibility", "hidden")
    mtexts = [(t, w) for t, w in _texts(mask) if 2 <= len(w) <= 48 and re.search(r"[A-Za-z]{2}", w)]
    if len(mtexts) != len(texts):
        return {}
    for i, (t, _) in enumerate(mtexts):
        r, g, b = _colour(i)
        for e in [t, *t.iter(f"{SVG}tspan", f"{SVG}textPath")]:
            e.set("style", f"fill:rgb({r},{g},{b});fill-opacity:1;stroke:none;visibility:visible;opacity:1")
            for a in ("fill", "stroke", "visibility", "opacity", "class", "filter"):
                e.attrib.pop(a, None)
    try:
        m = np.asarray(_render(mask))
    except Exception:  # noqa: BLE001 - a diagram resvg cannot draw is skipped
        return {}
    solid = m[..., 3] > 140
    labels = []
    for i, (_, words) in enumerate(texts):
        r, g, b = _colour(i)
        hit = solid & (np.abs(m[..., 0].astype(int) - r) < 6) & (np.abs(m[..., 1].astype(int) - g) < 6) & (np.abs(m[..., 2].astype(int) - b) < 6)
        ys, xs = np.nonzero(hit)
        if len(xs) < 12:
            continue
        labels.append({"text": words, "box": (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))})
    labels = _merge(labels)
    # 1: the picture without its labels
    for t, _ in texts:
        t.getparent().remove(t)
    try:
        clean = _render(root, background="#ffffff").convert("RGB")
    except Exception:  # noqa: BLE001
        return {}
    return {"png": clean, "labels": labels} if len(labels) >= 4 else {}


R = 14  # a letter circle's radius in the rendered picture


def _merge(labels: list) -> list:
    """A label printed on two lines is two <text>s: join each line to the one right under it (same left edge or
    centre, no gap), so "Smooth endoplasmic" + "reticulum" is one label again."""
    labels = sorted(labels, key=lambda l: (l["box"][1], l["box"][0]))
    out = []
    for l in labels:
        x0, y0, x1, y1 = l["box"]
        for o in reversed(out[-6:]):
            ox0, oy0, ox1, oy1 = o["box"]
            hgt = max(oy1 - oy0, 6)
            aligned = abs(ox0 - x0) < hgt or abs((ox0 + ox1) - (x0 + x1)) < 2 * hgt or abs(ox1 - x1) < hgt
            if aligned and 0 <= y0 - oy1 < 0.9 * hgt and o.get("lines", 1) < 3:
                o["parts"] = o.get("parts") or [{k: v for k, v in o.items() if k != "parts"}]
                o["parts"].append(dict(l))  # kept: two labels printed one under the other are split again (letters)
                o["text"] = (o["text"][:-1] if o["text"].endswith("-") else o["text"] + " ") + l["text"]
                o["box"] = (min(ox0, x0), oy0, max(ox1, x1), y1)
                o["lines"] = o.get("lines", 1) + 1
                break
        else:
            out.append(dict(l))
    return out


def place(clean: Image.Image, box: tuple) -> tuple:
    """Where the letter goes: (x, y, how). Labels sit on white paper; the pointer line (any colour, any slope) is the
    ink next to the label. The letter goes between the label's edge and the nearest ink, touching the line's end;
    a label with no ink next to it (printed on the part itself) gets its letter at its centre."""
    a = np.asarray(clean.convert("RGB")).astype(int)
    ink = a.min(axis=2) < 170  # lines are dark or strongly coloured; pale fills (a label's box) are not ink
    h, w = ink.shape
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    best = None
    for side in ("left", "right", "top", "bottom"):
        if side == "left":
            win = (max(x0 - 60, 0), max(y0 - 4, 0), max(x0 - 2, 0), min(y1 + 5, h))
        elif side == "right":
            win = (min(x1 + 3, w), max(y0 - 4, 0), min(x1 + 61, w), min(y1 + 5, h))
        elif side == "top":
            win = (max(x0 - 4, 0), max(y0 - 40, 0), min(x1 + 5, w), max(y0 - 2, 0))
        else:
            win = (max(x0 - 4, 0), min(y1 + 3, h), min(x1 + 5, w), min(y1 + 41, h))
        if win[2] <= win[0] or win[3] <= win[1]:
            continue
        ys, xs = np.nonzero(ink[win[1]:win[3], win[0]:win[2]])
        if len(xs) < 8:
            continue
        xs, ys = xs + win[0], ys + win[1]
        edge = {"left": (x0, cy), "right": (x1, cy), "top": (cx, y0), "bottom": (cx, y1)}[side]
        d = np.hypot(xs - edge[0], ys - edge[1])
        k = int(d.argmin())
        if best is None or d[k] < best[0]:
            best = (float(d[k]), (int(xs[k]), int(ys[k])), side)
    if best is None:
        return cx, cy, "on"
    (px, py), side = best[1], best[2]
    dx, dy = {"left": (R + 1, 0), "right": (-R - 1, 0), "top": (0, R + 1), "bottom": (0, -R - 1)}[side]
    return px + dx, py + dy, side


def forms(text: str) -> list:
    """The ways a label may name its part: "Centrosome(with 2 centrioles)" -> the whole, "Centrosome", "with 2 centrioles"."""
    t = " ".join(text.replace("_", " ").split()).strip(" :;,.-–")
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1].strip()
    out = [t]
    m = re.match(r"^(.*?)\s*\((.*?)\)\s*$", t)
    if m:
        out += [m.group(1).strip(), m.group(2).strip()]
    return [f for f in out if f and re.search(r"[A-Za-z]{3}", f)]


def letters(r: dict, accept, max_letters: int = 8) -> list:
    """[{letter, x, y, text}] for the labels `accept` (form -> the NCERT name, or None) knows: one per name, none
    overlapping another, at most `max_letters` (lettered in reading order: top to bottom, left to right)."""
    def named(text):
        return next((n for n in (accept(f) for f in forms(text)) if n), None)

    def pieces(l):  # a joined label NCERT does not name is split back: lines first, then words (OCR)
        if named(l["text"]):
            return [l]
        if l.get("parts"):
            return [q for p in l["parts"] for q in pieces(p)]
        ws, out, i = l.get("words") or [], [], 0
        while len(ws) > 1 and i < len(ws):
            for j in range(len(ws), i, -1):  # the longest named run of words starting here
                t = " ".join(w[0] for w in ws[i:j])
                if named(t):
                    bs = [w[1] for w in ws[i:j]]
                    out.append({"text": t, "box": (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))})
                    i = j
                    break
            else:
                i += 1
        return out or [l]

    seen, marks = set(), []
    for l in [q for l in r["labels"] for q in pieces(l)]:
        name = named(l["text"])
        if not name or name.lower() in seen:
            continue
        x, y, how = place(r["png"], l["box"])
        if any(abs(x - m["x"]) < 2 * R + 6 and abs(y - m["y"]) < 2 * R + 6 for m in marks):
            continue
        seen.add(name.lower())
        marks.append({"x": x, "y": y, "text": name, "how": how})
    marks = sorted(marks[:max_letters], key=lambda m: (round(m["y"] / 40), m["x"]))
    return [{**m, "letter": chr(65 + i)} for i, m in enumerate(marks)]
