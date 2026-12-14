"""West Bengal results printed to PDF with Type3 fonts (no text layer): each page carries its own Type3 font whose
character codes are numbered in order of first use, so a code means nothing on its own. Each glyph's drawing (its
CharProc stream) is the same Arial outline wherever it appears, so a glyph is known by a fingerprint of that drawing.

The fingerprint -> character table (data/wb/glyphs.json) is learned once from the glyphs themselves: every drawing is
rendered and matched against Liberation Sans (Arial's metric twin) by shape and by the advance width the PDF itself
gives it; only a match whose width agrees exactly and whose shape is clearly the best is kept. The table is then
proved on the documents (wb.py: the header must read word for word, and every row must read as a valid row).

Run: python3 wb_glyphs.py learn <pdf>...   (adds the files' glyphs to data/wb/glyph_streams.json, then scores them all)
     python3 wb_glyphs.py score          (scores the kept glyphs again into data/wb/glyphs.json, prints doubtful ones)
"""
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "data" / "wb"
TABLE = OUT / "glyphs.json"
EM = 64  # pixels per em when rendering
BOX = (96, 96)
BASE = (16, 76)  # left, baseline
FONTS = {"regular": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"}
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,-()/&:;'\"+_*#@[]=%"
NUM = re.compile(rb"-?\d*\.?\d+(?:[eE]-?\d+)?")


def key(stream: bytes) -> str:
    return hashlib.sha1(stream).hexdigest()[:16]


def font(doc, x):
    """{code: glyph key} of the Type3 font at xref x; key None = an empty drawing (the space)."""
    procs = dict(re.findall(r"/([^\s/<>\[\]]+)\s+(\d+)\s+0\s+R", doc.xref_get_key(x, "CharProcs")[1]))
    t, enc = doc.xref_get_key(x, "Encoding")
    enc = doc.xref_get_key(int(enc.split()[0]), "Differences")[1] if t == "xref" else doc.xref_get_key(x, "Encoding/Differences")[1]
    codes, code = {}, 0
    for tok in re.findall(r"/[^\s/\[\]]+|\d+", enc):
        if tok[0] == "/":
            codes[code] = tok[1:]
            code += 1
        else:
            code = int(tok)
    g = {}
    for c, name in codes.items():
        s = doc.xref_stream(int(procs[name])) if name in procs else b""
        g[c] = key(s) if paths(s) else None
    return g


def fonts(doc):
    """{font xref: {code: glyph key}} for every Type3 font in the document."""
    return {x: font(doc, x) for x in range(1, doc.xref_length()) if doc.xref_get_key(x, "Subtype") == ("name", "/Type3")}


def paths(stream: bytes):
    """The glyph's contours as point lists, in em units (the drawing's own 0.01 cm applied)."""
    toks, scale, out, cur = [], 1.0, [], []
    for t in re.findall(rb"[A-Za-z*][A-Za-z0-9*]*|" + NUM.pattern, stream):
        if NUM.fullmatch(t):
            toks.append(float(t))
            continue
        op = t.decode()
        if op == "cm":
            scale = toks[-6]
        elif op == "m":
            if cur:
                out.append(cur)
            cur = [(toks[0], toks[1])]
        elif op == "l":
            cur.append((toks[0], toks[1]))
        elif op == "c":
            (x0, y0), (x1, y1, x2, y2, x3, y3) = cur[-1], toks[:6]
            for i in range(1, 9):
                s = i / 8
                cur.append(((1 - s) ** 3 * x0 + 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3 * x3,
                            (1 - s) ** 3 * y0 + 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3 * y3))
        elif op == "re":
            if cur:
                out.append(cur)
            x, y, w, h = toks[:4]
            out.append([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
            cur = []
        elif op in ("h", "f", "f*", "F", "B", "b"):
            if cur:
                out.append(cur)
                cur = []
        toks = []
    if cur:
        out.append(cur)
    return [[(x * scale, y * scale) for x, y in p] for p in out if len(p) > 2]


def raster_paths(ps):
    acc = np.zeros(BOX[::-1], bool)
    for p in ps:  # even-odd: TrueType holes run the other way round
        im = Image.new("1", BOX, 0)
        ImageDraw.Draw(im).polygon([(BASE[0] + x * EM, BASE[1] - y * EM) for x, y in p], fill=1)
        acc ^= np.array(im, bool)
    return acc


def raster_char(ch, weight):
    im = Image.new("1", BOX, 0)
    ImageDraw.Draw(im).text(BASE, ch, font=ImageFont.truetype(FONTS[weight], EM), fill=1, anchor="ls")
    return np.array(im, bool)


def ref_width(ch, weight):
    return round(ImageFont.truetype(FONTS[weight], 2048).getlength(ch) * 1000 / 2048)


def widths(doc, fmap):
    """Advance widths (1/1000 em) each glyph key is drawn with, from consecutive character origins."""
    w = defaultdict(list)
    for p in doc:
        for s in p.get_texttrace():
            m = re.search(r"\((\d+) 0 R\)", s["font"])
            if not m or int(m.group(1)) not in fmap:
                continue
            g, ch = fmap[int(m.group(1))], s["chars"]
            for a, b in zip(ch, ch[1:]):
                d = ((b[2][0] - a[2][0]) ** 2 + (b[2][1] - a[2][1]) ** 2) ** 0.5 / s["size"] * 1000
                w[g.get(a[1])].append(round(d))
    return w


def collect(files):
    """Every glyph drawing (and the advance widths it is drawn with) in these files, kept in data/wb/glyph_streams.json
    (written after each file; files already taken are listed in data/wb/glyph_files.json and skipped)."""
    path, done_path = OUT / "glyph_streams.json", OUT / "glyph_files.json"
    seen = json.loads(path.read_text()) if path.exists() else {}
    done = json.loads(done_path.read_text()) if done_path.exists() else {}
    for f in files:
        if Path(f).name in done:
            continue
        doc = pymupdf.open(f)
        fmap = fonts(doc)
        new = set()
        for x in fmap:
            procs = dict(re.findall(r"/([^\s/<>\[\]]+)\s+(\d+)\s+0\s+R", doc.xref_get_key(x, "CharProcs")[1]))
            for ref in procs.values():
                s = doc.xref_stream(int(ref))
                if paths(s) and key(s) not in seen:
                    seen[key(s)] = {"stream": s.decode("latin-1"), "widths": {}, "first": Path(f).name}
                    new.add(key(s))
        for k, v in widths(doc, fmap).items():
            if k in seen:
                for w in v:
                    seen[k]["widths"][str(w)] = seen[k]["widths"].get(str(w), 0) + 1
        used = {k for g in fmap.values() for k in g.values() if k}
        done[Path(f).name] = {"fonts": len(fmap), "glyphs": len(used), "new": len(new)}
        doc.close()
        path.write_text(json.dumps(seen, indent=1, sort_keys=True))
        done_path.write_text(json.dumps(done, indent=1, sort_keys=True))
        print(f, len(fmap), "fonts", len(used), "glyphs used,", len(new), "new;", len(seen), "known", flush=True)
    return seen


def bbox(m):
    ys, xs = np.nonzero(m)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, 0, 0)


def likeness(a, ba, b, bb):
    """Shape agreement of two renderings with their ink boxes aligned at the bottom left (Arial and Liberation Sans
    differ in side bearings, not in shape), less the difference in ink box size."""
    dx, dy = ba[0] - bb[0], ba[3] - bb[3]
    b = np.roll(np.roll(b, dy, 0), dx, 1)
    iou = (a & b).sum() / max(1, (a | b).sum())
    size = (abs((ba[2] - ba[0]) - (bb[2] - bb[0])) + abs((ba[3] - ba[1]) - (bb[3] - bb[1]))) / EM
    return float(iou - size)


def score(seen):
    refs = {}
    for c in CHARS:
        for wt in FONTS:
            img = raster_char(c, wt)
            refs[(c, wt)] = (img, bbox(img), ref_width(c, wt))
    old = json.loads(TABLE.read_text()) if TABLE.exists() else {}
    table, doubtful = {}, []
    for k, x in seen.items():
        ws = {int(w): n for w, n in x["widths"].items()}
        w = max(ws, key=ws.get) if ws else None
        r = raster_paths(paths(x["stream"].encode("latin-1")))
        br = bbox(r)
        scored = sorted(((likeness(r, br, img, bi), c, wt, rw) for (c, wt), (img, bi, rw) in refs.items()), reverse=True)
        fit = [s for s in scored if w is not None and abs(s[3] - w) <= 2]
        best = fit[0] if fit else scored[0]
        nxt = next((s for s in (fit or scored) if s[1] != best[1]), (0.0, "", "", 0))
        e = {"char": best[1], "weight": best[2], "iou": round(best[0], 3), "width": w, "ref_width": best[3],
             "next": nxt[1], "next_iou": round(nxt[0], 3), "uses": sum(ws.values())}
        e["sure"] = bool(fit and best[0] >= 0.8 and best[0] - nxt[0] >= 0.08)
        if "seen" in old.get(k, {}):  # the character read off the glyph sheet (data/wb/glyph_sheet*.png) stands
            e["seen"] = old[k]["seen"]
        table[k] = e
        if not e["sure"]:
            doubtful.append((k, e))
    TABLE.write_text(json.dumps(table, indent=1, sort_keys=True))
    print(len(table), "glyphs in table,", len(doubtful), "doubtful")
    for k, e in sorted(doubtful, key=lambda x: -x[1]["uses"]):
        print(k, e)


if __name__ == "__main__":
    if sys.argv[1:2] == ["learn"]:
        score(collect(sys.argv[2:]))
    elif sys.argv[1:2] == ["score"]:
        score(json.loads((OUT / "glyph_streams.json").read_text()))
