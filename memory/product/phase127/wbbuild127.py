"""Phase 127 (REQ-12703/12705/12706/12707/12711): build data/rank/neet_state/WB.json.gz from the wb127.py checkpoints (aggregates
only) and spot-check 20 rows per round with a second reader (poppler `pdftotext -layout` on the page the last allotted rank sits
on: the AIR, the course and the quota re-found on one printed row, the institute's first word next to it).
WB.json.gz is a NEW file: it is served only once the P127 flag turns West Bengal ON.
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase127/wbbuild127.py
"""
import gzip
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "/app/memory/product/phase127")
from wb127 import CK, REG, RN, fn_of  # noqa: E402

OUT = "/app/backend/data/rank/neet_state/WB.json.gz"


def fdate(pdf):
    m = re.search(r"CreationDate:\s+\w+ (\w+)\s+(\d+) [\d:]+ (\d{4})", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout)
    return f"file dated {int(m.group(2)):02d}-{'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split().index(m.group(1)) + 1:02d}-{m.group(3)}"


def clean_cat(c):
    return c.replace("(Non- Creamy", "(Non-Creamy")  # a printed "Non-" + line break inside the cell


names, rows, spot, files = {}, [], {}, []
for key, label, rk in RN:
    st = json.load(open(f"{CK}/{key}.json"))
    assert st["next"] == st.get("pages", st["next"]) and st["bad"] == 0, key
    for k in st["agg"]:
        names.setdefault(k.split("\t")[0], None)
codes = {n: f"WB{i + 1:02d}" for i, n in enumerate(sorted(names))}
for key, label, rk in RN:
    reg = REG[rk]
    st = json.load(open(f"{CK}/{key}.json"))
    got = []
    for k, (mx, page, mn, n) in st["agg"].items():
        inst, course, quota, cat = k.split("\t")
        got.append((codes[inst], course, quota, clean_cat(cat), key, mx, mn, n, page, inst))
    rows += [list(g[:8]) for g in got]
    ok, fails = 0, []
    for g in random.Random(1270 + int(key[1])).sample(got, 20):
        code, course, quota, cat, _, mx, _, _, page, inst = g
        lines = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), fn_of(reg), "-"], capture_output=True, text=True).stdout.splitlines()
        hit = False
        for i, ln in enumerate(lines):
            m = re.match(rf"^\s*\d\s+{mx}\s+[\d-]+\s", ln)  # choice no. is "-" for a retained seat
            if m and re.search(rf"\b{course}\b", ln) and quota.split()[0] in ln:
                near = " ".join(lines[max(0, i - 2): i + 4])
                hit = inst.split()[0].strip(",.") in near
                break
        ok += hit
        if not hit:
            fails.append([code, course, quota, cat, mx, page])
    spot[key] = {"cells": 20, "passed": ok, "fails": fails}
    files.append({"round": key, "title": f"WBMCC UG Medical & Dental Counselling 2025: Provisional Seat Allotment Result {label}", "url": reg["url"],
                  "sha256": reg["sha256"], "bytes": reg["bytes"], "pages": reg["pages"], "object": reg["object"]})
    print(key, "rows", len(got), f"{ok}/20", fails)

cats = ["UR", "UR PwD", "EWS", "OBC-A (Non-Creamy Layer)", "OBC-A (Non-Creamy Layer) PwD", "OBC-B (Non-Creamy Layer)", "OBC-B (Non-Creamy Layer) PwD",
        "OBC (Non-Creamy Layer)", "SC", "SC PwD", "ST", "ST PwD"]
have = {r[3] for r in rows}
assert have <= set(cats), have - set(cats)
data = {"format": "neet-state.v1", "state": "WB", "year": 2025, "rank_label": "AIR", "close_label": "Last rank allotted",
        "rule": "Last rank allotted: the highest NEET AIR holding a seat per institute + course + allotted quota + allotted category in WBMCC's official "
                "provisional seat allotment result of that round (interpreted from the candidate-wise list; Rounds 2-3 include retained and upgraded seats). "
                "Quota and category names as WBMCC prints them.",
        "rounds": [{"key": k, "label": lb, "source": REG[rk]["url"], "line": f"Last rank allotted · {lb} · official allotment list",
                    "title": f"WBMCC · {lb} · 2025 · Provisional Seat Allotment Result", "dated": fdate(fn_of(REG[rk]))} for k, lb, rk in RN],
        "final_round": "R3",
        "source": {"title": "WBMCC · UG Medical & Dental Counselling 2025 · Provisional Seat Allotment Results (Round 1, 2, 3)",
                   "url": "https://wbmcc.nic.in/ug-medical-dental-counselling/ugmedical-archive-2025/", "label": "Official WBMCC (wbmcc.nic.in)", "files": files},
        "domicile": {"text": "", "source": "https://wbmcc.nic.in/ug-medical-dental-counselling/", "note": "Domicile rules: WBMCC's official 2025 information bulletin."},
        "legend": "UR = Unreserved · EWS · OBC-A / OBC-B (Non-Creamy Layer) · SC · ST · PwD (as printed by WBMCC)",
        "quotas": [q for q in ("State Quota", "Private Management Quota", "NRI Quota") if any(r[2] == q for r in rows)],
        "rows": rows, "colleges": {c: {"official": n, "id": None, "mcc": None} for n, c in codes.items()},
        "categories": [c for c in cats if c in have], "validation": {"rows": len(rows), "candidate_rows_read": {k: json.load(open(f"{CK}/{k}.json"))["rows"] for k, _, _ in RN}},
        "spot_check_rounds": {k: {"cells": v["cells"], "passed": v["passed"]} for k, v in spot.items()},
        "spot_check": {"cells": 60, "passed": sum(v["passed"] for v in spot.values()),
                       "method": "build: pdfplumber table cells, page by page; check: poppler pdftotext -layout on the page holding each last allotted rank"}}
with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(rows), "colleges", len(codes), {k: v["passed"] for k, v in spot.items()})
