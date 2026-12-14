"""Phase 1.2 pocket 15 (second half): Haryana 2024-2026 opening and closing NEET AIR per college, course, quota,
allotted category, round.

Reads data/hr/ (hr.py: two reads of every allotment list).
- A round's list holds that round's participants: fresh allotments ("Allotted"), seats kept from the round before by
  those who asked for an upgrade ("No Change") and upgrades ("Upgraded"); Round 2 and 3 lists print the previous
  round's seat and outcome ("Joined", "Tuition Fee Not Paid", "Not Participated", ...) beside this round's. Opening /
  closing count every row listed (as for Bihar's participant lists).
- Rank = NEET AIR as printed.
- Quota and category from the allotted category code (letters only, as read): Government quota OPEN CAT -> UR, BCA ->
  BC-A, BCB -> BC-B, SC, SC DEPRIVED -> DSC, EWS; "PWBD" adds "-PH", "ESM FF ... (Priority / DFF)" adds "-ESMFF"
  (ex-servicemen / freedom fighters' wards), the printed code kept. MGT -> Management quota, MINORITY -> Minority quota,
  NRI CATEGORY - I..VI -> NRI quota (the NRI priority class kept on the rows).
- Not published / not archived: 2024 Special Stray Round-2's later BDS list (no. 83). Listed as a gap, never filled in.
Checks (a build is "ok" only when all pass): both reads agree on every list; serials 1..n; no AIR twice in a list; every
row has an AIR, college, course and a known category; a "No Change" row keeps its previous seat; an "Upgraded" row
moves. No official cut-off table is published for Haryana to look at a third time (noted on the build).
Nothing earlier is deleted: each run is a new build.

Run: python3 hr_cut.py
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
import hr  # noqa: E402

DATA = hr.OUT
AUTH = "Haryana"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "SSTRAY", "SSTRAY2", "R5", "R6")
COURSES = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS"}
BASE = [("OPENCAT", "UR"), ("BCA", "BC-A"), ("BCB", "BC-B"), ("SCDEPRIVED", "DSC"), ("OSC", "OSC"), ("SC", "SC"), ("EWS", "EWS")]
# 2026: SC printed as Deprived SC / "OSC" (Other Scheduled Castes, Haryana's SC sub-classification): kept as printed, for review
MISSING = {(2024, "SSTRAY2-BDS"): "Special Stray Round-2 Provisional Allotment for BDS Course (Notifications/83.PDF): "
                                  "linked on the Notice page (copy of 21 Jan 2025), no archived copy of the file"}
NOT_HELD = {(2024, "R5"), (2024, "R6"), (2025, "SSTRAY2"), (2025, "R6"), (2026, "SSTRAY2"), (2026, "R5")}


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def quota_cat(code):
    """'OPENCATPWBDESMFFPRIORITY-VI' -> ('STATE', 'UR-PH-ESMFF'); 'NRICATEGORY-IV' -> ('NRI', 'NRI'); unknown -> (None, None)."""
    if code == "MGT":
        return "MGT", "MGT"
    if code == "MINORITY":
        return "MINORITY", "MINORITY"
    if re.fullmatch(r"NRICATEGORY-(I|II|III|IV|V|VI)", code):
        return "NRI", "NRI"
    for p, c in BASE:
        if code.startswith(p):
            rest = code[len(p):]
            tags = []
            if rest.startswith("PWBD"):
                tags.append("PH")
                rest = rest[4:]
            if re.fullmatch(r"ESMFF(PRIORITY-(I|II|III|IV|V|VI)|\(DFF\)|\(FF\))?", rest):
                tags.append("ESMFF")
                rest = ""
            if rest == "":
                return "STATE", "-".join([c] + tags)
    return None, None


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"hr-{now:%Y%m%d-%H%M%S}"
    problems, groups, colleges, used, lists = collect()
    write(d, now, build, problems, groups, colleges, used, lists)


def collect():
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, groups, colleges, used, lists = [], {}, {}, [], {}
    for _id, year, rnd, title, n, ts in hr.LISTS:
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
        odd = [r["sno"] for r in rows if r["remark"] == "No Change" and (r["inst"], r["course"], r["acat"]) != (r["pinst"], r["pcourse"], r["pcat"])]
        odd += [r["sno"] for r in rows if r["remark"] == "Upgraded" and (r["inst"], r["course"], r["acat"]) == (r["pinst"], r["pcourse"], r["pcat"])]
        if odd:
            problems.append(f"{_id}: {len(odd)} 'No Change' rows that moved or 'Upgraded' rows that did not: {odd[:5]}")
        ug = [r for r in rows if r["course"] in COURSES]
        used.append({"doc": _id, "year": year, "round": rnd, "rows": len(rows), "mbbs_bds": len(ug), "via": s.get("via"),
                     "remark": dict(collections.Counter(r["remark"] or "(not printed)" for r in rows))})
        if ug:
            lists[(year, rnd)] = {"doc": _id, "rows": ug}
        if len(ug) != len(rows):
            problems.append(f"{_id}: {len(rows) - len(ug)} rows of another course")
    names = collections.defaultdict(list)
    for L in lists.values():
        for r in L["rows"]:
            names[key(r["inst"])].append(r["inst"])
    shown = {k: collections.Counter(v).most_common(1)[0][0] for k, v in names.items()}
    for (year, rnd), L in lists.items():
        for r in L["rows"]:
            q, cat = quota_cat(r["acat"])
            if not q:
                problems.append(f"{L['doc']} sl {r['sno']}: category {r['acat']!r} not known")
                continue
            if not (r["air"] and r["inst"]):
                problems.append(f"{L['doc']} sl {r['sno']}: no AIR or college")
                continue
            cid = f"HR:{slug(shown[key(r['inst'])])}"
            course = COURSES[r["course"]]
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, q, cat), {"rows": [], "doc": L["doc"], "codes": collections.Counter()})
            g["rows"].append(r)
            g["codes"][r["acat"]] += 1
    return problems, groups, colleges, used, lists


def write(d, now, build, problems, groups, colleges, used, lists):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": "participants", "main": rnd in MAIN, "college": cid,
                     "course": course, "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"],
                     "held": len(rs), "codes": dict(g["codes"]),
                     "remarks": dict(collections.Counter(r["remark"] or "(not printed)" for r in rs)),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"], "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] for y in years}
    gaps = [f"{y} {r}" for y in years for r in ORDER if (y, r) not in lists and (y, r) not in NOT_HELD]
    gaps += [f"{y} {r}" for (y, r) in MISSING]
    stamp = now.isoformat(timespec="seconds")
    for (y, r), t in MISSING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing",
            "title": f"Haryana {y}: Special Stray Round-2 later BDS list not available",
            "text": "UHSR's Notice page listed this BDS allotment (Notifications/83.PDF; Internet Archive copy of the page, "
                    "21 Jan 2025); the file is no longer on the site and no archived copy exists. The round's first list "
                    "(Notifications/76.PDF) is used; this one is not filled in.",
            "source": {"name": "UHSR UG counselling Notice (archived 21 Jan 2025)", "url": f"{hr.B}83.PDF",
                       "archived_page": "20250121135337"}}, stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": "none published by the authority",
              "missing": {f"{y} {r}": t for (y, r), t in MISSING.items()}, "rank_basis": "NEET AIR as printed",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))
    for u in used:
        print(" ", u)


if __name__ == "__main__":
    main()
