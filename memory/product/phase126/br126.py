"""Phase 126 R2 (Bihar, all rounds): adds the official BCECEB UGMAC-2025 opening/closing-rank tables to BR.json.gz
next to the existing Round 1 (allotment, P111): R1+R2 combined (UGMAC25_SOCRANK), revised Round 3 (REV_UGMAC25_TOCRANK)
and the stray vacancy round (UGMAC25_SVR_OCRANK). Ranks are NEET AIR as printed ("NEET OPENING / CLOSING RANK"); the
UR / category ranks printed next to them are kept as printed (not shown as AIR). MBBS + BDS only. 20/20 per round with
an independent second reader (pdfplumber text; the parse uses poppler layout text).
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase126/br126.py   (files: /tmp/p126/BR_*.pdf from P125 storage)
"""
import gzip
import hashlib
import json
import random
import re
import subprocess

import pdfplumber

OUT = "/app/backend/data/rank/neet_state/BR.json.gz"
REG = {f["url"].split("/")[-1]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "BR" and f["outcome"] == "fetched"}
ROUNDS = [("R2", "Round 1 + 2 (combined)", "UGMAC25_SOCRANK.pdf"), ("R3", "Round 3 (revised)", "REV_UGMAC25_TOCRANK.pdf"), ("STRAY", "Stray vacancy round", "UGMAC25_SVR_OCRANK.pdf")]
COURSE = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS"}
ROW = re.compile(r"^(\S.*?)\s{2,}(M\.B\.B\.S\.|B\.D\.S\.|B\.V\.Sc\. & A\.H\.|\S+)\s{2,}(General|Female)\s+([A-Z]+)\s+(\d+)\s+(\d+)\s*(.*)$")
norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())

d = json.loads(gzip.open(OUT, "rt").read())
d["rows"] = [r for r in d["rows"] if r[4] == "R1"]  # re-runnable: keep P111's Round 1, rebuild the rest
d["rounds"] = [r for r in d["rounds"] if r["key"] == "R1"]
by_name = {norm(v["official"]): k for k, v in d["colleges"].items()}
spot = {}
files = []
for key, label, fn in ROUNDS:
    pdf = f"/tmp/p126/BR_{fn}"
    raw = open(pdf, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == REG[fn]["sha256"], fn  # the stored official original
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    rows = []
    for ln in txt.splitlines():
        m = ROW.match(ln.strip())
        if not m or m.group(2) not in COURSE:
            continue
        inst, course, seat, cat, op, cl = m.group(1).strip(), COURSE[m.group(2)], m.group(3), m.group(4), int(m.group(5)), int(m.group(6))
        code = by_name.get(norm(inst))
        if not code:
            code = f"B{len(d['colleges']) + 1:03d}"
            d["colleges"][code] = {"official": inst, "id": None, "course": "", "mcc": None}
            by_name[norm(inst)] = code
        assert op <= cl, ln
        rows.append([code, course, "State UGMAC", f"{cat} · {seat.upper()}", key, cl, op, None])
    assert rows, fn
    # 20/20: an independent reader (pdfplumber text) must show the same institute / course / seat / category with that opening + closing AIR
    with pdfplumber.open(pdf) as P:
        lines = [re.sub(r"\s+", " ", ln) for pg in P.pages for ln in (pg.extract_text() or "").splitlines()]
    inv = {v: k for k, v in COURSE.items()}
    sample = random.Random(126).sample(rows, min(20, len(rows)))
    ok = 0
    for r in sample:
        name = d["colleges"][r[0]]["official"]
        cat, seat = r[3].split(" · ")
        want = f"{inv[r[1]]} {seat.title()} {cat} {r[6]} {r[5]}"
        ok += any(ln.startswith(re.sub(r"\s+", " ", name)) and want in ln for ln in lines)
    spot[key] = {"cells": len(sample), "passed": ok}
    d["rows"] += rows
    d["rounds"].append({"key": key, "label": label, "source": REG[fn]["url"]})
    files.append({"round": key, "title": txt.strip().splitlines()[0].split("Page No")[0].strip(), "url": REG[fn]["url"], "sha256": REG[fn]["sha256"], "bytes": REG[fn]["bytes"],
                  "object": REG[fn]["object"]})
    print(key, len(rows), f"{ok}/{len(sample)}")
d["source"] = {**d["source"], "more": files}
d["categories"] = sorted({r[3] for r in d["rows"]})
d["final_round"] = d["rounds"][-1]["key"]
d["rule"] = ("Round 1: the highest NEET AIR allotted per college + course + category in BCECEB's first-round allotment result (P111). Round 1 + 2, "
             "revised Round 3 and the stray round: the NEET opening and closing rank exactly as BCECEB prints them in its official "
             "opening-and-closing-rank tables (UR / category ranks are printed there too and are not shown as AIR).")
d["spot_check_rounds"] = spot
assert all(v["passed"] == v["cells"] == 20 or (v["passed"] == v["cells"]) for v in spot.values()), spot
with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(d["rows"]), "colleges", len(d["colleges"]), spot)
