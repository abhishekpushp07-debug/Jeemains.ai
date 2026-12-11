"""Card factory step 2 (read): the text of a PDF page as lines, with sub- and superscripts kept.

pdfplumber and pdftotext lose "BF4–" into "BF – ... 4" on the next line. PyMuPDF gives every span's size and baseline:
a span smaller than the page's body text is a subscript when its baseline is below the body line it belongs to, and a
superscript when it is above. Small spans are attached to the nearest body line, and the line is written left to right
with Unicode sub/superscript characters (₂, ⁻, ⁺ ...). Free, exact, and no model is asked to "clean" chemistry.
"""
from collections import Counter

import pymupdf

SUB = str.maketrans("0123456789+-–−=()aeoxnmhklpst", "₀₁₂₃₄₅₆₇₈₉₊₋₋₋₌₍₎ₐₑₒₓₙₘₕₖₗₚₛₜ")
SUP = str.maketrans("0123456789+-–−=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻⁼⁽⁾ⁿ")


def body_size(doc) -> float:
    """The commonest span size of the document (its body text)."""
    sizes = Counter()
    for page in doc:
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        sizes[round(s["size"], 1)] += len(s["text"])
    return sizes.most_common(1)[0][0] if sizes else 10.0


def script_text(text: str, table) -> str:
    out = text.strip().translate(table)
    return out if all(ord(ch) > 127 or ch == " " for ch in out) else text.strip()  # a letter with no Unicode form stays as it is


def page_lines(page, body: float) -> list:
    """[(y, x0, text)] in reading order: one row per body line, small spans folded in as sub/superscripts."""
    spans = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    spans.append({"t": s["text"], "x0": s["bbox"][0], "x1": s["bbox"][2], "y": s["origin"][1], "size": s["size"]})
    big = [s for s in spans if s["size"] >= body * 0.8]
    small = [s for s in spans if s["size"] < body * 0.8]
    rows: list = []
    for s in sorted(big, key=lambda s: (round(s["y"]), s["x0"])):
        for r in rows:
            if abs(r["y"] - s["y"]) < body * 0.4:
                r["spans"].append(s)
                break
        else:
            rows.append({"y": s["y"], "spans": [s]})
    for s in small:
        near = min(rows, key=lambda r: abs(r["y"] - s["y"]), default=None)
        if near is None or abs(near["y"] - s["y"]) > body * 0.9:
            rows.append({"y": s["y"], "spans": [dict(s, kind="plain")]})  # a small line on its own (a footnote, a label)
            continue
        s = dict(s, kind="sub" if s["y"] > near["y"] + 0.5 else "sup")
        near["spans"].append(s)
    out = []
    for r in sorted(rows, key=lambda r: r["y"]):  # a wide gap on one row is two lines (a running header beside the text)
        spans = sorted(r["spans"], key=lambda s: s["x0"])
        groups = [[spans[0]]]
        for s in spans[1:]:
            if s["x0"] - groups[-1][-1]["x1"] > body * 6:
                groups.append([s])
            else:
                groups[-1].append(s)
        for g in groups:
            out.extend(_row_text(r["y"], g, body))
    return out


def _row_text(y, spans, body) -> list:
    if True:
        parts, last = [], None
        for s in spans:
            kind = s.get("kind")
            text = script_text(s["t"], SUB) if kind == "sub" else script_text(s["t"], SUP) if kind == "sup" else s["t"]
            if last is not None and s["x0"] - last > body * 0.25 and parts and not parts[-1].endswith(" ") and kind not in ("sub", "sup"):
                parts.append(" ")
            parts.append(text)
            last = s["x1"]
        line = " ".join("".join(parts).split())
        return [(y, min(s["x0"] for s in spans), line)] if line else []


def document_lines(path) -> list:
    """[(page number, y, x0, text)] for the whole PDF."""
    doc = pymupdf.open(str(path))
    body = body_size(doc)
    return [(i, y, x, t) for i, page in enumerate(doc) for y, x, t in page_lines(page, body)]
