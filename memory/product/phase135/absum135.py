"""Phase 135: summarise an interleaved A/B (runs/<name>_A<i>.json / _B<i>.json) per journey: runs, median, spread, delta.
    python3 absum135.py <name>   -> runs/<name>_summary.json + a table"""
import glob
import json
import re
import statistics
import sys

NAME = sys.argv[1]
R = "/app/memory/product/phase135/runs"
side = {"A": [], "B": []}
for f in sorted(glob.glob(f"{R}/{NAME}_[AB]*.json"), key=lambda x: int(re.search(r"_[AB](\d+)\.json", x).group(1))):
    if f.endswith("_summary.json"):
        continue
    side[re.search(r"_([AB])\d+\.json", f).group(1)].append(json.load(open(f))["runs"][0])
J = [k for k in ("J1", "J2", "J3", "J4", "J5", "J6", "J7", "J8") if any(k in r for r in side["A"])]
out = {}
for k in J:
    a = [r[k]["ms"] for r in side["A"] if r.get(k, {}).get("ms") is not None]
    b = [r[k]["ms"] for r in side["B"] if r.get(k, {}).get("ms") is not None]
    ma, mb = statistics.median(a), statistics.median(b)
    spread = max(a) - min(a)
    out[k] = {"A": a, "B": b, "median_A": ma, "median_B": mb, "delta_ms": mb - ma, "delta_pct": round(100 * (mb - ma) / ma, 1), "spread_A": spread,
              "beyond_spread": abs(mb - ma) > spread, "errors": [len(side["A"]) - len(a), len(side["B"]) - len(b)],
              "api_A": round(statistics.median([len(r[k]["api"]) for r in side["A"] if "api" in r.get(k, {})]), 1),
              "api_B": round(statistics.median([len(r[k]["api"]) for r in side["B"] if "api" in r.get(k, {})]), 1)}
    o = out[k]
    print(f"{k}: A {a} med {ma} | B {b} med {mb} | {o['delta_ms']:+} ms ({o['delta_pct']:+}%) spread_A {spread} beyond={o['beyond_spread']} api {o['api_A']}->{o['api_B']}")
loads = [r["load"] for s in side.values() for r in s]
out["_load"] = loads
json.dump(out, open(f"{R}/{NAME}_summary.json", "w"), indent=1)
