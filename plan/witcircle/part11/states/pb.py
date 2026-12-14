"""Phase 1.2 pocket 16: Punjab (Baba Farid University of Health Sciences, Faridkot) MBBS/BDS state allotment lists 2026,
read two ways; 2024 and 2025 from the University's own cut-off sheet (pb_cut.py).

Sources: admission.bfuhsonline.ac.in/mbbs_bds/mbbsbds.asp links every file under MBBS2026/ (data/pb/links_all.json).
  2026: Round 1 (29.08 allocation; the 27.08 provisional list kept, superseded), Round 2 (15.09 allocation after
        objections + the 16.09 amendment of 4 candidates; the 12.09 provisional list kept, superseded), J&K Migrants
        (21.09), Round 3 (final result; the 10.10 provisional list kept, superseded), Stray (23.10; the 22.10 list kept,
        superseded), Round 5 BDS (11.11) + the 12.11 revised allotment against a vacant seat. The Special Round (6th)
        was taking willingness when read.
  2024, 2025: "Cut off of session 2024 and 2025 of MBBS/BDS" (MBBS2026/), final closing NEET rank and lowest marks per
        college, course and quota-category; the round lists of those years are no longer on the site or archived.
Columns (by heading): merit no. | regd. / roll no., names, gender (read past, never stored) | NEET rank | joined college,
course, quota, category (Round 2 / 3: the seat held before) | allotted college, course, quota, category | status
(New Allotted / No Change / Upgraded ...). Round 1 prints the State Merit No. but no NEET rank: its NEET rank is taken
from the University's merit list of 15.08.2026 (merit no. -> NEET rank, matched in memory).
Read A: PyMuPDF's table finder. Read B: pdfplumber's. They must agree row for row.

Run: python3 pb.py [again] [doc=<id>]   (rows in data/pb/, summary in data/pb/summary.json)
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
from readhelp import mu_find, plumb  # noqa: E402

OUT = Path(__file__).parent / "data" / "pb"
CACHE = OUT / "pdf"
B = "https://admission.bfuhsonline.ac.in/MBBS2026/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
# (id, year, round, file under MBBS2026/); the title is the University's link text (links_all.json)
LISTS = [
    ("pb_2026_R1_FIRST", 2026, "R1-FIRST", "ProvisionalSelectionList-270826.pdf"),
    ("pb_2026_R1", 2026, "R1", "AllocationofSeats-1stRoundcounselling-290826.pdf"),
    ("pb_2026_R2_FIRST", 2026, "R2-FIRST", "Allocation of Seats - 2nd Round counselling 12.09.26.pdf"),
    ("pb_2026_R2", 2026, "R2", "Final Allocation of Seats - 2nd Round counselling 15.09.26.pdf"),
    ("pb_2026_R2_AMD", 2026, "R2", "Final Allocation of Seats - 2nd Round counselling 16.09.26_amd.pdf"),
    ("pb_2026_JKM", 2026, "JKM", "Allotment of Seat under J&K Migrants category 21-09-2026.pdf"),
    ("pb_2026_R3_FIRST", 2026, "R3-FIRST", "Provisional Allotment of 3rd Round Result 10.10.26.pdf"),
    ("pb_2026_R3", 2026, "R3", "FinalAllotmentofSeats3rdRounddated11-11-26.pdf"),
    ("pb_2026_STRAY_FIRST", 2026, "STRAY-FIRST", "Provisional Allotment Stray Round 221026.pdf"),
    ("pb_2026_STRAY", 2026, "STRAY", "23-10-2026/ProvisionalAllotment.pdf"),
    ("pb_2026_R5", 2026, "R5", "11-11-26/Allotment-BDS.pdf"),
    ("pb_2026_R5_REV", 2026, "R5", "Publice Notice regarding revised result.pdf"),
]
MERIT = ("pb_2026_R1_MERIT", 2026, "MeritList/Merit List Round _1508.pdf")
# NRI candidates print State Merit No. 0 in Round 1: their NEET rank is the NRI merit list's (roll no. -> rank, matched in
# memory; the roll no. is never stored)
NRI_MERIT = ("pb_2026_R1_NRI_MERIT", 2026, "MeritList/Revised NRI UG-MERIT-2026 15_08.pdf")
CUTOFF = ("pb_2024_2025_CUTOFF", 2025, "Cut off of session 2024 and 2025 of MBBSBDS.pdf")
ROLE = [(r"^(state)?meritno$|^mno$", "mno"), (r"^neetrank$", "air"),
        (r"^joinedcolleg", "jinst"), (r"^joinedcourse", "jcourse"), (r"^joinedquota", "jquota"), (r"^joinedcateg", "jcat"),
        (r"^allot+edcolleg|^collegename$", "inst"), (r"^allot+edcourse|^course$", "course"), (r"^allot+edquota", "quota"),
        (r"^allot+edcateg", "acat"), (r"^status$", "status"), (r"rollno$|^neetrollnocandidat", "roll"),
        (r"regdno|regnno|name$|^gender$", None)]
FIELDS = ["mno", "air", "inst", "course", "quota", "acat", "jinst", "jcourse", "jquota", "jcat", "status", "roll"]


def cell(c):
    return " ".join((c or "").split())


def header(row, *below):
    """A heading row (or two or three: 'State | Allotted' over 'Merit | Course' over 'No |') -> fields."""
    cs = [cell(c) for c in row]
    for b_row in below:
        cs = [(a + " " + cell(b)).strip() for a, b in zip(cs, b_row)]
    fs = []
    for c in cs:
        k = re.sub(r"[^a-z0-9]", "", c.lower())
        fs.append(next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?")
    return fs if "mno" in fs and "inst" in fs else None


def read(tables_of, n_pages):
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for i, raw in enumerate(t):
                h = header(raw)
                if not h and i + 1 < len(t) and cell(raw[0]) == "State" and cell(t[i + 1][0]).startswith("Merit"):
                    h = header(raw, t[i + 1]) or (header(raw, t[i + 1], t[i + 2]) if i + 2 < len(t) else None)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if fs is None or not any(cs) or not cs[0][:1].isdigit():
                    continue  # titles, dates, the second heading line
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:2]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in FIELDS:
                        r[f] = c
                for f in ("course", "jcourse"):
                    r[f] = r[f].replace(" ", "").rstrip(".") + ("." if r[f] else "")
                # Round 1 page 7: PyMuPDF's finder joins "NEET Roll No" and "Candidate's Name" into one column; the
                # roll no. is that cell's 10-digit number, before the name or after it when the name wraps ("AJAYDEEP
                # SINGH\n3805102403") (only matched in memory, never stored)
                m = re.search(r"(?<!\d)\d{10}(?!\d)", r["roll"])
                r["roll"] = m.group(0) if m else ""
                for f in ("mno", "air"):
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    elif r[f] == "" and f == "air":
                        r[f] = None
                    else:
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r}")
                        r[f] = None
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def tables_a(page):
    """Read A's tables: PyMuPDF's finder, plus any ruled grid it left out (the last page of the 12.09 Round 2 list
    draws one candidate as a one-row table of its own, below a court note; the finder skips it). Such a grid's cells
    are read straight off the page: its lines give the cells, PyMuPDF the text in each."""
    found = sorted(mu_find(page), key=lambda t: t.bbox[1])  # ruled lines first: the layout model rebuilt 3rd-round
    # rows from words, one row per text line (a wrapped college name split over three rows)
    out = [t.extract() for t in found]
    boxes = [pymupdf.Rect(t.bbox) + (-2, -2, 2, 2) for t in found]
    rs = [d["rect"] * page.rotation_matrix for d in page.get_drawings()]
    rs = [r for r in rs if not any(b.contains(r) for b in boxes)]
    vs = [r for r in rs if r.width < 2 and r.height > 5]
    ys = sorted({round((r.y0 + r.y1) / 2) for r in rs if r.height < 2 and r.width > 5})
    for y0, y1 in zip(ys, ys[1:]):
        if any(b.y0 <= (y0 + y1) / 2 <= b.y1 for b in boxes):  # a row of a grid the finder did find (15.09 Round 2, last page)
            continue
        xs = sorted({round((r.x0 + r.x1) / 2, 1) for r in vs if r.y0 <= y0 + 2 and r.y1 >= y1 - 2})
        if len(xs) > 3:
            out.append([[page.get_textbox(pymupdf.Rect(a, y0, b, y1) * page.derotation_matrix)
                         for a, b in zip(xs, xs[1:])]])
    return out


def merit_air(path):
    """{merit no.: NEET rank} from the merit list's text rows (merit no., regd. no., roll no., marks, rank, ...)."""
    out = {}
    for p in pymupdf.open(path):
        for m in re.finditer(r"(?<!\d)(\d{1,5}) \d{6} \d{10} \d{1,3} (\d{1,7}) ", " ".join(p.get_text().split())):
            out.setdefault(int(m.group(1)), int(m.group(2)))
    return out


def nri_air(path):
    """{roll no.: NEET rank} from the NRI merit list's text rows (merit no., roll no., marks, rank, ...)."""
    out = {}
    for p in pymupdf.open(path):
        for m in re.finditer(r"(?<!\d)\d{1,4} (\d{10}) \d{1,3} (\d{1,7}) ", " ".join(p.get_text().split())):
            out.setdefault(m.group(1), int(m.group(2)))
    return out


def fetch(name):
    f = CACHE / re.sub(r"[^A-Za-z0-9.]+", "_", name)
    if f.exists():
        return f.read_bytes()
    data = S.get(B + name, timeout=250, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    out = []
    held = [r for r in rows if r["inst"]]
    if any(not r["mno"] and r["acat"] != "NRI" for r in rows):
        out.append("a row without merit no.")
    mnos = [r["mno"] for r in held if r["mno"]]
    if len(set(mnos)) != len(mnos):
        out.append("a merit no. holding two seats")
    nri = [r["roll"] for r in held if not r["mno"]]
    if len(set(nri)) != len(nri) or not all(nri):
        out.append("an NRI roll no. holding two seats, or missing")
    return out


def main():
    d = db()
    titles = {u.split("MBBS2026/")[-1]: v["title"] for u, v in json.loads((OUT / "links_all.json").read_text()).items()}
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, name in (MERIT, NRI_MERIT, CUTOFF):
        data = fetch(name)
        if data[:4] == b"%PDF":
            keep(d, _id, {"name": titles.get(name, name), "url": B + name}, "closing-ranks" if _id == CUTOFF[0] else "merit-list",
                 year, "Punjab", data)
    air_of = merit_air(CACHE / re.sub(r"[^A-Za-z0-9.]+", "_", MERIT[2]))
    nri_of = nri_air(CACHE / re.sub(r"[^A-Za-z0-9.]+", "_", NRI_MERIT[2]))
    for _id, year, rnd, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        title = titles.get(name, name)
        keep(d, _id, {"name": title, "url": B + name}, "result", year, "Punjab", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: tables_a(doc[i]), len(doc))
        with pdfplumber.open(CACHE / re.sub(r"[^A-Za-z0-9.]+", "_", name)) as pl:
            # overprinted ("bold") letters are drawn twice on some lists: pdfplumber would read "BB..DD..SS."
            b, odd_b = read(lambda i: plumb(pl, i, lambda p: p.dedupe_chars().extract_tables()), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        diff = json.loads(json.dumps([(x, y) for x, y in zip(a, b) if x != y][:5]))  # as read, before any rank is filled in
        own = checks(a)
        merit = rnd.startswith("R1")
        for r in a:
            if merit and r["air"] is None and r["mno"]:
                r["air"] = air_of.get(r["mno"])
                r["air_from"] = "merit list 15.08.2026"
            elif merit and r["air"] is None and r["acat"] == "NRI":
                r["air"] = nri_of.get(r["roll"])
                r["air_from"] = "NRI merit list 15.08.2026"
        if merit and any(r["air"] is None and r["mno"] for r in a):
            own.append(f"{sum(1 for r in a if r['air'] is None and r['mno'])} merit nos. not on the merit list")
        # an NRI roll no. on none of the published NRI merit lists (13.08, revised 15.08, 2nd round's): no rank to use;
        # the row is kept, pb_cut.py leaves it out of the cut-offs and counts it
        unranked = sum(1 for r in a if r["air"] is None and not r["mno"]) if merit else 0
        for r in a + b:
            r.pop("roll", None)  # matched in memory only
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": B + name, "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)], "diff": diff,
             **({"merit_list_rows": len(air_of), "nri_without_rank": unranked} if merit else {})}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]  # re-read: parallel runs
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
