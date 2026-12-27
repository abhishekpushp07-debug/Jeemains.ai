"""Phase 111: Maharashtra NEET UG 2025 CAP Round 1 provisional selection list (State CET Cell) -> closing AIR per college x seat type.

Column positions come from the PDF's own header (x of "G", "Cat.", "Quota", "Code"), so a seat type is never confused with the
candidate's category. Personal fields (roll no., form no., name, gender) are read past and never stored. Output: one JSON with
per-row aggregates + validation counters. Usage: python3 mh_parse.py <pdf> <out.json>
"""
import json
import re
import sys
from collections import defaultdict

import pdfplumber

pdf, out = sys.argv[1], sys.argv[2]
agg = defaultdict(lambda: {"n": 0, "close": 0, "open": 10 ** 9})
srs, not_alloted, bad = [], 0, []
colleges = {}
with pdfplumber.open(pdf) as P:
    for pi, pg in enumerate(P.pages):
        ws = pg.extract_words()
        hx = {w["text"]: w["x0"] for w in ws if w["top"] < 200 and w["text"] in ("G", "Cat.", "Code")}
        q0 = min((w["x0"] for w in ws if w["text"] == "Quota" and w["x0"] > 300), default=None)
        if not {"G", "Cat.", "Code"} <= set(hx) or q0 is None:
            continue
        lines = defaultdict(list)
        for w in ws:
            lines[round(w["top"])].append(w)
        for top in sorted(lines):
            row = sorted(lines[top], key=lambda w: w["x0"])
            if len(row) < 4 or not row[0]["text"].isdigit() or row[0]["x0"] > 110:
                continue
            sr, air = row[0]["text"], row[1]["text"]
            if not air.isdigit():
                bad.append((pi + 1, sr, "air"))
                continue
            srs.append(int(sr))
            seat = " ".join(w["text"] for w in row if q0 - 2 <= w["x0"] < hx["Code"] - 2)
            coll = " ".join(w["text"] for w in row if w["x0"] >= hx["Code"] - 2)
            if "Choice Not Available" in " ".join(w["text"] for w in row) or not coll:
                not_alloted += 1
                continue
            m = re.match(r"^(\d{4}):(.*)$", coll)
            if not m or not seat:
                bad.append((pi + 1, sr, "college/seat", coll[:40], seat))
                continue
            code, name = m.group(1), m.group(2).strip()
            colleges[code] = name
            a = agg[(code, seat)]
            a["n"] += 1
            a["close"] = max(a["close"], int(air))
            a["open"] = min(a["open"], int(air))
        pg.flush_cache()
        if pi % 100 == 0:
            print("page", pi + 1, "rows", len(srs), flush=True)
srs.sort()
gaps = [x for x in range(srs[0], srs[-1] + 1) if x not in set(srs)] if srs else []
res = {"rows": len(srs), "allotted": sum(a["n"] for a in agg.values()), "not_allotted": not_alloted, "bad": bad[:50], "bad_count": len(bad),
       "sr_first": srs[0] if srs else None, "sr_last": srs[-1] if srs else None, "sr_gaps": gaps[:50], "sr_gap_count": len(gaps),
       "colleges": colleges, "cells": [{"code": k[0], "seat": k[1], **v} for k, v in sorted(agg.items())]}
json.dump(res, open(out, "w"), indent=1)
print("rows", res["rows"], "allotted", res["allotted"], "not", not_alloted, "bad", len(bad), "gaps", len(gaps), "colleges", len(colleges), "cells", len(agg))
