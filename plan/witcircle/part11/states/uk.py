"""Phase 1.2 pocket 20: Uttarakhand (Hemwati Nandan Bahuguna Uttarakhand Medical Education University, Dehradun) MBBS/BDS
state counselling broadsheets 2024-2026, read two ways.

Sources: the University's NEET UG counselling page meta-secure.com/HNBUMU_NEETUG/ (linked from hnbumu.ac.in) links every
file under meta-secure.com/HNBUMUCollegLogin/UploadDocs/. 2026's files are live; 2024's and 2025's are Internet Archive
copies of the same official addresses (`via` kept). File names are reused across years (2026 Round 1 is
"UG2025SeatAllocationround1.pdf"; 2025 Round 1 is "UG2025SeatAllocationPrefOrder.pdf"): each list's own printed title
("PROVISIONAL BROADSHEET (ROUND-1) NEET-UG-2026") gives its year and round, checked on page 1.
  2024: Round 1, Round 2, Round 3 (revised), Stray.   2025: Round 1, Round 2, Round 3, Stray.
  2026: Round 1, Round 2, Round 3, Stray, Special Stray.
A broadsheet lists every candidate of the round in UK state-rank order: one line with the candidate's details and the
seat allotted (if any), then a line per further preference opted (passed over). Round 2+ also print the seat held from
the round before and "Previous admitted seat retained." where it is kept.
Columns (by heading): UK state rank of the round | name, sex, roll no., percentile, 10th / 12th state, PCB % (read
past, never stored) | NEET marks | NEET AIR | UK domicile claimed | NEET category | UK category, sub-category, WKM
(Kashmiri migrant), PwD claimed | previous round's allotted category, college, quota | opted preferences, college
(passed over) | allotted quota, category, college, preference no. | remark.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. They must agree row for row.

Run: python3 uk.py [again] [doc=<id>]   (rows in data/uk/, summary in data/uk/summary.json)
"""
import gzip
import itertools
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

OUT = Path(__file__).parent / "data" / "uk"
CACHE = OUT / "pdf"
B = "https://meta-secure.com/HNBUMUCollegLogin/UploadDocs/"
WB = "https://web.archive.org/web/{ts}id_/"
# (id, year, round, official file name, Internet Archive capture or None (live), printed title on page 1)
LISTS = [
    ("uk_2024_R1", 2024, "R1", "PROVISIONAL.pdf", "20240903021904", "PROVISIONAL BROADSHEET (ROUND-1) FOR NEET-UG-2024"),
    ("uk_2024_R2", 2024, "R2", "PROVISIONALBROADSHEETROUNDIIFORNEET.pdf", "20241129213831", "PROVISIONAL BROADSHEET (ROUND-II) FOR NEET-UG-2024"),
    ("uk_2024_R3", 2024, "R3", "UGAllotmentRound3Revisedresult.pdf", "20241031192247", "PROVISIONAL BROADSHEET (ROUND-III) FOR NEET-UG-2024"),
    ("uk_2024_STRAY", 2024, "STRAY", "UGAllotmentStrayRound.pdf", "20250412075214", "PROVISIONAL BROADSHEET (STRAY ROUND) FOR NEET-UG-2024"),
    ("uk_2025_R1", 2025, "R1", "UG2025SeatAllocationPrefOrder.pdf", "20251205162909", "PROVISIONAL BROADSHEET (ROUND-1) NEET-UG-2025"),
    ("uk_2025_R2", 2025, "R2", "UG2025Round2.pdf", "20251001133908", "PROVISIONAL BROADSHEET (ROUND-2) NEET-UG-2025"),
    ("uk_2025_R3", 2025, "R3", "UG2025SeatAllocationRound3.pdf", "20251229023113", "PROVISIONAL BROADSHEET (ROUND-3) NEET-UG-2025"),
    ("uk_2025_STRAY", 2025, "STRAY", "UG2025Strayround.pdf", "20251228231223", "PROVISIONAL BROADSHEET (STRAY ROUND) NEET-UG-2025"),
    ("uk_2026_R1", 2026, "R1", "UG2025SeatAllocationround1.pdf", None, "PROVISIONAL BROADSHEET (ROUND-1) NEET-UG-2026"),
    ("uk_2026_R2", 2026, "R2", "UG2026SeatAllocationround2final.pdf", None, "PROVISIONAL BROADSHEET (ROUND-2) NEET-UG-2026"),
    ("uk_2026_R3", 2026, "R3", "UG2026SeatAllocationround3final.pdf", None, "PROVISIONAL BROADSHEET (ROUND-3) NEET-UG-2026"),
    ("uk_2026_STRAY", 2026, "STRAY", "UG2026SeatAllocationround4FINAL.pdf", None, "PROVISIONAL BROADSHEET (STRAY ROUND) NEET-UG-2026"),
    ("uk_2026_SSTRAY", 2026, "SSTRAY", "UG2026SeatAllocationround5FINAL1.pdf", None,
     "PROVISIONAL BROADSHEET (SPECIAL STRAY ROUND) NEET-UG-2026"),
]
ROLE = [(r"^ukstaterank", "srank"), (r"^name$|^sex$|rollno$|percentile$|^10th|^10\+?2|^12th|^pcb|^p\+?c\+?b|^optedpref|^optedcollege$", None),
        (r"^neetmarks$", "marks"), (r"^neetair$", "air"), (r"^dom", "dom"), (r"^neetcategory$", "ncat"),
        (r"^ukcategoryclaimed$", "ukcat"), (r"^uksubcategoryclaimed$", "uksub"), (r"^wkmclaimed$", "wkm"), (r"^(pwd|ph)$", "pwd"),
        (r"^allot+edquota$", "quota"), (r"^allot+edcategory$", "acat"), (r"^allot+edcollege$", "inst"),
        (r"^allot+edpreferencenumber$", "apref"), (r"^remarks?$", "remark")]
FIELDS = ["srank", "marks", "air", "dom", "ncat", "ukcat", "uksub", "wkm", "pwd", "pcat", "pinst", "pquota",
          "quota", "acat", "inst", "apref", "remark"]
NUM = ("srank", "marks", "air")


def cell(c):
    return " ".join((c or "").split())


def key(c):
    return re.sub(r"[^a-z0-9+]", "", cell(c).lower())


def role(k):
    return next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?"


def header(row, below=None):
    """The heading row, and (Round 2+) the line under it naming the columns of "Previous Round Allotment" and
    (2024) "2nd / 3rd Round Allotment details." -> fields; the previous round's are named p...."""
    top = [key(c) for c in row]
    if not top or not top[0].startswith("ukstaterank"):
        return None
    bot = [key(c) for c in below] if below is not None else [""] * len(top)
    fs, group = [], None
    for k, b in zip(top, bot):
        if k.startswith("previousroundallotment"):
            group, k = "p", ""
        elif re.search(r"roundallotmentdetails$", k):
            group, k = "", ""
        elif k:
            group = None
        if k:
            fs.append(role(k))
        elif b and group is not None:
            f = role(b)
            fs.append(("p" + f) if group == "p" and f in ("acat", "inst", "quota") else f)
        else:
            fs.append("?")
    fs = [{"pacat": "pcat"}.get(f, f) for f in fs]
    return fs if "air" in fs and "inst" in fs else None


def read(tables_of, n_pages):
    """-> rows (one per candidate line: the line with a state rank), odd."""
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for i, raw in enumerate(t):
                below = t[i + 1] if i + 1 < len(t) and not cell(t[i + 1][0]) and any(
                    "alloted" in key(c) or "allotted" in key(c) for c in t[i + 1]) else None
                h = header(raw, below)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if fs is None or not cs or not cs[0][:1].isdigit():
                    continue  # a further preference's line, the heading's second line
                if len(cs) == 1 and len(fs) > 1:
                    continue  # 2026 Stray pages 60-98: a column of roll nos. only (no rank, no seat)
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:1]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in r:
                        r[f] = c
                for f in NUM:
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    else:
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r} at rank {cs[0]}")
                        r[f] = None
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def by_baseline(p):
    """pdfplumber's page with each letter placed by its own baseline (its text matrix): these lists embed Cambria with a
    descent that puts pdfplumber's letter boxes ~10 pt below the line they sit on, so a page's last row falls out of its
    table and two rows can run together. Only pdfplumber's own numbers are used (read B stays independent of A)."""
    for c in p.chars:
        h = c["bottom"] - c["top"]
        shift = (p.height - c["matrix"][5] + 0.25 * h) - c["bottom"]
        for k in ("top", "bottom", "doctop"):
            c[k] += shift
        for k in ("y0", "y1"):
            c[k] -= shift
    return p.extract_tables()


def fetch(name, ts):
    f = CACHE / (f"wb{ts}_{name}" if ts else f"live_{name}")
    if f.exists():
        return f.read_bytes()
    import requests
    url = (WB.format(ts=ts) if ts else "") + B + name
    data = requests.get(url, timeout=250, headers={"User-Agent": "Mozilla/5.0 (Witcircle college data)"}).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def a_tables(page):
    """Read A: PyMuPDF's tables. Its finder first asks its layout model whether the page holds a table and returns
    nothing when the model says no, even on a ruled grid (2024 round-2 page 86): then the ruled lines alone decide.
    Where two lines of a cell sit closer than their letters' height
    (2025 R1 page 167: an institute over two 4.2 pt lines 5.3 pt apart) the table reader interleaves their letters
    ("H Sim ciea nla ..."); a cell holding a word the page's own words do not have is read again from the words whose
    middle lies in it, line by line."""
    ws = page.get_text("words")
    known = {w[4] for w in ws}
    ts = page.find_tables().tables or page.find_tables(use_layout=False).tables
    out = []
    for t in ts:
        rows = t.extract()
        for i, r in enumerate(t.rows):
            for j, bb in enumerate(r.cells):
                c = rows[i][j] if j < len(rows[i]) else None
                if not c or not bb or all(w in known for w in c.split()):
                    continue
                inside = sorted((w for w in ws if bb[0] <= (w[0] + w[2]) / 2 <= bb[2] and bb[1] <= (w[1] + w[3]) / 2 <= bb[3]),
                                key=lambda w: (w[5], w[6], w[7]))
                rows[i][j] = "\n".join(" ".join(w[4] for w in g) for _, g in itertools.groupby(inside, key=lambda w: (w[5], w[6])))
        out.append(rows)
    return out


def checks(rows):
    """State ranks rising; AIR rising with them; every allotted line names quota, category and college."""
    out = []
    sr = [r["srank"] for r in rows]
    if any(b is None or a is None or b <= a for a, b in zip(sr, sr[1:])):
        out.append("state ranks not rising")
    air = [r["air"] for r in rows]
    if any(b is None or a is None or b < a for a, b in zip(air, air[1:])):
        out.append("AIR not rising with the state rank")
    seat = [r for r in rows if r["inst"]]
    if any(not (r["quota"] and r["acat"]) for r in seat):
        out.append("an allotted line without quota / category")
    if any((r["quota"] or r["acat"]) and not r["inst"] for r in rows):
        out.append("a quota / category without a college")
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
    for _id, year, rnd, name, ts, title in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name, ts)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        doc = pymupdf.open(stream=data)
        printed = " ".join(doc[0].get_text().split())
        url = B + name
        ref = {"name": title, "url": url, **({"via": WB.format(ts=ts) + url} if ts else {})}
        keep(d, _id, ref, "result", year, "Uttarakhand", data)
        a, odd_a = read(lambda i: a_tables(doc[i]), len(doc))
        with pdfplumber.open(CACHE / (f"wb{ts}_{name}" if ts else f"live_{name}")) as pl:
            # (no dedupe_chars: these lists print no overprinted letters, and it would drop the second "l" of "College")
            b, odd_b = read(lambda i: plumb(pl, i, by_baseline), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        own = checks(a)
        if not printed.startswith(title):
            own.append(f"page 1 does not print {title!r}")
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": url, "via": ref.get("via"), "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "allotted": sum(1 for r in a if r["inst"]), "reads_agree": same, "checks": own,
             "odd_a": odd_a[:10], "odd_b": odd_b[:10], "n_odd": [len(odd_a), len(odd_b)],
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]  # re-read: parallel runs
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", s["allotted"], "allotted",
              "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})", own or "", flush=True)


if __name__ == "__main__":
    main()
