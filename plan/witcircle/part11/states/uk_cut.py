"""Phase 1.2 pocket 20 (second half): Uttarakhand 2024-2026 opening and closing NEET AIR per college, course, quota,
allotted category, round.

Reads data/uk/ (uk.py: two reads of every broadsheet).
- A round's broadsheet holds every candidate of the round; the lines with an allotted college are that round's seat
  holders: new seats, upgrades and (Round 2+) "Previous admitted seat retained." Opening / closing count them all.
- College: the printed name, one id per college by its distinctive words (ALIAS). Course: the broadsheets print none;
  the dental colleges (Seema, Uttaranchal) teach BDS only, the others MBBS only.
- Quota: "STATE QUOTA SEATS" -> UK-STATE; "ALL INDIA OPEN QUOTA SEATS" (private colleges' seats open to all states'
  candidates in this counselling) -> UK-OPEN; NRI seats -> NRI. Category: the allotted category as printed (UR(OPEN),
  UR(WOMEN), OBC(DPW) ...; sub-category words per the Information Bulletin, for review).
- Rank: NEET AIR as printed (the UK state rank of the round is kept on the rows, not used).
- 2024 Special Stray Vacancy Round (manual seat allotment at SGRRIM&HS on 02-12-2024, schedule kept): no allotment list on
  the counselling page or in the archive: noted. 2026 Special Stray Round-2 (MBBS) and BDS Round-6: merit lists out,
  allotments not yet (noted, pending).
Checks (a build is "ok" only when all pass): both reads agree on every list; state ranks rise; AIR rises with them; every
allotted line names quota, category and a known college; quota and category known. No cut-off table is published (no
third look).
Nothing earlier is deleted: each run is a new build.

Run: python3 uk_cut.py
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
import uk  # noqa: E402

DATA = uk.OUT
AUTH = "Uttarakhand"
MAIN = ("R1", "R2", "R3")
ALIAS = [("DOON", "GDMC-DEHRADUN", "MBBS"), ("HALDWANI", "GMC-HALDWANI", "MBBS"), ("HARIDWAR", "GMC-HARIDWAR", "MBBS"),
         ("SRINAGAR", "VCSGGMSRI-SRINAGAR", "MBBS"), ("ALMORA", "SSJGIMSR-ALMORA", "MBBS"), ("PITHORAGARH", "GMC-PITHORAGARH", "MBBS"),
         ("RUDRAPUR", "GMC-RUDRAPUR", "MBBS"), ("HIMALAYAN", "HIMS-JOLLY-GRANT", "MBBS"), ("GURURAMRAI", "SGRRIMHS-DEHRADUN", "MBBS"),
         ("GAUTAMBUDDHA", "GBCM-DEHRADUN", "MBBS"), ("SEEMADENTAL", "SEEMA-DENTAL-RISHIKESH", "BDS"),
         ("UTTARANCHALDENTAL", "UTTARANCHAL-DENTAL-DEHRADUN", "BDS")]
QUOTA = {"STATEQUOTASEATS": "UK-STATE", "ALLINDIAOPENQUOTASEATS": "UK-OPEN", "NRIQUOTASEATS": "NRI", "NRIQUOTA": "NRI",
         "ALLINDIAQUOTASEATS": "UK-OPEN"}  # 2024's words for the same seats: the same five private colleges, from 2025 "OPEN"
CAT = re.compile(r"^(UR|OBC|SC|ST|EWS|NRI)(\(NCL\))?(\([A-Z/ ]+\))?$")  # OBC(NCL)(OPEN): every year prints NCL
MISSING = {(2024, "SSTRAY"): "NEET UG 2024 Special Stray Vacancy Round: manual seat allotment at SGRRIM&HS, Dehradun on "
                             "02-12-2024 (University schedule, UploadDocs/ScheduleSpecialRound.pdf); no allotment list on the "
                             "counselling page or in the Internet Archive",
           (2026, "SSTRAY2"): "NEET UG 2026 Special Stray Vacancy Round-2 (MBBS): seats allotted in person at HNBUMU, Dehradun "
                              "on 16-11-2026 (notice of 13-11-2026, UploadDocs/splstrayround2.pdf); no allotment list on the "
                              "counselling page (read 15-12-2026)",
           (2026, "BDS-R6"): "NEET UG 2026 BDS Round-6 (Special Stray Vacancy Round-2 for BDS): seats allotted in person at "
                             "HNBUMU, Dehradun on 26-11-2026 (notice UploadDocs/BDSround86.pdf); no allotment list on the "
                             "counselling page (read 15-12-2026)"}
PENDING = {}


def college(name):
    k = re.sub(r"[^A-Z]", "", name.upper())
    return next(((f"UK:{cid}", course) for w, cid, course in ALIAS if w in k), (None, None))


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"uk-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, used, lists, groups, colleges = [], [], {}, {}, {}
    for _id, year, rnd, name, ts, title in uk.LISTS:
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
        held = [r for r in rows if r["inst"]]
        used.append({"doc": _id, "year": year, "round": rnd, "candidates": len(rows), "seats": len(held), "via": s.get("via"),
                     "retained": sum(1 for r in held if r["remark"].startswith("Previous admitted seat retained"))})
        lists[(year, rnd)] = {"doc": _id, "rows": held}
    for (year, rnd), L in lists.items():
        for r in L["rows"]:
            cid, course = college(r["inst"])
            q = QUOTA.get(re.sub(r"[^A-Z]", "", r["quota"].upper()))
            cat = re.sub(r"\s", "", r["acat"].upper())
            if not (cid and q and CAT.match(cat) and r["air"]):
                problems.append(f"{L['doc']} rank {r['srank']} p{r['page']}: college {r['inst']!r} / quota {r['quota']!r} / "
                                f"category {r['acat']!r} / AIR")
                continue
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, q, cat), {"rows": [], "doc": L["doc"]})
            g["rows"].append(r)
    write(d, now, build, problems, groups, colleges, used, lists)


def write(d, now, build, problems, groups, colleges, used, lists):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "seat holders after the round", "main": rnd in MAIN, "college": cid,
                     "course": course, "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"],
                     "held": len(rs), "retained": sum(1 for r in rs if r["remark"].startswith("Previous admitted seat retained")),
                     "printed_quota": dict(collections.Counter(r["quota"] for r in rs)),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "state_rank_of_close": rs[-1]["srank"],
                             "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): sorted(r for (yy, r) in lists if yy == y) for y in years}
    gaps = [f"{y} {r}" for y in years for r in MAIN if (y, r) not in lists] + [f"{y} {r}" for (y, r) in list(MISSING) + list(PENDING)]
    stamp = now.isoformat(timespec="seconds")
    for (y, r), t in {**MISSING, **PENDING}.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing",
            "title": f"Uttarakhand {y}: {r} " + ("allotment not out yet" if (y, r) in PENDING else "allotment list not published"),
            "text": t, "source": {"name": "HNBUMU NEET UG counselling page", "url": "https://meta-secure.com/HNBUMU_NEETUG/"}}, stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": "none published by the authority",
              "missing": {f"{y} {r}": t for (y, r), t in {**MISSING, **PENDING}.items()}, "rank_basis": "NEET AIR as printed",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": stamp, "years": years, "gaps": gaps,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))


if __name__ == "__main__":
    main()
