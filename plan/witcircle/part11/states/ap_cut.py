"""Phase 1.2 pocket 18 (second half): Andhra Pradesh 2024-2026 opening and closing NEET AIR per college, course, quota,
seat category, round.

Reads data/ap/ (ap.py: two reads of every college-wise allotment list).
- A list holds that round's allotments as the University prints them (college-wise); opening / closing count every row.
- College = the University's 4-letter college code (ACSR, AMCV ...), its printed name kept.
- Quota (from the seat code): Competent Authority Quota by area - "CQ-UR" (unreserved, open to the whole state),
  "CQ-AU" / "CQ-SVU" (local areas); "CQ-MINORITY" (2024: Fathima, minority seats); Management Quota Category B "MQ"
  (B1, B2 kept as the category) and Category C "NRI". Category = the seat's category (OC, BCA..BCE, SC (SC1-SC3 where
  printed), ST, EWS) + special-category tags (PH / PWBD, CAP, NCC, BSG Scouts & Guides, PMC Police Martyrs' Children,
  SG Sports & Games) + G (general) / F (women) [+ CON: a special seat converted to a general one, kept apart]; "MRC" (a
  meritorious reserved candidate on that seat) counted, not keyed.
- CQ special-category rounds (CAP, PwBD, NCC, Sports) are their own rounds, never main rounds.
Checks (a build is "ok" only when all pass): both reads agree on every list; serials restart at 1 per college and run
on; every seat code understood, of the list's own course and quota; no AIR twice in a list; every row under a college
name. Third look (reported): the University's "MBBS 2024-25 CQ LAST RANKS (UPTO PHASE-3 REVISED)" vs the highest AIR
of 2024 CQ MBBS Phase I-III per area, college and category.
Nothing earlier is deleted: each run is a new build.

Run: python3 ap_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
import ap  # noqa: E402

DATA = ap.OUT
AUTH = "Andhra Pradesh"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "STRAY2", "STRAY3", "SSTRAY", "SSTRAY2", "SPECIAL", "CAP", "PWBD", "NCC", "SPORTS")
# rounds held but whose college-wise list is not on the notifications page (or only a notice is): sourced gaps
MISSING = {
    (2024, "CQ", "MBBS", "SSTRAY"): "MBBS CQ 2024-25 Special Stray Vacancy Round: only the notices (23-11-2024, revised "
                                    "29-11-2024 for KIMS Amalapuram and VMCK Kurnool) are posted, not the list",
    (2024, "MQ", "MBBS", "STRAY"): "MBBS MQ 2024-25 Stray Round: 'List of Added Candidates for Stray Round' and Stray "
                                   "Round-II allotments are posted, not the first Stray Round's list",
    (2025, "CQ", "BDS", "SSTRAY"): "BDS CQ 2025-26 Special Stray Round 1: the Round-2 list is posted, not Round 1's",
}
PENDING = {(2026, "MQ", "MBBS", "STRAY3"): "MBBS/BDS MQ 2026-27 Second Stray Round (revised notification 12-12-2026): "
                                           "allotment not out when read"}


def quota_cat(s):
    if s["cat"] in ("B1", "B2", "CA-SF") or s["cat"].endswith("-L"):  # CA-SF: a government college's self-financing
        return "MQ", s["cat"]  # seat; "-L": an NRI seat (C / CA-NRI) given on the management merit, kept apart, for review
    if s["cat"] == "CA-NRI":
        return "NRI", "CA-NRI"
    if s["cat"] == "C":
        return "NRI", "C"
    if s["cat"] == "MINORITY":
        return "CQ-MINORITY", "MINORITY"
    # "CON": a special seat (PH, CAP, PMC ...) not taken by its own candidates and converted to a general seat of its category
    # (2024's last-rank sheet counts it as one): kept apart from the special seats it was printed as
    return f"CQ-{s['area']}", "-".join([s["cat"]] + s["tags"] + ([s["gender"]] if s["gender"] else []) + (["CON"] if s.get("con") else []))


def last_ranks():
    """The 2024 CQ MBBS last-rank sheet, by word positions: category headings over Score | RANK pairs; area lines
    (AU / SVU); a row = college code + numbers placed under their nearest column. -> {(area, code, cat): rank}."""
    f = ap.CACHE / ap.LAST_RANKS[2]
    out = {}
    for p in pymupdf.open(f):
        words = p.get_text("words")
        sy = min(w[1] for w in words if w[4] == "Score")  # the Score | RANK line; the category line just above it
        heads = [w for w in words if w[4] in ("BCA", "BCB", "BCC", "BCD", "BCE", "EWS", "MINORITY", "OC", "SC", "ST")
                 and sy - 20 < w[1] < sy]
        ranks = sorted(((w[0] + w[2]) / 2 for w in words if w[4] == "RANK" and abs(w[1] - sy) < 3))
        scores = sorted(((w[0] + w[2]) / 2 for w in words if w[4] == "Score" and abs(w[1] - sy) < 3))
        cat_of = {}
        for x in ranks:
            h = min(heads, key=lambda w: abs((w[0] + w[2]) / 2 - x + 20))
            cat_of[x] = h[4]
        lines = collections.defaultdict(list)
        for w in words:
            if w[1] > 80:
                lines[round(w[3])].append(w)
        area = None
        for y in sorted(lines):
            ws = sorted(lines[y], key=lambda w: w[0])
            if len(ws) == 1 and ws[0][4] in ("AU", "SVU"):
                area = ws[0][4]
                continue
            if not (area and re.fullmatch(r"[A-Z]{4}", ws[0][4])):
                continue
            for w in ws[1:]:
                if not w[4].isdigit():
                    continue
                x = (w[0] + w[2]) / 2
                near_r = min(ranks, key=lambda c: abs(c - x))
                near_s = min(scores, key=lambda c: abs(c - x))
                if abs(near_r - x) < abs(near_s - x):
                    out[(area, ws[0][4], cat_of[near_r])] = int(w[4])
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"ap-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, used, lists = [], [], {}
    for _id, year, quota, rnd, name in ap.LISTS:
        s = summary.get(_id)
        course = "BDS" if "_BDS_" in _id else "MBBS"
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            problems.append(f"{_id}: {s['checks'][:2]}")
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        used.append({"doc": _id, "year": year, "quota": quota, "round": rnd, "rows": len(rows),
                     **({"use": "superseded by the revised list"} if rnd.endswith("-FIRST") else {})})
        if not rnd.endswith("-FIRST"):
            lists.setdefault((year, quota, course, rnd), []).extend(dict(r, doc=_id) for r in rows)
    groups, colleges = {}, {}
    for (year, quota, course, rnd), rows in lists.items():
        for r in rows:
            s = ap.seat(r["seat"])
            mq = s and (s["cat"] in ("B1", "B2", "C", "CA-SF", "CA-NRI") or s["cat"].endswith("-L"))  # the MQ lists' seats
            if not s or s["course"] != course or (quota == "MQ") != mq:
                problems.append(f"{r['doc']} sl {r['sno']} p{r['page']}: seat {r['seat']!r} not of this list's course / quota")
                continue
            q, cat = quota_cat(s)
            cid = f"AP:{s['code']}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["college"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, q, cat), {"rows": [], "mrc": 0, "doc": r["doc"]})
            g["rows"].append(r)
            g["mrc"] += s["mrc"]
    third = third_look(groups)
    write(d, now, build, problems, groups, colleges, used, lists, third)


def third_look(groups):
    sheet = last_ranks()
    high = collections.defaultdict(int)
    for (year, rnd, cid, course, q, cat), g in groups.items():
        if year == 2024 and course == "MBBS" and rnd in MAIN and q in ("CQ-AU", "CQ-SVU", "CQ-UR", "CQ-MINORITY"):
            base, *rest = cat.split("-")
            if rest[:-1] and rest[-1:] != ["CON"]:  # PH / CAP / NCC / sports / PMC seats: not on the sheet (its cells are the
                continue  # general seats', converted special seats included)
            both = q in ("CQ-UR", "CQ-MINORITY")  # open to both areas (a minority seat code names no area)
            for k in ({(q[3:], cid[3:], base)} if not both else set()) | ({("AU", cid[3:], base), ("SVU", cid[3:], base)} if both else set()):
                high[k] = max(high[k], max(r["air"] for r in g["rows"]))
    same = [k for k, v in sheet.items() if high.get(k) == v]
    return {"sheet_cells": len(sheet), "equal_to_highest_air": len(same),
            "differ_examples": [[list(k), v, high.get(k)] for k, v in sheet.items() if high.get(k) != v][:8],
            "how": "highest AIR of Phase I-III general seats (area's own, the UR and minority seats, and special seats converted "
                   "to general ('CON'); no PH/CAP/NCC/sports/PMC) per college and category, any gender"}


def write(d, now, build, problems, groups, colleges, used, lists, third):
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": "allotments", "main": rnd in MAIN, "college": cid, "course": course,
                     "quota": q, "cat": cat, "rank_kind": "AIR", "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "mrc": g["mrc"], "src": {"doc": rs[-1]["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"],
                                              "rank_of_close": rs[-1]["air"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): sorted({f"{k[1]}-{k[2]}-{k[3]}" for k in lists if k[0] == y}) for y in years}
    gaps = [f"{y} {q}-{c}-{r}" for (y, q, c, r) in list(MISSING) + list(PENDING)]
    stamp = now.isoformat(timespec="seconds")
    for (y, q, c, r), t in {**MISSING, **PENDING}.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{q}-{c}-{r}", {
            "state": AUTH, "year": y, "round": f"{q}-{c}-{r}", "kind": "round-missing",
            "title": f"Andhra Pradesh {y}: {q} {c} {r} list " + ("not out yet" if (y, q, c, r) in PENDING else "not posted"),
            "text": t, "source": {"name": "Dr NTR UHS notifications", "url": "https://drntr.uhsap.in/index/notifications/"}}, stamp)
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(v) for v in lists.values()), "third_look": third, "rank_basis": "NEET AIR as printed",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": stamp, "years": years, "gaps": gaps,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:6], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("cutoffs", "colleges", "rows", "third_look")})[:1500])


if __name__ == "__main__":
    main()
