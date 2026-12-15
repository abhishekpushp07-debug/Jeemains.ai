"""Phase 1.2 pocket 22 (second half): Odisha 2025-2026 opening and closing AIR per college, course, quota, category, round.

Reads data/od/ (od.py: two reads of every OJEE MBBS/BDS allotment list).
- The seat a row holds after its round: the last round block printed with an institute (2026 round 2: round 1's seat when
  the candidate froze or retained it; final round 3: round 3's). A row whose last block has no institute holds none.
- Lists that print everyone's seat after the round ("holding": round 1-3) give that round's closing AIR as the last AIR
  holding the seat then; the stray upgradation and physical stray lists hold that round's new seats only ("new": rows
  marked "Fresh Allotment" / "Seat Upgraded"; "Seat Retained" rows there held their seat already).
- A final list replaces its round's provisional one (2026 round 3): the final is used, the provisional kept and listed.
  2025's final round 3 is on neither site: its provisional list is used, marked "R3-PROV".
- Quota: every list here is OJEE's state quota counselling, whose seats are home-state, Govt.-school (SGS) or NRI: kept as
  three quotas ("State Quota", "State Quota (SGS)", "NRI Quota"); the printed column ("HS", "SGS", "NR", "-") is kept on
  the group. Allotted category as printed (OPNO, EBNO, SCNO, ... : category + sub-category code, for review against the brochure).
- 2024 (ojee.nic.in's file store): the round 1-3 provisional lists (state common rank; the NEET AIR taken from OJEE's state
  merit lists by application no., the state rank checked against the same merit row) and the consolidated admitted list
  after the spot / stray round ("FINAL").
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
from rules import put  # noqa: E402

DATA = Path(__file__).parent / "data" / "od"
NEWS = "https://odishajee.com/news_document/"
AUTH = "Odisha"
MAIN = ("R1", "R2", "R3", "R1-PROV", "R2-PROV", "R3-PROV")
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


def quota_of(r, b):
    """OJEE's seats are home-state, Govt.-school (SGS: printed in the quota column, or "SG" in 2024 round 2's own SGS
    column) or NRI; the three are filled separately and kept apart."""
    q = (b["quota"] or "").upper()
    if q in ("NR", "NRI"):
        return "NRI Quota"
    if q == "SGS" or "SG" in r["sub"] or "SGS" in r["sub"]:
        return "State Quota (SGS)"
    return "State Quota"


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
        twice = [k for k, n in collections.Counter(r["air"] for r in rows if r["air"] is not None).items() if n > 1]
        if twice:
            problems.append(f"{s['doc']}: {len(twice)} AIRs listed twice")
        kind = "new" if rnd in NEW else "holding"
        seats, none, bad, norank = [], 0, [], []
        for r in rows:
            b = held(r)
            if b is None or (kind == "new" and b["status"] not in NEW_SEAT):
                none += 1
                continue
            if r["air"] is None and r.get("air_from") and b["course"] in ("MBBS", "BDS") and b["acat"] not in ("", "-"):
                # the list prints no AIR and the application no. is on none of OJEE's merit lists: the seat is counted on
                # its group ("held_no_rank"), its rank cannot be: that group's closing AIR may sit above the real one
                norank.append((r, b))
                continue
            if not (isinstance(r["air"], int) and b["course"] in ("MBBS", "BDS") and b["acat"] not in ("", "-")):
                bad.append(r)
                continue
            seats.append((r, b))
        if bad:
            problems.append(f"{s['doc']}: {len(bad)} seat rows without an AIR, course or category")
        name = s["round"]
        used.append({"doc": s["doc"], "round": name, "rows": len(rows), "seats": len(seats), "no_seat_after": none, "kind": kind,
                     "seats_without_rank": len(norank), "status": dict(collections.Counter(b["status"] for _, b in seats))})
        for r, b in norank:
            nr = groups.setdefault((year, name, f"OD:{slug(b['inst'])}", b["course"], quota_of(r, b), b["acat"]),
                                   {"airs": [], "doc": s["doc"], "kind": kind, "printed": collections.Counter()})
            nr["no_rank"] = nr.get("no_rank", 0) + 1
        for r, b in seats:
            cid = f"OD:{slug(b['inst'])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set()})
            c["names"][b["inst"]] += 1
            c["courses"].add(b["course"])
            g = groups.setdefault((year, name, cid, b["course"], quota_of(r, b), b["acat"]),
                                  {"airs": [], "doc": s["doc"], "kind": kind, "printed": collections.Counter()})
            g["airs"].append(r["air"])
            g.setdefault("pages", {}).setdefault(r["air"], r["page"])  # the closing row's page, shown with its number
            g["printed"][b["quota"] or "-"] += 1
    # 2024: OJEE's consolidated admitted list after the spot / stray round (od24.py), the final seat holders of all rounds
    s24 = json.loads((DATA / "summary24.json").read_text())
    f24 = next(x for x in s24["lists"] if x["doc"] == "od_2024_FINAL_0311")
    if not (f24["reads_agree"] and not f24["checks"] and s24["spot_check"]["equal"]):
        problems.append(f"od_2024_FINAL_0311: reads differ / checks {f24['checks']} / spot check {s24['spot_check']}")
    else:
        moved = {(f"OD:{slug(r[0])}", r[1], r[3]): r for r in s24["reissue"]["left_out_in_reissue"] + s24["reissue"]["new_in_reissue"]}
        rows24 = [json.loads(x) for x in gzip.open(DATA / "od_2024_FINAL_0311.jsonl.gz", "rt")]
        for r in rows24:
            cid = f"OD:{slug(r['inst'])}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(r["course"])
            q = "NRI Quota" if r["acat"] == "NRI" else "State Quota (SGS)" if r["acat"].endswith("_SG") else "State Quota"
            g = groups.setdefault((2024, "FINAL", cid, r["course"], q, r["acat"]), {
                "airs": [], "doc": "od_2024_FINAL_0311", "kind": "final admitted, all rounds (web + spot/stray)",
                "printed": collections.Counter(), "pages": {}, "during": collections.Counter()})
            g["airs"].append(r["air"])
            g["pages"][r["air"]] = r["page"]
            g["during"][r["during"]] += 1
            g["printed"]["(state quota)"] += 1
            if (cid, r["course"], r["acat"]) in moved:
                g["reissue"] = [v for k, v in moved.items() if k == (cid, r["course"], r["acat"])]
        used.append({"doc": "od_2024_FINAL_0311", "round": "FINAL", "rows": len(rows24), "seats": len(rows24), "kind": "final",
                     "reissue_not_used": "06-11-2024 re-issue: its two reads differ (a garbled college cell, a missed row); "
                                         "its 3 seats out / 2 in are marked on the groups they touch", "spot_check": s24["spot_check"]})
    docs = []
    for (year, rnd, cid, course, quota, cat), g in groups.items():
        a = sorted(g["airs"])
        if not a:  # only seats with no known rank: nothing to show
            continue
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{quota}|{cat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": g["kind"], "main": rnd in MAIN, "college": cid, "course": course,
                     "quota": quota, "quota_printed": dict(g["printed"]), "cat": cat, "rank_kind": "AIR",
                     "open": a[0], "close": a[-1], "held": len(a) + g.get("no_rank", 0), "held_no_rank": g.get("no_rank", 0),
                     "src": {"doc": g["doc"], "rank_of_close": a[-1], **({"page_of_close": g["pages"][a[-1]]} if "pages" in g else {})},
                     **({"during": dict(g["during"]), "cat_scheme": "2024 list's own codes (UR, UR_GC, SC_PC ...), not 2025-26's "
                         "OPNO coding: for review"} if "during" in g else {}),
                     **({"reissue_differs": g["reissue"]} if g.get("reissue") else {})})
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
    for y in years:  # a round noted missing by an earlier build whose list has since been found: the note says so now
        for r in ("R1", "R2", "R3"):
            nid = f"STATE:{AUTH}:{y}:{r}"
            if f"{y} {r}" not in gaps and d.wc_college_notes.find_one({"_id": nid, "kind": "round-missing"}):
                s = pick[(y, r)]
                put(d.wc_college_notes, nid, {
                    "state": AUTH, "year": y, "round": r, "kind": "round-source", "title": f"{AUTH} {y} {r}: list found",
                    "text": f"OJEE's {y} round {r[1:]} list was found later ({s['doc']}, {s['url']})"
                            + (": it is the provisional list (the final one is not published as a list); ranks are NEET "
                               "AIRs taken from OJEE's state merit lists by application no." if s["round"].endswith("-PROV") else "."),
                    "source": {"name": s["doc"], "url": s["url"]}}, now.isoformat(timespec="seconds"))
    for g_ in gaps:  # each round not found is noted with where it was looked for (od.py's discovery)
        y_, r_ = g_.split()
        put(d.wc_college_notes, f"STATE:{AUTH}:{y_}:{r_}", {
            "state": AUTH, "year": int(y_), "round": r_, "kind": "round-missing", "title": f"{AUTH} {g_}: list not found",
            "text": (f"OJEE's {y_} round {r_[1:]} MBBS/BDS allotment list is on neither odishajee.com/news_document/ (OJEE's notice "
                     "files, live and in the Internet Archive's copies of the same addresses) nor ojee.nic.in's MBBS/BDS page."
                     if y_ != "2024" else
                     f"OJEE's 2024 round {r_[1:]} list with NEET ranks was not found (the round 1 and 2 provisional lists on "
                     "ojee.nic.in's file store print the state common rank only; round 3's is not there). Witcircle shows OJEE's "
                     "consolidated admitted list after the spot / stray round (OJEE/0620, 03-11-2024, NEET AIR) as 2024's final "
                     "closing (all rounds), not as a round's closing."),
            "source": {"name": "OJEE notices (odishajee.com) and ojee.nic.in", "url": NEWS}}, now.isoformat(timespec="seconds"))
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k != "lists_used"}))
    for u in used:
        print(" ", u)


if __name__ == "__main__":
    main()
