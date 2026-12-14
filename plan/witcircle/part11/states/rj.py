"""Phase 1.2 pocket 9r: Rajasthan (NEET UG Counselling / Admissions Board, SMS Medical College) 2026 MBBS/BDS allotment lists.

The Board's 2026 portal (rajugneet2026.com) blocks automated access (browser check); the official files are taken from
the exampath.in mirror, which keeps them unchanged (each opens with the Board's own notice "RAJASTHAN NEET UG COUNSELLING
2026 ... SEAT ALLOTMENT RESULT", dated). Source marked "official" with the mirror named (owner's rule of 14 Dec 2026).
Lists: Round 1 (provisional: the final Round 1 file is a scan without text; the Round 2 file prints every candidate's
Round 1 college and category, so the build checks the provisional list against it), Round 2 (revised), the revised
Round 2 PwBD list, Round 3, Stray Vacancy (revised).
Ruled tables: read A PyMuPDF find_tables, read B pdfplumber extract_tables; columns by heading. They must agree.
Registration IDs only link lists: stored as a short one-way hash, never as printed. Names are never read.

Run: python3 rj.py [again] [doc=<id> ...]   (rows in data/rj/, summary in data/rj/summary.json)
"""
import gzip
import hashlib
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

OUT = Path(__file__).parent / "data" / "rj"
MIRROR = OUT / "mirror"
BASE = "https://exampath.in/assets/downloads/neet-ug/2026/state/rajasthan/"
LISTS = [("rj_2026_R1", 2026, "R1", "allotment-2026-r1-provisional.pdf", "Provisional Round 1 Seat Allotment Result"),
         ("rj_2026_R2", 2026, "R2", "allotment-2026-r2.pdf", "Revised Provisional Round 2 Seat Allotment Result (15.09.2026)"),
         ("rj_2026_R2_PWBD", 2026, "R2", "allotment-2026-r2-pwbd-revised.pdf", "Revised Round 2 result for PwBD candidates (20.09.2026)"),
         ("rj_2026_R3", 2026, "R3", "allotment-2026-r3.pdf", "Provisional Round 3 Seat Allotment Result (11.10.2026)"),
         ("rj_2026_STRAY", 2026, "STRAY", "allotment-2026-stray-revised.pdf", "Revised Provisional Stray Vacancy Round Seat Allotment Result (24.10.2026)")]
FIELDS = ("sno", "reg", "dom", "ccat", "addl", "acat", "course", "inst", "prev_inst", "prev_cat", "prev_status", "remarks", "score", "srank", "air")
INTS = ("sno", "score", "srank", "air")


def cell(c):
    return " ".join((c or "").split())


def role(k, n):
    """Heading (letters and digits only, lower case) -> field, for a list of round n."""
    cur, prev = rf"^round{n}", rf"^round{n - 1}"
    for pat, f in ((r"^s\.?no$|^sno$", "sno"), (r"^regid$", "reg"), (r"rollnumber$|candidatename$|fathersname$|^gender$|eligibilitycriteria$", None),
                   (r"^domicile$", "dom"), (r"^(categoryconsidered|consideredcategory)$", "ccat"), (r"^additionalcategory(verified)?$", "addl"),
                   (r"^additionalcategoryfilled$", None), (r"^categoryallotted$", "acat"), (cur + r"allottedcategory$", "acat"),
                   (r"^course$", "course"), (r"^allottedcollege", "inst"), (cur + r"allottedcollege", "inst"),
                   (prev + r"allottedcollege", "prev_inst"), (prev + r"(allotted)?category$", "prev_cat"), (prev + r"reportingstatus$", "prev_status"),
                   (r"^remarks$", "remarks"), (r"^(neetscore|neetug2026marks)$", "score"), (r"^statemeritrank", "srank"),
                   (r"^(neetallindiarank|neetair)$", "air")):
        if re.search(pat, k):
            return f
    return "?" + k


def header(row, n):
    fs = [role(re.sub(r"[^a-z0-9]", "", cell(c).lower()), n) if cell(c) else "?" for c in row]
    return fs if "air" in fs and "inst" in fs else None


def read(tables_of, n_pages, n):
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            for raw in t:
                h = header(raw, n)
                if h:
                    fs = h
                    unknown = [f for f in fs if f and f.startswith("?") and f != "?"]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
                    continue
                cs = [cell(c) for c in raw]
                if fs is None or not cs or not cs[0][:1].isdigit():
                    continue
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:1]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in r:
                        r[f] = c
                for f in INTS:
                    if re.fullmatch(r"\d+", r[f]):
                        r[f] = int(r[f])
                    elif f in ("sno", "air"):
                        odd.append(f"page {pno + 1}: {f} = {r[f]!r}")
                        r[f] = None
                    else:
                        r[f] = r[f] or None
                r["reg"] = hashlib.sha256(("wc-rj-2026:" + r["reg"]).encode()).hexdigest()[:16] if r["reg"] else ""
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def checks(rows):
    out = []
    if sorted(r["sno"] for r in rows) != list(range(1, len(rows) + 1)):  # a few neighbours are printed out of order (4193 before 4192)
        out.append("serials not 1..n")
    airs = [r["air"] for r in rows]
    if len(set(airs)) != len(airs):
        out.append("a NEET rank listed twice")
    if any(not (r["air"] and r["inst"] and r["course"] and r["acat"]) for r in rows):
        out.append("a row without AIR / college / course / category")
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
        n = int(rnd[1:]) if rnd[1:].isdigit() else 4
        f = MIRROR / f"ep_{name}"
        data = f.read_bytes()
        keep(d, _id, {"name": f"Rajasthan NEET UG Counselling Board: {title} (official file from the exampath.in mirror)", "url": BASE + name,
                      "via": "exampath.in mirror (rajugneet2026.com blocks automated access)"}, "result", year, "Rajasthan", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [t.extract() for t in doc[i].find_tables().tables], len(doc), n)
        with pdfplumber.open(f) as pl:
            b, odd_b = read(lambda i: plumb(pl, i, lambda p: p.extract_tables()), len(pl.pages), n)
        # Compared: every field the build uses. pdfplumber reads a few overprinted words in the candidate's own category
        # column as letter soup ("eGsehneral" for "General"); that column (and domicile / remarks) is not used, so not compared.
        def used(rows):
            return [{k: r[k] for k in ("sno", "reg", "acat", "course", "inst", "prev_inst", "prev_cat", "score", "srank", "air", "page")} for r in rows]
        same = used(a) == used(b) and len(a) > 0 and not odd_a and not odd_b
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as g:
            for row in a:
                g.write(json.dumps(dict(row, round_of_list=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "url": BASE + name, "pages": len(doc), "rows": len(a), "rows_b": len(b),
             "reads_agree": same, "checks": checks(a), "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "diff": [(x, y) for x, y in zip(used(a), used(b)) if x != y][:5]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              s["checks"], flush=True)


if __name__ == "__main__":
    main()
