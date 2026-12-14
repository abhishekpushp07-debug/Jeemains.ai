"""Phase 1.2 pocket 19 (second half): Madhya Pradesh 2024-2026 opening and closing NEET AIR per college, course, domicile,
allotted category/class, round - with DME's own opening / closing table of every round as the third look.

Reads data/mp/ (mp.py: two reads of every allotment list and of every opening / closing table).
- A round's list holds that round's allotments as DME prints them (status where printed: FRESH ALLOTTED, UPGRADED ...).
  Opening / closing count every row listed, exactly as DME's own table of that round does.
- College = DME's institute code (from the opening / closing tables, name -> code; the name as printed is kept).
- Quota: DME splits every table by the candidate's MP domicile (YES / NO: non-domicile candidates on private colleges'
  open seats): "MP-DOMICILE" / "NON-DOMICILE". Category = the allotted category/class as printed (UR/X/OP: category /
  sub-category X none, GS, PH, SN, FF ... / class OP open, F female), its sub-category words per the Admission Rules,
  marked for review until read from them.
- 2025 First Round: the revised list (V002) is used; V001 (allotments cancelled by DME's notice) is read and kept.
- Stray vacancy rounds 2024-2026: DME published eligibility and vacancy lists only, no allotment list: noted per year.
Checks (a build is "ok" only when all pass): both reads agree on every list and table; serials 1..n; no AIR twice in a
list; every row an AIR, college, course, category; every college name has a DME code; the third look: for every group
of every round, the list's opening, closing and count equal DME's table, and no group is only on one side.
Nothing earlier is deleted: each run is a new build.

Run: python3 mp_cut.py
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
import mp  # noqa: E402

DATA = mp.OUT
AUTH = "Madhya Pradesh"
MAIN = ("R1", "R2", "MOPUP")
ORDER = ("R1", "R2", "MOPUP", "COURT")
REVIEW = "allotted category/class sub-category codes (X, GS, PH, SN, FF ...) per the MP Admission Rules: for review"


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def quota(dom):
    return {"YES": "MP-DOMICILE", "NO": "NON-DOMICILE", "Y": "MP-DOMICILE", "N": "NON-DOMICILE"}.get(dom.upper())  # 2024 / 2025 tables: Y / N


def rows_of(_id):
    return [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"mp-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, used = [], []
    lists, tables = {}, {}
    for _id, year, rnd, kind, name in mp.LISTS:
        s = summary.get(_id)
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            problems.append(f"{_id}: {s['checks']}")
        rows = rows_of(_id)
        used.append({"doc": _id, "year": year, "round": rnd, "kind": kind, "rows": len(rows),
                     **({"status": dict(collections.Counter(r.get("status") or "(not printed)" for r in rows))} if kind == "list" else {}),
                     **({"use": "superseded by the revised list"} if rnd.endswith("-FIRST") else {})})
        (lists if kind == "list" else tables)[(year, rnd)] = (_id, rows)
    code = {}
    for (year, rnd), (_id, rows) in tables.items():
        for r in rows:
            c = code.setdefault(key(r["inst"]), r["code"])
            if c != r["code"]:
                problems.append(f"{_id}: {r['inst']} under codes {c} and {r['code']}")
    groups, colleges = {}, {}
    for (year, rnd), (_id, rows) in lists.items():
        if rnd.endswith("-FIRST"):
            continue
        for r in rows:
            if r.get("status") == "NOT ALLOTTED" or r["inst"].upper() == "NOT ALLOTTED":
                continue  # a candidate listed with no seat (Round 1 lists every candidate; later rounds print the status)
            q = "MP-DOMICILE" if "/SN/" in r["acat"] else quota(r["dom"])  # SN seats: DME's tables count every holder
            # under domicile YES (a few holders print "NO": eligible without domicile); the candidate's own is kept
            c = code.get(key(r["inst"]))
            if not (q and c and r["air"] and r["acat"] and r["course"] in ("MBBS", "BDS")):
                problems.append(f"{_id} sl {r['sno']}: domicile {r['dom']!r} / code for {r['inst']!r} / AIR / category / course missing")
                continue
            cid = f"MP:{c}"
            col = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set(), "type": collections.Counter()})
            col["names"][r["inst"]] += 1
            col["courses"].add(r["course"])
            col["years"].add(year)
            col["type"][r["itype"].upper()] += 1
            g = groups.setdefault((year, rnd, cid, r["course"], q, r["acat"]), {"rows": [], "doc": _id, "dom": collections.Counter()})
            g["rows"].append(r)
            g["dom"][r["dom"]] += 1
    # DME's opening / closing tables count a round's holders one of two ways (read from the tables themselves): "split"
    # (2025 MOP UP): every holder, a group printed twice where its holders differ in "need to report" (YES: fresh or
    # upgraded seats; NO: seats kept from the round before); "new" (2024 R2, 2026 R2 / MOP UP: the 2026 tables print
    # NEED_TO_REPORT_STATUS = YES): the round's new seats only, groups of kept seats alone not printed. Round 1 lists all
    # holders (no status). Each table is held to the one way that fits it best; every group must fit that way.
    def stats(rs):
        airs = sorted(r["air"] for r in rs)
        return (airs[0], airs[-1], len(airs))
    third = {"same": 0, "ways": {}, "differ": [], "only_table": [], "only_list": []}
    for (year, rnd), (_id, rows) in tables.items():
        if rnd.endswith("-FIRST"):
            continue
        printed = collections.defaultdict(list)
        for t in rows:
            printed[(year, rnd, f"MP:{t['code']}", t["course"], quota(t["dom"]), t["acat"])].append((t["open"], t["close"], t["n"]))
        mine = {k: g for k, g in groups.items() if k[:2] == (year, rnd)}
        tried = {}
        for way in ("split", "new"):
            bad, only_t, only_l, same = [], [], [], 0
            for k, g in mine.items():
                parts = {x: [r for r in g["rows"] if r["report"] == x] for x in {r["report"] for r in g["rows"]}}
                if way == "split" or "" in parts:
                    want = sorted(stats(v) for v in parts.values())
                else:
                    want = [stats(parts["YES"])] if "YES" in parts else []
                ts = sorted(printed.get(k, []))
                if not want and not ts:
                    continue  # kept seats only: not printed by a "new" table
                if not ts:
                    only_l.append(list(k))
                elif ts == want:
                    same += 1
                else:
                    bad.append([list(k), [stats(g["rows"])] + [stats(v) for v in parts.values()], ts])
            only_t = [list(k) for k in printed if k not in mine]
            tried[way] = (len(bad) + len(only_t) + len(only_l), same, bad, only_t, only_l)
        way = min(tried, key=lambda w: tried[w][0])
        n, same, bad, only_t, only_l = tried[way]
        third["ways"][f"{year} {rnd}"] = way
        third["same"] += same
        third["differ"] += bad
        third["only_table"] += only_t
        third["only_list"] += only_l
    for k in ("differ", "only_table", "only_list"):
        if third[k]:
            problems.append(f"third look: {len(third[k])} groups {k.replace('_', ' ')}: {third[k][:2]}")
    if "dry" in sys.argv:  # checks only, nothing written
        print(problems[:6], {k: (v if isinstance(v, (int, dict)) else len(v)) for k, v in third.items()})
        for k in ("differ", "only_table", "only_list"):
            print(k, third[k][:6])
        return
    write(d, now, build, problems, groups, colleges, used, lists, third)


def write(d, now, build, problems, groups, colleges, used, lists, third):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "allotments", "main": rnd in MAIN, "college": cid, "course": course,
                     "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "review": REVIEW, "status": dict(collections.Counter(r.get("status") or "(not printed)" for r in rs)),
                     **({"candidate_domicile": dict(g["dom"])} if len(g["dom"]) > 1 or q != quota(next(iter(g["dom"]))) else {}),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"],
                             "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "type": c["type"].most_common(1)[0][0],
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] for y in years}
    gaps = [f"{y} {r}" for y in years for r in MAIN if (y, r) not in lists]
    stamp = now.isoformat(timespec="seconds")
    for y in years:
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:STRAY", {
            "state": AUTH, "year": y, "round": "STRAY", "kind": "round-not-published",
            "title": f"Madhya Pradesh {y}: stray vacancy round allotments not published",
            "text": "DME's UG counselling boards carry the stray vacancy round's eligible-candidate and vacancy lists but no "
                    "allotment list; Witcircle shows Round 1, Round 2 and MOP UP (and 2025's Special Court Round) only.",
            "source": {"name": "DME MP UG counselling boards", "url": "https://dme.mponline.gov.in/Portal/Services/DMEMP/DMEUG/Profile/Instructions.aspx?tab=tab6"}}, stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(g["rows"]) for g in groups.values()),
              "third_look": {"same": third["same"], "ways": third["ways"], "differ": len(third["differ"]),
                             "only_table": len(third["only_table"]),
                             "only_list": len(third["only_list"]), "examples": third["differ"][:5]},
              "rank_basis": "NEET AIR as printed", "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": stamp, "years": years, "gaps": gaps,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:6], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows", "third_look")})[:1500])


if __name__ == "__main__":
    main()
