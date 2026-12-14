"""Phase 1.2 pocket 8k: Karnataka (KEA) 2026 MBBS/BDS final seat allotment lists, Rounds 1-3 + Stray.

KEA's own site does not answer from this server; the official files are taken from the exampath.in mirror, which keeps
them unchanged (Microsoft Reporting Services originals: "Karnataka Examinations Authority, UGNEET-2026 MEDICAL 1st ROUND
FINAL SEAT ALLOTMENT LIST"). Source marked "official" with the mirror named (owner's rule of 14 Dec 2026).

One record = the line holding SL.NO (x < 55), All India Rank (55-110) and course code ("M001MG": M medical / D dental,
college 001, last letter G govt / P private) at 110-165; the college name (165-305) wraps over two or three lines around
it, the course name (305-385), allotted category (385-440), fees (440-505) and status (505+) sit on a line within 12
points. Every word is given to the nearest record line on its page.
Read A: PyMuPDF words; read B: pdfplumber words; same bounds. They must agree on every field.

Run: python3 ka.py [again] [doc=<id> ...]   (rows in data/ka/, summary in data/ka/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402
from readhelp import plumb  # noqa: E402

OUT = Path(__file__).parent / "data" / "ka"
MIRROR = OUT / "mirror"
BASE = "https://exampath.in/assets/downloads/neet-ug/2026/state/karnataka/"
LISTS = [("ka_2026_R1_MED", 2026, "R1", "allotment-2026-r1-medical-final.pdf", "UGNEET-2026 Medical 1st Round Final Seat Allotment List"),
         ("ka_2026_R2_MED", 2026, "R2", "allotment-2026-r2-medical-final.pdf", "UGNEET-2026 Medical 2nd Round Final Seat Allotment List"),
         ("ka_2026_R3_MED", 2026, "R3", "allotment-2026-r3.pdf", "UGNEET-2026 Medical 3rd Round Final Seat Allotment List"),
         ("ka_2026_STRAY_MED", 2026, "STRAY", "allotment-2026-stray-medical.pdf", "UGNEET-2026 Medical Stray Round Final Seat Allotment List"),
         ("ka_2026_R1_DEN", 2026, "R1", "allotment-2026-r1-dental-final.pdf", "UGNEET-2026 Dental 1st Round Final Seat Allotment List"),
         ("ka_2026_R2_DEN", 2026, "R2", "allotment-2026-r2-dental-final.pdf", "UGNEET-2026 Dental 2nd Round Final Seat Allotment List"),
         ("ka_2026_R3_DEN", 2026, "R3", "allotment-2026-r3-dental.pdf", "UGNEET-2026 Dental 3rd Round Final Seat Allotment List"),
         ("ka_2026_STRAY_DEN", 2026, "STRAY", "allotment-2026-stray-dental.pdf", "UGNEET-2026 Dental Stray Round Final Seat Allotment List")]
COLS = [("college", 165, 305), ("course", 305, 385), ("cat", 385, 440), ("fees", 440, 505), ("status", 505, 600)]
CODE = re.compile(r"[MD]\d{3}[A-Z]{2}")


def read(words_of, n_pages):
    """words_of(pno) -> [(x0, y0, text)]."""
    rows, odd = [], []
    for pno in range(n_pages):
        ws = words_of(pno)
        anchors = sorted({round(y, 1) for x, y, t in ws if 110 <= x < 165 and CODE.fullmatch(t)})
        recs = {a: {"sl": [], "air": [], "code": [], **{k: [] for k, _, _ in COLS}} for a in anchors}
        for x, y, t in ws:
            if y < 115 or not anchors:  # page heading
                continue
            a = min(anchors, key=lambda v: abs(v - y))
            if abs(a - y) > 16:
                continue
            if x < 55:
                k = "sl"
            elif x < 110:
                k = "air"
            elif x < 165:
                k = "code"
            else:
                k = next((c for c, lo, hi in COLS if lo <= x < hi), None)
            if k:
                recs[a][k].append((round(y, 1), x, t))
        for a in anchors:
            r = {k: " ".join(t for _, _, t in sorted(v)) for k, v in recs[a].items()}
            r["page"] = pno + 1
            if not (r["sl"].isdigit() and r["air"].isdigit() and CODE.fullmatch(r["code"])):
                odd.append(f"page {pno + 1} y{a}: {r}")
                continue
            r["sl"], r["air"] = int(r["sl"]), int(r["air"])
            rows.append(r)
    return rows, odd


def checks(rows):
    out = []
    if [r["sl"] for r in rows] != list(range(1, len(rows) + 1)):
        out.append("serials not 1..n")
    if any(not r["cat"] or not r["status"] or not r["course"] for r in rows):
        out.append("a row without category / status / course")
    return out


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    sf = OUT / "summary.json"
    done = {s["doc"] for s in (json.loads(sf.read_text()) if sf.exists() else [])}
    for _id, year, rnd, name, title in LISTS:
        if (only and _id not in only) or (not only and _id in done and not again):
            continue
        f = MIRROR / f"ep_{name}"
        data = f.read_bytes()
        keep(d, _id, {"name": f"KEA: {title} (official file from the exampath.in mirror)", "url": BASE + name,
                      "via": "exampath.in mirror (KEA's site does not answer from this server)"}, "result", year, "Karnataka", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [(w[0], w[1], w[4]) for w in doc[i].get_text("words")], len(doc))
        with pdfplumber.open(f) as pl:
            b, odd_b = read(lambda i: plumb(pl, i, lambda p: [(w["x0"], w["top"], w["text"]) for w in p.extract_words()]), len(pl.pages))

        def used(rows):  # the college name is read past: the course code names the college
            return [{k: r[k] for k in ("sl", "air", "code", "course", "cat", "fees", "status", "page")} for r in rows]
        same = used(a) == used(b) and len(a) > 0 and not odd_a and not odd_b
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as g:
            for row in a:
                g.write(json.dumps(dict(row, round_of_list=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "url": BASE + name, "pages": len(doc), "rows": len(a), "rows_b": len(b),
             "reads_agree": same, "checks": checks(a), "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "diff": [(x, y) for x, y in zip(used(a), used(b)) if x != y][:5]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]  # re-read: parallel runs
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              s["checks"], flush=True)


if __name__ == "__main__":
    main()
