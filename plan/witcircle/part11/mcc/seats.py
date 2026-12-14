"""Pockets 1.1.4, 1.1.7 and 1.1.11-1.1.12: seats held after each MCC round, one name per college, opening and closing ranks.

Seats held at the end of a round (pocket 4):
- Round 1: every allotted row.
- Round 2: the Round 2 seat if one was given (fresh or upgraded); else the Round 1 seat if the candidate reported to it
  (they kept it: did not opt for, or did not get, an upgrade); else none.
- Round 3: the Round 3 seat if given; else the Round 2 seat if reported to; else, with no Round 2 seat, the Round 1 seat
  if reported to; else none.
- Stray, special stray and the extra BDS / B.Sc Nursing rounds: the seats allotted in that round (kept apart: stray).
Each candidate (rank) appears once per round, so nobody holds two seats; a kept seat must be found in the round it came from.

Colleges (pocket 7): MCC writes a college in full (name, address, state, PIN) where it is allotted and by its short name
where an earlier round's seat is shown. A full name belongs to the short name it starts with; a college with no short
name yet (first allotted late) is its own. The state is read from the end of the full name.

Writes /app/plan/witcircle/part11/mcc/data/seats/<year>.json (colleges, rounds, cutoffs) and prints the checks. Rows from the second read
(/app/plan/witcircle/part11/mcc/data/rows_b); compare.py proves the first read gives the same rows.
"""
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from words import CAND_CATS, COURSES, QUOTAS, SEAT_CATS  # noqa: E402

ROWS = Path("/app/plan/witcircle/part11/mcc/data/rows_b")
OUT = Path("/app/plan/witcircle/part11/mcc/data/seats")
MAIN = ["R1", "R2", "R3"]
STATES = ["Andaman and Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
          "Dadra and Nagar Haveli", "Daman and Diu", "Delhi (NCT)", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
          "Jammu and Kashmir", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh",
          "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Orissa", "Puducherry", "Pondicherry", "Punjab",
          "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"]
STATE_FLAT = sorted(((re.sub(r"\W", "", s).lower(), s) for s in STATES), key=lambda t: -len(t[0]))
CANON = {"Delhi (NCT)": "Delhi", "Orissa": "Odisha", "Pondicherry": "Puducherry", "Jammu & Kashmir": "Jammu and Kashmir"}


def flat(s) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def load(doc_id: str):
    p = ROWS / f"{doc_id}.jsonl.gz"
    return [json.loads(line) for line in gzip.open(p, "rt")] if p.exists() else None


def state_of(full: str):
    tail = re.sub(r"[\W\d]", "", full[-80:]).lower()
    for f, s in STATE_FLAT:
        if f in tail[-len(f) - 12:]:
            return CANON.get(s, s)
    return None


def seat_of(g: dict, problems: Counter):
    q = flat(g.get("quota"))
    if q in ("", "-"):
        return None
    if q not in QUOTAS:
        problems[f"quota? {g.get('quota')}"] += 1
        return None
    c, a = COURSES.get(flat(g.get("course"))), SEAT_CATS.get(flat(g.get("acat")))
    if not c or not a:
        problems[f"course/category? {g.get('course')} / {g.get('acat')}"] += 1
        return None
    code = QUOTAS[q][0]
    if code == "NRI" and "jamia" in (g.get("inst") or "").lower():  # MCC's 2026 lists say "Non-Resident Indian" for Jamia's own NRI seats
        code = "JN"
    return {"q": code, "inst": g.get("inst", ""), "c": c, "a": a, "cand": CAND_CATS.get(flat(g.get("ccat")))}


def year_rounds(year: int):
    docs = list(db().wc_college_docs.find({"authority": "MCC", "year": year, "kind": "result"}))
    order = {r: i for i, r in enumerate(MAIN)}
    return sorted(docs, key=lambda d: (order.get(d["round"], 9), d["round"]))


def build(year: int) -> dict:
    problems = Counter()
    held, rounds, shorts = {}, {}, set()
    for d in year_rounds(year):
        rows = load(d["_id"])
        if rows is None:
            problems[f"not read: {d['_id']}"] += 1
            continue
        code, out = d["round"], {}
        ranks = Counter(r["rank"] for r in rows)
        problems["candidate listed twice"] += sum(n - 1 for n in ranks.values() if n > 1)
        for r in rows:
            for g in r["rounds"][:-1]:
                if flat(g.get("inst")) not in ("", "-"):
                    shorts.add(g["inst"])
            cur = r["rounds"][-1]
            s = seat_of(cur, problems)
            if s:
                s.update(src={"doc": d["_id"], "page": r["page"], "sno": r["sno"], "rank": r["rank"]}, new=True)
                out[r["rank"]] = s
                continue
            if code not in ("R2", "R3"):
                continue
            prev = r["rounds"][:-1]
            # the latest earlier round with a seat: kept only if the candidate reported to it
            kept_from = None
            for i in range(len(prev) - 1, -1, -1):
                if flat(prev[i].get("quota")) not in ("", "-"):
                    kept_from = i if flat(prev[i].get("remarks")) == "reported" else None
                    break
            if kept_from is None:
                continue
            k = held.get(MAIN[kept_from], {}).get(r["rank"])
            if not k:
                problems[f"kept seat not found in {MAIN[kept_from]}"] += 1
                continue
            out[r["rank"]] = {**k, "new": False}
        held[code] = out
        rounds[code] = {"doc": d["_id"], "name": d["round_name"], "version": d["version"], "stray": code not in MAIN, "rows": len(rows), "held": len(out)}
    # colleges: full names grouped under the short name they start with
    short_flat = sorted({flat(s): s for s in shorts}.items(), key=lambda t: -len(t[0]))
    colleges, of_full = {}, {}
    for seats in held.values():
        for s in seats.values():
            full = s["inst"]
            if full in of_full:
                continue
            ff = flat(full)
            sf = next((f for f, _ in short_flat if ff.startswith(f)), None)
            key = sf or flat(",".join(full.split(",")[:2]))  # no short name yet: its name and town
            of_full[full] = key
            c = colleges.setdefault(key, {"key": key, "fulls": [], "state": None})
            c["fulls"].append(full)
            c["state"] = c["state"] or state_of(full)
    for c in colleges.values():
        full = max(c["fulls"], key=len)
        n, taken = len(c["key"]), ""
        for ch in full:  # the college's name as written in its full name, as far as its short name reaches
            if len(flat(taken)) >= n:
                break
            taken += ch
        c["name"] = re.sub(r"\s+", " ", taken).strip(" ,")
    # opening and closing ranks per round, college, course, quota and seat category
    cut = defaultdict(lambda: {"open": None, "close": None, "n": 0, "new": 0, "close_src": None})
    for code, seats in held.items():
        for rank, s in seats.items():
            k = (code, of_full[s["inst"]], s["c"], s["q"], s["a"])
            v, x = cut[k], float(rank)
            v["n"] += 1
            v["new"] += 1 if s["new"] else 0
            if v["open"] is None or x < v["open"]:
                v["open"] = x
            if v["close"] is None or x > v["close"]:
                v["close"], v["close_src"] = x, s["src"]
    cutoffs = [{"round": k[0], "college": k[1], "course": k[2], "quota": k[3], "cat": k[4], **v} for k, v in cut.items()]
    no_state = sum(1 for c in colleges.values() if not c["state"])
    return {"year": year, "rounds": rounds, "colleges": colleges, "cutoffs": cutoffs, "problems": dict(problems), "no_state": no_state}


def main(years):
    OUT.mkdir(parents=True, exist_ok=True)
    for y in years:
        b = build(y)
        (OUT / f"{y}.json").write_text(json.dumps(b, ensure_ascii=False))
        print(y, "colleges", len(b["colleges"]), "without state", b["no_state"], "cutoffs", len(b["cutoffs"]))
        for code, r in b["rounds"].items():
            by = Counter((c["course"]) for c in b["cutoffs"] if c["round"] == code for _ in range(c["n"]))
            print("  ", code, r["rows"], "rows,", r["held"], "seats held", dict(by), "(stray)" if r["stray"] else "")
        print("   problems", b["problems"])


if __name__ == "__main__":
    main([int(y) for y in sys.argv[1:]] or [2024, 2025, 2026])
