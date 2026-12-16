"""Phase 50 (pocket a, REQ-1172/1173): MCC NEET-UG allotment PDFs (every round) -> closing ranks, read as TABLES.

Later-round MCC PDFs put several rounds side by side and centre multi-line cells vertically, so a line-based text read
(research/mcc.py, kept for Round 1 checks) loses rows. Here each page's ruled table is read cell by cell (pdfplumber),
then the SAME rules as mcc.parse apply:
  * the current round is the LAST block of columns: Round 1 = quota, institute, course, allotted category, candidate
    category, remarks; later rounds add the option number before the remarks;
  * a seat counts when its remarks say allotted / upgraded / retained (not "not allotted", cancelled, surrendered ...);
  * a category's closing rank counts non-PwD candidates only; PwD candidates (PwD seat, or a PwD candidate on any seat)
    get their own "<category>-PwD" row;
  * closing rank = the highest rank allotted IN THAT ROUND per institute (its full name + address as printed in the
    current-round column) + course + quota + category.
Each closing row keeps its source PDF, page, round and year, and is re-found in that page's text (verify()).
Read-only, no AI.  CLI:  nice python3 -m features.colleges.research.mcc_tables <pdf> <round> <out.json>"""
import json
import re
import sys
from multiprocessing import Pool

import pdfplumber

TAKEN = re.compile(r"allot|upgrad|retain", re.I)
NOT_TAKEN = re.compile(r"not\s+allot|cancel|surrender|withdraw|vacat", re.I)
COURSE = re.compile(r"^(MBBS|BDS)$", re.I)


def clean(c) -> str:
    return re.sub(r"\s+", " ", (c or "").replace("\n", " ")).strip()


def _pages(args):
    path, lo, hi = args
    out = []
    with pdfplumber.open(path) as pdf:
        for i in range(lo, min(hi, len(pdf.pages))):
            for t in pdf.pages[i].extract_tables():
                for r in t:  # line breaks kept: a name wrapped mid-word is joined back by its vocabulary (neet_build)
                    out.append((i + 1, [(c or "").strip() for c in r]))
    return out


def table_rows(path: str, procs: int = 3, chunk: int = 60) -> list:
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
    with Pool(procs) as pool:
        parts = pool.map(_pages, [(path, lo, lo + chunk) for lo in range(0, n, chunk)])
    return [r for p in parts for r in p]


def row(cells: list, first_round: bool = False):
    """-> dict for a candidate row, or None for headers / abbreviation tables. A one-round table (Round 1, Stray,
    Special Stray: 8 columns) has no option number."""
    first_round = first_round or len(cells) == 8
    cells = [c if i == len(cells) - (6 if first_round else 7) + 1 else clean(c) for i, c in enumerate(cells)]  # the institute keeps its line breaks
    if len(cells) < 7 or not all(cells):
        return None
    nums = [c for c in cells[:2] if c.isdigit()]
    if not nums:
        return None
    rank = int(cells[1]) if cells[1].isdigit() and cells[0].isdigit() else int(cells[0])
    if first_round:
        q, inst, crs, cat, cand, rem = cells[-6:]
        opt = ""
    else:
        q, inst, crs, cat, cand, opt, rem = cells[-7:]
    return {"rank": rank, "quota": q, "institute": inst, "course": crs, "category": cat, "candidate_category": cand,
            "option": opt, "remarks": rem}


def closing(rows: list, round_name: str, source: str, year: int = 2025) -> list:
    groups: dict = {}
    for page, r in rows:
        if r["quota"] == "-" or not COURSE.match(r["course"]):
            continue
        if not TAKEN.search(r["remarks"]) or NOT_TAKEN.search(r["remarks"]):
            continue
        pwd = bool(re.search(r"pwd|ph\b", f"{r['category']} {r['candidate_category']}", re.I))
        seat = re.sub(r"[\s-]*(PwD|PH)\b", "", r["category"], flags=re.I).strip() or r["category"]
        cat = f"{seat}-PwD" if pwd else seat
        k = (r["institute"], r["course"].upper(), r["quota"], cat)
        g = groups.setdefault(k, {"closing_rank": 0, "seats_allotted": 0, "page": page})
        g["seats_allotted"] += 1
        if r["rank"] > g["closing_rank"]:
            g["closing_rank"], g["page"] = r["rank"], page
    return [{"institute": k[0], "course": k[1], "quota": k[2], "category": k[3], **v, "round": round_name, "year": year,
             "source": source} for k, v in sorted(groups.items())]


def read(path: str, round_name: str, source: str, procs: int = 3) -> dict:
    raw = table_rows(path, procs)
    first = round_name == "Round 1"
    rows, skipped = [], 0
    for page, cells in raw:
        r = row(cells, first)
        if r is None:
            skipped += 1
            continue
        rows.append((page, r))
    return {"round": round_name, "source": source, "candidate_rows": len(rows), "other_rows": skipped,
            "closing_ranks": closing(rows, round_name, source)}


def page_texts(path: str) -> list:
    """Each page's text (poppler's pdftotext, a second reader independent of pdfplumber's table cells)."""
    import subprocess
    out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
    return out.split("\f")


def verify(path: str, closing_rows: list) -> list:
    """Re-find each closing row on its page with a second reader (pdftotext): the rank as a word, the institute's first
    word, the quota's first word and the category's first word. -> the rows that are NOT re-found (must be empty)."""
    pages = page_texts(path)
    bad = []
    for c in closing_rows:
        text = re.sub(r"\s+", " ", pages[c["page"] - 1] if c["page"] - 1 < len(pages) else "")
        inst = re.escape(re.findall(r"\w+", c["institute"])[0])
        quota = re.escape(re.findall(r"\w+", c["quota"])[0][:4])  # a quota name can wrap mid-word in a cell ("Non- / Resident")
        need = [rf"(^|\s){c['closing_rank']}(\s|$)", inst, rf"\b{quota}", re.escape(c["category"].split("-")[0])]
        if not all(re.search(n, text, re.I) for n in need):
            bad.append(c)
    return bad


if __name__ == "__main__":
    pdf, rnd, out = sys.argv[1:4]
    res = read(pdf, rnd, sys.argv[4] if len(sys.argv) > 4 else pdf)
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(rnd, res["candidate_rows"], res["other_rows"], len(res["closing_ranks"]))
