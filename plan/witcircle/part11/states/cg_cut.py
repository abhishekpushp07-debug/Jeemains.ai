"""Phase 1.2 pocket 17 (second half): Chhattisgarh 2024-2026 opening and closing NEET AIR per college, course, quota,
allotted category, round.

Reads data/cg/ (cg.py: two reads of every allotment list).
- A round's list holds that round's allotments; Round 2+ lists also print seats kept from earlier rounds ("Round 1
  admission retained", "Upgraded", "Fresh Allotment" in the remark). Opening / closing count every row listed
  (participants, as for Bihar and Haryana); the remark counts are kept on every group.
- 2024 Stray Vacancy Round 2 was allotted in two lists (Group 1 already registered, Group 2 newly registered): one round.
- 2025 Stray: the revised list is used; the first one is read and kept, superseded.
- Rank = NEET AIR as printed; the CG state rank is kept beside it (rank of the round's merit list).
- Quota as printed (GQ = Government quota, Mgmt = Management, NRI, Minority, ...). Category = the allotted category as
  printed ("UR-NC", "OBC-F", "ST-PH", ...; "UR-Female" written "UR-F"), its suffix meanings per the Information
  Bulletin, marked for review until read from it.
- 2026 Round 9 (Special Stray 5): merit list out 12 Dec 2026, allotment not yet: pending, never filled in.
Checks (a build is "ok" only when all pass): both reads agree on every list; serials 1..n; every row an AIR, college,
course, quota and category; no AIR twice in a round. No official cut-off table found to look at a third time (noted).
Nothing earlier is deleted: each run is a new build.

Run: python3 cg_cut.py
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
from rules import put  # noqa: E402
import cg  # noqa: E402

DATA = cg.OUT
AUTH = "Chhattisgarh"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "STRAY2", "SSTRAY", "SSTRAY2", "SSTRAY3", "SSTRAY4", "SSTRAY5")
PENDING = {}  # 2026 Round 9 (Special Stray Round-5): allotment list notice 2400 of 14 Dec 2026, read
# 2026 numbers its rounds 1-9: Round 4 Stray, Rounds 5-9 Special Stray 1-5 (notices 2260, 2312, 2335, 2371, 2387, 2400): no
# second Stray round
NOT_HELD = {(2024, "R3"), (2024, "SSTRAY4"), (2024, "SSTRAY5"), (2025, "SSTRAY3"), (2025, "SSTRAY4"), (2025, "SSTRAY5"),
            (2026, "STRAY2")}
REVIEW = ("category suffix (NC / F / PH / FF / EX) and SST (Special ST, applied category SP) per the Information Bulletin: "
          "for review")


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def cat_of(acat):
    """"SpecialST-NC" (2024 / 2025) and "SST-NC" (2026), applied category "SP": the Special ST seats, one category SST."""
    c = acat.upper().replace("FEMALE", "F").replace("SPECIALST", "SST")
    return c if re.fullmatch(r"(UR|OBC|SC|ST|SST|EWS)(-[A-Z]+)*", c) else None


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"cg-{now:%Y%m%d-%H%M%S}"
    problems, groups, colleges, used, lists = collect()
    write(d, now, build, problems, groups, colleges, used, lists)


def collect():
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, groups, colleges, used, lists = [], {}, {}, [], {}
    for _id, year, rnd, n in cg.LISTS:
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
        used.append({"doc": _id, "year": year, "round": rnd, "rows": len(rows),
                     "remark": dict(collections.Counter(r["remark"] or "(not printed)" for r in rows)),
                     **({"use": "superseded by the revised list"} if rnd.endswith("-FIRST") else {})})
        if rnd.endswith("-FIRST"):
            continue
        L = lists.setdefault((year, rnd), {"docs": [], "rows": [], "retained": 0})
        L["docs"].append(_id)
        L["retained"] += sum(1 for r in rows if cg.RETAINED.match(r["inst"]))
        rows = [r for r in rows if not cg.RETAINED.match(r["inst"])]  # kept an earlier seat; the list does not print which
        L["rows"] += [dict(r, doc=_id) for r in rows if r["course"] in cg.COURSES]
        other = [r for r in rows if r["course"] not in cg.COURSES]
        if other:
            problems.append(f"{_id}: {len(other)} rows of another course {sorted({r['course'] for r in other})[:3]}")
    names = collections.defaultdict(list)
    for L in lists.values():
        for r in L["rows"]:
            names[key(r["inst"])].append(r["inst"])
    shown = {k: max(set(v), key=len) for k, v in names.items()}
    for (year, rnd), L in lists.items():
        airs = [r["air"] for r in L["rows"]]
        if len(set(airs)) != len(airs):
            problems.append(f"{year} {rnd}: an AIR listed twice")
        for r in L["rows"]:
            cat = cat_of(r["acat"])
            if not (cat and r["air"] and r["inst"] and r["quota"]):
                problems.append(f"{r['doc']} sl {r['sno']}: AIR / college / quota / category {r['acat']!r} missing or not known")
                continue
            cid = f"CG:{slug(shown[key(r['inst'])])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(r["course"])
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, r["course"], r["quota"].upper(), cat), {"rows": []})
            g["rows"].append(r)
    return problems, groups, colleges, used, lists


def write(d, now, build, problems, groups, colleges, used, lists):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": "participants", "main": rnd in MAIN, "college": cid,
                     "course": course, "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"],
                     "held": len(rs), "review": REVIEW,
                     "remarks": dict(collections.Counter(r["remark"] or "(not printed)" for r in rs)),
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
    gaps = [f"{y} {r}" for y in years for r in ORDER if (y, r) not in lists and (y, r) not in NOT_HELD and (y, r) not in PENDING
            and not (y == 2025 and r == "SSTRAY5")]
    gaps += [f"{y} {r}" for (y, r) in PENDING]
    for (y, r), t in PENDING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing", "title": f"Chhattisgarh {y}: {r} allotment not out yet",
            "text": t, "source": {"name": "CGDME notices", "url": "https://cgdme.in/"}}, now.isoformat(timespec="seconds"))
    for (y, r), L in lists.items():  # a round noted "not out yet" earlier and read now: the note says so (its old text kept)
        nid = f"STATE:{AUTH}:{y}:{r}"
        if (d.wc_college_notes.find_one({"_id": nid}) or {}).get("kind") == "round-missing":
            put(d.wc_college_notes, nid, {"state": AUTH, "year": y, "round": r, "kind": "round-source",
                                          "title": f"Chhattisgarh {y}: {r} allotment list read",
                                          "text": f"Read from CGDME's list ({', '.join(L.get('docs', [])) or 'cgdme.in notice'}).",
                                          "source": {"name": "CGDME notices", "url": "https://cgdme.in/"}}, now.isoformat(timespec="seconds"))
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()),
              "retained_unprinted": {f"{y} {r}": L["retained"] for (y, r), L in lists.items() if L["retained"]},
              "third_look": "none found",
              "pending": {f"{y} {r}": t for (y, r), t in PENDING.items()}, "rank_basis": "NEET AIR as printed",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))


if __name__ == "__main__":
    main()
