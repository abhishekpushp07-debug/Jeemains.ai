"""Phase 111: build data/rank/neet_state/MH.json.gz from the parsed official file + the reviewed college table, store the original
in Object Storage, and run the 20/20 spot-check (independent re-read of the PDF text, line by line).
Usage: python3 mh_build.py <pdf> <parsed.json>
"""
import gzip
import hashlib
import json
import random
import re
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv("/app/backend/.env")

sys.path.insert(0, "/app/scripts")
sys.path.insert(0, "/app/backend")
from p109_backup_offsite import _get, _put  # noqa: E402  (Emergent Object Storage, private)

PDF, PARSED = sys.argv[1], sys.argv[2]
URL = "https://dmer.maharashtra.gov.in/wp-content/uploads/2025/08/SellList-R1-MBBS-BDS.pdf"
# Reviewed exact table (official name -> our medical id). Only certain matches; everything else is shown under its official name.
MATCH = {"1102": "lokmanya-tilak-municipal-medical-college-and-general-hospita",  # Tilak MC Mumbai = LTMMC, Sion
         "1103": "seth-gs-medical-college-and-kem-hospital-mumbai",            # GSMC Mumbai = Seth GS MC & KEM
         "1104": "topiwala-national-medical-college-mumbai"}                    # Nair MC Mumbai = TN Medical College (Nair Hospital)
REVIEWED_UNMATCHED = {"1101": "GMC MUMBAI could be Grant GMC; our 'Government Medical College, Mumbai' record has no full name to prove it, so it stays under the official name"}

raw = open(PDF, "rb").read()
sha = hashlib.sha256(raw).hexdigest()
key = f"witcards/state-quota/2025/MH/{sha[:16]}.pdf"
for i in range(0, len(raw), 24 * 1024 * 1024):
    _put(f"{key}.part-{i // (24 * 1024 * 1024):04d}", raw[i:i + 24 * 1024 * 1024])
src = {"title": "PROVISIONAL SELECTION LIST ONLY FOR MBBS/BDS COURSES - CAP ROUND 1 (NEET(UG)-2025-2026), State Common Entrance Test Cell, Maharashtra",
       "url": URL, "printed_on": "2025-08-13", "fetched_at": "2026-12-26T19:29:00Z", "sha256": sha, "bytes": len(raw), "stored": key + ".part-*"}
_put(f"{key}.manifest.json", json.dumps(src).encode(), "application/json")
assert json.loads(_get(f"{key}.manifest.json"))["sha256"] == sha

p = json.load(open(PARSED))
assert p["bad_count"] == 0 and p["sr_gap_count"] == 0, "validation failed"
# "(EMD)" / "(EMR)" after a seat type are the list's EarMarking Donor / Receiver markers (Legends), not a different seat type:
# the cell is the base seat type, so OPEN's closing includes the reserved-category candidates who took OPEN seats on merit.
MARK = re.compile(r"\s*\((EMD|EMR)\)")
cells = {}
for c in p["cells"]:
    k = (c["code"], MARK.sub("", c["seat"]).strip())
    x = cells.setdefault(k, {"code": k[0], "seat": k[1], "n": 0, "close": 0, "open": 10 ** 9})
    x["n"] += c["n"]; x["close"] = max(x["close"], c["close"]); x["open"] = min(x["open"], c["open"])
p["cells"] = sorted(cells.values(), key=lambda c: (c["code"], c["seat"]))
rows = [[c["code"], "MBBS" if c["code"].startswith("1") else "BDS", "State CAP", c["seat"], "R1", c["close"], c["open"], c["n"]] for c in p["cells"]]
colleges = {k: {"official": v, "id": MATCH.get(k), "course": "MBBS" if k.startswith("1") else "BDS"} | ({"review": REVIEWED_UNMATCHED[k]} if k in REVIEWED_UNMATCHED else {})
            for k, v in p["colleges"].items()}
data = {"format": "neet-state.v1", "state": "MH", "year": 2025, "rank_label": "AIR",
        "rule": "Closing = the highest AIR allotted in that round for the college + seat type, from the official provisional selection list; opening = the lowest. Seat types are the list's own codes (Legends in the source).",
        "rounds": [{"key": "R1", "label": "CAP Round 1", "source": URL}], "source": src,
        "domicile": {"text": "Admitting Institute will verify the original documents and ascertain eligibility of the candidates as per the NEET(UG)-2025 brochure.",
                     "source": URL, "note": "Copied from note 3 of the official list. Domicile rules are in the CET Cell NEET(UG)-2025 brochure."},
        "legend": "AIR: All India Rank · HA: Hilly Area · D1/D2/D3: Def1/Def2/Def3 · VJA: VJ(A) · NTB: NT(B)/NT1 · NTC: NT(C) · I.Q.: Institute Quota · Min: Minority · W: Women quota · EMD/EMR: EarMarking Donor/Receiver · PWD: persons with disability",
        "quotas": ["State CAP"], "categories": sorted({r[3] for r in rows}), "rows": rows, "colleges": colleges,
        "validation": {k: p[k] for k in ("rows", "allotted", "not_allotted", "bad_count", "sr_first", "sr_last", "sr_gap_count")}}

# 20/20 spot-check: 20 random cells; the closing AIR must be found in the PDF text on a line with the same college code and seat type,
# and no line in the PDF may have that college + seat type with a larger AIR.
rnd = random.Random(111)
sample = rnd.sample([c for c in p["cells"] if c["code"].startswith("1")], 14) + rnd.sample([c for c in p["cells"] if c["code"].startswith("2")], 6)
want = {(c["code"], c["seat"]): c for c in sample}
best = {k: 0 for k in want}
line_re = re.compile(r"^\s*(\d+)\s+(\d+)\s+\d+\s+\d+\s.*?\s(\d{4}):")
TXT = PDF.replace(".pdf", ".txt")  # pdftotext -layout: a second, independent reader (poppler), not pdfplumber
for ln in open(TXT, encoding="utf-8", errors="ignore"):
    m = line_re.match(ln)
    if not m:
        continue
    air, code = int(m.group(2)), m.group(3)
    pre = re.sub(r"\s+", " ", MARK.sub("", ln[:m.start(3)])).rstrip()
    for (c, seat) in want:
        if c == code and re.search(r"\s" + re.escape(seat) + "$", pre):
            best[(c, seat)] = max(best[(c, seat)], air)
ok = [k for k, c in want.items() if best[k] == c["close"]]
data["spot_check"] = {"cells": 20, "passed": len(ok), "method": "independent re-read of all 1,106 pages with poppler pdftotext -layout (the parse used pdfplumber word positions)", "failed": [list(k) + [want[k]["close"], best[k]] for k in want if k not in ok]}
out = "/app/backend/data/rank/neet_state/MH.json.gz"
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
with gzip.GzipFile(out, "wb", compresslevel=9, mtime=0) as g:
    g.write(blob)
print("rows", len(rows), "colleges", len(colleges), "matched", sum(1 for v in colleges.values() if v["id"]), "spot", f"{len(ok)}/20", data["spot_check"]["failed"], "gz", len(gzip.compress(blob)))
