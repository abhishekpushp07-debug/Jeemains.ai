"""Phase 1.2 pocket 21: Himachal Pradesh (Atal Medical & Research University, Ner Chowk, Mandi) MBBS/BDS state counselling
seat allocation lists 2024-2026, read two ways; NEET AIR from the University's own merit lists.

Sources: amruhp.ac.in links each file under wp-content/uploads/; the site's own media list (WordPress, every upload with its
date and title: data/hp/media_mbbs_bds.json) names them all.
  2024: Round 1, 2, 3 (final allocations), Stray (the revised final list; the first kept, superseded), Extended Stray
        Vacancy Round (provisional allocation, the only list of that round).
  2025: Round 1, 2, 3, Stray (final), 2nd Stray, BDS 3rd Stray, BDS 4th Stray.
  2026: Round 1, 2, 3, Stray (final), 2nd Stray.
Columns (by heading; they change from list to list): Sr No | merit no. of the round | application no. (matched in
memory, never stored) | name, roll no. (read past) | institute | degree | applied quota / category | admission type or
allotted quota | allotted category | All India Rank, NEET score (some lists) | "Seat Allocation" (college - course -
-(quota)) in the stray lists.
NEET AIR: printed on some lists; for the others taken from the University's merit lists of that year (application no.
-> All India Rank, matched in memory). Where both exist they must be equal.
Read A: PyMuPDF's table finder. Read B: pdfplumber's. They must agree row for row (text compared without spaces: a wrapped
word "Manageme nt" is the same word).

Run: python3 hp.py [again] [doc=<id>]   (rows in data/hp/, summary in data/hp/summary.json)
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

OUT = Path(__file__).parent / "data" / "hp"
CACHE = OUT / "pdf"
B = "https://amruhp.ac.in/wp-content/uploads/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
LISTS = [
    ("hp_2024_R1", 2024, "R1", "2024/08/Final-Seat-allocation-for-MBBS-BDS-1st-round-counselling-2024-website.pdf"),
    ("hp_2024_R2", 2024, "R2", "2024/09/Final-Seat-alloacation-for-MBBS-BDS-2nd-round-Counselling-2024-wesbite.pdf"),
    ("hp_2024_R3", 2024, "R3", "2024/10/Final-Seat-allocation-for-MBBS-BDS-3rd-round-counselling-2024-website.pdf"),
    ("hp_2024_STRAY_FIRST", 2024, "STRAY-FIRST", "2024/10/Final-Seat-allocation-MBBS-BDS-Stray-Round-counselling-2024-wesbite.pdf"),
    ("hp_2024_STRAY", 2024, "STRAY", "2024/11/Revised-Final-Seat-allocation-for-MBBS-BDS-Stray-Round-Counselling-2024-website-n.pdf"),
    ("hp_2024_STRAY2", 2024, "STRAY2",
     "2024/11/Provisional-Seat-allocation-for-MBBS-BDS-extended-Stray-Round-counselling-2024-website.pdf"),
    ("hp_2025_R1", 2025, "R1", "2025/08/Final-Seat-Allocation-of-MBBS-BDS-1st-Round-Counselling-2025-merged.pdf"),
    ("hp_2025_R2", 2025, "R2", "2025/09/Final-Seat-allocation-of-MBBS-BDS-2nd-round-Counselling-2025-merged.pdf"),
    ("hp_2025_R3", 2025, "R3", "2025/11/Final-Seat-allocation-of-MBBS-BDS-3rd-round-Counselling-2025-merged.pdf"),
    ("hp_2025_STRAY", 2025, "STRAY", "2025/11/Final-Seat-Allocation-of-MBBS-BDS-Stray-Round-Counselling-2025-merged-n.pdf"),
    ("hp_2025_STRAY2", 2025, "STRAY2", "2025/11/Seat-Allocation-of-MBBS-BDS-2nd-Stray-ROund-Counselling-2025-merged.pdf"),
    ("hp_2025_STRAY3", 2025, "STRAY3", "2025/12/Seat-Allocation-of-BDS-3rd-Stray-Round-Counselling-2025-merged.pdf"),
    ("hp_2025_STRAY4", 2025, "STRAY4", "2025/12/BDS-4th-Stray-round-allocation.pdf"),
    ("hp_2026_R1", 2026, "R1", "2026/08/Final-Seat-allocation-of-MBBS-BDS-1st-round-Counselling-2026-merged.pdf"),
    ("hp_2026_R2", 2026, "R2", "2026/09/Final-Seat-Allocation-of-MBBS-BDS-2nd-Round-Counselling-2026-merged.pdf"),
    ("hp_2026_R3", 2026, "R3", "2026/10/Final-Seat-Allocation-of-MBBS-BDS-3rd-round-Counselling-2026-merged.pdf"),
    ("hp_2026_STRAY", 2026, "STRAY", "2026/10/Final-Seat-Allocation-of-MBBS-BDS-Stray-round-counselling-2026-merged.pdf"),
    ("hp_2026_STRAY2", 2026, "STRAY2", "2026/11/Seat-allocation-of-MBBS-BDS-2nd-Stray-Round-Counselling-2026-merged.pdf"),
]
ROLE = [(r"^srno$", "sno"), (r"^applicat", "app"), (r"^allindia(rank|merit)$", "air"), (r"merit(no)?$", "mno"),
        (r"^neetscore$|^marksobtained$|^marksobtaine?d$", "score"), (r"^nameof|^studentname$", None), (r"^neetrollno$", None),
        (r"^institute(name)?$", "inst"), (r"^seatallocation$", "seat"), (r"^degree$", "course"),
        (r"^admissiontype$|^allot+edquota$|^admissionquota$", "quota"), (r"^appliedquota$", "aquota"),
        (r"^appliedcategory$|^categoryof", "ccat"),
        (r"^allot+edseat$|^category$|^allot+edseatcategory$|^allocatedseatcategory$|^allocatedcategory$|^allocationcategory$"
         r"|^allot+edcategory$|^admissioncategory$", "acat")]
FIELDS = ["sno", "mno", "app", "air", "score", "inst", "seat", "course", "aquota", "ccat", "quota", "acat"]
NUM = ("sno", "mno", "air", "score")
APP = re.compile(r"^2[456]01\d{4}$")
MERIT_ROW = re.compile(r"(?<!\d)(2[456]01\d{4}) (\D+?) (\d{1,7}) (?:\d{8} \d{4} )?(\d{10}) (\d{1,3})(?!\d)")
# Scanned lists (a picture with a machine-read text layer; pdfplumber finds no table): read B is the page picture, read
# by eye (rendered at 110 dpi). Every field must equal read A's, except those the text layer cut short: there read A's
# text must be the end of what the picture prints, and the picture's value is used.
SEEN = {"hp_2025_STRAY4": {"how": "page 1 picture read by eye (2025_12_BDS-4th-Stray-round-allocation.pdf)",
                           "cut": ("sno", "quota"),
                           "rows": [{"sno": 1, "mno": 2586, "inst": "Himachal Institute of Dental Sciences, Paonta Sahib, Sirmour.",
                                     "course": "Bachelor of Dental Surgery", "ccat": "General", "quota": "HP Quota",
                                     "acat": "General", "page": 1}]}}


def seen(_id, a):
    """-> (rows B, problems): the picture's rows checked against read A's; read A takes the picture's cut-short fields."""
    s, out = SEEN[_id], []
    if len(s["rows"]) != len(a):
        return [], [f"picture {len(s['rows'])} rows, read A {len(a)}"]
    for x, y in zip(a, s["rows"]):
        for k, v in y.items():
            have = x.get(k)
            if k in s["cut"]:
                if have not in (None, "") and not str(v).replace(" ", "").endswith(str(have).replace(" ", "")):
                    out.append(f"{k}: read A {have!r}, picture {v!r}")
                x[k] = v
                x.setdefault("from_picture", []).append(k)
            elif str(have).replace(" ", "") != str(v).replace(" ", ""):
                out.append(f"{k}: read A {have!r}, picture {v!r}")
    return [dict(r) for r in a], out


def cell(c):
    return " ".join((c or "").split())


def header(row):
    fs = []
    for c in row:
        k = re.sub(r"[^a-z0-9]", "", cell(c).lower())
        fs.append(next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else "?")
    return fs if fs and fs[0] == "sno" and "app" in fs and ("inst" in fs or "seat" in fs) else None


def read(tables_of, n_pages):
    """-> rows, odd. A row starts at an application no.; a line without one (a wrapped cell's next line, split off by
    one reader) is joined to the row above."""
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
                if not any(cs):
                    continue
                if len(cs) != len(fs):
                    if any(APP.match(c) for c in cs):
                        odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}")
                    continue
                r = {f: "" for f in FIELDS}
                for f, c in zip(fs, cs):
                    if f in r:
                        r[f] = c
                if not APP.match(r["app"]):
                    if rows and rows[-1]["page"] == pno + 1 and not r["app"] and not (r["sno"] or r["mno"]):
                        for f in ("inst", "seat", "course", "quota", "acat", "ccat", "aquota"):
                            if r[f]:
                                rows[-1][f] = (rows[-1][f] + " " + r[f]).strip()
                    continue
                for f in NUM:
                    v = r[f]
                    if v == "":
                        r[f] = None
                    elif re.fullmatch(r"\d+", v):
                        r[f] = int(v)
                    else:
                        odd.append(f"page {pno + 1}: {f} = {v!r}")
                        r[f] = None
                r["page"] = pno + 1
                rows.append(r)
    return [tidy(r) for r in rows], odd


def fetch(name):
    f = CACHE / name.replace("/", "_")
    if f.exists() and f.stat().st_size:  # (an empty file is a download cut short: fetched again)
        return f.read_bytes()
    data = S.get(B + name, timeout=250, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(f)
    return data


def unmix(v, extra="ntQuota"):
    """A wrapped "Manageme|nt Quota" whose second line runs into the next column: pdfplumber interleaves its letters
    with that cell's ("nGteQnueortaal" = "nt Quota" + "General"). The letters of "nt Quota", in order, are taken out."""
    s, i, out = v.replace(" ", ""), 0, []
    for ch in s:
        if i < len(extra) and ch == extra[i]:
            i += 1
        else:
            out.append(ch)
    return "".join(out) if i == len(extra) and s.startswith("n") else v


def tidy(r):
    """Quota "Manageme" (the rest of the word ran into the next column and is not printed in its own) = Management
    Quota; the category cell loses the stray letters."""
    if re.sub(r"\s", "", r["quota"]).upper() in ("MANAGEME", "MANAGEMENTQUOTA"):
        r["quota"] = "Management Quota"
        r["acat"] = unmix(r["acat"])
    return r


def merit_lists():
    """(year, file) of every MBBS/BDS merit list in the site's media list."""
    m = json.loads((OUT / "media_mbbs_bds.json").read_text())
    return sorted((int(d[:4]) if d[5:7] >= "06" else int(d[:4]) - 1, u.split("uploads/")[-1]) for u, (d, t) in m.items()
                  if d >= "2024-06" and re.search(r"merit", t, re.I) and re.search(r"MBBS|BDS", t)
                  and not re.search(r"\bMD\b|MDS|PG|Nursing|BAMS|corrigendum", t, re.I))


def air_of_app(d):
    """{application no.: (AIR, NEET score)} from the merit lists' text rows; a number seen with two AIRs is dropped
    and reported."""
    out, clash, used = {}, set(), []
    for year, name in merit_lists():
        data = fetch(name)
        if data[:4] != b"%PDF":
            continue
        keep(d, "hp_merit_" + re.sub(r"[^A-Za-z0-9]+", "_", name.split("/")[-1][:-4])[:60], {"name": name.split("/")[-1], "url": B + name},
             "merit-list", year, "Himachal Pradesh", data)
        n = 0
        for p in pymupdf.open(stream=data):
            for app, _, air, _, score in MERIT_ROW.findall(" ".join(p.get_text().split())):
                v = (int(air), int(score))
                if out.get(app, v) != v:
                    clash.add(app)
                out.setdefault(app, v)
                n += 1
        used.append([name, n])
    for app in clash:
        out.pop(app, None)
    return out, len(clash), used


def air_by_tables(need):
    """For application nos. the text rows did not give: the merit lists' tables, on the pages that print them. In a row
    the application no. is followed by the merit no. (some lists), name, quota, category, then the All India Rank: the
    first all-digit cell after the first text cell (a wrapped number's two lines joined)."""
    out = {}
    for _, name in merit_lists():
        f = CACHE / name.replace("/", "_")
        if not need - set(out) or not (f.exists() and f.stat().st_size):
            continue
        doc = pymupdf.open(f)
        for p in doc:
            text = p.get_text()
            if not any(a in text for a in need - set(out)):
                continue
            for t in p.find_tables().tables:
                for raw in t.extract():
                    cs = [re.sub(r"\s", "", c or "") for c in raw]
                    i = next((j for j, c in enumerate(cs) if c in need), None)
                    if i is None:
                        continue
                    j = i + 1
                    while j < len(cs) and cs[j].isdigit():
                        j += 1
                    while j < len(cs) and not cs[j].isdigit():
                        j += 1
                    if j < len(cs):
                        v = int(cs[j])
                        if out.get(cs[i], v) != v:
                            out[cs[i]] = None
                        else:
                            out[cs[i]] = v
    return {k: v for k, v in out.items() if v}


def checks(rows):
    """An application no. twice is a failure unless at two merit positions (one candidate on the HP-quota and the
    management merit: both seats as printed, reported on the build)."""
    out = []
    by = {}
    for r in rows:
        by.setdefault(r["app"], []).append(r["mno"])
    if any(len(v) != len(set(v)) for v in by.values()):
        out.append("an application no. holding two seats at one merit position")
    if any(not ((r["inst"] or r["seat"]) and (r["quota"] or r["seat"]) and r["acat"]) for r in rows):
        out.append("a row without college / quota / category")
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
    air_of, clashes, merit_used = air_of_app(d)
    titles = {u.split("uploads/")[-1]: t for u, (_, t) in json.loads((OUT / "media_mbbs_bds.json").read_text()).items()}
    for _id, year, rnd, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        title = titles.get(name, name)
        keep(d, _id, {"name": title, "url": B + name}, "result", year, "Himachal Pradesh", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: [x.extract() for x in doc[i].find_tables().tables], len(doc))
        read_b = "pdfplumber"
        if _id in SEEN:
            b, odd_b = seen(_id, a)
            read_b = SEEN[_id]["how"]
        else:
            with pdfplumber.open(CACHE / name.replace("/", "_")) as pl:
                b, odd_b = read(lambda i: pl.pages[i].extract_tables(), len(pl.pages))

        def flat(rs):
            return [{k: (re.sub(r"\s", "", v) if isinstance(v, str) else v) for k, v in r.items()} for r in rs]
        fa, fb = flat(a), flat(b)
        same = fa == fb and len(a) > 0 and not odd_a and not odd_b
        diff = [({k: v for k, v in x.items() if k != "app"}, {k: v for k, v in y.items() if k != "app"})
                for x, y in zip(fa, fb) if x != y][:5]
        own = checks(a)
        twice = sum(1 for app in {r["app"] for r in a} if sum(1 for r in a if r["app"] == app) > 1)
        unequal, missing = 0, 0
        need = {r["app"] for r in a if r["air"] is None and r["app"] not in air_of}
        by_table = air_by_tables(need) if need else {}
        for r in a:
            m = air_of.get(r["app"])
            if r["air"] is not None:
                r["air_from"] = "printed"
                if m and m[0] != r["air"]:
                    unequal += 1
            elif m:
                r["air"], r["air_from"] = m[0], "merit lists"
            elif r["app"] in by_table:
                r["air"], r["air_from"] = by_table[r["app"]], "merit lists (table)"
            else:
                missing += 1
        if unequal:
            own.append(f"{unequal} printed AIRs differ from the merit lists'")
        if missing:
            own.append(f"{missing} rows whose application no. is on no merit list (no AIR)")
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps({k: v for k, v in dict(row, round=rnd).items() if k != "app"}) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": B + name, "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "read_b": read_b, "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)], "merit_map": len(air_of), "merit_clashes": clashes,
             "candidates_on_two_seats": twice, "diff": diff}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)
    (OUT / "merit_lists_used.json").write_text(json.dumps(merit_used, indent=1))


if __name__ == "__main__":
    main()
