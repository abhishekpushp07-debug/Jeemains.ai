"""Root (29 Dec): MP Mop-up two-row seat groups shown as printed (never combined). Full-row check of the SERVED API against the poppler
second reader: every row's closing / opening as the app shows it (the printed_ranks text for a two-row group: both values, in printed
order) must equal the printed rows.
    cd /app/backend && python3 /app/memory/product/phase129/fullcheck_mp_served.py"""
import gzip
import json
import sys

import httpx

sys.path.insert(0, "/app/memory/product/phase129")
from mpbuild129 import ROUNDS, second  # noqa: E402

d = json.loads(gzip.open("/app/backend/data/rank/neet_state/MP.json.gz", "rt", encoding="utf-8").read())
num = lambda t: [int(x.replace(",", "")) for x in t.replace(" (do rows printed)", "").split(" · ")]
served = {}
for course in ("MBBS", "BDS"):
    for cat in d["categories"]:
        j = httpx.get("http://localhost:8001/api/rank/neet/state", params={"state": "MP", "course": course, "category": cat}, timeout=30).json()
        if j["status"] != "ok":
            continue
        pr = j.get("printed_ranks", {})
        for r in j["rows"]:
            k = "|".join(map(str, r[:5]))
            served[tuple(r[:5])] = (tuple(num(pr[k][0])), tuple(num(pr[k][1]))) if k in pr else ((r[5],), (r[6],))
assert len(served) == len(d["rows"]), (len(served), len(d["rows"]))
out = {}
for key, label, url in ROUNDS:
    sec = second(url)
    printed = {(*k, key): (tuple(x[0] for x in v), tuple(x[1] for x in v)) for k, v in sec.items()}
    mine = {k: v for k, v in served.items() if k[4] == key}
    mis = [[list(k), mine.get(k), printed.get(k)] for k in set(mine) | set(printed) if mine.get(k) != printed.get(k)]
    out[key] = {"served": len(mine), "printed": len(printed), "two_row_groups": sum(len(v[0]) > 1 for v in mine.values()), "mismatches": len(mis), "examples": mis[:5]}
    print(key, {k: v for k, v in out[key].items() if k != "examples"})
json.dump(out, open("/app/memory/product/phase129/fullcheck_mp_served.json", "w"), indent=1)
