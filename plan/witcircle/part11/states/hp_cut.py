"""Phase 1.2 pocket 21 (second half): Himachal Pradesh 2024-2026 opening and closing NEET AIR per college, course, quota,
allotted category, round.

Reads data/hp/ (hp.py: two reads of every seat allocation list; AIR printed or from the University's merit lists).
- A round's list holds that round's allocations (Round 2+: new seats and upgrades only, not seats kept).
- College: the printed name (it changes a little between lists: "Himachal Dental College, Sunder Nagar" / "... Sunder
  Nagar"), one id per college by its distinctive words (ALIAS). Course: printed in some lists (Degree / the stray lists'
  "college - course - -(quota)"); otherwise the college's (the dental colleges teach BDS only, the others MBBS only):
  where printed, it must agree.
- Quota: HP Quota "HP", Management Quota "MQ", NRI Quota "NRI". Category: the allotted category as printed, in short
  (General GEN, SC, ST, OBC, EWS, Physically Handicapped PH, Backward Area BA, Single Girl Child SGC, Widows / Wards of
  Ex-Servicemen WESM, Wards / Wives of Defence Personnel WDP, Children of J&K Migrants JKM, Children of Tibetan Refugees
  TIB, Ward of Freedom Fighters FF, IRDP/BPL, NRI, NRI Sponsored NRI-SP).
- 2025 BDS 4th Stray: one allocation on a scanned list; its text layer cuts the quota word to "Quota", the picture
  prints "HP Quota" (hp.py: read B is the picture, by eye). Filled in; the earlier "not filled in" note is updated
  (its old text kept in the note's history).
Checks (a build is "ok" only when all pass): both reads agree on every list; every row an AIR, college, quota and a
known category; printed course = the college's. No official cut-off table is published (no third look).
Nothing earlier is deleted: each run is a new build.

Run: python3 hp_cut.py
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
import hp  # noqa: E402

DATA = hp.OUT
AUTH = "Himachal Pradesh"
MAIN = ("R1", "R2", "R3")
ALIAS = [("BHOJIA", "BHOJIA-DENTAL-NALAGARH", "BDS"), ("RADHAKRISHANAN", "RKGMC-HAMIRPUR", "MBBS"),
         ("RAJENDRAPRASAD", "RPGMC-TANDA", "MBBS"), ("YASHWANTPARMAR", "YSPGMC-NAHAN", "MBBS"),
         ("HPGOVERNMENTDENTAL", "HPGDC-SHIMLA", "BDS"), ("HIMACHALDENTALCOLLEGE", "HDC-SUNDER-NAGAR", "BDS"),
         ("HIMACHALINSTITUTEOFDENTAL", "HIDS-PAONTA-SAHIB", "BDS"), ("INDIRAGANDHI", "IGMC-SHIMLA", "MBBS"),
         ("MAHARISHIMARKANDESHWAR", "MMMC-SOLAN", "MBBS"), ("JAWAHARLALNEHRU", "PJLNGMC-CHAMBA", "MBBS"),
         ("LALBAHADURSHASTRI", "SLBSGMC-NERCHOWK", "MBBS")]
QUOTA = {"HPQUOTA": "HP", "MANAGEMENTQUOTA": "MQ", "NRIQUOTA": "NRI"}
CAT = {"GENERAL": "GEN", "SC": "SC", "ST": "ST", "OBC": "OBC", "EWS": "EWS", "ECONOMICALYWEAKERSECTIONS": "EWS",
       "ECONOMICALLYWEAKERSECTIONS": "EWS", "PHYSICALLYHANDICAPPED": "PH", "BACKWARDAREA": "BA", "SINGLEGIRLCHILD": "SGC",
       "WIDOWS/WARDSOFEXSERVICEMEN": "WESM", "WARDS/WIVESOFDEFENCEPERSONNEL": "WDP", "CHILDRENOFJANDKMIGRANTS": "JKM",
       "CHILDRENOFTIBETANREFUGEES": "TIB", "WARDOFFREEDOMFIGHTERS": "FF", "IRDP/BPL": "IRDP", "NRI": "NRI",
       "NRISPONSERED": "NRI-SP", "NRISPONSORED": "NRI-SP"}
COURSE = {"MBBS": "MBBS", "MBBS.": "MBBS", "BACHELOROFDENTALSURGERY": "BDS", "BDS": "BDS"}
MISSING = {}
FILLED = {(2025, "STRAY4"): "BDS 4th Stray Vacancy Round 2025 (allocation of 26 Dec 2025): one allocation on a scanned list; "
                            "the text layer cuts the admission type to 'Quota', the page picture prints 'HP Quota': filled in"}


def college(name):
    k = re.sub(r"[^A-Z]", "", name.upper())
    return next(((f"HP:{cid}", course) for w, cid, course in ALIAS if w in k), (None, None))


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"hp-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, used, lists, groups, colleges = [], [], {}, {}, {}
    for _id, year, rnd, name in hp.LISTS:
        s = summary.get(_id)
        if (year, rnd) in MISSING:
            used.append({"doc": _id, "year": year, "round": rnd, "use": "not filled in: " + MISSING[(year, rnd)]})
            continue
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            problems.append(f"{_id}: {s['checks']}")
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        used.append({"doc": _id, "year": year, "round": rnd, "rows": len(rows), "candidates_on_two_seats": s.get("candidates_on_two_seats"),
                     "air_from": dict(collections.Counter(r.get("air_from") for r in rows)),
                     **({"use": "superseded by the revised list"} if rnd.endswith("-FIRST") else {})})
        if not rnd.endswith("-FIRST"):
            lists[(year, rnd)] = {"doc": _id, "rows": rows}
    for (year, rnd), L in lists.items():
        for r in L["rows"]:
            parts = [p.strip() for p in r["seat"].split(" - ")] if r["seat"] else []
            inst = r["inst"] or (parts[0] if parts else "")
            printed_course = r["course"] or (parts[1] if len(parts) > 1 else "")
            seat_quota = re.search(r"\(([^)]*)\)\s*$", r["seat"])
            quota = r["quota"] or (seat_quota.group(1) if seat_quota else "")
            cid, course = college(inst)
            q = QUOTA.get(re.sub(r"\s", "", quota).upper())
            cat = CAT.get(re.sub(r"\s", "", r["acat"]).upper())
            pc = COURSE.get(re.sub(r"\s", "", printed_course).upper()) if printed_course else course
            if not (cid and q and cat and r["air"]):
                problems.append(f"{L['doc']} sl {r['sno']} p{r['page']}: college {inst!r} / quota {quota!r} / category {r['acat']!r} / AIR")
                continue
            if pc != course:
                problems.append(f"{L['doc']} sl {r['sno']}: printed course {printed_course!r} not the college's {course}")
                continue
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][re.sub(r"\s+", " ", inst).strip(" .")] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, q, cat), {"rows": [], "doc": L["doc"], "printed": collections.Counter()})
            g["rows"].append(r)
            g["printed"][r["acat"]] += 1
    write(d, now, build, problems, groups, colleges, used, lists)


def write(d, now, build, problems, groups, colleges, used, lists):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "allotments", "main": rnd in MAIN, "college": cid, "course": course, "quota": q,
                     "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "printed": dict(g["printed"]), "air_from": dict(collections.Counter(r.get("air_from") for r in rs)),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"], "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): sorted(r for (yy, r) in lists if yy == y) for y in years}
    gaps = [f"{y} {r}" for y in years for r in MAIN if (y, r) not in lists] + [f"{y} {r}" for (y, r) in MISSING]
    stamp = now.isoformat(timespec="seconds")
    for (y, r), t in MISSING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing", "title": f"Himachal Pradesh {y}: {r} list not filled in",
            "text": t, "source": {"name": "AMRU: BDS 4th Stray round allocation", "url": hp.B + "2025/12/BDS-4th-Stray-round-allocation.pdf"}},
            stamp)
    for (y, r), t in FILLED.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-filled", "title": f"Himachal Pradesh {y}: {r} list filled in",
            "text": t, "source": {"name": "AMRU: BDS 4th Stray round allocation", "url": hp.B + "2025/12/BDS-4th-Stray-round-allocation.pdf"}},
            stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": "none published by the authority",
              "missing": {f"{y} {r}": t for (y, r), t in MISSING.items()},
              "rank_basis": "NEET AIR: printed, or from AMRU's merit lists by application no.",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": stamp, "years": years, "gaps": gaps,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))


if __name__ == "__main__":
    main()
