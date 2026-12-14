"""Phase 1.2 pocket 2b: Delhi's own MBBS counselling by GGSIP University (programme code 103: Delhi-quota seats of
GGSIPU's medical colleges, e.g. Dr BSA Medical College, NDMC Medical College, Army College of Medical Sciences), beside
the DU / IP quotas MCC allots (already in MCC's build). Found 14 Dec 2026 with Claude's web search, every file fetched by
this server from GGSIPU's own addresses (ipu.ac.in/Pubinfo<year>/ and its NIC CDN cdnbbsr.s3waas.gov.in/s3ea119...);
data/dl/links_checked.json, data/dl/ipu_links.json.

Lists (allotted candidates per round): columns by heading (serial, round, application / roll no. and name read past and
never stored, NEET rank, institute, programme, allotted quota, allotted category).
Read A: PyMuPDF's table finder; read B: pdfplumber's. They must agree row for row. Scanned lists (no text layer) are read
from the page pictures by Claude Sonnet 5.5, twice, independently; the two must agree (a third read decides a page where
they do not). GGSIPU's own "Cutoff Report" per round is the third look (dl_cut.py).

Run: python3 dl.py [again] [doc=<id>]   (rows in data/dl/, summary in data/dl/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf
import requests

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "dl"
CACHE = OUT / "pdf"
CDN = "https://cdnbbsr.s3waas.gov.in/s3ea119a40c1592979f51819b0bd38d39d/uploads/"
IPU = "https://ipu.ac.in/Pubinfo"
# (id, year, round, kind, url, title)
LISTS = [
    ("dl_2024_R1", 2024, "R1", "list", IPU + "2024/nt020924431p%20(11).pdf", "List of candidates allotted seat in MBBS (code 103) after Round 01, GGSIPU 2024-25"),
    ("dl_2024_R1_CUT", 2024, "R1", "cut", CDN + "2024/08/2024083130.pdf", "MBBS (CET CODE-103): Cut-off in allotment in Round 01, 2024-25"),
    ("dl_2024_R2", 2024, "R2", "list", "https://www.ipu.ac.in/Pubinfo2024/nt300924631p%20(7).pdf", "List of candidates allotted / upgraded, Round 02, MBBS 2024-25 (scanned)"),
    ("dl_2024_R4_REPORTED", 2024, "R4", "reported", IPU + "2024/nt011024600p%20(6).pdf", "List of reported candidates up to Round 3 and allotted candidates during Round 04, GGSIPU 2024-25"),
    ("dl_2024_SPECIAL_STRAY", 2024, "SPECIAL_STRAY", "list", "https://www.ipu.ac.in/Pubinfo2024/nt0512248%20(4).pdf", "List of candidates allotted and reported in MBBS (code 103) after Special Stray Round, GGSIPU 2024-25"),
    ("dl_2025_R1", 2025, "R1", "list", IPU + "2025/nt180825731%20(5).pdf", "List of candidates allotted seat in MBBS (Code 103), GGSIPU 2025-26 (Round 1)"),
    ("dl_2025_R1_CUT", 2025, "R1", "cut", IPU + "2025/nt140825518%20(7).pdf", "Cutoff Report, MBBS 2025 [CODE-103] Round 1"),
    ("dl_2025_R2", 2025, "R2", "list", CDN + "2025/09/20250925409539838.pdf", "MBBS (Code-103) Allotted Candidates List, GGSIPU Round 02, 2025-26"),
    ("dl_2025_R2_CUT", 2025, "R2", "cut", IPU + "2025/nt2509256p.pdf", "MBBS Cut Off Report, CODE-103, 24.09.2025"),
    ("dl_2025_R2X", 2025, "R2X", "list", CDN + "2025/10/202510012052207740.pdf", "MBBS Allotted Candidates List, GGSIPU Extended Round 02, 2025-26"),
    ("dl_2025_R2X_CUT", 2025, "R2X", "cut", IPU + "2025/nt300925600%20(6).pdf", "MBBS (Code-103): Cut Off in allotment in Extended Round 02, 2025-26"),
    ("dl_2025_R3", 2025, "R3", "list", IPU + "2025/nt301025330%20(3).pdf", "MBBS Allotted Candidates List of Round 03, 2025-26"),
    ("dl_2025_R3_CUT", 2025, "R3", "cut", IPU + "2025/nt291025645%20(9).pdf", "MBBS (Code-103): Cut Off in allotment in Round 03, 2025-26"),
    ("dl_2025_STRAY", 2025, "STRAY", "list", CDN + "2025/11/202511191748793271.pdf", "GGSIPU MBBS allotted list, Stray Round, 2025-26"),
    ("dl_2025_SPECIAL_STRAY", 2025, "SPECIAL_STRAY", "list", IPU + "2025/nt020126500%20(8).pdf", "GGSIPU MBBS allotted candidates, Special Stray Round 2025-26"),
    ("dl_2026_R1", 2026, "R1", "list", CDN + "2026/08/202608271495127589.pdf", "Provisional seat allotment in MBBS (CODE-103), Round 01, GGSIPU 2026-27"),
    ("dl_2026_R1_CUT", 2026, "R1", "cut", CDN + "2026/08/20260827300118955.pdf", "MBBS (CODE-103) Cutoff Round 01, 2026"),
    ("dl_2026_R2", 2026, "R2", "list", CDN + "2026/09/202609151604629451.pdf", "Provisional list of allotted candidates, Round 02, MBBS (CODE 103) 2026-27"),
    ("dl_2026_R2_CUT", 2026, "R2", "cut", CDN + "2026/09/20260915603423442.pdf", "MBBS (CODE-103) Cutoff Round 02, 2026"),
    ("dl_2026_R3", 2026, "R3", "reported", CDN + "2026/11/20261109618924804.pdf", "List of candidates reported after allotment of seat in MBBS (CODE 103) up to Round 03, GGSIPU 2026-27"),
    ("dl_2026_R3_CUT", 2026, "R3", "cut", CDN + "2026/10/202610081609171604.pdf", "MBBS (CODE-103) Cutoff Round 03, GGSIPU 2026"),
]
ROLE = [(r"^s\.?l?\.?no\.?$", "sno"), (r"^roundno\.?$", "round"), (r"rank", "rank"), (r"institute", "inst"),
        (r"^program", "program"), (r"allot+edquota", "quota"), (r"allot+edcat", "cat"), (r"^reportingstatus", "status")]
FIELDS = ("sno", "round", "rank", "inst", "quota", "cat", "status")
PICTURE_COLUMNS = {"sno": "serial number (integer)", "rank": "NEET UG rank (integer)", "inst": "institute allotted, full text",
                   "quota": "allotted quota code as printed (e.g. HS, OS, AI)", "cat": "allotted category code as printed (e.g. OPNO, SCNO, NOAF)"}


def cell(c):
    return " ".join((c or "").split())


def header(row):
    fs = []
    for c in row:
        k = re.sub(r"[^a-z0-9.]", "", cell(c).lower())
        fs.append(next((f for pat, f in ROLE if re.search(pat, k)), None))
    return fs if "rank" in fs and "inst" in fs and ("cat" in fs or "quota" in fs) else None


def read(tables_of, n_pages):
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for raw in t:
                h = header(raw)
                if h:
                    fs = h
                    continue
                cs = [cell(c) for c in raw]
                if fs is None or not cs or not re.fullmatch(r"\d+\.?", cs[0]):
                    continue
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: {len(cs)} cells, heading {len(fs)}: {cs[:2]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f:
                        r[f] = c
                r["sno"] = int((r["sno"] or cs[0]).rstrip("."))
                r["rank"] = int(r["rank"]) if r["rank"].isdigit() else None
                if r["rank"] is None:
                    odd.append(f"page {pno + 1}: rank {cs}")
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def picture_read(data, n_pages, tag):
    """Scanned list: Claude reads every page picture; rows as printed."""
    from claude import read_page
    rows = []
    for pno in range(1, n_pages + 1):
        for r in read_page(data, pno, PICTURE_COLUMNS, hint=f"GGSIPU MBBS allotment list ({tag}). Candidates' names are not needed."):
            rows.append({"sno": int(str(r.get("sno")).rstrip(".")) if str(r.get("sno") or "").rstrip(".").isdigit() else None,
                         "round": "", "rank": int(r["rank"]) if str(r.get("rank") or "").isdigit() else None,
                         "inst": cell(r.get("inst")), "quota": cell(r.get("quota")), "cat": cell(r.get("cat")), "status": "", "page": pno})
    return rows


def fetch(_id, url):
    f = CACHE / f"{_id}.pdf"
    if f.exists():
        return f.read_bytes()
    data = requests.get(url, timeout=120, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"}).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    out = []
    if [r["sno"] for r in rows] != list(range(1, len(rows) + 1)):
        out.append("serials not 1..n")
    if any(not (r["rank"] and r["inst"] and (r["cat"] or r["quota"])) for r in rows):
        out.append("a row without rank / institute / category")
    return out


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, kind, url, title in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(_id, url)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        keep(d, _id, {"name": "GGSIPU: " + title, "url": url}, {"list": "result", "cut": "closing-ranks", "reported": "reported"}[kind],
             year, "Delhi", data)
        doc = pymupdf.open(stream=data)
        scanned = sum(len(p.get_text().strip()) for p in doc) < 50
        if kind == "cut":
            s = {"doc": _id, "year": year, "round": rnd, "kind": kind, "title": title, "url": url, "pages": len(doc), "scanned": scanned}
        else:
            if scanned:
                a = picture_read(data, len(doc), f"{year} {rnd}, read 1")
                b = picture_read(data, len(doc), f"{year} {rnd}, read 2")
                how, odd_a, odd_b = "picture (Claude Sonnet 5.5, two reads)", [], []
                if a != b:  # a third read decides each differing row
                    c = picture_read(data, len(doc), f"{year} {rnd}, read 3")
                    a = [x if x == y or x == z else y if y == z else x for x, y, z in zip(a, b, c)] if len(a) == len(b) == len(c) else a
                    how += ", third read on differences"
            else:
                a, odd_a = read(lambda i: [x.extract() for x in doc[i].find_tables().tables], len(doc))
                with pdfplumber.open(CACHE / f"{_id}.pdf") as pl:
                    b, odd_b = read(lambda i: pl.pages[i].dedupe_chars().extract_tables(), len(pl.pages))
                how = "text (PyMuPDF / pdfplumber tables)"
            def norm(rows):  # PyMuPDF splits some words of the institute's name with spaces ("Army Co llege"): compared without spaces
                return [dict(r, inst=r["inst"].replace(" ", "")) for r in rows]
            same = norm(a) == norm(b) and len(a) > 0 and not odd_a and not odd_b
            if same and not scanned:
                a = b  # pdfplumber's spacing of the names
            with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
                for row in a:
                    f.write(json.dumps(dict(row, year=year, round_of_list=rnd)) + "\n")
            s = {"doc": _id, "year": year, "round": rnd, "kind": kind, "title": title, "url": url, "pages": len(doc), "scanned": scanned,
                 "how": how, "rows": len(a), "rows_b": len(b), "reads_agree": same, "checks": checks(a), "odd_a": odd_a[:10],
                 "odd_b": odd_b[:10], "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", s.get("rows", "-"), "rows", "scanned" if scanned else "",
              ("agree" if s.get("reads_agree") else f"DIFFER (b {s.get('rows_b')})") if kind != "cut" else "", s.get("checks", ""), flush=True)


if __name__ == "__main__":
    main()
