"""Phase 1.2 pocket 23 (second half): Puducherry (CENTAC) 2024-2026 opening and closing NEET AIR per college, course,
quota, allotted category, round.

Reads data/py/ (py.py: two reads of every provisional allotment list).
- A round's lists hold the round's allotments; Round 2+ lists also print the seats kept ("RETAINED"), upgraded and
  transferred: opening / closing count every MBBS / BDS row listed (the status counts kept on every group). 2024 Round 2
  Christian Minority: the revised list is used, the first kept, superseded. Stray rounds: existing + fresh candidates'
  lists are one round.
- College: one id per college by its distinctive words (ALIAS); course from the section's bracket: M.B.B.S. -> MBBS,
  B.D.S. -> BDS (B.A.M.S. and B.V.Sc. rows are left out, counted).
- Quota from the section: GOVERNMENT QUOTA - U.T. -> GQ (the U.T.'s own seats); MANAGEMENT QUOTA -> MQ (CHRISTIAN
  MINORITY -> MQ-CM, TELUGU MINORITY -> MQ-TM, MGPGIDS "B.D.S. [SS]" self-supporting seats -> MQ-SS); NRI / NRI
  SPONSORED / OCI / PIO / FN -> NRI.
- Category: the allotted category as printed: region (U Puducherry, K Karaikal, M Mahe, Y Yanam; A open to all) +
  community (GE, OB, MB, EB, BM, BT, SC, ST, EW) + special reservation suffixes (/FF, /GSS, /MSP, /ESM, /PWD, /GOVT); NRI.
  Meanings per the CENTAC prospectus: for review.
- Rank: NEET AIR as printed.
- 2026 Round 2 additional list (5 seats withheld in Rounds 1-2 for W.A. 2674/2026, released 05 Oct 2026): prints no
  quota: kept, not grouped (noted). Notices naming one candidate without rank (2024 Round 1 additional, 2024 Stray one
  vacant seat, 2026 Stray additional): kept as sources, noted.
- Not held for MBBS / BDS: 2025 Special Stray (BAMS at RGAMC Mahe only); 2025 Special Stray 2 and 2026 Stray Two lists
  hold no MBBS / BDS row (read, counted).
Checks (a build is "ok" only when all pass): both reads agree on every list; every MBBS / BDS row an AIR, a known
college, quota and category; no AIR twice in one round. No official cut-off table is published (no third look).
Nothing earlier is deleted: each run is a new build.

Run: python3 py_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
import py  # noqa: E402

DATA = py.OUT
AUTH = "Puducherry"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "STRAY2", "SSTRAY", "SSTRAY2")
ALIAS = [("INDIRAGANDHIMEDICAL", "IGMCRI-PUDUCHERRY", "MBBS"), ("PONDICHERRYINSTITUTE", "PIMS-PUDUCHERRY", "MBBS"),
         ("MANAKULAVINAYAGAR", "SMVMCH-PUDUCHERRY", "MBBS"), ("VENKATESHWARAAMEDICAL", "SVMCRI-PUDUCHERRY", "MBBS"),
         ("MAHATMAGANDHIPOSTGRADUATE", "MGPGIDS-PUDUCHERRY", "BDS"), ("MAHEINSTITUTEOFDENTAL", "MIDS-MAHE", "BDS"),
         ("VENKATESWARADENTAL", "SVDC-PUDUCHERRY", "BDS")]
CAT = re.compile(r"^((U|K|M|Y|A)(GE|OB|MB|EB|BM|BT|SC|ST|EW)(/[A-Z]+)*|NRI)$")
NOT_HELD = {(2025, "SSTRAY"): "2025 Special Stray Round: BAMS at RGAMC, Mahe only (CENTAC notice of 28-11-2025)"}
NOTES = {"py_2024_R1_ADDL": "one UGE/MSP seat at MGPGIDS withheld in Round 1 (W.P. 19853/2024), released 02-09-2024; no rank printed",
         "py_2024_STRAY_ADDL": "one Stray-round management quota seat at SVDC left vacant, allotted to the next BDS MQ fresh "
                               "candidate 05-11-2024; no rank printed",
         "py_2026_STRAY_ADDL": "one Government Quota allotment released by court order 29-10-2026; no college / rank printed",
         "py_2026_R2_ADDL": "5 seats withheld in Rounds 1-2 (W.A. 2674/2026) released 05-10-2026: AIR, category, college and "
                            "course printed, quota not: not grouped"}


def college(name):
    k = re.sub(r"[^A-Z]", "", name.upper())
    return next(((f"PY:{cid}", course) for w, cid, course in ALIAS if w in k), (None, None))


def quota_of(sec):
    q, middle, course = sec
    if q == "GOVERNMENT QUOTA":
        return "GQ" if middle.startswith("U.T.") else None
    if q.startswith("NRI"):
        return "NRI"
    if "[SS]" in course:
        return "MQ-SS"
    return {"CHRISTIAN MINORITY": "MQ-CM", "TELUGU MINORITY": "MQ-TM"}.get(middle.split(" - ")[0], "MQ")


def course_of(c):
    k = re.sub(r"[^A-Z]", "", c.upper())
    return "MBBS" if k.startswith("MBBS") else "BDS" if k.startswith("BDS") else None


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"py-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, used, lists, groups, colleges = [], [], {}, {}, {}
    for _id, year, rnd, _, title in py.LISTS:
        s = summary.get(_id)
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            problems.append(f"{_id}: {s['checks']}")
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        mine = [r for r in rows if r["section"] and course_of(r["section"][2])]
        used.append({"doc": _id, "year": year, "round": rnd, "rows": len(rows), "mbbs_bds": len(mine),
                     "status": dict(collections.Counter(r["status"] for r in mine)),
                     **({"use": "superseded by the revised list"} if rnd.endswith("-FIRST") else {}),
                     **({"use": "not grouped: " + NOTES[_id]} if _id in NOTES else {})})
        if rnd.endswith("-FIRST") or _id in NOTES:
            continue
        L = lists.setdefault((year, rnd), {"docs": [], "rows": []})
        L["docs"].append(_id)
        L["rows"] += [dict(r, doc=_id) for r in mine]
    for (year, rnd), L in lists.items():
        airs = collections.Counter(r["air"] for r in L["rows"])
        if any(v > 1 for v in airs.values()):
            problems.append(f"{year} {rnd}: {sum(1 for v in airs.values() if v > 1)} AIRs listed twice")
        for r in L["rows"]:
            q, middle, printed_course = r["section"]
            cid, course = college(middle)
            quota = quota_of(r["section"])
            cat = re.sub(r"\s", "", r["acat"])
            if not (cid and quota and CAT.match(cat) and r["air"]):
                problems.append(f"{r['doc']} sl {r['sno']} p{r['page']}: college {middle!r} / quota / category {r['acat']!r} / AIR")
                continue
            if course_of(printed_course) != course:
                problems.append(f"{r['doc']} sl {r['sno']}: printed course {printed_course!r} not the college's {course}")
                continue
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][re.sub(r"^(U\.T\.|CHRISTIAN MINORITY|TELUGU MINORITY) - ", "", middle)] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, quota, cat), {"rows": []})
            g["rows"].append(r)
    write(d, now, build, problems, groups, colleges, used, lists)


def write(d, now, build, problems, groups, colleges, used, lists):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "listed seat holders (allotted, upgraded, transferred or retained)",
                     "main": rnd in MAIN, "college": cid, "course": course, "quota": q, "cat": cat, "rank_kind": "AIR",
                     "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "status": dict(collections.Counter(r["status"] for r in rs)), "review": "category meanings per the prospectus",
                     "src": {"doc": rs[-1]["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"],
                             "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] for y in years}
    gaps = [f"{y} {r}" for y in years for r in MAIN if (y, r) not in lists]
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": "none published by the authority",
              "not_held": {f"{y} {r}": t for (y, r), t in NOT_HELD.items()}, "notices": NOTES,
              "rank_basis": "NEET AIR as printed", "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))


if __name__ == "__main__":
    main()
