"""NEET (MCC) for the Rank tools, built like JEE Advanced's and WBJEE's files: rank_data/neet_2026.json.gz.

From the checked MCC build in the database (wc_college_cutoffs, every number read from MCC's own result lists): MBBS and
BDS seats a student from any state may take (All India 15%, open seats of AIIMS / JIPMER / central universities, deemed
and self-financed seats), 2026 Round 1, 2, 3 and Stray closing (and opening) AIR per college, course, quota and category,
and 2025 Round 3 as the trend. Numbers the owner holds are left out. Ranks stay exactly as MCC printed them.

Run from /app/backend:  python3 tools/rank_data/build_neet.py
"""
import gzip
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent.parent
load_dotenv(BACKEND / ".env")
OUT = BACKEND / "rank_data" / "neet_2026.json.gz"

YEAR, TREND = 2026, (2025, "R3")
ROUNDS = ["R1", "R2", "R3", "STRAY"]
LABELS = ["R1", "R2", "R3", "Stray"]
QUOTAS = ("AI", "OS", "PS", "SF", "SA")  # open to all (MCC's own rules); special quotas (NRI, ESIC, DU / IP, minority ...) left out
COURSES = ("MBBS", "BDS")
CAT = {"OPEN": "OPEN", "EWS": "EWS", "OBC": "OBC-NCL", "SC": "SC", "ST": "ST"}


def kind_of(c):
    n = c["name"].upper()
    if "AIIMS" in n or "ALL INDIA INSTITUTE OF MEDICAL" in n:
        return "AIIMS"
    if "JIPMER" in n:
        return "JIPMER"
    if "ESIC" in n or "EMPLOYEES STATE INSURANCE" in n or "EMPLOYEES' STATE INSURANCE" in n:
        return "ESIC"
    if c.get("type") == "Deemed university":
        return "Deemed"
    return "Govt"


def city_of(c):
    parts = [p.strip() for p in c["name"].split(",") if p.strip()]
    city = parts[-1] if len(parts) > 1 else (c.get("state") or "")
    return re.sub(r"\s+", " ", city).title() if city.isupper() else city


def main():
    d = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    b = d.wc_college_builds.find_one({"authority": "MCC", "ok": True}, sort=[("at", -1)])
    held = {h["_id"] for h in d.wc_college_holds.find({"held": True}, {"_id": 1})}
    key = lambda r: f"{r['year']}:{r['round']}:{r['college']}:{r['course']}:{r['quota']}:{r['cat']}"  # noqa: E731 (wc_college.key_of)
    want = {"build": b["_id"], "course": {"$in": list(COURSES)}, "quota": {"$in": list(QUOTAS)}}
    seats, trend = {}, {}
    for r in d.wc_college_cutoffs.find({**want, "year": {"$in": [YEAR, TREND[0]]}}):
        if key(r) in held or r.get("close") is None:
            continue
        base, pwd = r["cat"].replace("-PWD", ""), r["cat"].endswith("-PWD")
        if base not in CAT:
            continue
        k = (r["college"], r["course"], r["quota"], CAT[base], int(pwd))
        if r["year"] == TREND[0]:
            if r["round"] == TREND[1]:
                trend[k] = int(r["close"])
        elif r["round"] in ROUNDS:
            seats.setdefault(k, [[None, None] for _ in ROUNDS])[ROUNDS.index(r["round"])] = [int(r["open"]), int(r["close"])]
    colleges = {c["_id"]: c for c in d.wc_colleges.find({"authority": "MCC", "build": b["_id"]})}
    insts, inst_of, progs, prog_of, rows = [], {}, [], {}, []
    for k in sorted(seats, key=lambda k: min(c[1] for c in seats[k] if c[1])):
        code, course = k[0], k[1]
        c = colleges.get(code)
        if not c:
            continue
        if code not in inst_of:
            inst_of[code] = len(insts)
            insts.append({"name": c["name"], "short": c["name"], "city": city_of(c), "state": c.get("state") or "", "kind": kind_of(c), "code": code})
        if (code, course) not in prog_of:
            prog_of[(code, course)] = len(progs)
            progs.append({"inst": inst_of[code], "name": course, "degree": "", "group": course})
        rows.append([prog_of[(code, course)], k[2], k[3], k[4], seats[k], trend.get(k)])
    quotas = {q["code"]: q["plain"] for q in d.wc_college_quotas.find({"authority": "MCC", "code": {"$in": list(QUOTAS)}})}
    sources = [{"label": f"MCC UG {YEAR} {LABELS[ROUNDS.index(x['_id'].rsplit('_', 1)[1])]} result", "url": x["url"]}
               for x in d.wc_college_docs.find({"_id": {"$in": [f"mcc_{YEAR}_{r}" for r in ROUNDS]}}, {"url": 1}).sort("_id", 1) if x.get("url")]
    out = {"exam": "neet", "name": "NEET UG", "year": YEAR, "max_marks": 720, "rounds": LABELS, "trend_label": f"{TREND[0]} {TREND[1]}",
           "institutes": insts, "programs": progs, "seats": rows, "quotas": quotas, "build": b["_id"],
           "sources": sources or [{"label": "MCC UG Medical Counselling 2026: allotment results", "url": "https://mcc.nic.in/ug-medical-counselling/"}]}
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(OUT.name, b["_id"], len(insts), "colleges", len(progs), "college-courses", len(rows), "seats", sum(1 for r in rows if r[5]), "with 2025 trend,",
          OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
