"""Phase 1.2 pocket 12 (second half): Telangana 2024-2026 opening and closing ranks per college, course, quota, seat category, phase.

Reads data/tg/ (tg.py: two reads of every KNRUHS MBBS/BDS college-wise allotment list).
- Seat category: "Adm Details" without its phase suffix ("BCB-GEN-MRC-P2" -> "BCB-GEN-MRC"); the suffix says the phase the
  seat came in. A list holding seats from an earlier phase (a "-P1" seat in the Second phase list) lists every seat held
  after its phase ("holding": its closing rank is the last rank holding that seat then); otherwise "new".
- Quota: CQ (Competent Authority) or MQ (Management: "CTB-..." B category, "NRI-..." C category), the list's own.
- Ranks: KNRUHS's own merit ranks as printed (the rank basis per quota is marked for review against the prospectus).
- MBBS and BDS lists of one phase are separate documents; "MBBS-BDS" lists give each row's course from its section.
Checks (a build is "ok" only when all pass): both reads agree on every list; every row has a college, a course, a rank and
a seat category; no rank twice within one college, course and list. Nothing earlier is deleted: each run is a new build.

Run: python3 tg_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402

DATA = Path(__file__).parent / "data" / "tg"
AUTH = "Telangana"
MAIN = ("P1", "P2", "P3")
ORDER = ("P1", "P2", "P3", "STRAY", "ASTRAY", "SSTRAY", "ASSTRAY")


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"tg-{now:%Y%m%d-%H%M%S}"
    summary = json.loads((DATA / "summary.json").read_text())
    problems, groups, colleges, used = [], {}, {}, []
    for s in sorted(summary, key=lambda s: (s["year"], ORDER.index(s["phase"]), s["quota"], s["course"])):
        if not s["reads_agree"]:
            problems.append(f"{s['doc']}: the two reads differ")
            continue
        rows = [json.loads(x) for x in gzip.open(DATA / f"{s['doc']}.jsonl.gz", "rt")]
        for r in rows:  # a BDS-only (or MBBS-only) list may print no CRS line: its course is the list's
            if not r["course"] and s["course"] in ("MBBS", "BDS"):
                r["course"] = s["course"]
        bad = [r for r in rows if not (r["college"] and r["course"] and (r["rank"] or "").isdigit() and re.search(r"-P\d$", r["adm"]))]
        if bad:
            problems.append(f"{s['doc']}: {len(bad)} rows without a college, course, rank or seat category")
        twice = [k for k, n in collections.Counter((r["college"], r["course"], r["rank"]) for r in rows).items() if n > 1]
        if twice:
            problems.append(f"{s['doc']}: {len(twice)} ranks twice in one college and course")
        phases = {r["adm"].rsplit("-", 1)[-1] for r in rows if r not in bad}
        kind = "holding" if len(phases) > 1 or (s["phase"] != "P1" and "P1" in phases) else "new"
        used.append({"doc": s["doc"], "rows": len(rows), "kind": kind, "phases": sorted(phases)})
        for r in rows:
            if r in bad:
                continue
            course = "MBBS" if r["course"].startswith("MBBS") else "BDS" if r["course"].startswith("BDS") else r["course"]
            cid = f"TG:{r['college']}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set()})
            c["names"][r["college_name"]] += 1
            c["courses"].add(course)
            cat = r["adm"].rsplit("-", 1)[0]
            g = groups.setdefault((s["year"], s["phase"], cid, course, s["quota"], cat), {"rows": [], "doc": s["doc"], "kind": kind})
            g["rows"].append(r)
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: int(r["rank"]))
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": g["kind"], "main": rnd in MAIN, "college": cid, "course": course, "quota": q,
                     "cat": cat, "rank_kind": "KNRUHS merit rank", "open": int(rs[0]["rank"]), "close": int(rs[-1]["rank"]),
                     "held": len(rs), "src": {"doc": g["doc"], "rank_of_close": rs[-1]["rank"], "page_of_close": rs[-1].get("page")}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "code": cid[3:],
                                                         "name": c["names"].most_common(1)[0][0], "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({s["year"] for s in summary})
    have = {(s["year"], s["phase"], s["quota"]) for s in summary}
    # each year's main phases, both quotas: a missing one is listed (never filled in)
    gaps = [f"{y} {p} {q}" for y in years for p in MAIN for q in ("CQ", "MQ") if (y, p, q) not in have]
    checks = {"lists_used": used, "cutoffs": len(docs), "colleges": len(colleges), "rows": sum(u["rows"] for u in used),
              "rank_basis": "KNRUHS merit ranks as printed; per-quota basis for review (prospectus)"}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k != "lists_used"}))
    for u in used:
        print(" ", u["doc"], u["rows"], u["kind"], u["phases"])


if __name__ == "__main__":
    main()
