"""Phase 1.2 pocket 14: Jharkhand (JCECEB) MBBS/BDS state-quota seat allotment lists 2024-2026, read two ways.

Sources: the Board's NEET (UG) counselling portal (neetug.jceceb.co.in, earlier neetug.jceceb.org.in) links each list as a
file on the Board's own storage (blobstorage2.blob.core.windows.net/jceceb/notifications/<n>.pdf). Titles for 2024 and
2025 are those the portal showed (Internet Archive copies of its home page, 08 Sep 2024 - 10 Jun 2026); 2026 from the
live page (Dec 2026). The storage's own file list (kept in data/jh/blobs.json) dates every file.
  2024: Rounds 1 and 3, Stray Vacancy, Special Stray Vacancy, Special Stray Vacancy (II). Round 2's allotment list was
        never linked on the portal (its copy of 03 Dec 2024 links the Round 2 merit list, not-eligible list and the
        vacancies after Round 2, no allotment list) and no file of that kind is in the storage: a sourced gap.
  2025: Rounds 1-3, Stray Vacancy, Special Stray, Additional Round (BHMS only, read and counted, no MBBS/BDS rows).
  2026: Rounds 1-3, Stray Vacancy, Special Stray Vacancy (BDS and BHMS), Special Stray Vacancy - II (BDS and BHMS).
  Third look: the Board's "Reference admission Cut-Off for Academic Year 2025-26" (notifications/2220.pdf): closing CML
  rank per college, course, round and category for the 2025 counselling.
Columns differ list to list; they are found by their heading ("CML Rank", "Allotted Institute" / "CollegeName",
"Allotted Course", "Allotted Category / Quota" / "Seat Opted Category", "Previous Allotted ...", "Remarks", ...).
CML Rank = the candidate's rank on the Board's State Merit List for that round (drawn afresh each round). NEET AIR is
printed only by the 2026 Stray / Special Stray lists. Application / roll numbers, names, dates of birth and certificate
numbers are read past and never stored.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. Both follow the ruled grid; they must agree row for row.

Run: python3 jh.py [again] [doc=<id>]   (rows in data/jh/, summary in data/jh/summary.json)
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

OUT = Path(__file__).parent / "data" / "jh"
CACHE = OUT / "pdf"  # the official PDFs as fetched (also kept in object storage by keep())
B = "https://blobstorage2.blob.core.windows.net/jceceb/notifications/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
T = "Provisional Seat Allotment List for {} of Online Counselling on the basis of NEET (UG) - {} Result"
# (id, year, round, title as linked, file)
LISTS = [
    ("jh_2024_R1", 2024, "R1", T.format("1st Round", 2024) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.", "1541.pdf"),
    # Round 2: not on the portal or the Board's file storage, but on its own site's downloads (found 15 Dec 2026)
    ("jh_2024_R2", 2024, "R2", T.format("2nd Round", 2024) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.",
     "https://jceceb.jharkhand.gov.in/download/1574.pdf"),
    ("jh_2024_R3", 2024, "R3", T.format("3rd Round", 2024) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.", "1618.pdf"),
    ("jh_2024_STRAY", 2024, "STRAY", T.format("Stray Vacancy Round", 2024), "1627.pdf"),
    ("jh_2024_SSTRAY", 2024, "SSTRAY", T.format("Special Stray Vacancy Round", 2024), "1668.pdf"),
    ("jh_2024_SSTRAY2", 2024, "SSTRAY2", T.format("Special Stray Vacancy Round (II)", 2024), "1680.pdf"),
    ("jh_2025_R1", 2025, "R1", T.format("1st Round", 2025) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.", "1780.pdf"),
    ("jh_2025_R2", 2025, "R2", T.format("2nd Round", 2025) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.", "1852.pdf"),
    ("jh_2025_R3", 2025, "R3", T.format("3rd Round", 2025) + " For Admission in M.B.B.S., B.D.S. & B.H.M.S.", "1909.pdf"),
    ("jh_2025_STRAY", 2025, "STRAY", T.format("Stray Vacancy Round", 2025) + " For Admission in State Quota Seats", "1968.pdf"),
    ("jh_2025_SSTRAY", 2025, "SSTRAY", T.format("Special Stray Round", 2025) + " For Admission in State Quota Seats", "1998.pdf"),
    ("jh_2025_ADDL", 2025, "ADDL", "Provisional Seat Allotment List for Additional Round of Online Counseling on the basis of "
     "NEET (UG) - 2025 Result for Admission under state quota seats in B.H.M.S Course", "2007.pdf"),
    ("jh_2026_R1", 2026, "R1", T.format("1st Round", 2026) + " For Admission in M.B.B.S. & B.D.S. Courses", "2118.pdf"),
    ("jh_2026_R2", 2026, "R2", T.format("2nd Round", 2026) + " For Admission in M.B.B.S. , B.D.S. & B.H.M.S.", "2162.pdf"),
    ("jh_2026_R3", 2026, "R3", T.format("3rd Round", 2026) + " For Admission in State Quota Seats", "2224.pdf"),
    ("jh_2026_STRAY", 2026, "STRAY", T.format("Stray Vacancy Round", 2026) + " For Admission in State Quota Seats", "2256.pdf"),
    ("jh_2026_SSTRAY", 2026, "SSTRAY", "Provisional Seat Allotment List for Admission in B.D.S. and B.H.M.S. Courses under "
     "State Quota Seats through Special Stray Vacancy Round of Online Counselling", "2305.pdf"),
    ("jh_2026_SSTRAY2", 2026, "SSTRAY2", "Provisional Seat Allotment List for Admission in B.D.S. and B.H.M.S. Courses under "
     "State Quota Seats through Special Stray Vacancy Round - II of Online Counselling", "2330.pdf"),
]
CUT = [("jh_2025_CUTOFF", 2025, "Reference admission Cut-Off for Academic Year - 2025-26 for Medical, Dental & Homeopathic "
        "State Quota UG Seats", "2220.pdf")]
# the 2nd Round's State Merit List: the Board's 2025-26 table ranks Round 2 seats on it (jh_cut.py, third look)
MERIT = [("jh_2025_R2_MERIT", 2025, "State Merit List for 2nd Round of Online Counseling on the basis of NEET (UG) - 2025 "
          "Result for Admission in M.B.B.S. , B.D.S. & B.H.M.S.", "1827.pdf")]
COURSES = ("M.B.B.S.", "B.D.S.")

# heading (letters and digits only, lower case) -> field; None = read past, never stored
HEAD = [
    (r"^sl", "sno"), (r"^(neet\w*)?rollno$|^neetug\d*rollno$", None), (r"^regno$", None), (r"appno$", None),
    (r"^nameofthecandidate", None), (r"^dob$", None), (r"^(category|categoryname)$", "cat"), (r"^gender$", "sex"),
    (r"^isdq$", "dq"), (r"^isph$", "ph"), (r"disabilitytype$|^typeofdisability$", "dis"), (r"^isews$", "ews"),
    (r"^isptg$", "ptg"), (r"^ptgtype$", "ptgtype"), (r"^appliedforcategoryseatsstatus$", "applied"),
    (r"^neetscore$", "score"), (r"allindiarank$", "air"), (r"^cmlrank$", "crank"), (r"^(cat|category)rank$", "catrank"),
    (r"^ewsrank$", "ewsrank"), (r"^ptgrank$", "ptgrank"), (r"^phrank$", "phrank"), (r"^dqrank$", "dqrank"),
    (r"^previous(allotted)?(institute|collegename)$", "pinst"), (r"^previous(allotted)?course(name)?$", "pcourse"),
    (r"^previous(allotted)?(seatopted)?(category|categoryquota)|^previousallottedtype$", "pcat"),
    (r"^(nameofthe)?allotted(institute|insititute)$|^collegename$", "inst"), (r"^(allotted)?course$", "course"),
    (r"^(allottedcategoryquota|seatoptedcategory(quota)?)$", "acat"), (r"^preferenceno$", "pref"), (r"^remarks?$", "remark"),
    (r"^localresident|^castecertificate|^incomeassets|^issuedate$|certificateno", None),
]
FIELDS = ["sno", "cat", "sex", "dq", "ph", "dis", "ews", "ptg", "ptgtype", "applied", "score", "air", "crank", "catrank",
          "ewsrank", "ptgrank", "phrank", "dqrank", "inst", "course", "acat", "pref", "pinst", "pcourse", "pcat", "remark"]
NUM = ("sno", "score", "air", "crank", "catrank", "ewsrank", "ptgrank", "phrank", "dqrank", "pref")


def cell(c):
    return " ".join((c or "").split())


def field(h):
    k = re.sub(r"[^a-z0-9]", "", h.lower())
    if not k:
        return "?"
    for pat, f in HEAD:
        if re.search(pat, k):
            return f
    return "?" + k


def header(row):
    """A heading row maps to fields (each at most once, except read-past ones); anything else is None."""
    fs = [field(cell(c)) for c in row]
    if "sno" not in fs or "crank" not in fs:
        return None
    return fs


def read(tables_of, doc_pages):
    """Every page's ruled table -> rows. The heading row is on every page (a page without one keeps the last)."""
    rows, odd, fs = [], [], None
    for pno in range(doc_pages):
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
                if not any(cs):
                    continue
                if fs is None and cs[0] and not cs[0][:1].isdigit() and not any(cs[1:]):
                    continue  # the list's own title, printed as the grid's first row above the heading
                if fs is None or len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs or [])}: {cs[:3]}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in FIELDS:
                        r[f] = c
                if not r["sno"].isdigit():
                    odd.append(f"page {pno + 1}: no serial number {cs[:4]}")
                    continue
                for f in NUM:
                    v = r[f]
                    if v in ("", "-", "NA", "--"):
                        r[f] = None
                    elif re.fullmatch(r"\d+", v):
                        r[f] = int(v)
                    else:
                        odd.append(f"page {pno + 1} sl {r['sno']}: {f} = {v!r}")
                        r[f] = None
                r["page"] = pno + 1
                rows.append(r)
    return rows, odd


def src(name):
    """A file on the Board's storage by its number, or a full address on another of its sites."""
    return name if name.startswith("http") else B + name


def local(name):
    return CACHE / (("site_" + name.rsplit("/", 1)[-1]) if name.startswith("http") else name)


def fetch(name):
    f = local(name)
    if f.exists():
        return f.read_bytes()
    data = S.get(src(name), timeout=200, verify=not name.startswith("http")).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    """Serials run 1..n; every row a CML rank, institute, course and allotted category; no CML rank twice."""
    out = []
    sn = [r["sno"] for r in rows]
    if sn != list(range(1, len(sn) + 1)):
        out.append("serial numbers do not run 1..n")
    miss = [r["sno"] for r in rows if not (r["crank"] and r["inst"] and r["course"] and r["acat"])]
    if miss:
        out.append(f"{len(miss)} rows without CML rank / institute / course / category: {miss[:5]}")
    seen, twice = set(), []
    for r in rows:
        if r["crank"] in seen:
            twice.append(r["crank"])
        seen.add(r["crank"])
    if twice:
        out.append(f"CML rank listed twice: {twice[:5]}")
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
    for _id, year, rnd, title, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        keep(d, _id, {"name": title, "url": src(name)}, "result", year, "Jharkhand", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [t.extract() for t in doc[i].find_tables().tables], len(doc))
        with pdfplumber.open(local(name)) as pl:
            b, odd_b = read(lambda i: pl.pages[i].extract_tables(), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        own = checks(a)
        ug = [dict(x, round=rnd) for x in a if x["course"] in COURSES]
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in ug:
                f.write(json.dumps(row) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": src(name), "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "mbbs_bds": len(ug), "reads_agree": same, "checks": own,
             "odd_a": odd_a[:10], "odd_b": odd_b[:10], "n_odd": [len(odd_a), len(odd_b)],
             "diff": [(x, y) for x, y in zip(a, b) if x != y][:5]}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", len(ug), "MBBS/BDS",
              "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})", own or "", flush=True)
    for _id, year, title, name in CUT:
        data = fetch(name)
        if data[:4] == b"%PDF":
            keep(d, _id, {"name": title, "url": B + name}, "closing-ranks", year, "Jharkhand", data)
    for _id, year, title, name in MERIT:
        data = fetch(name)
        if data[:4] == b"%PDF":
            keep(d, _id, {"name": title, "url": B + name}, "merit-list", year, "Jharkhand", data)


if __name__ == "__main__":
    main()
