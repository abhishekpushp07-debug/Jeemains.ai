"""Phase 1.2 pocket 22 (second half): Odisha 2025-2026 opening and closing AIR per college, course, quota, category, round.

Reads data/od/ (od.py: two reads of every OJEE MBBS/BDS allotment list).
- The seat a row holds after its round: the last round block printed with an institute (2026 round 2: round 1's seat when
  the candidate froze or retained it; final round 3: round 3's). A row whose last block has no institute holds none.
- Lists that print everyone's seat after the round ("holding": round 1-3) give that round's closing AIR as the last AIR
  holding the seat then; the stray upgradation and physical stray lists hold that round's new seats only ("new": rows
  marked "Fresh Allotment" / "Seat Upgraded"; "Seat Retained" rows there held their seat already).
- A final list replaces its round's provisional one (2026 round 3): the final is used, the provisional kept and listed.
  2025's final round 3 is on neither site: its provisional list is used, marked "R3-PROV".
- Quota: every list here is OJEE's state quota counselling; the printed column ("HS", "-") is kept on the group.
  Allotted category as printed (OPNO, EBNO, SCNO, ... : category + sub-category code, for review against the brochure).
Checks (a build is "ok" only when all pass): both reads agree on every list used; no AIR twice in a list; every seat row has
its AIR, institute, course (MBBS / BDS) and category. Nothing earlier is deleted: each run is a new build.

Run: python3 od_cut.py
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

DATA = Path(__file__).parent / "data" / "od"
AUTH = "Odisha"
MAIN = ("R1", "R2", "R3", "R3-PROV")
NEW = ("STRAY", "SPOT")
NEW_SEAT = ("Fresh Allotment", "Seat Upgraded")
NOT_HELD = re.compile(r"withdr|cancel|not reported|surrender", re.I)


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def held(r):
    """The seat block a row holds after its round, or None."""
    for b in reversed(r["blocks"]):
        if b["inst"] not in ("", "-"):
            return None if NOT_HELD.search(b["status"]) else b
        if NOT_HELD.search(b["status"]):
            return None
    return None


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"od-{now:%Y%m%d-%H%M%S}"
    summary = json.loads((DATA / "summary.json").read_text())
    pick, replaced = {}, []
    for s in sorted(summary, key=lambda s: s["round"].endswith("-PROV"), reverse=True):
        rnd = s["round"].removesuffix("-PROV")
        if (s["year"], rnd) in pick:
            replaced.append({"year": s["year"], "round": rnd, "doc": pick[(s["year"], rnd)]["doc"], "by": s["doc"]})
        pick[(s["year"], rnd)] = s
    problems, groups, colleges, used = [], {}, {}, []
    for (year, rnd), s in sorted(pick.items()):
        if not s["reads_agree"]:
            problems.append(f"{s['doc']}: the two reads differ")
            continue
        rows = [json.loads(x) for x in gzip.open(DATA / f"{s['doc']}.jsonl.gz", "rt")]
        twice = [k for k, n in collections.Counter(r["air"] for r in rows).items() if n > 1]
        if twice:
            problems.append(f"{s['doc']}: {len(twice)} AIRs listed twice")
        kind = "new" if rnd in NEW else "holding"
        seats, none, bad = [], 0, []
        for r in rows:
            b = held(r)
            if b is None or (kind == "new" and b["status"] not in NEW_SEAT):
                none += 1
                continue
            if not (isinstance(r["air"], int) and b["course"] in ("MBBS", "BDS") and b["acat"] not in ("", "-")):
                bad.append(r)
                continue
            seats.append((r, b))
        if bad:
            problems.append(f"{s['doc']}: {len(bad)} seat rows without an AIR, course or category")
        name = s["round"]
        used.append({"doc": s["doc"], "round": name, "rows": len(rows), "seats": len(seats), "no_seat_after": none, "kind": kind,
                     "status": dict(collections.Counter(b["status"] for _, b in seats))})
        for r, b in seats:
            cid = f"OD:{slug(b['inst'])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set()})
            c["names"][b["inst"]] += 1
            c["courses"].add(b["course"])
            g = groups.setdefault((year, name, cid, b["course"], b["acat"]), {"airs": [], "doc": s["doc"], "kind": kind,
                                                                             "printed": collections.Counter()})
            g["airs"].append(r["air"])
            g["printed"][b["quota"] or "-"] += 1
    docs = []
    for (year, rnd, cid, course, cat), g in groups.items():
        a = sorted(g["airs"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|State Quota|{cat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": g["kind"], "main": rnd in MAIN, "college": cid, "course": course,
                     "quota": "State Quota", "quota_printed": dict(g["printed"]), "cat": cat, "rank_kind": "AIR",
                     "open": a[0], "close": a[-1], "held": len(a), "src": {"doc": g["doc"], "rank_of_close": a[-1]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "courses": sorted(c["courses"]), "seen_at": now.isoformat(timespec="seconds")}},
                                 upsert=True)
    years = [2024, 2025, 2026]
    rounds = {str(y): sorted(pick[k]["round"] for k in pick if k[0] == y) for y in years}
    # rounds OJEE ran whose lists are on neither its site nor the web archive: listed, never filled in
    gaps = [f"{y} {r}" for y in years for r in ("R1", "R2", "R3")
            if not any(x.removesuffix("-PROV") == r for x in rounds[str(y)])]
    checks = {"lists_used": used, "replaced": replaced, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(u["rows"] for u in used), "seats": sum(u["seats"] for u in used)}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k != "lists_used"}))
    for u in used:
        print(" ", u)


if __name__ == "__main__":
    main()
