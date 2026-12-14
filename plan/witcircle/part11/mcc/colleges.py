"""Pocket 1.1.7: one college, one record, under MCC's own college code, across 2024, 2025 and 2026.

MCC's code for a college does not change between years (AIIMS New Delhi is 200502 in all three). 2024 and 2025's seat
matrices give each college's code beside its name; for 2026 the joined list gives the code beside the full name as
written in 2026's allotment lists, and 2026's seat matrix gives the state and college type beside the name.
Each college found in the allotment lists (seats.py) is matched to a code: its full name must start with the
matrix name (or be the joined list's full name). The state comes from 2026's matrix, else from the end of a full name.
A college with no code is kept under its own name and listed for review.

Writes /app/plan/witcircle/part11/mcc/data/colleges.json {code: {...}} and /app/plan/witcircle/part11/mcc/data/college_of.json {year: {seats.py key: code}}.
"""
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from seats import CANON, OUT as SEATS, flat  # noqa: E402

MATRIX = Path("/app/plan/witcircle/part11/mcc/data/matrix")
STATE_FIX = {"Andaman And Nicobar Islands": "Andaman and Nicobar Islands", "Jammu And Kashmir": "Jammu and Kashmir",
             "The Dadra And Nagar Haveli And Daman And Diu": "Dadra and Nagar Haveli and Daman and Diu",
             "Dadra and Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu", "Daman and Diu": "Dadra and Nagar Haveli and Daman and Diu"}
TYPE = [("aiims", "AIIMS"), ("jipmer", "JIPMER"), ("deemed", "Deemed university"), ("central university", "Central university"),
        ("employees state insurance", "ESIC"), ("esic", "ESIC"), ("all india", "Government")]


def matrix_rows(year: int):
    rows = []
    for p in sorted(MATRIX.glob(f"mcc_{year}_SM_*.jsonl.gz")):
        rows += [json.loads(line) for line in gzip.open(p, "rt")]
    return rows


def kind_of(t: str):
    t = (t or "").lower()
    return next((v for k, v in TYPE if k in t), None)


def state_fix(s):
    if not s:
        return None
    s = re.sub(r"\s+", " ", s).strip()
    return STATE_FIX.get(s, CANON.get(s, s))


def main():
    codes26 = json.loads(Path("/app/plan/witcircle/part11/mcc/data/codes_2026.json").read_text())
    full26 = {flat(n): c for c, names in codes26.items() for n in names}
    # every name MCC wrote beside a code, in any year: a college first seen after Round 1 is matched through another year
    coded = {flat(r["inst"]): r["code"] for y in (2024, 2025) for r in matrix_rows(y) if r.get("code")}
    coded.update(full26)
    coded_names = sorted(coded, key=len, reverse=True)
    registry, college_of, unmatched = {}, {}, []
    for year in (2024, 2025, 2026):
        seats = json.loads((SEATS / f"{year}.json").read_text())
        mrows = matrix_rows(year)
        by_name = {}
        for r in mrows:
            by_name.setdefault(flat(r["inst"]), r)
        names = sorted(by_name, key=len, reverse=True)
        college_of[year] = {}
        for key, c in seats["colleges"].items():
            code, m = None, None
            for full in c["fulls"]:
                ff = flat(full)
                if year == 2026 and ff in full26:
                    code = full26[ff]
                m = next((by_name[n] for n in names if len(n) >= 10 and (ff.startswith(n) or n.startswith(ff))), None) or m
                code = code or (m or {}).get("code")
                if code:
                    break
            if year == 2026 and not code:  # the joined list writes a few names a little differently: the longest shared start
                best = max(full26, key=lambda n: len(_common(n, flat(c["fulls"][0]))), default=None)
                if best and len(_common(best, flat(c["fulls"][0]))) >= 24:
                    code = full26[best]
            if not code:
                for full in c["fulls"]:
                    ff = flat(full)
                    hit = next((n for n in coded_names if len(n) >= 14 and (ff.startswith(n) or n.startswith(ff))), None)
                    if hit:
                        code = coded[hit]
                        break
            if not code:  # a name MCC spelt differently in its matrix, set by hand with the reason (for the owner's review)
                ff = flat(c["fulls"][0])
                code = next((a for n, (a, _) in ALIAS.items() if ff.startswith(n)), None)
            if not code:
                code = f"x{year}:{key}"
                unmatched.append({"year": year, "name": c["name"], "full": c["fulls"][0]})
            college_of[year][key] = code
            reg = registry.setdefault(code, {"code": code, "names": {}, "states": Counter(), "types": Counter(), "years": []})
            reg["names"][str(year)] = c["name"]
            reg["years"].append(year)
            if c.get("state"):
                reg["states"][state_fix(c["state"])] += 1
            if m:
                if m.get("state"):
                    reg["states"][state_fix(m["state"])] += 5  # MCC's own StateName counts most
                if m.get("type"):
                    reg["types"][kind_of(m["type"])] += 1
    # second pass: colleges still without a code, by their place words (marked for the owner's review)
    names_by_code, state_of = {}, {}
    for code, reg in registry.items():
        if not code.startswith("x"):
            names_by_code[code] = set().union(*(words(n) for n in reg["names"].values()))
            state_of[code] = reg["states"].most_common(1)[0][0] if reg["states"] else None
    for code in [c for c in registry if c.startswith("x")]:
        reg = registry[code]
        name = next(iter(reg["names"].values()))
        st = reg["states"].most_common(1)[0][0] if reg["states"] else None
        hit = by_words(name, st, names_by_code, state_of)
        if not hit:
            continue
        tgt = registry[hit]
        for y, n in reg["names"].items():
            tgt["names"].setdefault(y, n)
        tgt["years"] += reg["years"]
        tgt["states"].update(reg["states"])
        tgt.setdefault("review", []).append({"merged": code, "name": name, "why": "place words"})
        for y in reg["years"]:
            for k, v in college_of[y].items():
                if v == code:
                    college_of[y][k] = hit
        del registry[code]
        unmatched[:] = [u for u in unmatched if f"x{u['year']}:" not in code or u["name"] != name]
    for reg in registry.values():
        reg["state"] = reg["states"].most_common(1)[0][0] if reg["states"] else None
        if not reg["state"]:  # MCC wrote no state: the town in the college's own name says it (marked for review)
            name = " ".join(reg["names"].values()).lower()
            reg["state"] = next((st for town, st in TOWN_STATE.items() if town in name), None)
            if reg["state"]:
                reg.setdefault("review", []).append({"state": reg["state"], "why": "town in its name"})
        reg["type"] = next((t for t, _ in reg["types"].most_common() if t), None)
        reg["states"], reg["types"] = dict(reg["states"]), {k or "?": v for k, v in reg["types"].items()}
    Path("/app/plan/witcircle/part11/mcc/data/colleges.json").write_text(json.dumps(registry, ensure_ascii=False, indent=0))
    Path("/app/plan/witcircle/part11/mcc/data/college_of.json").write_text(json.dumps(college_of, ensure_ascii=False))
    Path("/app/plan/witcircle/part11/mcc/data/colleges_unmatched.json").write_text(json.dumps(unmatched, ensure_ascii=False, indent=1))
    per_year = Counter(y for r in registry.values() for y in r["years"])
    twice = [r["names"] for r in registry.values() if len(r["years"]) != len(set(r["years"]))]
    print("colleges", len(registry), "per year", dict(per_year), "without code", len(unmatched), "without state",
          sum(1 for r in registry.values() if not r["state"]), "two seats.py names on one code in a year", len(twice), twice[:5])
    print("states", Counter(r["state"] for r in registry.values()).most_common(45))


COMMON = {"government", "medical", "college", "hospital", "and", "of", "the", "institute", "sciences", "science", "research", "&", "centre",
          "center", "dental", "state", "autonomous", "university", "school", "medicine", "mc", "gmc", "india", "district", "dist"}
SPELL = {"govt": "government", "goverment": "government", "coll": "college", "med": "medical", "hosp": "hospital", "inst": "institute"}
KINDS = ("esic", "dental", "nursing", "aiims")
ALIAS = {"governmentmedicalcollege,mumbai": ("902828", "MCC's 2024 matrix writes it 'Goverment medical College Mumbai, gokuldas tejpal hospital'")}
TOWN_STATE = {"naroda": "Gujarat", "ahmed abad": "Gujarat", "pragjyotishpur": "Assam", "guwahati": "Assam", "maval": "Maharashtra",
              "chapra": "Bihar", "bagalkot": "Karnataka", "karpaga vinayaga": "Tamil Nadu", "pithoragarh": "Uttarakhand", "pitho": "Uttarakhand",
              "punyashlok ahilyadevi holkar": "Maharashtra", "datta meghe": "Maharashtra"}


# state names (and MCC's short forms of them) are not place words: they say where, not which college
COMMON |= {w for st in ("andhra pradesh arunachal assam bihar chhattisgarh goa gujarat haryana himachal jammu kashmir jharkhand "
                       "karnataka kerala madhya maharashtra manipur meghalaya mizoram nagaland odisha punjab rajasthan sikkim tamil nadu "
                       "telangana tripura uttar uttarakhand west bengal delhi puducherry chandigarh ladakh m p u up mp").split() for w in [st]}


def words(name: str) -> set:
    ws = {SPELL.get(w, w) for w in re.findall(r"[a-z]+", name.lower())}
    return ws


def by_words(name: str, state, names_by_code: dict, state_of: dict):
    """A college MCC first listed mid-season, matched by its place words to a coded name in the same state (for review)."""
    mine = words(name)
    place = mine - COMMON
    if not place:
        return None
    hits = []
    for code, ws in names_by_code.items():
        if state and state_of.get(code) and state_of[code] != state:
            continue
        if any((k in mine) != (k in ws) for k in KINDS):
            continue
        if place <= ws:
            hits.append(code)
    return hits[0] if len(hits) == 1 else None


def _common(a: str, b: str) -> str:
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return a[:n]


if __name__ == "__main__":
    main()
