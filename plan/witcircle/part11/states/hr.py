"""Phase 1.2 pocket 15: Haryana (DMER Haryana, counselling by Pt. B.D. Sharma UHS Rohtak) MBBS/BDS seat allotment lists
2024-2026, read two ways.

Sources: uhsrugcounselling.com/Notice links each list as Images/Notifications/<n>.PDF (numbers are not reused across
years). The site keeps only the running session's files, so 2024-25 and 2025-26 files are the Internet Archive's copies
of those same addresses (each copy's own heading names its session; capture time kept as `via`); 2026-27 from the site.
Titles are the Notice page's (archived copies 20 Sep 2024 - 09 Mar 2026; live Dec 2026).
  2024: Round 1, 2, 3, Stray, Special Stray, Special Stray Round-2 (MBBS/BDS). Special Stray Round-2's later BDS list
        (no. 83) has no archived copy: a sourced gap.
  2025: Round 1, 2, 3, Stray, Round 5 (BDS), Special Stray.
  2026: Round 1, 2, 3, Stray, Special Stray, Round 6 (BDS).
Columns (found by heading): Sr No | NEET AIR | NEET score | (login / reg. no., names: read past, never stored) |
allotted institute, course, category, remark - for Round 2 and 3 twice: the previous round's seat, then this round's.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. Both follow the ruled grid; they must agree row for row.

Run: python3 hr.py [again] [doc=<id>]   (rows in data/hr/, summary in data/hr/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "hr"
CACHE = OUT / "pdf"  # the official PDFs as fetched (also kept in object storage by keep())
B = "https://uhsrugcounselling.com/Images/Notifications/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
M, D = "MBBS/BDS Courses", "BDS Course"
# (id, year, round, title as linked, number, Internet Archive capture or None = from the site)
LISTS = [
    ("hr_2024_R1", 2024, "R1", f"Round-1 Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 18, "20240827141340"),
    ("hr_2024_R2", 2024, "R2", f"Round-2 Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 35, "20240923143812"),
    ("hr_2024_R3", 2024, "R3", f"Round-3 Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 48, "20241203175643"),
    ("hr_2024_STRAY", 2024, "STRAY", f"Stray Round Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 64, "20241203175101"),
    ("hr_2024_SSTRAY", 2024, "SSTRAY", f"Special Stray Round Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 71, "20250412120323"),
    ("hr_2024_SSTRAY2", 2024, "SSTRAY2", f"Special Stray Round-2 Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2024-25", 76, "20250413075938"),
    ("hr_2025_R1", 2025, "R1", f"(Round-1) Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2025-26", 92, "20250901042437"),
    ("hr_2025_R2", 2025, "R2", f"(Round-2) Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2025-26", 108, "20250922080731"),
    ("hr_2025_R3", 2025, "R3", f"(Round-3) Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2025-26", 133, "20251109063318"),
    ("hr_2025_STRAY", 2025, "STRAY", f"(Round-Stray) Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2025-26", 143, "20251214143620"),
    ("hr_2025_R5", 2025, "R5", f"(Round-5) Provisional Allotment of seats of the Candidates for admission to {D} Academic Session 2025-26", 148, "20260113181907"),
    ("hr_2025_SSTRAY", 2025, "SSTRAY", f"(Round-Special Stray) Provisional Allotment of seats of the Candidates for admission to {M} Academic Session 2025-26", 154, "20260113184054"),
    ("hr_2026_R1", 2026, "R1", f"(Round-1) Provisional Allotment of seats for {M} for Academic Session 2026-27", 162, None),
    ("hr_2026_R2", 2026, "R2", f"(Round-2) Provisional Allotment of seats for {M} for Academic Session 2026-27", 175, None),
    ("hr_2026_R3", 2026, "R3", f"(Round-3) Provisional Allotment of seats for {M} for Academic Session 2026-27", 186, None),
    ("hr_2026_STRAY", 2026, "STRAY", f"(Round-Stray) Provisional Allotment of seats for {M} for Academic Session 2026-27", 205, None),
    ("hr_2026_SSTRAY", 2026, "SSTRAY", f"(Round-Special Stray) Provisional Allotment of seats for {M} for Academic Session 2026-27", 212, None),
    ("hr_2026_R6", 2026, "R6", f"(Round-6) Provisional Allotment of seats for {D} for Academic Session 2026-27", 218, None),
]
COURSES = ("M.B.B.S.", "B.D.S.")
ROLE = [(r"^srno$", "sno"), (r"air$|allindiarank$", "air"), (r"score$", "score"),
        (r"^loginid$|^regno$|name$", None), (r"^allottedinstitute", "inst"), (r"^(allotted)?course", "course"),
        (r"^allottedcat", "acat"), (r"^remark", "remark")]
FIELDS = ["sno", "air", "score", "inst", "course", "acat", "remark", "pinst", "pcourse", "pcat", "premark"]
PREV = {"inst": "pinst", "course": "pcourse", "acat": "pcat", "remark": "premark"}


def cell(c):
    return " ".join((c or "").split())


def header(row):
    """Heading row -> fields. A role met twice (Round 2 / 3 lists) is the previous round's seat first, then this round's."""
    fs, seen = [], set()
    for c in row:
        k = re.sub(r"[^a-z0-9]", "", cell(c).lower())
        f = next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?"
        if f in PREV and f in seen:
            fs[fs.index(f)] = PREV[f]
        seen.add(f)
        fs.append(f)
    return fs if fs and fs[0] == "sno" and "air" in fs else None


def read(tables_of, n_pages):
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for raw in t:
                h = header(raw)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if not any(cs) or (cs[0] and not cs[0][:1].isdigit() and not any(cs[1:])):
                    continue  # empty, or the page's title printed as a row of the grid
                if fs is None or len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs or [])}: {cs[:3]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in FIELDS:
                        r[f] = c
                for f in ("course", "pcourse"):
                    r[f] = r[f].replace(" ", "")
                for f in ("acat", "pcat"):  # codes wrap mid-word and lose "_" at the wrap in one read: letters, digits, "-"
                    r[f] = re.sub(r"[\s_]+", "", r[f]).upper()
                for f in ("sno", "air", "score"):
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    else:
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r} in {cs[:3]}")
                        r[f] = None
                if r["sno"] is None:
                    continue
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def fetch(n, ts):
    f = CACHE / f"{n}.pdf"
    if f.exists():
        return f.read_bytes()
    url = f"https://web.archive.org/web/{ts}id_/{B}{n}.PDF" if ts else f"{B}{n}.PDF"
    data = S.get(url, timeout=200, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    out = []
    sn = [r["sno"] for r in rows]
    if sn != list(range(1, len(sn) + 1)):
        out.append("serial numbers do not run 1..n")
    air = [r["air"] for r in rows]
    if len(set(air)) != len(air):
        out.append("an AIR listed twice")
    if any(not r["air"] for r in rows):
        out.append("a row without AIR")
    return out


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, title, n, ts in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(n, ts)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        ref = {"name": title, "url": f"{B}{n}.PDF"}
        if ts:
            ref["via"] = f"https://web.archive.org/web/{ts}id_/{B}{n}.PDF"
        keep(d, _id, ref, "result", year, "Haryana", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [t.extract() for t in doc[i].find_tables().tables], len(doc))
        with pdfplumber.open(CACHE / f"{n}.pdf") as pl:
            # overprinted ("bold") letters are drawn twice on some lists (2025 Special Stray): "NNCC MMeeddiiccaall"
            b, odd_b = read(lambda i: pl.pages[i].dedupe_chars().extract_tables(), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        own = checks(a)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": ref["url"], "via": ref.get("via"), "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "mbbs_bds": sum(1 for x in a if x["course"] in COURSES), "reads_agree": same,
             "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10], "n_odd": [len(odd_a), len(odd_b)],
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
