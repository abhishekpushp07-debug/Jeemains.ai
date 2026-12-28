"""Phase 132 REQ-13202..13204: consistency lists over every served official cell, each item with its review outcome.
  A. closing < opening (a printed row whose closing AIR is better than its opening)
  B. a later round stricter than an earlier one (same college + course + quota + category, closing gets better later)
  C. per-category allotted totals vs a stored official seat matrix (> 5 %)
  D. official value vs the owner's andaza for the same cell (outside the range by > 15 %) - internal list, official stays served
Review rule: rankcheck132 proves every listed value equals its printed PDF row (full-row, 0 mismatches), so an item is KEPT
"printed so" when rankcheck.json says the state is clean; otherwise it is HELD. Output: phase132/consistency.json.
    cd /app/backend && python3 /app/memory/product/phase132/consistency132.py"""
import gzip
import json
import sys

sys.path.insert(0, "/app/backend")
from features.rank import neet_state_engine as eng  # noqa: E402

P, D = "/app/memory/product", "/app/backend/data/rank/neet_state"
FILES = {"MH": "MH_p127", "BR": "BR_p126", "KL": "KL", "WB": "WB", "TN": "TN", "MP": "MP", "PB": "PB", "DL": "DL_p130", "RJ": "RJ_p130b"}
rc = json.load(open(f"{P}/phase132/rankcheck.json"))
clean = {st: v["mismatches"] == 0 for st, v in rc["totals"].items()}
out = {"A_close_lt_open": [], "B_later_stricter": [], "C_seat_matrix": {}, "D_official_vs_andaza": []}
for st, f in FILES.items():
    d = json.loads(gzip.open(f"{D}/{f}.json.gz", "rt", encoding="utf-8").read())
    keys = [r["key"] for r in d["rounds"]]
    name = lambda c: d["colleges"].get(c, {}).get("official", c)
    outcome = "kept: printed so (full-row equal to the PDF row)" if clean.get(st) else "HELD: state not clean in rankcheck"
    cells = {}
    for r in d["rows"]:
        if r[6] is not None and r[5] < r[6]:
            out["A_close_lt_open"].append({"state": st, "college": name(r[0]), "course": r[1], "quota": r[2], "cat": r[3], "round": r[4], "close": r[5], "open": r[6], "review": outcome})
        cells.setdefault((r[0], r[1], r[2], r[3]), {})[r[4]] = r[5]
    for (c, co, q, ca), rv in cells.items():
        seq = sorted(rv.items(), key=lambda x: keys.index(x[0]))
        for (k1, v1), (k2, v2) in zip(seq, seq[1:]):
            if v2 < v1:
                out["B_later_stricter"].append({"state": st, "college": name(c), "course": co, "quota": q, "cat": ca, "from": [k1, v1], "to": [k2, v2],
                                                "review": outcome + "; a later round's last allotted rank is lower when seats are taken by upgrades (MCC/state rule)"})
    out["C_seat_matrix"][st] = "no official seat matrix stored for this state's 2025 allotments - nothing to compare (listed in gap_list.md)"
    # D: the doc's cells joined only through the reviewed table, same category labels, round span
    m = eng._match().get(st, {})
    for a in eng._doc()["cells"]:
        if a["state"] != st or not m.get(f"{a['college']}|{a['city']}"):
            continue
        code = m[f"{a['college']}|{a['city']}"]
        span = eng._span(a["round"], keys)
        for lab in eng.DOC_TO_STATE.get(st, {}).get(a["category"], []):
            for (c, co, q, ca), rv in cells.items():
                if c == code and co == a["course"] and ca == lab and (st != "TN" or q.startswith("Government Quota")):
                    vals = [v for k, v in rv.items() if k in span]
                    if not vals:
                        continue
                    v = max(vals)
                    if v < a["low"] * 0.85 or v > a["high"] * 1.15:
                        out["D_official_vs_andaza"].append({"state": st, "college": name(c), "course": co, "quota": q, "cat": ca, "official_max_in_span": v,
                                                            "andaza": [a["low"], a["high"], a["round"]], "review": "official stays served (andaza never in this cell)"})
summary = {k: (len(v) if isinstance(v, list) else len(v)) for k, v in out.items()}
by_state = {k: {} for k in ("A_close_lt_open", "B_later_stricter", "D_official_vs_andaza")}
for k in by_state:
    for x in out[k]:
        by_state[k][x["state"]] = by_state[k].get(x["state"], 0) + 1
json.dump({"summary": summary, "by_state": by_state, **out}, open(f"{P}/phase132/consistency.json", "w"), indent=1, ensure_ascii=False)
print(summary, by_state, "held:", sum(1 for k in ("A_close_lt_open", "B_later_stricter") for x in out[k] if x["review"].startswith("HELD")))
