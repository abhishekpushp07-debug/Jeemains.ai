"""Phase 1.2 pocket 6b (2024 half): UP 2024 MBBS state-quota closing ranks from the unofficial PDF neetugguidance.in links
on its UP "Cutoff" page ("U.P. Cutoff 2024", printed from that page on 3 Feb 2026; data/up/unofficial/). Pages 2-8 hold
2024 (pages 9-17 are 2023: not used).

Tables: government colleges college-wise (UR / OBC / EWS / SC / ST x R1, R2, R3/Score: closing AIR, the Round 3 cell
also prints the NEET score; "G" after a rank = that category's girls seat; "(R4)" = a Round 4 (stray) value written in
the cell); private colleges college-wise (UROP = all categories counted in open seats; R1-R5 AIR + score); private
minority colleges.
Read A: PyMuPDF's words; read B: pdfplumber's words; both placed into cells by the column headings' x positions and
the serial number that starts each row. They must agree. A page where they differ is read by Claude from its picture
(claude.read_page) and decided against both.

Run: python3 up_ngg24.py  -> data/up/ngg24.json
"""
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf

PDF = Path(__file__).parent / "data" / "up" / "unofficial" / "up_cutoff_2024_neetugguidance.pdf"
OUT = Path(__file__).parent / "data" / "up" / "ngg24.json"
PAGES = range(2, 9)  # 1-based, 2024 only
CATS = ("UR", "OBC", "EWS", "SC", "ST")
GOV_ROUNDS = ("R1", "R2", "R3")
PVT_ROUNDS = ("R1", "R2", "R3", "STRAY", "SPECIAL_STRAY")
LATER = {"R4": "STRAY", "R5": "SPECIAL_STRAY"}
TOKEN = re.compile(r"^(\d+)(G)?(?:\((R\d)\))?(?:/(\d+))?$")


def words_a(doc, pno):
    return [(w[0], w[1], w[4]) for w in doc[pno - 1].get_text("words")]


def words_b(pl, pno):
    return [(w["x0"], w["top"], w["text"]) for w in pl.pages[pno - 1].extract_words()]


def lines(ws):
    out = {}
    for x, y, t in sorted(ws, key=lambda w: (round(w[1]), w[0])):
        out.setdefault(round(y), []).append((x, t))
    return sorted(out.items())


def read(words_of):
    """-> (rows, odd). rows: {"mode", "sno", "name", "cells": {(cat, col): [tokens]}}"""
    rows, odd, mode, anchors, cur = [], [], None, None, None
    for pno in PAGES:
        for y, ln in lines(words_of(pno)):
            if y < 25 or y > 565:
                continue  # the browser's print header (date, site name) and footer (address, page n/17)
            text = " ".join(t for _, t in ln).replace("\xa0", " ")
            if "2023" in text and ("Cutoff" in text or "Cut Off" in text):
                return rows, odd
            if "College-wise" in text or "Collge-wise" in text:
                mode = "min" if "Minority" in text else "pvt" if "Private" in text else "gov"
                anchors, cur = None, None
                continue
            if "Private Medical Colleges State Quota Cutoff" in text:
                mode, cur = None, None
                continue
            if mode is None:
                continue
            if mode == "gov" and "R3/Score" in text:
                xs = [x for x, t in ln if t in ("R1", "R2", "R3/Score")]
                anchors = [(x, CATS[i // 3], GOV_ROUNDS[i % 3]) for i, x in enumerate(xs)]
                continue
            if mode in ("pvt", "min") and ln and ln[0][1] == "AIR":
                xs = [x for x, t in ln if t in ("AIR", "Score", "score")]
                anchors = [(x, "OPEN" if mode == "pvt" else "MIN", (PVT_ROUNDS[i // 2], "air" if i % 2 == 0 else "score")) for i, x in enumerate(xs)]
                continue
            if anchors is None:
                continue
            if all(t in CATS + ("R1", "R2", "R3", "R4", "R5", "R3/Score", "S.N.", "Colleges", "AIR", "Score", "score") for _, t in ln):
                continue  # a heading line printed again on the next page
            first = anchors[0][0]
            if ln[0][0] < 50 and ln[0][1].isdigit():
                cur = {"mode": mode, "page": pno, "sno": int(ln[0][1]), "name": [], "cells": {}}
                rows.append(cur)
                ln = ln[1:]
            if cur is None:
                continue
            for x, t in ln:
                if x < first - 6:
                    cur["name"].append(t)
                    continue
                a = max((a for a in anchors if a[0] <= x + 4), key=lambda a: a[0], default=None)
                if a is None:
                    odd.append(f"p{pno} y{y}: {t!r} left of every column")
                    continue
                cur["cells"].setdefault(f"{a[1]}|{a[2]}", []).append(t)
    return rows, odd


def values(rows):
    """Cells -> closing rows {"sno", "mode", "name", "cat", "round", "close", "score", "girls"}; odd tokens listed."""
    out, odd = [], []
    for r in rows:
        name = " ".join(r["name"])
        if r["mode"] == "gov":
            for key, toks in r["cells"].items():
                cat, rnd = key.split("|")
                for t in toks:
                    if t in ("-", "NA", "–"):
                        continue
                    m = TOKEN.match(t)
                    if not m:
                        odd.append(f"{name[:30]} {key}: {t!r}")
                        continue
                    out.append({"sno": r["sno"], "page": r["page"], "mode": "gov", "name": name, "cat": cat, "round": LATER.get(m.group(3), rnd),
                                "close": int(m.group(1)), "score": int(m.group(4)) if m.group(4) else None, "girls": bool(m.group(2))})
        else:
            by_round = {}
            for key, toks in r["cells"].items():
                cat, spec = key.split("|")
                rnd, what = spec.strip("()").replace("'", "").split(", ")
                by_round.setdefault(rnd, {})[what] = [t for t in toks if t not in ("-", "NA", "–")]
            for rnd, v in by_round.items():
                air, score = v.get("air", []), v.get("score", [])
                if not air:
                    continue
                if len(air) != 1 or len(score) > 1 or not air[0].isdigit() or (score and not score[0].isdigit()):
                    odd.append(f"{name[:30]} {rnd}: {air} / {score}")
                    continue
                out.append({"sno": r["sno"], "page": r["page"], "mode": r["mode"], "name": name, "cat": cat, "round": rnd.strip(),
                            "close": int(air[0]), "score": int(score[0]) if score else None, "girls": False})
    return out, odd


def main():
    doc = pymupdf.open(PDF)
    rows_a, odd_a = read(lambda p: words_a(doc, p))
    with pdfplumber.open(PDF) as pl:
        rows_b, odd_b = read(lambda p: words_b(pl, p))
    va, oa = values(rows_a)
    vb, ob = values(rows_b)
    same = va == vb
    diff_pages = sorted({x["sno"] for x, y in zip(va, vb) if x != y})
    OUT.write_text(json.dumps({"pdf": PDF.name, "reads_agree": same, "rows": va, "n_rows": [len(va), len(vb)],
                               "odd": odd_a + oa, "odd_b": odd_b + ob, "diff_snos": diff_pages}, indent=0, ensure_ascii=False))
    print("rows", len(va), len(vb), "agree" if same else f"DIFFER at serials {diff_pages[:10]}", "odd", (odd_a + oa)[:8], (odd_b + ob)[:4])
    from collections import Counter
    print(Counter((r["mode"], r["round"]) for r in va))


if __name__ == "__main__":
    sys.exit(main())
