"""Merge load118 shard outputs into one stage row (exact p95 from the raw samples)."""
import json
import sys


def pct(xs, q):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 1) if xs else None


outs = [json.load(open(f)) for f in sys.argv[1:]]
raw: dict = {}
for o in outs:
    for k, v in o["raw"].items():
        raw.setdefault(k, []).extend(v)
allms = [x for v in raw.values() for x in v]
errs = sum(o["errors"] for o in outs)
print(json.dumps({"users": sum(o["users"] for o in outs), "rps": round(sum(o["rps"] for o in outs), 1), "requests": len(allms), "errors": errs,
                  "error_pct": round(100 * errs / max(1, len(allms)), 3), "p50": pct(allms, .5), "p95": pct(allms, .95), "p99": pct(allms, .99),
                  "by_action_p95": {k: pct(v, .95) for k, v in sorted(raw.items())}}))
