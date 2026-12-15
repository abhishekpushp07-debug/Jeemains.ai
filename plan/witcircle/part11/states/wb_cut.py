"""Phase 1.2 pocket 11 (second half): West Bengal 2024-2026 opening and closing AIR per college, course, quota, category, round.

Reads data/wb/ (wb.py: two reads of every WBMCC MBBS/BDS allotment result).
- One list per year and round. A list titled "... DATED 30-12-2025" is a further allotment of that round (no AIR shared with
  the first), kept as its own round named by the date: "SSV-3012", "R5-BDS-0901". A list titled "REVISED ..." replaces
  that round's first list (same seats, corrected): the revised one is used, the first is kept and listed as replaced.
- A list with "Retained" rows holds every seat after its round ("holding": its closing AIR is the last AIR holding that
  seat then); extended / special stray and later dental lists hold only that round's allotments ("new").
- Quota (State Quota, Private Management Quota, NRI Quota) and allotted category (UR, SC, OBC-A (Non-Creamy Layer), ...
  "PwD" kept) are the seat's; the candidate's own category is kept on the rows, not used for grouping.
Checks (a build is "ok" only when all pass): both reads agree on every list used; no AIR twice in a list; every row has
its institute, course, quota, category and a seat-holding status. Nothing earlier is deleted: each run is a new build.

Run: python3 wb_cut.py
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

DATA = Path(__file__).parent / "data" / "wb"
AUTH = "West Bengal"
MAIN = ("R1", "R2", "R3")
HOLDS = ("Retained", "Fresh Allotment", "Upgraded", "Not Upgraded")  # "Not Upgraded": asked to move up, kept the seat held


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"wb-{now:%Y%m%d-%H%M%S}"
    summary = json.loads((DATA / "summary.json").read_text())
    pick, replaced = {}, []
    for s in sorted(summary, key=lambda s: s["title"].upper().startswith("REVISED")):
        revised = s["title"].upper().startswith("REVISED")
        m = None if revised else re.search(r"DATED (\d\d)-(\d\d)-\d{4}", s["title"])
        rnd = s["round"] + (f"-{m.group(1)}{m.group(2)}" if m else "")
        if (s["year"], rnd) in pick and not revised:  # never silently drop one of two lists
            raise SystemExit(f"{s['doc']}: a second list for {s['year']} {rnd}")
        if revised:
            if (s["year"], rnd) not in pick or (s["year"], rnd) in {(r["year"], r["round"]) for r in replaced}:
                raise SystemExit(f"{s['doc']}: a revised list with no first list (or a second revision) for {s['year']} {rnd}")
            replaced.append({"year": s["year"], "round": rnd, "doc": pick[(s["year"], rnd)]["doc"], "by": s["doc"]})
        pick[(s["year"], rnd)] = s
    problems, groups, colleges, used = [], {}, {}, []
    for (year, rnd), s in sorted(pick.items()):
        if not s["reads_agree"]:
            problems.append(f"{s['doc']}: the two reads differ")
            continue
        rows = [json.loads(x) for x in gzip.open(DATA / f"{s['doc']}.jsonl.gz", "rt")]
        twice = [k for k, n in collections.Counter(r["rank"] for r in rows).items() if n > 1]
        if twice:
            problems.append(f"{s['doc']}: {len(twice)} AIRs listed twice")
        bad = [r for r in rows if not (r["inst"] and r["course"] in ("MBBS", "BDS") and r["quota"] and r["acat"]
                                       and r["rank"].isdigit() and r["status"] in HOLDS)]
        if bad:
            problems.append(f"{s['doc']}: {len(bad)} rows without an institute, course, quota, category or seat status")
        kind = "holding" if any(r["status"] == "Retained" for r in rows) else "new"
        used.append({"doc": s["doc"], "rows": len(rows), "kind": kind,
                     "status": dict(collections.Counter(r["status"] for r in rows))})
        for r in rows:
            if r in bad:
                continue
            cid = f"WB:{slug(r['inst'])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(r["course"])
            g = groups.setdefault((year, rnd, cid, r["course"], r["quota"], r["acat"]), {"rows": [], "doc": s["doc"], "kind": kind})
            g["rows"].append(r)
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: int(r["rank"]))
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": g["kind"], "main": rnd in MAIN, "college": cid, "course": course, "quota": q,
                     "cat": cat, "rank_kind": "AIR", "open": int(rs[0]["rank"]), "close": int(rs[-1]["rank"]), "held": len(rs),
                     "src": {"doc": g["doc"], "rank_of_close": rs[-1]["rank"], "page_of_close": rs[-1].get("page")}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "courses": sorted(c["courses"]), "seen_at": now.isoformat(timespec="seconds")}},
                                 upsert=True)
    years = sorted({k[0] for k in pick})
    rounds = {str(y): sorted(r for (yy, r) in pick if yy == y) for y in years}
    # rounds WBMCC ran (its schedules) whose results are not on its site or in the web archive: listed, never filled in
    gaps = [f"{y} {r}" for y in years for r in ("R1", "R2", "R3", "STRAY") if r not in rounds[str(y)]]
    checks = {"lists_used": used, "replaced": replaced, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(u["rows"] for u in used)}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k != "lists_used"}))
    for u in used:
        print(" ", u["doc"], u["rows"], u["kind"], u["status"])


if __name__ == "__main__":
    main()
