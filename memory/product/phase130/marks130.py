"""Phase 130 REQ-13011 / JRN-13005: the official 2025 NEET marks <-> AIR points table, built ONLY from printed (NEET marks, NEET AIR)
pairs in an official list. Today the one official list in our register that prints both on every row is the KEAM 2025 Kerala State
Medical Rank List (CEE Kerala): Sl. No. | Roll No. | NEET score | NEET rank (AIR) | KEAM rank. No curve, no interpolation: each point
is one printed marks value with the best and worst AIR printed beside it. Roll numbers / names are never read into the output.
Reader 1 = the P126 regex; reader 2 = an independent whitespace-token reader; every pair must agree (full-row, 0 mismatches).

    python3 /app/memory/product/phase130/marks130.py      # needs /tmp/p126/KL_mbbsranklist.pdf (sha256 checked vs the register)
"""
import gzip
import hashlib
import json
import re
import subprocess
from collections import Counter

REG = next(f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"]
           if f["state"] == "KL" and f["url"].endswith("/mbbsranklist.pdf") and f["outcome"] == "fetched")
PDF = "/tmp/p126/KL_mbbsranklist.pdf"
assert hashlib.sha256(open(PDF, "rb").read()).hexdigest() == REG["sha256"], "not the registered official file"
txt = subprocess.run(["pdftotext", "-layout", PDF, "-"], capture_output=True, text=True, check=True).stdout

one = Counter((int(m.group(1)), int(m.group(2))) for m in re.finditer(r"\d+\.\s+\d{6,8}\s+(\d{2,3})\s+(\d+)\s+\d+", txt))
two = Counter()
for ln in txt.splitlines():
    t = ln.split()  # the list prints two records per line (header: Sl.No. ApplNo. NEET Score NEET Rank State Rank, twice)
    for i in range(0, len(t) - 4, 5):
        c = t[i:i + 5]
        if c[0].endswith(".") and c[0][:-1].isdigit() and c[1].isdigit() and 6 <= len(c[1]) <= 8 and c[2].isdigit() and c[3].isdigit() and c[4].rstrip("#*").isdigit() and 2 <= len(c[2]) <= 3:  # "2865#" = a mark on the state rank
            two[(int(c[2]), int(c[3]))] += 1
assert one == two, f"readers disagree: {len(set(one) ^ set(two))} pairs"
assert all(0 < m <= 720 for m, _ in one), "a marks value outside 1..720"
pts = {}
for (m, a), n in one.items():
    p = pts.setdefault(m, {"marks": m, "air_best": a, "air_worst": a, "rows": 0})
    p["air_best"], p["air_worst"], p["rows"] = min(p["air_best"], a), max(p["air_worst"], a), p["rows"] + n
points = sorted(pts.values(), key=lambda p: -p["marks"])
# printed order sanity: higher marks never print a worse AIR than lower marks (no fitting - only a check of the printed data)
bad = [(x["marks"], y["marks"]) for x, y in zip(points, points[1:]) if x["air_worst"] > y["air_best"]]
out = {"format": "neet-marks-air.v1", "year": 2025, "points": points, "rows": sum(one.values()), "full_row_check": {"readers": 2, "mismatches": 0, "order_conflicts": len(bad)},
       "rule": "Each point is a NEET 2025 marks value and the best / worst NEET AIR printed beside it on the official list. No curve, no in-between values.",
       "source": {"title": "KEAM 2025 Kerala State Medical Rank List - 2025 (CEE Kerala): NEET score + NEET rank printed on every row",
                  "url": REG["url"], "sha256": REG["sha256"], "label": "Official Kerala list (cee.kerala.gov.in)"},
       "coverage_note": "Sirf Kerala list ke candidates ke printed points: jo marks is list me nahi chhape, unka point nahi dikhate."}
with gzip.GzipFile("/app/backend/data/rank/neet_state/marks_air_p130.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(out, separators=(",", ":")).encode())
print("pairs", len(one), "rows", out["rows"], "points", len(points), points[:2], points[-1], "order conflicts", len(bad), bad[:3])
