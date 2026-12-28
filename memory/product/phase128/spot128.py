"""Phase 128: the human-readable 20/20 sample per TN round (next to the full-row check): each sampled last-allotted GRANK is
re-found in poppler `pdftotext -layout` text on a printed row (SNO, GRANK at the line start) whose next lines name the same college,
with the row's community (GQ / 7.5 %) or category (MQ) on it.
    cd /app/backend && python3 /app/memory/product/phase128/spot128.py"""
import gzip
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "/app/memory/product/phase128")
from tn128 import FILES  # noqa: E402

d = json.loads(gzip.open("/app/backend/data/rank/neet_state/TN.json.gz", "rt", encoding="utf-8").read())
name = {k: v["official"] for k, v in d["colleges"].items()}
RK = {"Round 1": "R1", "Round 2": "R2", "Round 3": "R3", "Stray Round": "STRAY"}
GRP = {"G75": "7.5 %", "GQ": "Government Quota", "MQ": "Management Quota"}
res = {}
for rk in ("R1", "R2", "R3", "STRAY"):
    rows = [r for r in d["rows"] if r[4] == rk]
    ok, fails = 0, []
    for r in random.Random(1280 + len(rk)).sample(rows, 20):
        fk = next(f for f, q, lb, fn, dt in FILES if RK[lb] == rk and r[2].startswith(GRP[f.split("-")[0]]))
        fn = next(fn for f, q, lb, fn, dt in FILES if f == fk)
        lines = subprocess.run(["pdftotext", "-layout", f"/tmp/p128/TN_{fn}", "-"], capture_output=True, text=True).stdout.splitlines()
        hit = False
        for i, ln in enumerate(lines):
            close = d.get("printed_ranks", {}).get("|".join(map(str, r[:5])), [str(r[5])])[0]  # a tie rank as printed (701A)
            if re.match(rf"^\s*\d+\s+{close}\s+25UG", ln):
                near = " ".join(lines[i: i + 4])
                word = r[3].split()[0] if r[3] not in ("Management Quota", "NRI") else ("MQ_" if r[3] == "Management Quota" else "NRI_")
                if name[r[0]].split(",")[0][:18] in re.sub(r"\s+", " ", near) and word in near and r[1] in near:
                    hit = True
                    break
        ok += hit
        if not hit:
            fails.append(r)
    res[rk] = {"cells": 20, "passed": ok, "failed": fails[:5]}
    print(rk, f"{ok}/20", fails[:2])
json.dump(res, open("/app/memory/product/phase128/spot_tn.json", "w"), indent=1, ensure_ascii=False)
