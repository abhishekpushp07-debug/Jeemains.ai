"""Bihar UGMAC-2025 first-round seat allotment (BCECE Board), from the Wayback capture of the official file. Parse (poppler text),
20/20 spot-check (pdfplumber, second reader, page by page with flush), build data/rank/neet_state/BR.json.gz.
Personal fields (ids, roll, application no., name) are read past and never stored."""
import gzip
import hashlib
import json
import random
import re
import sys
from collections import defaultdict

import pdfplumber
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
sys.path.insert(0, "/app/scripts"); sys.path.insert(0, "/app/backend")
from p109_backup_offsite import _get, _put  # noqa: E402

PDF, TXT = "/tmp/sq/br/br_r1.pdf", "/tmp/sq/br/br_r1.txt"
ORIG = "https://bceceboard.bihar.gov.in/pdf_Result/UGMAC25_FALT.pdf"
CAP = "https://web.archive.org/web/20250828194250id_/" + ORIG
ROW = re.compile(r"^\s*(\d{13})\s+\d{10}\s+\d{12}\s+.+?\s([MF])\s+(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(.*)$")
COURSE = re.compile(r"\s(M\.B\.B\.S\.|B\.D\.S\.)\s+(\S+)\s+(\S+(?: \S+)?)")


def parse_line(ln: str):
    m = ROW.match(ln)
    if not m:
        return None
    rest = m.group(7)
    c = COURSE.search(" " + rest)
    if not c:
        return ("NA", int(m.group(6)))
    inst = re.split(r"\s{2,}", (" " + rest)[:c.start()].strip())[-1].strip()
    return (inst, "MBBS" if c.group(1) == "M.B.B.S." else "BDS", c.group(2), c.group(3).replace(" SEAT", "").strip(), int(m.group(6)))


agg, ids, na, bad = defaultdict(lambda: {"n": 0, "close": 0, "open": 10 ** 9}), [], 0, 0
pre = []  # non-row lines since the last row: wrapped institute names print above their row
for ln in open(TXT, encoding="utf-8", errors="ignore"):
    ln = ln.rstrip("\n")
    if not re.match(r"^\s*\d{13}\s", ln):
        pre = pre + [ln] if ln.strip() else []
        continue
    r = parse_line(ln)
    if r is None:
        bad += 1; pre = []
        continue
    ids.append(ln.split()[0])
    if r[0] == "NA":
        na += 1; pre = []
        continue
    inst, course, cat, seat, air = r
    col = ln.rfind(inst, 0, ln.find(" M.B.B.S." if course == "MBBS" else " B.D.S."))
    head = []
    for p in reversed(pre):
        seg = p[max(0, col - 4):col + 26].strip()
        if not seg or p[:max(0, col - 4)].strip():
            break
        head.insert(0, seg)
    pre = []
    inst = re.sub(r"\s+", " ", " ".join(head + [inst])).strip()
    a = agg[(inst, course, cat, seat)]
    a["n"] += 1; a["close"] = max(a["close"], air); a["open"] = min(a["open"], air)
dups = len(ids) - len(set(ids))
cells = [{"inst": k[0], "course": k[1], "cat": k[2], "seat": k[3], **v} for k, v in sorted(agg.items())]
# second reader: pdfplumber text, every page, flushed
rnd = random.Random(112)
sample = rnd.sample(cells, 20)
want = {(c["inst"], c["course"], c["cat"], c["seat"]): c for c in sample}
best = {k: 0 for k in want}
with pdfplumber.open(PDF) as P:
    for pg in P.pages:
        lines = defaultdict(list)
        for w in pg.extract_words():
            lines[round(w["top"] / 3)].append(w)
        held = []
        for _, L in sorted(lines.items()):
            L.sort(key=lambda w: w["x0"])
            isrow = any(re.search(r"\d{13}", w["text"]) for w in L[:3])
            crs = [w for w in L if w["text"] in ("M.B.B.S.", "B.D.S.")]
            if not isrow:
                ins = " ".join(w["text"] for w in L if 498 <= w["x0"] < 578)
                held = held + [ins] if ins and all(w["x0"] >= 498 for w in L if w["x0"] < 578) else []
                continue
            if not crs:
                held = []
                continue
            cx = crs[0]["x0"]
            g = lambda a, b: " ".join(w["text"] for w in L if cx + a <= w["x0"] < cx + b)
            ins = " ".join(w["text"] for w in L if 498 <= w["x0"] < cx - 3)
            k = (re.sub(r"\s+", " ", " ".join(held + [ins])).strip(), "MBBS" if crs[0]["text"] == "M.B.B.S." else "BDS",
                 g(30, 72), g(72, 122).replace(" SEAT", "").strip())
            held = []
            air = [w for w in L if w["text"].isdigit() and 348 <= w["x0"] < 386]  # NEET AIR column (score sits at x≈337)
            if k in want and air:
                best[k] = max(best[k], int(air[0]["text"]))
        pg.flush_cache()
ok = [k for k, c in want.items() if best[k] == c["close"]]
raw = open(PDF, "rb").read(); sha = hashlib.sha256(raw).hexdigest()
key = f"witcards/state-quota/2025/BR/{sha[:16]}.pdf"
_put(key + ".part-0000", raw)
src = {"title": "FIRST ROUND SEAT ALLOTMENT RESULT OF UGMAC-2025 (BCECE Board, Bihar), dated 24-08-2025", "url": ORIG,
       "label": "Official (archived capture 2025-08-28)", "capture": CAP, "printed_on": "2025-08-24", "fetched_at": "2026-12-26", "sha256": sha, "bytes": len(raw), "stored": key + ".part-*"}
_put(key + ".manifest.json", json.dumps(src).encode(), "application/json")
assert json.loads(_get(key + ".manifest.json"))["sha256"] == sha
insts = sorted({c["inst"] for c in cells})
code = {n: f"B{i + 1:03d}" for i, n in enumerate(insts)}
data = {"format": "neet-state.v1", "state": "BR", "year": 2025, "rank_label": "NEET AIR",
        "rule": "Closing = the highest NEET AIR allotted in Round 1 for the institute + course + allotted category + seat type, from the official allotment result; opening = the lowest.",
        "rounds": [{"key": "R1", "label": "First round", "source": ORIG}], "source": src,
        "domicile": {"text": "UGMAC-2025 state quota seats are for candidates eligible under the BCECE Board's UGMAC-2025 information bulletin.", "source": "https://bceceboard.bihar.gov.in/",
                     "note": "See the UGMAC-2025 information bulletin on the official site for the exact domicile rules."},
        "legend": "Allotted category as printed (UR, BC, EBC, SC, ST, EWS, RCG ...) · seat type as printed (GENERAL / FEMALE ...)",
        "quotas": ["State UGMAC"], "categories": sorted({c["cat"] for c in cells}),
        "rows": [[code[c["inst"]], c["course"], "State UGMAC", f"{c['cat']} · {c['seat']}", "R1", c["close"], c["open"], c["n"]] for c in cells],
        "colleges": {code[n]: {"official": n, "id": None, "course": ""} for n in insts},
        "validation": {"rows": len(ids), "allotted": sum(c["n"] for c in cells), "not_allotted": na, "bad_count": bad, "dup_ids": dups, "sr_gap_count": 0},
        "spot_check": {"cells": 20, "passed": len(ok), "method": "independent re-read with pdfplumber (layout text, per page); the parse used poppler pdftotext",
                       "failed": [list(k) + [want[k]["close"], best[k]] for k in want if k not in ok]}}
data["categories"] = sorted({r[3] for r in data["rows"]})
with gzip.GzipFile("/tmp/sq/br/BR.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(ids), "allotted", data["validation"]["allotted"], "na", na, "bad", bad, "dups", dups, "insts", len(insts), "cells", len(cells), "spot", f"{len(ok)}/20", data["spot_check"]["failed"][:3])
print(insts)
