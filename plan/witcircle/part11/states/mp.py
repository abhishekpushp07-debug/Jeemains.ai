"""Phase 1.2 pocket 19: Madhya Pradesh (Directorate of Medical Education, MP State Combined NEET UG Counselling, on
dme.mponline.gov.in) MBBS/BDS allotment lists 2024-2026 and the Directorate's own opening / closing tables, read two ways.

Sources: the UG counselling page's notice boards (Profile/Instructions.aspx?tab=1..6; data/mp/instr_links.json) for
2026; for 2024 and 2025 the same boards as the Internet Archive kept them (data/mp/wayback_links.json), the files
themselves fetched from the Directorate's own folder ql_dme/DMECounselling_Public/DMEUG/<year>/ (still served).
  2024: First Round, Second Round, MOP UP Round (each: allotment list + opening/closing table).
  2025: First Round (V001, then the Revised V002 list after the notice cancelling first-round allotments: V001 read,
        kept, superseded), Second Round, MOP UP Round (V2), Special Court Round (Guru Gobind Dental College, Burhanpur).
  2026: First Round, Second Round, MOP UP Round.
  Stray vacancy rounds: only eligibility lists and vacancies are on the boards (no allotment list).
Allotment list columns (by heading): S.NO | roll no., name (read past, never stored) | NEET AI rank | NEET score |
common rank | MP state rank | MP domicile | eligible category (the candidate's) | allotted institute type, course,
college, category/class (UR/X/OP: category / sub-category / gender class).
Opening / closing tables: institute code, type, name, course | opening, closing AI rank | opening, closing score |
allotted category/class | total allotted | MP domicile status.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. They must agree row for row.

Run: python3 mp.py [again] [doc=<id>]   (rows in data/mp/, summary in data/mp/summary.json)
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
from readhelp import plumb  # noqa: E402

OUT = Path(__file__).parent / "data" / "mp"
CACHE = OUT / "pdf"
B = "https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
# (id, year, round, kind, file under DMEUG/)
LISTS = [
    ("mp_2024_R1", 2024, "R1", "list", "2024/First Round Allotment Result of MP State NEET UG Counselling 2024_28.pdf"),
    ("mp_2024_R1_OC", 2024, "R1", "oc", "2024/First Round Allotment Opening Closing of MP State NEET UG Counselling 2024_27.pdf"),
    ("mp_2024_R2", 2024, "R2", "list", "2024/DME UG Second Round Allotment Result 2024_51.pdf"),
    ("mp_2024_R2_OC", 2024, "R2", "oc", "2024/DME UG Second Round Allotment Opening Closing 2024_50.pdf"),
    ("mp_2024_MOPUP", 2024, "MOPUP", "list", "2024/MOP UP Round DME UG Allotment Result 2024_63.pdf"),
    ("mp_2024_MOPUP_OC", 2024, "MOPUP", "oc", "2024/MOP UP Round DME UG Allotment Opening Closing 2024_64.pdf"),
    ("mp_2025_R1_FIRST", 2025, "R1-FIRST", "list", "2025/2025_DME_UG_DISPLAY FINAL RESULT_FR_V001_29.pdf"),
    ("mp_2025_R1_FIRST_OC", 2025, "R1-FIRST", "oc", "2025/2025_DME_UG__DISPLAY OPENING_CLOSING_FR_V001_30.pdf"),
    ("mp_2025_R1", 2025, "R1", "list", "2025/2025_DME_UG_ Revised First Round Allotment List (Provisional)_FR_V002_32.pdf"),
    ("mp_2025_R1_OC", 2025, "R1", "oc", "2025/2025_DME_UG_ Revised First Round Allotment Opening Closing _FR_V002_34.pdf"),
    ("mp_2025_R2", 2025, "R2", "list", "2025/Display Second Round Allotment List 2025_DME_UG_SR_REPORT_64.pdf"),
    ("mp_2025_R2_OC", 2025, "R2", "oc", "2025/Display Second Round Allotment Opening Closing 2025_DME_UG_SR_REPORT_65.pdf"),
    ("mp_2025_MOPUP", 2025, "MOPUP", "list", "2025/Display allotment _MOPUP_ROUND_V2 _94.pdf"),
    ("mp_2025_MOPUP_OC", 2025, "MOPUP", "oc", "2025/DISPLAY_OPENING_CLOSING MOPUP ROUND V2_93.pdf"),
    ("mp_2025_COURT", 2025, "COURT", "list", "2025/Display allotment _GURUGOBIND_COLLEGE_110.pdf"),
    ("mp_2025_COURT_OC", 2025, "COURT", "oc", "2025/Display Special court round opening closing _GURUGOBIND_COLLEGE_109.pdf"),
    ("mp_2026_R1", 2026, "R1", "list", "2026/Display 2026_DME_UG_ALLOTMENT_REPORT_FR_31.pdf"),
    ("mp_2026_R1_OC", 2026, "R1", "oc", "2026/Display 2026_ Opening closing_30.pdf"),
    ("mp_2026_R2", 2026, "R2", "list", "2026/DISPLAY_ALLOTMENT_RESULT_2026_DME_UG_SR_REPORT 1_43.pdf"),
    ("mp_2026_R2_OC", 2026, "R2", "oc", "2026/Revised Second Round Allotment Opening Closing 2026_DME_UG_SR_REPORT_42.pdf"),
    ("mp_2026_MOPUP", 2026, "MOPUP", "list", "2026/Display Mopup Round Allotment List_56.pdf"),
    ("mp_2026_MOPUP_OC", 2026, "MOPUP", "oc", "2026/Display Mopup Round Allotment Opening Closing_55.pdf"),
]
ROLE = {
    "list": [(r"^s\.?no$", "sno"), (r"roll(no|number)$", None), (r"^neet.*rol", None), (r"^candidatename$", None),
             (r"airank$", "air"), (r"aiscore$", "score"),  # "^neet.*rol": 2026 Mop-up's two-line roll no. heading,
             # its lines' letters interleaved by read A ("NEET NU UG M-20 B2 E6 ROL")
             (r"^commonrank$", "crank"), (r"^mpstaterank$", "srank"), (r"^mpdomicile$", "dom"), (r"^eligiblecategory$", "ccat"),
             (r"^allot+edinstitutetype$", "itype"), (r"^allot+edcourse$", "course"), (r"^allot+edcollege$", "inst"),
             (r"^allot+edcategory(class)?$", "acat"), (r"^status$", "status"), (r"^needtoreport", "report")],
    "oc": [(r"^instcode$", "code"), (r"^insttype$", "itype"), (r"^instname$", "inst"), (r"^course$", "course"),
           (r"^openingairank$", "open"), (r"^closingairank$", "close"), (r"^openingneetaiscore$", "open_score"),
           (r"^closingneetaiscore$", "close_score"), (r"^allot+edcategory(class)?$", "acat"), (r"^totalallot+ed$", "n"),
           (r"^mpdomicilestatus$", "dom"), (r"^needtoreport", "report")],  # 2026 R2 / MOP UP: "Need to report status"
}
NEED = {"list": ("air", "inst"), "oc": ("close", "inst")}
INTS = {"list": ("sno", "air", "score", "crank", "srank"), "oc": ("code", "open", "close", "open_score", "close_score", "n")}


def cell(c):
    return " ".join((c or "").split())


def header(row, kind):
    """Headings by name; the opening / closing tables print theirs turned upright, which pdfplumber reads bottom to
    top ("EDOC_TSNI"): a heading not known as read is tried reversed."""
    fs = []
    for c in row:
        k = re.sub(r"[^a-z0-9]", "", cell(c).lower())
        f = next((f for kk in (k, k[::-1]) for pat, f in ROLE[kind] if re.search(pat, kk)), "?" + k) if k else "?"
        fs.append(f)
    return fs if all(f in fs for f in NEED[kind]) else None


def read(tables_of, n_pages, kind):
    """-> rows, odd, spilled. spilled: cells after the candidate's name that also carry the end of a long name, printed
    past its column and clipped from view (2025 R1: 'JAYVARDHAN SINGH RATHOR' | 'E 5494'): only capital letters and
    spaces besides the digits; the letters are dropped, the digits kept in order, and counted."""
    fields = [f for _, f in ROLE[kind] if f]
    rows, odd, fs, spilled = [], [], None, 0
    for pno in range(n_pages):
        for t in tables_of(pno):
            for raw in t:
                h = header(raw, kind)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if fs is None or not cs or not cs[0][:1].isdigit():
                    continue  # titles, the "CANDIDATES DETAILS | ALLOTMENT DETAILS" line
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:2]}")
                    continue
                r = {f: "" for f in fields}
                for f, c in zip(fs, cs):
                    if f in r:
                        r[f] = c
                for f in ("air", "score"):
                    if f in r and re.search(r"\d", r[f]) and re.fullmatch(r"[A-Z\d ]+", r[f]) and not r[f].isdigit():
                        r[f] = re.sub(r"[A-Z ]", "", r[f])
                        spilled += 1
                for f in INTS[kind]:
                    if f not in r:
                        continue
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    else:
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r}")
                        r[f] = None
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd, spilled


def cache_name(name):
    return re.sub(r"[^A-Za-z0-9.]+", "_", name)


def fetch(name):
    f = CACHE / cache_name(name)
    if f.exists():
        return f.read_bytes()
    data = S.get(B + name, timeout=250, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows, kind):
    out = []
    if kind == "list":
        sn = [r["sno"] for r in rows]
        if sn != list(range(1, len(rows) + 1)):
            out.append("serials not 1..n")
        airs = [r["air"] for r in rows]
        if len(set(airs)) != len(airs):
            out.append("a NEET rank listed twice")
        if any(not (r["air"] and r["inst"] and r["course"] and r["acat"]) for r in rows if r["status"] != "NOT ALLOTTED"):
            out.append("a row without AIR / college / course / category")
    else:
        if any(r["open"] is None or r["close"] is None or r["open"] > r["close"] for r in rows):
            out.append("an opening rank after its closing rank, or missing")
    return out


def main():
    d = db()
    titles = {}
    for f in ("instr_links.json", "wayback_links.json"):
        for h, v in json.loads((OUT / f).read_text()).items():
            titles[h.split("DMEUG/")[-1]] = v if isinstance(v, str) else v[1]
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, kind, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        title = titles.get(name, name)
        keep(d, _id, {"name": title, "url": B + name}, "result" if kind == "list" else "closing-ranks", year,
             "Madhya Pradesh", data)
        doc = pymupdf.open(stream=data)
        a, odd_a, spill_a = read(lambda i: [x.extract() for x in doc[i].find_tables().tables], len(doc), kind)
        with pdfplumber.open(CACHE / cache_name(name)) as pl:
            # (dedupe at 0.5 pt: at 1 pt it takes the second "l" of "College" for an overprint, 2026 Mop-up)
            b, odd_b, spill_b = read(lambda i: plumb(pl, i, lambda p: p.dedupe_chars(tolerance=0.5).extract_tables()), len(pl.pages), kind)
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        own = checks(a, kind)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "kind": kind, "title": title, "url": B + name, "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)], "name_spilled_into_numbers": [spill_a, spill_b],
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]  # re-read: parallel runs
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
