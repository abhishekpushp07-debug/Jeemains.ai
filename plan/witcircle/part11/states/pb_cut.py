"""Phase 1.2 pocket 16 (second half): Punjab - 2026 opening and closing NEET AIR per college, course, quota, category,
round (pb.py's lists); 2024 and 2025 closing NEET AIR per college, course, quota, category over the whole counselling,
from the University's own sheet "Cut off of session 2024 and 2025 of MBBS/BDS" (read here two ways, like the lists).

- 2026 round lists hold that round's participants: New Allotted, No Change (kept the joined seat), Upgraded; rows with no
  allotted seat (debarred, not allotted) hold none. Opening / closing count every row with a seat.
- The final Round 2 list (15.09) prints no course column: the course is BDS when the college's name says "Dental", else
  MBBS - checked on every 2026 list that does print the course (every row) before it is used.
- Round 1 prints no NEET rank: it is the University's merit list's (15.08.2026), merit no. -> NEET rank (pb.py).
- 2024 / 2025: round "FINAL" (round_kind "final, all rounds": the University's highest NEET rank allotted in that
  college / course / quota / category, and the lowest marks). The round lists of those years are not published any more;
  noted as such (round-missing R1-R3) so the years count, and the tools never take them for a main-round closing.
- Quota: Govt. -> GOVT, Management -> MGT, Open (incl. AIQ) -> OPEN, NRI, Minority -> MINORITY; category as printed.
Checks: both reads agree on every list and on the sheet; every seat row has an AIR, college, quota and category; no merit
no. twice in a round; the "Dental" rule holds on every printed course. Nothing earlier is deleted: each run is a new build.

Run: python3 pb_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
import pb  # noqa: E402

DATA = pb.OUT
AUTH = "Punjab"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "JKM", "R3", "STRAY", "R5")
PENDING = {(2026, "R6"): "Special Round (6th): willingness being taken when read (Dec 2026)"}
SHEET = DATA / "pdf" / "cutoff_2024_2025.pdf"
SHEET_URL = pb.B + pb.CUTOFF[2]


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def quota_of(q):
    k = re.sub(r"[^A-Z]", "", q.upper())
    for p, v in (("GOVT", "GOVT"), ("GOVERNMENT", "GOVT"), ("MANAGEMENT", "MGT"), ("MGT", "MGT"), ("OPEN", "OPEN"), ("NRI", "NRI"),
                 ("MINORITY", "MINORITY")):  # "GOVERNMENT": Round 1 prints the word out
        if k.startswith(p):
            return v
    if k == "CHRISTIANMINORITY":  # 2025: Christian Medical / Dental College, Ludhiana (2024 sheet: MINORITY_QUOTA_..)
        return "MINORITY"
    return None


def course_by_name(inst):
    return "BDS" if re.search(r"dental", inst, re.I) else "MBBS"


def sheet(tables_of, n):
    """-> [(year, college, course, quota, category, closing AIR, lowest marks)]. Pages with "College | Course | Alloted
    Category" are 2024 (category "GOVT_QUOTA_SC": quota and category in one; the college is printed once per block);
    pages from "INSTITUTENAME | Course Name | ..." on are 2025."""
    out, year, inst, course, odd = [], None, None, None, []
    for pno in range(n):
        for t in tables_of(pno):
            for raw in t:
                cs = [pb.cell(c) for c in raw]
                if cs and cs[0] == "College":
                    year = 2024
                    continue
                if cs and cs[0] == "INSTITUTENAME":
                    year = 2025
                    continue
                if year == 2024 and len(cs) == 5:
                    inst, course = cs[0] or inst, cs[1] or course
                    m = re.match(r"(.+?)[ _]QUOTA[ _](.+)$", cs[2])
                    if not (m and cs[3].isdigit() and cs[4].isdigit()):
                        odd.append(f"page {pno + 1}: {cs}")
                        continue
                    out.append((2024, inst, course, m.group(1).replace(" ", "_"), m.group(2), int(cs[4]), int(cs[3]), cs[2], pno + 1))
                elif year == 2025 and len(cs) == 7:
                    if not (cs[5].isdigit() and cs[6].isdigit()):
                        odd.append(f"page {pno + 1}: {cs}")
                        continue
                    out.append((2025, cs[0], cs[1], cs[3], cs[4], int(cs[5]), int(cs[6]), f"{cs[3]} | {cs[4]}", pno + 1))
                elif any(cs):
                    odd.append(f"page {pno + 1}: {len(cs)} cells {cs[:3]}")
    return out, odd


def tables_a(page):
    """PyMuPDF's table finder; it misses a small table drawn below the page's first one (page 14: two Adesh Dental rows),
    so the ruled boxes left below the last table found are read as a grid: thin drawn bars = the lines, words -> cells."""
    ts = page.find_tables().tables
    out = [t.extract() for t in ts]
    low = max((t.bbox[3] for t in ts), default=0) + 1
    bars = [x["rect"] for x in page.get_drawings() if x["rect"].y0 > low]
    xs = sorted({round(r.x0) for r in bars if r.width < 2 and r.height > 5})
    ys = sorted({round(r.y0) for r in bars if r.height < 2 and r.width > 5})
    if len(xs) < 2 or len(ys) < 2:
        return out
    grid = [[[] for _ in xs[1:]] for _ in ys[1:]]
    for w in page.get_text("words"):
        cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        i = next((k for k in range(len(ys) - 1) if ys[k] <= cy < ys[k + 1]), None)
        j = next((k for k in range(len(xs) - 1) if xs[k] <= cx < xs[k + 1]), None)
        if i is not None and j is not None:
            grid[i][j].append(w[4])
    return out + [[[" ".join(c) for c in row] for row in grid]]


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"pb-{now:%Y%m%d-%H%M%S}"
    problems, groups, colleges, used, lists = collect()
    doc = pymupdf.open(SHEET)
    a, odd_a = sheet(lambda i: tables_a(doc[i]), len(doc))
    with pdfplumber.open(SHEET) as pl:
        b, odd_b = sheet(lambda i: pl.pages[i].dedupe_chars().extract_tables(), len(pl.pages))
    if a != b or odd_a or odd_b or not a:
        problems.append(f"cut-off sheet: reads differ or odd rows ({len(a)} / {len(b)}, odd {odd_a[:2]} {odd_b[:2]})")
    final = {}
    for year, inst, course, q, cat, close, marks, raw, page in a:
        qq = quota_of(q)
        if not qq:
            problems.append(f"cut-off sheet {year}: quota {q!r} not known")
            continue
        c = "BDS" if course.upper().replace(".", "").startswith("BDS") else "MBBS"
        cid = f"PB:{slug(inst)}"
        col = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
        col["names"][inst] += 1
        col["courses"].add(c)
        col["years"].add(year)
        k = (year, "FINAL", cid, c, qq, cat)
        if k in final:
            # The sheet is a spreadsheet pivot ("Max of NEET Rank", "Min of NEET Marks") grouped on the typed label, so a
            # label typed two ways splits one category into two rows (2024 Adesh Bathinda MBBS: "GOVT QUOTA SC" once in the
            # whole sheet, "GOVT_QUOTA_SC" everywhere): the category's closing is the larger rank and the lower marks of both.
            # The same label printed twice is no such split: held out.
            c0, m0, p0 = final[k]
            if raw in p0:
                problems.append(f"cut-off sheet {year}: {inst} {c} {q} {cat} printed twice")
                continue
            final[k] = (max(c0, close), min(m0, marks), {**p0, raw: (close, marks, page)})
            continue
        final[k] = (close, marks, {raw: (close, marks, page)})
    used.append({"doc": pb.CUTOFF[0], "rows": len(a), "years": sorted({x[0] for x in a})})
    write(d, now, build, problems, groups, colleges, used, lists, final)


def collect():
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, groups, colleges, used, lists, unranked = [], {}, {}, [], {}, []
    rule = collections.Counter()
    for _id, year, rnd, name in pb.LISTS:
        s = summary.get(_id)
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            own = [c for c in s["checks"] if not c.endswith("merit nos. / NRI roll nos. not on the merit lists")]
            rows_ = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
            if len(own) < len(s["checks"]) and any(r["air"] is None and r["mno"] for r in rows_):
                own.append("a merit no. not on the merit list")  # (older summaries: one message for both kinds)
            if own:
                problems.append(f"{_id}: {own}")
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        for r in rows:
            if r["inst"] and r["course"]:
                rule[(r["course"].replace(".", "")[:3] == "BDS") == (course_by_name(r["inst"]) == "BDS")] += 1
        used.append({"doc": _id, "year": year, "round": rnd, "rows": len(rows),
                     "status": dict(collections.Counter(r["status"] or "(no seat)" for r in rows)),
                     **({"use": "superseded by the later list"} if rnd.endswith("-FIRST") else {})})
        if rnd.endswith("-FIRST"):
            continue
        lists.setdefault((year, rnd), {"docs": [], "rows": []})
        lists[(year, rnd)]["docs"].append(_id)
        lists[(year, rnd)]["rows"] += [dict(r, doc=_id) for r in rows if r["inst"]]
    if rule[False]:
        problems.append(f"'Dental' course rule fails on {rule[False]} of {sum(rule.values())} printed courses")
    names = collections.defaultdict(list)
    for L in lists.values():
        for r in L["rows"]:
            names[key(r["inst"])].append(r["inst"])
    shown = {k: collections.Counter(v).most_common(1)[0][0] for k, v in names.items()}
    for (year, rnd), L in lists.items():
        mnos = [r["mno"] for r in L["rows"] if r["mno"]]  # NRI rows print merit no. 0 (their AIR: the NRI merit list)
        if len(set(mnos)) != len(mnos):
            problems.append(f"{year} {rnd}: a merit no. holding two seats")
        airs = [r["air"] for r in L["rows"] if r["air"]]
        if len(set(airs)) != len(airs):
            problems.append(f"{year} {rnd}: a NEET rank holding two seats")
        for r in L["rows"]:
            q = quota_of(r["quota"])
            if r["air"] is None and not r["mno"] and r["acat"] == "NRI":
                unranked.append({"doc": r["doc"], "page": r["page"], "college": r["inst"]})
                continue  # its roll no. is on no published NRI merit list: no rank, so no cut-off from it
            if not (q and r["acat"] and r["air"]):
                problems.append(f"{r['doc']} merit {r['mno']}: quota {r['quota']!r} / category / AIR missing")
                continue
            course = "BDS" if r["course"].replace(".", "")[:3] == "BDS" else "MBBS" if r["course"] else course_by_name(r["inst"])
            cid = f"PB:{slug(shown[key(r['inst'])])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, q, r["acat"]), {"rows": [], "quotas": collections.Counter()})
            g["rows"].append(r)
            g["quotas"][r["quota"]] += 1
    used.append({"nri_rows_without_rank": unranked})
    return problems, groups, colleges, used, lists


def write(d, now, build, problems, groups, colleges, used, lists, final):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "participants", "main": rnd in MAIN, "college": cid, "course": course,
                     "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "printed_quota": dict(g["quotas"]),
                     **({"air_from": "merit list 15.08.2026"} if rnd == "R1" else {}),
                     **({"course_from": "college name"} if any(not r["course"] for r in rs) else {}),
                     "status": dict(collections.Counter(r["status"] or "(not printed)" for r in rs)),
                     "src": {"doc": rs[-1]["doc"], "page_of_close": rs[-1]["page"], "merit_of_close": rs[-1]["mno"],
                             "rank_of_close": rs[-1]["air"]}})
    for (year, rnd, cid, course, q, cat), (close, marks, printed) in final.items():
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "final, all rounds", "main": False, "college": cid, "course": course,
                     "quota": q, "cat": cat, "rank_kind": "AIR", "open": None, "close": close, "held": None,
                     "marks": {"min": marks}, "printed_quota": {p: 1 for p in printed},
                     **({"printed_rows": [{"label": p, "close": v[0], "marks": v[1]} for p, v in printed.items()],
                         "combined": "one category printed under two typed labels; closing = larger rank, lower marks"}
                        if len(printed) > 1 else {}),
                     "src": {"doc": pb.CUTOFF[0], "url": SHEET_URL,
                             "page_of_close": next(v[2] for v in printed.values() if v[0] == close)}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists} | {k[0] for k in final})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] + (["FINAL"] if any(k[0] == y for k in final) else []) for y in years}
    gaps = [f"{y} {r}" for y in (2024, 2025) for r in MAIN] + [f"{y} {r}" for (y, r) in PENDING]
    stamp = now.isoformat(timespec="seconds")
    for y in (2024, 2025):
        for r in MAIN:
            put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
                "state": AUTH, "year": y, "round": r, "kind": "round-missing",
                "title": f"Punjab {y}: round lists not published any more",
                "text": f"BFUHS no longer publishes the {y} round-wise allotment lists, and no archived copies exist. Its own "
                        f"cut-off sheet gives each college's final closing NEET rank and lowest marks per quota and category for "
                        f"{y}; Witcircle shows those as the final closing (all rounds), not as a round's closing.",
                "source": {"name": "BFUHS: Cut off of session 2024 and 2025 of MBBS/BDS", "url": SHEET_URL}}, stamp)
    for (y, r), t in PENDING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing", "title": f"Punjab {y}: {r} allotment not out yet",
            "text": t, "source": {"name": "BFUHS MBBS/BDS counselling notifications", "url": pb.B}}, stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "final_rows": len(final), "third_look": "none (2026)",
              "pending": {f"{y} {r}": t for (y, r), t in PENDING.items()}, "rank_basis": "NEET AIR as printed (2026 R1: merit list)",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": stamp, "years": years, "gaps": gaps,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows", "final_rows")}))


if __name__ == "__main__":
    main()
