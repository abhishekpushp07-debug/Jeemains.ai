"""Card factory, Biology pictures from NCERT's own figures (V8 step "NCERT figure cutting, label cards").

In NCERT's PDFs the labels of a figure are printed text (Bookman, smaller than the body text), while the drawing is a
picture or line art. So, for free and without any model guessing where a part is:
  1. find each caption ("Figure 5.10 Parts of a flower") and the small-type labels printed above it,
  2. cut the figure out (drawings and pictures near the labels), drop the page's NCERT watermark,
  3. cover the printed labels with white (their leader lines stay) and put letters A, B, C ... where they were,
  4. the book's own label under each letter is that letter's answer.
A figure with fewer than four labels makes no card. Every figure is looked at by a person (owner sample) before release.
"""
import io
import re

import pymupdf
from PIL import Image

LABEL_MAX = 10.0  # labels are 9-9.5 pt; body text is 10.5 pt
SKIP = re.compile(r"^(\(?[a-z]\)|\(?[ivx]+\)|[A-Z]|\d+|[a-z]|\{|\}|Figure.*)$")


def _spans(page):
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    yield s


def _watermarks(page):
    area = page.rect.width * page.rect.height
    out = []
    for img in page.get_images(full=True):
        for r in page.get_image_rects(img[0]):
            if r.width * r.height > 0.35 * area:
                out.append(img[0])
    return set(out)


def captions(page):
    caps = []
    for s in _spans(page):
        t = s["text"].strip()
        if t.startswith("Figure") and "Demi" in s["font"] and s["size"] < LABEL_MAX and re.match(r"^Figure\s+\d+\.\d+", t):
            caps.append({"rect": pymupdf.Rect(s["bbox"]), "no": re.match(r"^Figure\s+(\d+\.\d+)", t).group(1)})
    for c in caps:  # the caption's words: every small span on its line and the next line or two just below it
        words = [s for s in _spans(page) if s["size"] < LABEL_MAX and c["rect"].y0 - 2 <= s["bbox"][1] <= c["rect"].y1 + 22
                 and s["bbox"][0] >= c["rect"].x0 - 4 and abs(s["bbox"][1] - c["rect"].y0) < 26]
        text = " ".join(" ".join(s["text"].split()) for s in sorted(words, key=lambda s: (round(s["bbox"][1]), s["bbox"][0])))
        c["text"] = re.sub(r"^Figure\s+\d+\.\d+\s*", "", text).strip()
        c["box"] = pymupdf.Rect(c["rect"])
        for s in words:
            c["box"] |= pymupdf.Rect(s["bbox"])
    return caps


def labels(page, caps):
    """Small-type spans that are not a caption, joined into phrases (one line or two stacked lines)."""
    inside = [c["box"] for c in caps]
    raw = [s for s in _spans(page) if s["size"] < LABEL_MAX and 40 < s["bbox"][1] < page.rect.height - 40
           and not any(pymupdf.Rect(s["bbox"]).intersects(b) for b in inside)]
    phrases = []
    for s in sorted(raw, key=lambda s: (round(s["bbox"][1]), s["bbox"][0])):
        r, t = pymupdf.Rect(s["bbox"]), " ".join(s["text"].split())
        for p in phrases:
            same_line = abs(p["rect"].y0 - r.y0) < 2 and 0 <= r.x0 - p["rect"].x1 < 6
            below = abs(p["rect"].x0 - r.x0) < 4 and 0 <= r.y0 - p["rect"].y1 < 2.5 and len(p["parts"]) < 3
            if same_line or below:
                p["rect"] |= r
                p["text"] += " " + t
                p["parts"].append(r)
                break
        else:
            phrases.append({"rect": r, "text": t, "parts": [r]})
    for p in phrases:
        p["text"] = re.sub(r"\s+", " ", p["text"]).strip(" ,;:")
    return [p for p in phrases if not SKIP.match(p["text"]) and len(p["text"]) >= 3 and not p["text"].isupper()  # small-caps headings
            and not re.match(r"^\([a-z]\)", p["text"]) and sum(ch.isdigit() for ch in p["text"]) < 2]  # sub-figure titles, floral formulas


def figures(pdf_path, min_labels: int = 4) -> list:
    """Each captioned figure with at least `min_labels` printed labels (4 for a label card; fewer for a figure shown after answering)."""
    doc = pymupdf.open(str(pdf_path))
    out = []
    for pno, page in enumerate(doc):
        caps = captions(page)
        if not caps:
            continue
        labs = labels(page, caps)
        marks = _watermarks(page)
        art = [pymupdf.Rect(r) for img in page.get_images(full=True) if img[0] not in marks for r in page.get_image_rects(img[0])]
        art += [d["rect"] for d in page.get_drawings() if (d["rect"].width * d["rect"].height > 2 or d["rect"].width > 6 or d["rect"].height > 6)
                and d["rect"].y0 > 70 and d["rect"].y1 < page.rect.height - 45 and d["rect"].width < 0.8 * page.rect.width]  # no page band
        body = [pymupdf.Rect(s["bbox"]) for s in _spans(page) if 10.3 <= s["size"] <= 11.5]
        for c in caps:
            mine = [l for l in labs if l["rect"].y1 <= c["rect"].y0 + 2 and c["rect"].y0 - l["rect"].y1 < 330
                    and min(caps, key=lambda k: (k["rect"].y0 - l["rect"].y1) if k["rect"].y0 >= l["rect"].y1 - 2 else 1e9) is c]
            if len({l["text"].lower() for l in mine}) < max(min_labels, 1):
                continue
            box = pymupdf.Rect(mine[0]["rect"])
            for l in mine:
                box |= l["rect"]
            near = box + (-140, -60, 140, 40)
            for _ in range(3):  # the drawing around the labels (pictures and line art that touch the growing box)
                for a in art:
                    if a.intersects(near) and a.y1 <= c["rect"].y0 + 1 and a.height < 400:
                        box |= a
                near = box + (-8, -8, 8, 8)
            lab = pymupdf.Rect(mine[0]["rect"])
            for l in mine:
                lab |= l["rect"]
            for b in body:  # the page's own text beside or above the figure stays out
                if b.intersects(box) and not b.intersects(lab):
                    if b.x0 >= lab.x1:
                        box.x1 = min(box.x1, b.x0 - 4)
                    elif b.x1 <= lab.x0:
                        box.x0 = max(box.x0, b.x1 + 4)
                    elif b.y1 <= lab.y0:
                        box.y0 = max(box.y0, b.y1 + 3)
            box = (box + (-6, -6, 6, 4)) & page.rect
            box.y1 = min(box.y1, c["rect"].y0 - 2)  # the caption itself stays out
            out.append({"page": pno, "no": c["no"], "caption": c["text"], "box": tuple(box),
                        "labels": [{"text": l["text"], "rect": tuple(l["rect"]), "parts": [tuple(p) for p in l["parts"]]} for l in mine]})
    return out


def render(pdf_path, fig: dict, dpi: int = 200):
    """(PNG bytes, width, height, letters) with the labels covered and lettered positions in picture pixels."""
    src = pymupdf.open(str(pdf_path))
    doc = pymupdf.open()
    doc.insert_pdf(src, from_page=fig["page"], to_page=fig["page"])
    page = doc[0]
    for x in _watermarks(page):
        page.delete_image(x)
    for l in fig["labels"]:
        for p in l["parts"]:
            page.add_redact_annot(pymupdf.Rect(p) + (-1, -1, 1, 1), fill=False)  # the text goes; what is under it (white or the drawing) shows
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    clip = pymupdf.Rect(fig["box"])
    pix = page.get_pixmap(clip=clip, dpi=dpi)
    k = dpi / 72
    # The letter goes where the printed label was, at the end its leader line touches. Which end that is, is read
    # from the picture itself (labels already covered): the thin dark line just outside the label's left or right
    # edge. A label with no line at either edge is covered but gets no letter (never a guessed position).
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    px, (w, h) = im.load(), im.size
    found = []
    for l in fig["labels"]:
        r = pymupdf.Rect(l["rect"])
        x0, x1 = (r.x0 - clip.x0) * k, (r.x1 - clip.x0) * k
        y0, y1 = int((r.y0 - clip.y0) * k) - 6, int((r.y1 - clip.y0) * k) + 6
        best = None
        for side, xs in (("left", range(int(x0) - 40, int(x0) - 3)), ("right", range(int(x1) + 3, int(x1) + 40))):
            for y in range(max(0, y0), min(h, y1)):
                dark = sum(1 for x in xs if 0 <= x < w and px[x, y] < 205)
                if dark >= 10 and (best is None or dark > best[0]):
                    best = (dark, side, y)
        if best:
            _, side, y = best
            found.append((l, round(x0 + 15 if side == "left" else x1 - 15), y))
    found.sort(key=lambda f: (round(f[2] / 16), f[1]))
    apart = []
    for f in found:  # two letters never overlap: the second of two labels closer than a letter's width gets none
        if all((f[1] - g[1]) ** 2 + (f[2] - g[2]) ** 2 >= 36 ** 2 for g in apart):
            apart.append(f)
    marks = [{"letter": "ABCDEFGHIJ"[i], "text": l["text"], "x": x, "y": y} for i, (l, x, y) in enumerate(apart[:10])]
    return keep_lettered(pix, marks) if marks else (None, 0, 0, [])


def keep_lettered(pix, marks):
    """Only the parts of the picture that carry letters: a figure printed beside others (Figure 5.10's separate calyx,
    corolla ... with their names printed in the picture) or a strip of page text is cut away at the white gap."""
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    w, h = im.size
    px = im.load()
    inked = [any(px[x, y] < 225 for y in range(0, h, 2)) for x in range(w)]
    segs, start = [], None
    for x, on in enumerate(inked + [False]):
        if on and start is None:
            start = x
        if not on and start is not None:
            if segs and start - segs[-1][1] < 16:
                segs[-1] = (segs[-1][0], x)
            else:
                segs.append((start, x))
            start = None
    keep = [sg for sg in segs if any(sg[0] - 24 <= m["x"] <= sg[1] + 24 for m in marks)]
    if keep:
        x0, x1 = max(0, keep[0][0] - 12), min(w, keep[-1][1] + 12)
        x0 = min(x0, min(m["x"] for m in marks) - 22)
        x1 = max(x1, max(m["x"] for m in marks) + 22)
        x0, x1 = max(0, x0), min(w, x1)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).crop((x0, 0, x1, h))
        marks = [dict(m, x=m["x"] - x0) for m in marks]
    else:
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    out = io.BytesIO()
    im.save(out, "PNG")
    return out.getvalue(), im.width, im.height, marks


def render_plain(pdf_path, fig: dict, dpi: int = 170) -> tuple:
    """The same figure with the book's labels left on (shown after a related card is answered): (PNG, width, height)."""
    src = pymupdf.open(str(pdf_path))
    doc = pymupdf.open()
    doc.insert_pdf(src, from_page=fig["page"], to_page=fig["page"])
    page = doc[0]
    for x in _watermarks(page):
        page.delete_image(x)
    pix = page.get_pixmap(clip=pymupdf.Rect(fig["box"]), dpi=dpi)
    return pix.tobytes("png"), pix.width, pix.height
