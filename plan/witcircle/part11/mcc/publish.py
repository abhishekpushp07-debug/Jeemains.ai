"""Pockets 1.1.11, 1.1.18 and 1.1.20: MCC's opening and closing ranks into the database, each traced to its page.

One build at a time: every cutoff row (year, round, college code, course, quota, seat category) is written under a new
build id with its opening and closing rank, seats held, seats newly given in the round, the document, page and row of
the closing rank, and (main rounds, from NTA's numbers) roughly the marks that closing rank took. Builds are never
removed or written over; `wc_college_builds` records each one with its checks, and the tools read the newest build
whose checks passed (`ok`). Colleges go to `wc_colleges` under MCC's code; a changed name or state keeps the old one.
"""
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, "/app/backend")
from docs import db  # noqa: E402
from seats import OUT as SEATS  # noqa: E402
import wc_rank_estimate as nta  # noqa: E402

MAIN = {"R1", "R2", "R3"}
_CURVE = {}


def marks_for(year: int, rank: float):
    """As wc_rank_estimate.by_rank (the lowest marks at which the rank was reached), with each year's counts read once."""
    if year not in nta.YEARS:
        return None
    if year not in _CURVE:
        curve = []
        for m in range(nta.YEARS[year]["top"], -181, -1):
            got = nta.count_at(year, m)
            if got is None:
                break
            curve.append((m, got[0], got[1], got[2]))
        _CURVE[year] = curve
    found = {}
    for m, mid, lo, hi in _CURVE[year]:
        for k, c in (("mid", mid), ("low", lo), ("high", hi)):
            if k not in found and c >= rank:
                found[k] = m
        if len(found) == 3:
            break
    if "mid" not in found:
        return None
    return {"mid": found["mid"], "low": found.get("low", found["mid"]), "high": found.get("high", found["mid"])}


def main():
    d = db()
    colleges = json.loads(Path("/app/plan/witcircle/part11/mcc/data/colleges.json").read_text())
    college_of = json.loads(Path("/app/plan/witcircle/part11/mcc/data/college_of.json").read_text())
    build = "mcc-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    rows, checks = {}, Counter()
    for year in (2024, 2025, 2026):
        s = json.loads((SEATS / f"{year}.json").read_text())
        for c in s["cutoffs"]:
            code = college_of[str(year)][c["college"]]
            r = s["rounds"][c["round"]]
            row = {"_id": f"{build}:{year}:{c['round']}:{code}:{c['course']}:{c['quota']}:{c['cat']}", "build": build, "authority": "MCC",
                   "year": year, "round": c["round"], "round_name": r["name"], "version": r["version"], "stray": r["stray"],
                   "college": code, "course": c["course"], "quota": c["quota"], "cat": c["cat"], "open": c["open"], "close": c["close"],
                   "held": c["n"], "new": c["new"], "src": c["close_src"]}
            have = rows.get(row["_id"])
            if have:  # MCC wrote one college two ways in a year: one code, one row
                checks["merged"] += 1
                if row["close"] > have["close"]:
                    have["close"], have["src"] = row["close"], row["src"]
                have["open"] = min(have["open"], row["open"])
                have["held"] += row["held"]
                have["new"] += row["new"]
                continue
            rows[row["_id"]] = row
            checks["rows"] += 1
            checks["traced"] += 1 if c["close_src"] and c["close_src"].get("page") else 0
            checks["no code"] += 1 if code.startswith("x") else 0
        checks[f"problems {year}"] = sum(s["problems"].values())
    for row in rows.values():
        if row["round"] in MAIN:
            row["marks"] = marks_for(row["year"], row["close"])
    ok = checks["traced"] == checks["rows"]
    if rows:
        d.wc_college_cutoffs.insert_many(list(rows.values()), ordered=False)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for code, c in colleges.items():
        have = d.wc_colleges.find_one({"_id": code}) or {}
        new = {"names": c["names"], "name": c["names"][max(c["names"])], "state": c["state"], "type": c["type"], "years": sorted(set(c["years"])), "authority": "MCC"}
        changed = {k: have[k] for k in ("name", "state", "type") if k in have and have[k] != new[k]}
        upd = {"$set": {**new, "build": build, "updated_at": now}}
        if changed:
            upd["$push"] = {"before": {**changed, "build": have.get("build")}}
        d.wc_colleges.update_one({"_id": code}, upd, upsert=True)
    d.wc_college_builds.insert_one({"_id": build, "authority": "MCC", "at": now, "ok": ok, "checks": dict(checks), "colleges": len(colleges)})
    print(build, "ok" if ok else "NOT ok", dict(checks))


if __name__ == "__main__":
    main()
