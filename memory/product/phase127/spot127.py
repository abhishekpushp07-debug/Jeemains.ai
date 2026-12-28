"""Phase 127 Q-12701: the human-readable 20/20 sample per new MH round (all rows when a round has fewer than 20), next to the
full-row check: each sampled closing AIR is re-found in poppler `pdftotext -layout` text on a printed row with the same college
code and seat type, and no printed row of that college + seat type has a larger AIR.
    cd /app/backend && python3 /app/memory/product/phase127/spot127.py"""
import gzip
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "/app/memory/product/phase127")
from mh127 import ROUNDS, seat_of  # noqa: E402

d = json.loads(gzip.open("/app/backend/data/rank/neet_state/MH_p127.json.gz", "rt", encoding="utf-8").read())
res = {}
for key, label, url, pj, title, dated in ROUNDS:
    pdf = "/tmp/p127/" + pj.replace("parsed_", "").replace(".json", "") + ".pdf"
    if subprocess.run(["test", "-f", pdf]).returncode:
        pdf = pdf.replace(".pdf", ".pdf.pdf")
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    rows = [r for r in d["rows"] if r[4] == key]
    sample = random.Random(1271).sample(rows, min(20, len(rows)))
    best = {}
    for ln in txt.splitlines():
        m = re.match(r"^\s*\d+\s+(\d+)\s+\d{10}\s", ln)
        cm = re.search(r"\s(\d{4}):", ln)
        if m and cm:
            for r in sample:
                if r[0] == cm.group(1) and re.search(r"\s" + re.escape(r[3]) + r"(\s*\((EMD|EMR)\))?\s+\d{4}:", re.sub(r"\s+", " ", ln[:cm.end()])):
                    best[(r[0], r[3])] = max(best.get((r[0], r[3]), 0), int(m.group(1)))
    ok = [r for r in sample if best.get((r[0], r[3])) == r[5]]
    res[key] = {"cells": len(sample), "passed": len(ok), "failed": [r for r in sample if r not in ok][:5]}
    print(key, f"{len(ok)}/{len(sample)}")
json.dump(res, open("/app/memory/product/phase127/spot_mh.json", "w"), indent=1)
