"""Phase 1.2 pocket 17: Chhattisgarh (Commissionerate of Medical Education, Raipur) MBBS/BDS state allotment lists
2024-2026, read two ways.

Sources: cgdme.in notice pages (notice.php?id=<n>, listed on NOTICES.php -> Notice_18..26.php and on MBBS.php / BDS.php);
each links its file on the Commissionerate's Google Drive. Titles are the notice pages' own (data/cg/notice_titles.json).
A file is a scanned covering notice (1-3 pages, no text) then the list as text.
  2024: Round 1, Round 2, Stray Vacancy Round 1 (Group 1, already registered), Stray Vacancy Round 2 (Group 1 and
        Group 2 newly registered: one round, two lists), BDS Special Stray 1-3.
  2025: Round 1, Round 2, Mop-up (Round 3), Stray (the revised list; the first one kept, superseded), Extended Stray,
        BDS Special Stray 1-2.
  2026: Round 1, Round 2, Round 3 (Mop-up, revised list as linked), Round 4 (Stray), Round 5-8 (Special Stray 1-4).
        Round 9 (Special Stray 5): merit list of 12 Dec 2026, allotment not out when read.
Columns (by heading): SN | roll no, name (read past, never stored) | allotted institute | applied course | allotted
program / course | choice no | allotted quota (GQ, Mgmt, NRI, ...) | domicile | candidate category | PH / FF / EX |
allotted category (UR-NC, OBC-F, ST-PH, ...) | allotted gender | candidate gender | NEET AIR | NEET score | CG state rank
| remark (Round 2+: Fresh Allotment / Upgraded / Round 1 admission retained ...). Some lists leave columns out.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. They must agree row for row.

Run: python3 cg.py [again] [doc=<id>]   (rows in data/cg/, summary in data/cg/summary.json)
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

OUT = Path(__file__).parent / "data" / "cg"
CACHE = OUT / "pdf"  # the official PDFs as fetched (also kept in object storage by keep())
NOTICE = "https://cgdme.in/notice.php?id="
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
# (id, year, round, notice number); the title is the notice page's
LISTS = [
    ("cg_2024_R1", 2024, "R1", 1669), ("cg_2024_R2", 2024, "R2", 1708), ("cg_2024_STRAY", 2024, "STRAY", 1754),
    ("cg_2024_STRAY2_G1", 2024, "STRAY2", 1758), ("cg_2024_STRAY2_G2", 2024, "STRAY2", 1759),
    ("cg_2024_SSTRAY", 2024, "SSTRAY", 1777), ("cg_2024_SSTRAY2", 2024, "SSTRAY2", 1784), ("cg_2024_SSTRAY3", 2024, "SSTRAY3", 1790),
    ("cg_2025_R1", 2025, "R1", 1896), ("cg_2025_R2", 2025, "R2", 1919), ("cg_2025_R3", 2025, "R3", 1977),
    ("cg_2025_STRAY_FIRST", 2025, "STRAY-FIRST", 1988), ("cg_2025_STRAY", 2025, "STRAY", 1991),
    ("cg_2025_STRAY2", 2025, "STRAY2", 1999), ("cg_2025_SSTRAY", 2025, "SSTRAY", 2043), ("cg_2025_SSTRAY2", 2025, "SSTRAY2", 2055),
    ("cg_2026_R1", 2026, "R1", 2171), ("cg_2026_R2", 2026, "R2", 2199), ("cg_2026_R3", 2026, "R3", 2242),
    ("cg_2026_STRAY", 2026, "STRAY", 2260), ("cg_2026_SSTRAY", 2026, "SSTRAY", 2312), ("cg_2026_SSTRAY2", 2026, "SSTRAY2", 2335),
    ("cg_2026_SSTRAY3", 2026, "SSTRAY3", 2371), ("cg_2026_SSTRAY4", 2026, "SSTRAY4", 2387),
    ("cg_2026_SSTRAY5", 2026, "SSTRAY5", 2400),  # Round 9 (Special Stray Round-5), 14 Dec 2026: one MBBS seat (RIMS Raipur)
]
COURSES = ("MBBS", "BDS")
ROLE = [(r"^s\.?no$|^sn$", "sno"), (r"^allottedinstitut|^instituename|^institutename|^institue", "inst"),
        (r"rollno$|name$|^appliedcourse$|percentage$|^candidategender$|^gender$", None),
        (r"^allottedprogram$|^allottedcourse$", "course"),
        (r"^choiceno$", "pref"), (r"^allot+edquota$", "quota"), (r"^allot+edcat(egory)?$", "acat"), (r"^candidatecategory$", "ccat"),
        (r"^(is)?(ph|pwd)$", "ph"), (r"^(is)?ff$", "ff"), (r"^(is)?ex$", "ex"), (r"^allottedgender$", "agender"),
        (r"domicile$", "dom"), (r"^neet(overall)?rank$", "air"), (r"^neetscore$", "score"), (r"^(cg)?staterank$", "srank"),
        (r"^remark", "remark")]
FIELDS = ["sno", "inst", "course", "pref", "quota", "acat", "ccat", "ph", "ff", "ex", "agender", "dom", "air", "score", "srank", "remark"]
NUM = ("sno", "pref", "air", "score", "srank")


def cell(c):
    return " ".join((c or "").split())


def header(row):
    fs = []
    for c in row:
        k = re.sub(r"[^a-z0-9.]", "", cell(c).lower()).replace(".", "") if cell(c) else ""
        fs.append(next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?")
    return fs if fs and fs[0] == "sno" and "air" in fs and "inst" in fs else None


def read(tables_of, n_pages):
    """Tables before the list's first heading (the covering notice) are passed over; after it every row is the list's."""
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
                if fs is None:
                    continue
                cs = [cell(c) for c in raw]
                if not any(cs) or (cs[0] and not cs[0][:1].isdigit() and not any(cs[1:])):
                    continue
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:2]}")
                    continue
                if cs[0] == "" and rows and rows[-1]["page"] == pno + 1:
                    # a wrapped cell's next line, split off as its own row by one reader: join it to the row above
                    for f, c in zip(fs, cs):
                        if c and f in FIELDS and f not in NUM:
                            rows[-1][f] = (rows[-1][f] + " " + c).strip() if f not in ("course", "quota", "acat", "ccat") else rows[-1][f] + c
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in FIELDS:
                        r[f] = c
                for f in ("course", "quota", "acat", "ccat"):
                    r[f] = r[f].replace(" ", "")
                for f in NUM:
                    v = r[f]
                    if v in ("", "-"):  # "-": a "Retained Round 1 admission" row prints no seat, rank or score
                        r[f] = None
                    elif re.fullmatch(r"\d+", v):
                        r[f] = int(v)
                    else:
                        odd.append(f"page {pno + 1}: {f} = {v!r} in {cs[:2]}")
                        r[f] = None
                if r["sno"] is None:
                    odd.append(f"page {pno + 1}: no serial number {cs[:3]}")
                    continue
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def fetch(n, drive_id):
    f = CACHE / f"{n}.pdf"
    if f.exists():
        return f.read_bytes()
    r = S.get("https://drive.google.com/uc", params={"export": "download", "id": drive_id}, timeout=200)
    data = r.content
    if data[:4] != b"%PDF":
        c = re.search(r'name="confirm" value="([^"]+)"', r.text)
        u = re.search(r'name="uuid" value="([^"]+)"', r.text)
        if c:
            data = S.get("https://drive.usercontent.google.com/download", timeout=250,
                         params={"id": drive_id, "export": "download", "confirm": c.group(1), "uuid": u.group(1) if u else ""}).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


RETAINED = re.compile(r"^Retained( .*admission)?$", re.I)  # 2025 Round 3 prints only "Retained"


def checks(rows):
    """Serials 1..n; an AIR on every row that names a seat ("Retained Round 1 admission" rows print none); no AIR twice."""
    out = []
    sn = [r["sno"] for r in rows]
    if sn != list(range(1, len(sn) + 1)):
        out.append("serial numbers do not run 1..n")
    seat = [r for r in rows if not RETAINED.match(r["inst"])]
    air = [r["air"] for r in seat]
    if None in air:
        out.append(f"{air.count(None)} rows without AIR")
    if len(set(a for a in air if a)) != len([a for a in air if a]):
        out.append("an AIR listed twice")
    return out


def main():
    d = db()
    titles = json.loads((OUT / "notice_titles.json").read_text())
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, n in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        t = titles[str(n)]
        data = fetch(n, t["drive"][0])
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        ref = {"name": f"{t['title']} (cgdme.in notice {n})", "url": f"https://drive.google.com/file/d/{t['drive'][0]}/view"}
        keep(d, _id, ref, "result", year, "Chhattisgarh", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [x.extract() for x in doc[i].find_tables().tables], len(doc))
        with pdfplumber.open(CACHE / f"{n}.pdf") as pl:
            # overprinted ("bold") letters drawn twice would read doubled ("MMBBBBSS"); one copy kept
            b, odd_b = read(lambda i: pl.pages[i].dedupe_chars().extract_tables(), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        own = checks(a)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "notice": n, "title": t["title"], "url": ref["url"], "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "mbbs_bds": sum(1 for x in a if x["course"] in COURSES), "reads_agree": same,
             "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10], "n_odd": [len(odd_a), len(odd_b)],
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
