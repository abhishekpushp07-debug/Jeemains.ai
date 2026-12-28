# T1 iteration 113 (P128): compare every served TN row (MBBS + BDS) with the independent second reader's aggregates.
import json
import os

import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
B = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api/rank/neet/state"
OUT = "/tmp/t1p128"
RND = {"GQ-R2": "R2", "GQ-R3": "R3", "G75-R2": "R2", "MQ-R1": "R1", "MQ-R2": "R2", "MQ-S": "STRAY"}
mine = {}
for key, rnd in RND.items():
    a = json.load(open(f"{OUT}/agg_{key}.json"))["agg"]
    for k, (mx, mn, n) in a.items():
        college, course, prefix, comm, cat = k.split("\t")
        cat = "" if cat in ("OF", "AND") else ("NRI" if cat == "NRI NRI" else cat)
        if key.startswith("G75"):
            q, c = "7.5 % Govt school reservation", comm
        elif key.startswith("GQ"):
            q, c = "Government Quota" + (" · A1 (ESIC)" if prefix == "A1" else ""), cat or comm
        else:
            q, c = "Management Quota" + (" · NRI" if prefix == "NRI" else ""), cat or ("NRI" if prefix == "NRI" else "Management Quota")
        kk = (college, course, q, c, rnd)
        o = mine.get(kk)
        rk = lambda r: (int(r.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")), r.lstrip("0123456789"))
        mine[kk] = [mx, mn, n] if not o else [max(o[0], mx, key=rk), min(o[1], mn, key=rk), o[2] + n]
served = {}
for course in ("MBBS", "BDS"):
    d = requests.get(B, params={"state": "TN", "course": course}, timeout=30).json()
    pr = d.get("printed_ranks") or {}
    if os.environ.get("T1_USE_FILE_PR"):  # fallback: printed_ranks from TN.json.gz when the API does not send them
        import gzip
        pr = json.load(gzip.open("/app/backend/data/rank/neet_state/TN.json.gz")).get("printed_ranks", {})
    print(course, "api printed_ranks:", len(d.get("printed_ranks") or {}), "using:", len(pr))
    for r in d["rows"]:
        cl, op = pr.get("|".join(map(str, r[:5])), [str(r[5]), str(r[6])])
        served[(d["colleges"][r[0]]["official"], r[1], r[2], r[3], r[4])] = [cl, op, r[7]]
by_round = {}
mism = []
for k, v in served.items():
    s = by_round.setdefault(k[4], {"served": 0, "close_ok": 0, "open_ok": 0, "count_ok": 0, "missing": 0})
    s["served"] += 1
    m = mine.get(k)
    if not m:
        s["missing"] += 1
        mism.append(("missing_in_pdf", k, v))
        continue
    s["close_ok"] += m[0] == v[0]
    s["open_ok"] += m[1] == v[1]
    s["count_ok"] += m[2] == v[2]
    if m != list(v):
        mism.append(("diff", k, v, m))
extra = [k for k in mine if k not in served]
print(json.dumps(by_round, indent=0))
print("served", len(served), "mine", len(mine), "extra_in_pdf_not_served", len(extra))
for x in mism[:15]:
    print(x)
for x in extra[:10]:
    print("extra", x, mine[x])
json.dump({"by_round": by_round, "mismatches": [list(map(str, x)) for x in mism], "extra": [list(x) for x in extra]}, open(f"{OUT}/compare.json", "w"))
