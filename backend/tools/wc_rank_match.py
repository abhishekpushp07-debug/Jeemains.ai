"""Witcircle v6 Part 1 (pocket 6): every number of every NEET Rank table, found in its official source document.

    python3 backend/tools/wc_rank_match.py            (development only: reads the PDF with pdfplumber)

For each table in wc_rank.TABLES it downloads the source document, reads the text of every page, and looks for each
row's numbers (and its unit words: lakh, crore, month names) on one page. It writes backend/wc_rank_evidence.json:
the document's SHA-256 and, per row, the page where all its numbers were found (null = not found). The server never
reads PDFs: at start-up it downloads the document again and opens a table only if the SHA-256 is the same and every
row was found (wc_rank.match_sources).

A row's numbers are those of its label and its value ("701–720 marks" / "19"). A scanned document (no text in it:
NTA's 2025 press release, 2026 key data and toppers list) is read by OCR (rapidocr, development only, not in the
server's requirements); its numbers were also checked by eye against the page (13 Dec 2026)."""
import hashlib
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

import pdfplumber

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))
import wc_rank  # noqa: E402

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
UNITS = re.compile(r"\b(lakh|crore|january|february|march|april|may|june|july|august|september|october|november|december)\b", re.I)


def numbers(text: str) -> set:
    return {n.replace(",", "") for n in NUM.findall(text)}


def row_page(value: str, pages: list) -> int | None:
    """The first page (1-based) that has every number and unit word of `value`, or None."""
    want, units = numbers(value), {u.lower() for u in UNITS.findall(value)}
    for i, text in enumerate(pages):
        if want <= numbers(text) and all(re.search(rf"\b{u}\b", text, re.I) for u in units):
            return i + 1
    return None


def ocr_pages(raw: bytes) -> list:
    """The text of each page of a scanned PDF, by OCR."""
    import numpy as np
    import pymupdf
    from rapidocr_onnxruntime import RapidOCR
    ocr, out = RapidOCR(), []
    for page in pymupdf.open(stream=raw, filetype="pdf"):
        pix = page.get_pixmap(dpi=170)
        res, _ = ocr(np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3])
        out.append("\n".join(text for _box, text, _conf in res or []))
    return out


def main():
    docs, out = {}, {}
    for t in wc_rank.TABLES:
        url = t["source"]["url"]
        if url not in docs:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Witcircle source check)"})
            raw = urllib.request.urlopen(req, timeout=60).read()
            with pdfplumber.open(io.BytesIO(raw)) as pdf:
                pages = [p.extract_text() or "" for p in pdf.pages]
            if not any(t.strip() for t in pages):  # a scanned document
                pages = ocr_pages(raw)
            docs[url] = (hashlib.sha256(raw).hexdigest(), pages)
        sha, pages = docs[url]
        rows = [row_page(f"{label} {value}", pages) for label, value in t["rows"]]
        out[t["_id"]] = {"url": url, "sha256": sha, "pages_read": len(pages), "rows": rows, "ok": all(p is not None for p in rows)}
        print(t["_id"], "ok" if out[t["_id"]]["ok"] else "NOT MATCHED", rows)
    (BACKEND / "wc_rank_evidence.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
