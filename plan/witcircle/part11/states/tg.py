"""Phase 1.2 pocket 12: Telangana (KNRUHS, Warangal) MBBS/BDS college-wise allotment lists 2024-2026, read two ways.

Discovery: KNRUHS's admission notifications (knruhs.telangana.gov.in/admission-notification/?results_page=N, every page
scanned; rows kept in data/tg_rows.json): the "COLLEGE WISE ALLOTMENT" lists of the Competent Authority quota (CQ) and the
Management quota (MQ: B category, C category / NRI) of each phase (First, Second, Mop-up, Stray, Additional stray, Special
stray, Additional special stray), for the academic years 2024-25, 2025-26, 2026-27.
Layout: sections "COLL :: OMCH - OSMANIA MEDICAL COLLEGE, HYDERABAD", "CRS :: MBBS - ...", then a fixed-width table:
RANK, ROLL_NO, STUDENT_NAME, the candidate's codes (CQ: CAT SX MIN PH NCC CAP PMC ANG SCL EWS; MQ: LOC CAT SX MIN NRI ACDS),
"Adm Details" (the seat's category and the phase it came in: "OPEN-GEN-P1", "BCB-FEM-MRC-P2", "CTB-LOC-MIN-GEN-MSM-P1").
Names and roll numbers are read past and never stored.
Read A: PyMuPDF's characters (rawdict), joined into words at spaces. Read B: its single words. Both place a cell by its left edge against the table's
own header (columns are left-aligned), and give each row the college and course of the section above it (a section runs
on over pages). They must agree row for row.

Run: python3 tg.py [again]   (rows in data/tg/, summary in data/tg/summary.json)
"""
import gzip
import json
import re
import sys
from html import unescape
from pathlib import Path

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from readhelp import again_stored  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "tg"
ROWS = Path(__file__).parent / "data" / "tg_rows.json"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
CODES = ("LOC", "CAT", "SX", "MIN", "PH", "NCC", "CAP", "PMC", "ANG", "SCL", "EWS", "NRI", "ACDS")
PHASES = ((r"ADDITIONAL\s+SPECIAL\s+STRAY", "ASSTRAY"), (r"SPECIAL\s+STRAY|SPL\.?\s+STRAY", "SSTRAY"),
          (r"ADDITIONAL\s+STRAY", "ASTRAY"), (r"STRAY", "STRAY"), (r"MOP[\s-]*UP", "P3"),
          (r"SECOND\s+PHASE|PHASE[\s-]*(?:2|II)\b", "P2"), (r"FIRST\s+PHASE|PHASE[\s-]*(?:1|I)\b", "P1"))


def classify(title):
    """(year, quota, phase) of a notification title, or None when it is not a 2024-26 MBBS/BDS college-wise list."""
    u = " ".join(title.upper().split())
    m = re.search(r"(20\d\d)\s*-\s*\d\d", u)
    if not (m and re.search(r"COLLEGE[\s-]*WISE\s+ALLOT|PHASE\s+ALLOTMENTS?\s+LIST", u) and re.search(r"\b(MBBS|BDS)\b", u)):
        return None
    year = int(m.group(1))
    if year not in (2024, 2025, 2026):
        return None
    quota = "MQ" if "MANAGEMENT" in u else "CQ" if "COMPETENT" in u else None
    phase = next((name for pat, name in PHASES if re.search(pat, u)), None)
    return (year, quota, phase) if quota and phase else None


def head(words):
    """The table header: {"y", "cols": [(x0, name)]} from the row holding RANK and "Adm"."""
    r = next((w for w in words if w[4] == "RANK" and any(v[4] == "Adm" and abs(v[1] - w[1]) < 3 for v in words)), None)
    if not r:
        return None
    # the roll number column is "ROLL_NO" in most lists, "HTNO" (hall ticket) in the 2024 MQ lists
    cols = sorted((w[0], {"Adm": "adm", "RANK": "rank", "HTNO": "ROLL_NO"}.get(w[4], w[4]))
                  for w in words if abs(w[1] - r[1]) < 3 and (w[4] in CODES or w[4] in ("RANK", "Adm", "HTNO") or w[4].startswith(("ROLL", "STUDENT"))))
    return {"y": r[1], "cols": cols}


def field(x, h):
    name = None
    for x0, n in h["cols"]:
        if x >= x0 - 3:
            name = n
    return name


def sections(lines):
    """(y, kind, code, name) of COLL :: / CRS :: lines, from (y, x, text) cells joined per line."""
    out = []
    for y, x, t in lines:
        # "COLL :: ACDS(111) - ARMY ...", "CRS :: BDS (002) - BACHELOR ..." (the code's number with or without a space)
        m = re.match(r"(COLL|CRS)\s*::\s*(\S+?)\s*(?:\(\d+\))?\s*-\s*(.*)$", t)
        if m:
            out.append((y, m.group(1), re.sub(r"\(\d+\)$", "", m.group(2)), m.group(3).strip()))
    return out


def read(doc, cells_of):
    """Shared walk over the pages: cells_of(page) gives (y, x, text) cells and whole lines; the header and section state
    carry on from page to page."""
    rows, h, coll, crs = [], None, ("", ""), ""
    for p in doc:
        words = p.get_text("words")
        h = head(words) or h
        cells, lines = cells_of(p)
        secs = sections(lines)
        # a row: a number in the RANK column and a roll number on the same line (a note's wrapped "27879 of 2025." is not)
        rolls = {round(c[0]) for c in cells if h and (field(c[1], h) or "").startswith("ROLL") and re.fullmatch(r"\d{6,}", c[2])}
        starts = sorted({c[0] for c in cells if h and abs(c[1] - h["cols"][0][0]) < 4 and re.fullmatch(r"\d+", c[2])
                         and round(c[0]) in rolls and c[0] > (h["y"] + 4 if head(words) else 0)})
        events = sorted([(y, "sec", s) for y, *s in secs] + [(y, "row", None) for y in starts], key=lambda e: e[0])
        for i, (y, kind, s) in enumerate(events):
            if kind == "sec":
                if s[0] == "COLL":
                    coll = (s[1], s[2])
                else:
                    crs = s[1]
                continue
            y2 = next((e[0] for e in events[i + 1:]), 1e9)
            r = {"rank": None, "college": coll[0], "college_name": coll[1], "course": crs, "adm": "", "page": p.number + 1}
            r.update({k: "" for k in CODES if any(n == k for _, n in h["cols"])})
            for cy, cx, t in cells:
                if y - 2 <= cy < min(y2 - 2, y + 4):  # a row is one printed line; a note after the last row is not it
                    f = field(cx, h)
                    if f == "rank" and r["rank"] is None:
                        r["rank"] = t
                    elif f in CODES or f == "adm":
                        r[f] = (r[f] + " " + t).strip()
            rows.append(r)
    return rows


def cells_a(p):
    """Read A: each text line's own characters (rawdict), cut into words at spaces, each word at its first character's x;
    whole printed lines for the section headings."""
    cells, lines = [], []
    for b in p.get_text("rawdict")["blocks"]:
        for ln in b.get("lines", []):
            cur, x0 = "", None
            for c in (c for s in ln["spans"] for c in s["chars"]):
                if c["c"].isspace():
                    if cur:
                        cells.append((ln["bbox"][1], x0, cur))
                    cur, x0 = "", None
                else:
                    if not cur:
                        x0 = c["bbox"][0]
                    cur += c["c"]
            if cur:
                cells.append((ln["bbox"][1], x0, cur))
    for y in sorted({round(c[0]) for c in cells}):
        lines.append((y, 0, " ".join(t for cy, cx, t in sorted(cells, key=lambda c: c[1]) if round(cy) == y)))
    return cells, lines


def cells_b(p):
    words = p.get_text("words")
    cells = [(w[1], w[0], w[4]) for w in words]
    lines = []
    for y in sorted({round(w[1]) for w in words}):
        lines.append((y, 0, " ".join(w[4] for w in sorted(words, key=lambda w: w[0]) if round(w[1]) == y)))
    return cells, lines


def lists():
    out = {}
    for n, t, url in json.loads(ROWS.read_text()):
        c = classify(t)
        url = unescape(url)  # the page's hrefs keep HTML entities ("MBBS%20&#038;%20BDS")
        if c:
            out.setdefault(url, {"title": t, "url": url, "year": c[0], "quota": c[1], "phase": c[2], "date": t[:10]})
    return list(out.values())


def main():
    d = db()
    again = "again" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    found = lists()
    summary = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else []
    done = {s["url"] for s in summary}
    if "stored" in sys.argv[1:]:  # each row's page, from the kept copies (rows must stay the same)
        return again_stored(d, OUT, summary, lambda doc: (read(doc, cells_a), read(doc, cells_b)),
                            lambda s: (OUT / "summary.json").write_text(json.dumps(s, indent=1)))
    for o in sorted(found, key=lambda o: o["date"][6:] + o["date"][3:5] + o["date"][:2]):
        if o["url"] in done and not again:
            continue
        course = "MBBS-BDS" if re.search(r"MBBS\s*(?:&|/|AND)?\s*BDS", o["title"].upper()) else (
            "BDS" if re.search(r"\bBDS\b", o["title"].upper()) and not re.search(r"\bMBBS\b", o["title"].upper()) else "MBBS")
        _id = f"tg_{o['year']}_{o['phase']}_{o['quota']}_{course}_{o['date'][6:]}{o['date'][3:5]}{o['date'][:2]}"
        try:
            r = S.get(o["url"], timeout=180, verify=False)
            data = r.content
        except requests.RequestException as e:
            print(_id, "NOT FETCHED", str(e)[:80], flush=True)
            continue
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        keep(d, _id, {"name": o["title"], "url": o["url"]}, "result", o["year"], "Telangana", data)
        doc = pymupdf.open(stream=data)
        a, b = read(doc, cells_a), read(doc, cells_b)
        same = a == b and len(a) > 0
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(row) + "\n")
        s = {"doc": _id, **o, "course": course, "pages": len(doc), "rows": len(a), "rows_b": len(b), "reads_agree": same,
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:10]}
        summary = [x for x in summary if x["url"] != o["url"]] + [s]
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)})", flush=True)


if __name__ == "__main__":
    main()
