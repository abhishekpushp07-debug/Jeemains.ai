"""Phase 1.2 pocket 18: Andhra Pradesh (Dr NTR University of Health Sciences, Vijayawada) MBBS/BDS college-wise
allotment lists 2024-2026, Competent Authority (Convener) Quota "CQ" and Management Quota "MQ", read two ways.

Sources: drntr.uhsap.in/index/notifications/ (one page linking every notification; kept as data/ap/notifications.html,
the allotment links picked from it in data/ap/allot_links.json); files under drntr.uhsap.in/index/notification/.
  Academic year 2024-25 = NEET 2024 (all its lists were re-posted on 1-2 Apr 2025), 2025-26 = NEET 2025, 2026-27 =
  NEET 2026. Lists posted in July 2024 are 2023-24 (and earlier) and are not used.
  A revised list replaces the first one of the same round ("-FIRST": read, kept, superseded). A round may have two files
  (2025 CQ Phase-I: one candidate allotted later under W.P. No. 24902 of 2025; 2026 MQ Phase-I: Category C (NRI)).
  CQ's special categories are allotted in their own lists (CAP, PwBD, NCC, Sports & Games): kept as their own rounds.
Columns (by heading): S.No. (from 1 in every college) | NEET rank | NEET roll no., name, gender (read past, never
stored) | NEET score | category, local area (the candidate's) | allotment details (the seat: college code - course -
area - category - [PH -] G/F [- MRC] --- n, or 2024: code-course-n-AREA_CAT_G/F; MQ: code - course - B1/B2/C--n) |
phase | remarks (court-order list only). Each college's rows follow its name printed above them.
Read A: PyMuPDF's table finder. Read B: pdfplumber's (one copy of overprinted letters). They must agree row for row.

Run: python3 ap.py [again] [doc=<id>]   (rows in data/ap/, summary in data/ap/summary.json)
"""
import collections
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

OUT = Path(__file__).parent / "data" / "ap"
CACHE = OUT / "pdf"
B = "https://drntr.uhsap.in/index/notification/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
# (id, year, quota, round, file under /index/notification/); titles: the University's link text (allot_links.json)
LISTS = [
    ("ap_2024_CQ_MBBS_R1_FIRST", 2024, "CQ", "R1-FIRST", "20250401145726857.pdf"),
    ("ap_2024_CQ_MBBS_R1", 2024, "CQ", "R1", "20250401150334513.pdf"),  # "... Phase1 - V2"
    ("ap_2024_CQ_MBBS_CAP", 2024, "CQ", "CAP", "20250401154946387.pdf"),
    ("ap_2024_CQ_MBBS_PWBD", 2024, "CQ", "PWBD", "20250401155150410.pdf"),
    ("ap_2024_CQ_MBBS_R2", 2024, "CQ", "R2", "20250401153123633.pdf"),
    ("ap_2024_CQ_MBBS_NCC", 2024, "CQ", "NCC", "20250402105729113.pdf"),
    ("ap_2024_CQ_MBBS_SPORTS", 2024, "CQ", "SPORTS", "20250402104758283.pdf"),
    ("ap_2024_CQ_MBBS_R3_FIRST", 2024, "CQ", "R3-FIRST", "20250402113454647.pdf"),
    ("ap_2024_CQ_MBBS_R3", 2024, "CQ", "R3", "20250402120715733.pdf"),
    ("ap_2024_MQ_MBBS_R1", 2024, "MQ", "R1", "20250401151812167.pdf"),
    ("ap_2024_MQ_MBBS_R2", 2024, "MQ", "R2", "20250401154800693.pdf"),
    ("ap_2024_MQ_MBBS_R3", 2024, "MQ", "R3", "20250402114020167.pdf"),
    ("ap_2024_MQ_MBBS_STRAY2", 2024, "MQ", "STRAY2", "20250402122711077.pdf"),
    ("ap_2024_CQ_BDS_R1", 2024, "CQ", "R1", "20250401161020543.pdf"),
    ("ap_2024_CQ_BDS_R2", 2024, "CQ", "R2", "20250402120738793.pdf"),
    ("ap_2024_CQ_BDS_R3", 2024, "CQ", "R3", "20250402121255310.pdf"),
    ("ap_2024_CQ_BDS_STRAY", 2024, "CQ", "STRAY", "20250402122735570.pdf"),  # REVISED
    ("ap_2024_CQ_BDS_SPECIAL", 2024, "CQ", "SPECIAL", "20250402150348937.pdf"),
    ("ap_2024_MQ_BDS_R1", 2024, "MQ", "R1", "20250402105408173.pdf"),
    ("ap_2024_MQ_BDS_R2", 2024, "MQ", "R2", "20250402121908070.pdf"),
    ("ap_2024_MQ_BDS_R3", 2024, "MQ", "R3", "20250402122258777.pdf"),  # Revised
    ("ap_2024_MQ_BDS_SPECIAL", 2024, "MQ", "SPECIAL", "20250402150740527.pdf"),
    ("ap_2025_CQ_MBBS_R1", 2025, "CQ", "R1", "20250824163147127.pdf"),
    ("ap_2025_CQ_MBBS_R1_COURT", 2025, "CQ", "R1", "20250924214857880.pdf"),
    ("ap_2025_CQ_MBBS_R2", 2025, "CQ", "R2", "20251001162444103.pdf"),
    ("ap_2025_CQ_MBBS_R3_FIRST", 2025, "CQ", "R3-FIRST", "20251109162535643.pdf"),
    ("ap_2025_CQ_MBBS_R3", 2025, "CQ", "R3", "20251110213651297.pdf"),
    ("ap_2025_CQ_MBBS_STRAY", 2025, "CQ", "STRAY", "20251117115956723.pdf"),  # REVISED (16-11 list held in abeyance)
    ("ap_2025_CQ_MBBS_SPORTS", 2025, "CQ", "SPORTS", "20251119184508210.pdf"),
    ("ap_2025_MQ_MBBS_R1", 2025, "MQ", "R1", "20250830135902987.pdf"),
    ("ap_2025_MQ_MBBS_R2", 2025, "MQ", "R2", "20251006171402617.pdf"),
    ("ap_2025_MQ_MBBS_R3", 2025, "MQ", "R3", "20251112220247953.pdf"),
    ("ap_2025_MQ_MBBS_STRAY", 2025, "MQ", "STRAY", "20251118214448957.pdf"),
    ("ap_2025_MQ_MBBS_STRAY2", 2025, "MQ", "STRAY2", "20251119191618590.pdf"),
    ("ap_2025_MQ_MBBS_STRAY3", 2025, "MQ", "STRAY3", "20251120203528237.pdf"),
    ("ap_2025_MQ_MBBS_SSTRAY", 2025, "MQ", "SSTRAY", "20251226191037360.pdf"),
    ("ap_2025_CQ_BDS_R1", 2025, "CQ", "R1", "20251007144240820.pdf"),
    ("ap_2025_CQ_BDS_R2", 2025, "CQ", "R2", "20251023132409533.pdf"),
    ("ap_2025_CQ_BDS_R3", 2025, "CQ", "R3", "20251211132550697.pdf"),
    ("ap_2025_CQ_BDS_STRAY", 2025, "CQ", "STRAY", "20251218163939117.pdf"),
    ("ap_2025_CQ_BDS_SSTRAY2", 2025, "CQ", "SSTRAY2", "20260106184357660.pdf"),
    ("ap_2025_MQ_BDS_R1", 2025, "MQ", "R1", "20251013163206767.pdf"),
    ("ap_2025_MQ_BDS_R2", 2025, "MQ", "R2", "20251027160300307.pdf"),
    ("ap_2025_MQ_BDS_R3", 2025, "MQ", "R3", "20251216171447553.pdf"),
    ("ap_2025_MQ_BDS_SSTRAY", 2025, "MQ", "SSTRAY", "20260103200640730.pdf"),
    ("ap_2025_MQ_BDS_SSTRAY2", 2025, "MQ", "SSTRAY2", "20260109142306110.pdf"),
    ("ap_2026_CQ_MBBS_R1", 2026, "CQ", "R1", "20260902210229750.pdf"),
    ("ap_2026_CQ_MBBS_R2", 2026, "CQ", "R2", "20260921202721048.pdf"),
    ("ap_2026_CQ_MBBS_NCC_FIRST", 2026, "CQ", "NCC-FIRST", "20261010130009173.pdf"),
    ("ap_2026_CQ_MBBS_NCC", 2026, "CQ", "NCC", "20261010163514610.pdf"),
    ("ap_2026_CQ_MBBS_R3", 2026, "CQ", "R3", "20261017151746310.pdf"),
    ("ap_2026_CQ_MBBS_STRAY", 2026, "CQ", "STRAY", "20261022160653247.pdf"),
    ("ap_2026_CQ_MBBS_SPORTS", 2026, "CQ", "SPORTS", "20261025213310843.pdf"),  # REVISED
    ("ap_2026_MQ_MBBS_R1", 2026, "MQ", "R1", "20260916185044870.pdf"),
    ("ap_2026_MQ_MBBS_R1_NRI", 2026, "MQ", "R1", "20260928191434047.pdf"),
    ("ap_2026_MQ_MBBS_R2", 2026, "MQ", "R2", "20261005190458720.pdf"),
    ("ap_2026_MQ_MBBS_R3", 2026, "MQ", "R3", "20261019133917093.pdf"),
    ("ap_2026_MQ_MBBS_STRAY", 2026, "MQ", "STRAY", "20261023222136980.pdf"),
    ("ap_2026_MQ_MBBS_STRAY2_FIRST", 2026, "MQ", "STRAY2-FIRST", "20261025184816407.pdf"),
    ("ap_2026_MQ_MBBS_STRAY2", 2026, "MQ", "STRAY2", "20261026171038260.pdf"),  # REVISED
    ("ap_2026_MQ_MBBS_SSTRAY", 2026, "MQ", "SSTRAY", "20261109180010213.pdf"),
    ("ap_2026_MQ_MBBS_SSTRAY2", 2026, "MQ", "SSTRAY2", "20261114141102350.pdf"),
    ("ap_2026_CQ_BDS_R1", 2026, "CQ", "R1", "20260917152748567.pdf"),
    ("ap_2026_CQ_BDS_R2", 2026, "CQ", "R2", "20261009225151100.pdf"),
    ("ap_2026_CQ_BDS_R3", 2026, "CQ", "R3", "20261024001302717.pdf"),
    ("ap_2026_CQ_BDS_STRAY", 2026, "CQ", "STRAY", "20261111180406997.pdf"),
    ("ap_2026_CQ_BDS_SSTRAY", 2026, "CQ", "SSTRAY", "20261118175737400.pdf"),
    ("ap_2026_CQ_BDS_SSTRAY2", 2026, "CQ", "SSTRAY2", "20261124170510680.pdf"),
    ("ap_2026_MQ_BDS_R1", 2026, "MQ", "R1", "20261013114235123.pdf"),
    ("ap_2026_MQ_BDS_R2", 2026, "MQ", "R2", "20261018174245340.pdf"),
    ("ap_2026_MQ_BDS_R3", 2026, "MQ", "R3", "20261025132241247.pdf"),
    ("ap_2026_MQ_BDS_STRAY", 2026, "MQ", "STRAY", "20261113151202647.pdf"),
    ("ap_2026_MQ_BDS_SSTRAY", 2026, "MQ", "SSTRAY", "20261121121345920.pdf"),
    ("ap_2026_MQ_BDS_SSTRAY2", 2026, "MQ", "SSTRAY2", "20261126165813830.pdf"),
]
LAST_RANKS = ("ap_2024_CQ_MBBS_LAST_RANKS", 2024, "20250430121703187.pdf")  # "... LAST RANKS (UPTO PHASE-3 REVISED)"
ROLE = [(r"^s(l)?no$", "sno"), (r"^neetrank$", "air"), (r"rollno", None), (r"^(neet)?score$", "score"),
        (r"^neet$", "score"),  # 2024 CQ BDS R3: the score's heading printed "NEET" (its "Score" line cut off)
        (r"^scorenameofthecandidate$", "score"),  # one heading over two columns (score | name); the name's has none
        (r"^neetnameofthecandidatescore$", "score"),  # 2025 CQ MBBS R3: "NEET / Score" with the name's heading run in
        (r"^neetscorenameofthecandidate$", "score"),  # 2025 MQ MBBS R3: the same, read in the other order
        (r"^nameof", None), (r"^gender$", None), (r"priority$", None), (r"^ncc(merit|priority)", None), (r"^category$", "ccat"),
        (r"^(local)?area$|^local$", "carea"),  # 2025: "Local / Area" over two lines, one of them alone in a reader's cell
        (r"^allotmentdetails?$", "seat"), (r"^phase$", "phase"), (r"^remarks?$", "remark")]
FIELDS = ["sno", "air", "score", "ccat", "carea", "seat", "phase", "remark"]
# A college's name, printed over its rows (read A may split it over two cells: "Katuri Medical College and Hospital," |
# "Guntur"). A lone word in the name column is a candidate's name run onto a second line ("KEERTHI"): never a college.
COLLEGE = re.compile(r"college|institute|inst\.|sciences|hospital|medical|dental|academy|university|foundation", re.I)
CODE_HEAD = re.compile(r"^[A-Z]{3,5} - \S")  # 2026 MQ: "RVSC - RVS,CHITTOOR - 2 - Private" (no college word)
NOT_A_COLLEGE = re.compile(r"^(note|classes|dr\.? ?n\.?t\.?r|college wise|college-wise|mbbs|bds|the last date|s\.? ?no)", re.I)


def cell(c):
    return " ".join((c or "").split())


def header(row):
    fs = []
    for c in row:
        k = re.sub(r"[^a-z0-9]", "", cell(c).lower())
        fs.append(next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?")
    for i, c in enumerate(row[:-1]):  # 2026 NCC lists: "NCC Merit / Priority Order" | "NEET RANK" over two lines; read A
        # sets both in the first cell and leaves the second empty: the first is the NCC order, the second the AIR
        if re.fullmatch(r"ncc(merit|priority)neetrank(order|no)", re.sub(r"[^a-z0-9]", "", cell(c).lower())):
            fs[i] = None
            if fs[i + 1] == "?":
                fs[i + 1] = "air"
    return fs if "air" in fs and "seat" in fs else None


def plumb_tables(p):
    """Read B: pdfplumber's tables, with the heading cells it leaves empty filled in. Where a heading row's rules are
    drawn short (2025 CQ MBBS R2 page 7: no rule over "NEET RANK", "Score", "Local Area") pdfplumber makes no cell
    there; the words inside that column (bounds from a row with every cell) on that row are its text."""
    p = p.dedupe_chars()
    out = []
    for t in p.find_tables():
        rows = t.extract()
        full = next((r.cells for r in t.rows if all(r.cells)), None)
        for i, r in enumerate(t.rows):
            if not full or len(r.cells) != len(full) or None not in r.cells:
                continue
            band = p.crop((full[0][0], r.bbox[1], full[-1][2], r.bbox[3]))
            if not re.search(r"Allotment", band.extract_text() or ""):
                continue  # a college's name over its rows (one cell across) is no heading
            for j, c in enumerate(r.cells):
                if c is None:
                    rows[i][j] = p.within_bbox((full[j][0], r.bbox[1], full[j][2], r.bbox[3])).extract_text()
        out.append(rows)
    return out


def heading_line(raw, nxt):
    """A heading's second line set as its own table row (2025: "NEET" | "RANK", "Local" | "Area"): no serial, no
    digit, only heading words. -> the two lines joined cell by cell, or None."""
    if not nxt or len(nxt) != len(raw) or cell(nxt[0]):
        return None
    words = [cell(c) for c in nxt if cell(c)]
    if not words or not all(re.fullmatch(r"(?i)rank|score|area|local area|no\.?", w) for w in words):
        return None
    return [f"{cell(a)} {cell(b)}".strip() for a, b in zip(raw, nxt)]


def read(tables_of, n_pages):
    """-> rows, odd. A row: the fields above + the college name printed above it ("college") + page."""
    rows, odd, fs, college = [], [], None, ""
    for pno in range(n_pages):
        for t in tables_of(pno):
            head_odd = False
            t = list(t)
            skip = False
            above = None  # the text line just above, when not a candidate's row
            for i, raw in enumerate(t):
                if skip:
                    skip = False
                    continue
                two = heading_line(raw, t[i + 1] if i + 1 < len(t) else None)
                h = header(two) if two else None
                skip = bool(h)
                h = h or header(raw)
                if h:
                    if head_odd:
                        odd.pop()  # a heading printed twice, the second over the first: the second's names count
                    if above and "," in above and not NOT_A_COLLEGE.match(above) and not re.search(r"-\s*(MBBS|BDS)\s*-", above):
                        college = above  # the line right above a heading names the college (2026 CQ Stray:
                        # "RVS,CHITTOOR", no college word, no code; a candidate's name run on has no comma)
                    above = None
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    head_odd = bool(unknown)
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                head_odd = False
                cs = [cell(c) for c in raw]
                filled = [c for c in cs if c]
                if not filled:
                    continue
                if not cs[0][:1].isdigit():
                    name = " ".join(filled)
                    above = name
                    if (COLLEGE.search(name) or CODE_HEAD.match(name) and not re.search(r"-\s*(MBBS|BDS)\s*-", name)) \
                            and not NOT_A_COLLEGE.match(name):
                        college = name
                    continue
                above = None
                if fs is None:
                    continue  # the notice's own numbered lines ("2. Date of Commencement of classes ...")
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:2]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in FIELDS:
                        r[f] = c
                for f in ("sno", "air", "score"):
                    if sorted(re.sub(r"\d", "", r[f])) == sorted("NEET") and re.search(r"\d", r[f]):
                        r[f] = re.sub(r"\D", "", r[f])  # pdfplumber runs the cut-off heading "NEET" into the first row's
                        # score ("N5E6E2T" = 562, 2024 CQ BDS R3 page 3): exactly those four letters, taken out
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    else:
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r}")
                        r[f] = None
                r["college"] = college
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


TAGS = {"PH", "BSG", "PMC", "CAP", "NCC", "SG", "SPORTS", "PWD", "PWBD"}  # special-category seats (PH; Scouts & Guides; Police
# Martyrs' Children; Children of Armed Personnel; NCC; Sports & Games): kept on the category as printed


def seat(s):
    """'ACSR - MBBS - UR - BCD - G - MRC --- 1' / 'ACSR-MBBS-7-APUR_BC_D_F-(MRC)' / 'FIMS-MBBS-1-MINORITY' /
    'AGMP - MBBS - B1--1' -> {code, course, area, cat, tags, gender, mrc, n} or None."""
    s = re.sub(r"\b([GF]) +MRC\b", r"\1-MRC", s)  # 2024 R3's first list: '... - CAP - G MRC --- 10'
    s = re.sub(r"\s+", "", s)
    m = re.match(r"^([A-Z]{3,5})-(MBBS|BDS)-(.+)$", s)
    if not m:
        return None
    code, course, rest = m.groups()
    out = {"code": code, "course": course, "area": None, "cat": None, "tags": [], "gender": None, "mrc": False, "n": None}
    q = re.fullmatch(r"((?:B1|B2|C|CA-SF|CA-NRI)(?:-L)?)--?\(?(\d+)\)?", rest)  # 2024 MQ: 'GMCE-MBBS-CA-SF--1', 'ANDV-BDS-B1--(1)';
    # 2026 MQ BDS 'ANDV - BDS - C - L--1': an NRI (C) seat filled from the general merit (its holders are not NRIs)
    if q:
        return dict(out, cat=q.group(1), n=int(q.group(2)))
    if "(MRC)" in rest or rest.endswith("-MRC") or "-MRC-" in rest:
        out["mrc"] = True
        rest = rest.replace("-(MRC)", "").replace("(MRC)", "")
        if rest.endswith("-MRC") and not rest.endswith("--MRC"):
            rest = rest[:-4]  # 2024 V2: 'ACSR-MBBS-7-APUR_BC_D_G- MRC'
    if re.search(r"\d-[A-Z_]+-CON$", rest):  # 2024: 'KMCK-MBBS-3-SVU_OC_PMC_G- CON' (a PMC seat so marked): kept, for review
        out["con"] = True
        rest = rest[:-4]
    q = re.fullmatch(r"(\d+)-([A-Z_]+)", rest)  # 2024: n-AREA_CAT[_TAG]_G (BC groups printed BC_A .. BC_E)
    if q:
        out["n"] = int(q.group(1))
        toks = q.group(2).split("_")
    else:
        q = re.fullmatch(r"(.+?)-{2,}(\d+)", rest)  # '--- 4'; 2024 R3's first list also '-- 3' and '- - 16'
        if q:
            left, n = q.groups()
        elif rest.endswith("-"):  # court-order list: 'SMCV- MBBS- AU- OC- PH-G-'
            left, n = rest.rstrip("-"), ""
        else:
            return None
        out["n"] = int(n) if n else None
        toks = [t for t in left.split("-") if t]
    if toks and toks[0] in ("APUR", "UR", "AU", "SVU", "APNL", "APL"):
        out["area"] = {"APUR": "UR", "APNL": "UR"}.get(toks[0], toks[0])  # 2024 "APL": kept as printed, for review
        toks = toks[1:]
    if "CON" in toks:  # 2024 R3: 'ACSR - MBBS - SVU - BCB - PH - G - CON --- 4' (as '- CON' above): kept, for review
        out["con"] = True
    toks = [t.upper() if t.upper() in TAGS else t for t in toks if t not in ("MRC", "CON")]  # "PwBD" -> PWBD
    if toks and toks[-1] in ("G", "F"):
        out["gender"] = toks.pop()
    out["tags"] = [t for t in toks if t in TAGS]
    toks = [t for t in toks if t not in TAGS]
    if len(toks) == 2 and toks[0] == "BC" and len(toks[1]) == 1:
        toks = ["BC" + toks[1]]
    if len(toks) != 1:
        return None
    out["cat"] = toks[0]
    if out["cat"] not in ("MINORITY", "ANGLO") and (out["gender"] is None and not out.get("con") or out["area"] is None):
        return None  # 'SMCV-MBBS-1-APUR_ANGLO'; 2025 'ACSR - MBBS - APUR - SC2 - CON --- 7': a converted seat, no gender
    return out


def outer_tables(page):
    """PyMuPDF's tables on a page, less any found again inside another (it can find a college's block as a second table
    within the page's table: its rows would be read twice). A college's name printed between two tables, outside both
    (2024 MQ BDS R1 page 22: "Vishnu Dental College, Bhimavaram"), is given as a one-cell row before the table under it."""
    ts = mu_find(page)
    area = [abs(pymupdf.Rect(t.bbox)) for t in ts]
    inside = [t for i, t in enumerate(ts) if any(j != i and area[j] > area[i] and pymupdf.Rect(o.bbox).contains(pymupdf.Rect(t.bbox))
                                                 for j, o in enumerate(ts))]
    out, prev = [], None
    for t in sorted((t for t in ts if t not in inside), key=lambda t: t.bbox[1]):
        if prev is not None:  # words whose middle lies in the gap (these fonts' boxes run into the rows around it)
            ws = sorted((w for w in page.get_text("words") if prev < (w[1] + w[3]) / 2 < t.bbox[1]), key=lambda w: (round(w[3]), w[0]))
            gap = " ".join(w[4] for w in ws)
            if gap and len(gap) < 120 and (COLLEGE.search(gap) or CODE_HEAD.match(gap)) and not NOT_A_COLLEGE.match(gap):
                out.append([[gap]])
        out.append(t.extract())
        prev = t.bbox[3]
    return out


def fetch(name):
    f = CACHE / name
    if f.exists():
        return f.read_bytes()
    data = S.get(B + name, timeout=250, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    out, prev = [], None
    for r in rows:
        if r["sno"] != 1 and (prev is None or r["sno"] != prev + 1):
            out.append(f"serial {r['sno']} after {prev} (page {r['page']})")
        prev = r["sno"]
    bad = [r["seat"] for r in rows if not seat(r["seat"])]
    if bad:
        out.append(f"{len(bad)} seats not understood: {bad[:3]}")
    if any(not r["college"] for r in rows):
        out.append("a row before any college name")
    airs = [r["air"] for r in rows]
    if len(set(airs)) != len(airs):
        out.append("a NEET rank listed twice")
    codes = collections.defaultdict(set)  # the seat code names the college: one college, one code (and back)
    for r in rows:
        if seat(r["seat"]):
            codes[re.sub(r"\s", "", r["college"])].add(seat(r["seat"])["code"])
    two = {c: sorted(v) for c, v in codes.items() if len(v) > 1}
    shared = [k for k, n in collections.Counter(x for v in codes.values() for x in v).items() if n > 1]
    if two or shared:
        out.append(f"college / seat code mismatch: {list(two.items())[:3]} {shared[:3]}")
    return out[:20]


def main():
    d = db()
    titles = {x["href"].split("/")[-1]: x["title"] for x in json.loads((OUT / "allot_links.json").read_text())}
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    data = fetch(LAST_RANKS[2])
    if data[:4] == b"%PDF":
        keep(d, LAST_RANKS[0], {"name": "MBBS 2024-25 COMPETENT AUTHORITY (CONVENOR) QUOTA - LAST RANKS (UPTO PHASE-3 REVISED)",
                                "url": B + LAST_RANKS[2]}, "closing-ranks", LAST_RANKS[1], "Andhra Pradesh", data)
    for _id, year, quota, rnd, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        title = titles.get(name, name)
        keep(d, _id, {"name": title, "url": B + name}, "result", year, "Andhra Pradesh", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: outer_tables(doc[i]), len(doc))
        with pdfplumber.open(CACHE / name) as pl:
            b, odd_b = read(lambda i: plumb(pl, i, plumb_tables), len(pl.pages))
        for r in a + b:  # the "ti" ligature: PyMuPDF "\u019f", pdfplumber "(cid:415)"
            r["college"] = r["college"].replace("\u019f", "ti").replace("(cid:415)", "ti")
        na = [dict(r, college=re.sub(r"\s", "", r["college"])) for r in a]
        nb = [dict(r, college=re.sub(r"\s", "", r["college"])) for r in b]
        same = na == nb and len(a) > 0 and not odd_a and not odd_b
        # (pdfplumber splits some letters of a college's printed name with a space, "M alkapuram": names compared unspaced,
        # read A's kept)
        own = checks(a)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd, quota=quota)) + "\n")
        s = {"doc": _id, "year": year, "quota": quota, "round": rnd, "title": title, "url": B + name, "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)],
             "diff": [({k: v for k, v in x.items() if x.get(k) != y.get(k)}, {k: v for k, v in y.items() if x.get(k) != y.get(k)},
                       x.get("page")) for x, y in zip(na, nb) if x != y][:8]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]  # re-read: parallel runs
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
