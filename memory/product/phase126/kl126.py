"""Phase 126 R2 (Kerala): CEE Kerala KEAM 2025 MBBS "Last Rank Table" for Phase 1, 2 and 3 (the final versions; the
provisional ones are recorded in the register but never served). Ranks are the KEAM state medical rank as printed - never AIR.
Columns as printed: SM (state merit) and the community quotas (EZ MU LA DV VK BH BX KN KU SC ST EW); type G = Government,
S = Self-financing. The "Other Categories" column is not used (packed, wrapped codes). Plus the exact official lookup:
CEE's Kerala State Medical Rank List 2025 prints the NEET rank next to the State rank on every row, so a NEET AIR maps to
the state rank of the nearest printed row (only those two numbers are kept; no application numbers / names).
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase126/kl126.py
"""
import gzip
import hashlib
import json
import random
import re
import subprocess

import pdfplumber

D = "/tmp/p126"
REG = {f["url"].split("/")[-1]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "KL" and f["outcome"] == "fetched"}
PH = [("P1", "Phase 1", "mbbs_lrank_final.pdf"), ("P2", "Phase 2", "mbbs_lrank_p2_final.pdf"), ("P3", "Phase 3", "mbbs_lrank_p3_final2.pdf")]
COLS = ["SM", "EZ", "MU", "LA", "DV", "VK", "BH", "BX", "KN", "KU", "SC", "ST", "EW"]
QUOTA = {"G": "Government", "S": "Self-financing"}
LINE = re.compile(r"^\s*([A-Z]{3})\s+(.*?)\s+([GS])\s{2,}(.*)$")


def sha_ok(fn):
    assert hashlib.sha256(open(f"{D}/KL_{fn}", "rb").read()).hexdigest() == REG[fn]["sha256"], fn


def parse(fn):
    """poppler layout text: the 13 printed cells after the type letter, in order (a dash = no allotment); the course from the
    table's section heading (MBBS / BDS)."""
    txt = subprocess.run(["pdftotext", "-layout", f"{D}/KL_{fn}", "-"], capture_output=True, text=True).stdout
    out, names, course, cols = [], {}, "MBBS", None
    lines = txt.splitlines()
    for i, ln in enumerate(lines):
        if re.fullmatch(r"\s*(MBBS|BDS)\s*", ln):
            course = ln.strip()
            continue
        if re.search(r"\bType\s+SM\b", ln):  # iteration 132: the column order is read from EACH table's own header (P3 prints BH before LA DV VK)
            cols = ln.split("Type")[1].split("Other")[0].split()
            assert sorted(cols) == sorted(COLS), cols
            continue
        m = re.match(r"^\s*([A-Z]{3})\s+(.*?)\s+([GS])\s+((?:[\d-]+\s+){12}[\d-]+)(?:\s|$)", ln)
        if not m:
            continue
        code, name, typ, cells = m.group(1), m.group(2).strip(), m.group(3), m.group(4).split()
        if not name:  # the name wrapped onto the lines above / below
            cut = ln.index(f" {typ} ", len(code))  # the name column ends before the type letter
            name = " ".join(x[:cut].strip() for x in (lines[i - 1], lines[i + 1]) if re.search(r"[A-Za-z]{3}", x[:cut]) and not re.search(r"\d", x[:cut]))
        names[code] = (name, course)
        assert cols, "a row before any header"
        out += [[code, course, QUOTA[typ], col, int(v)] for col, v in zip(cols, cells) if v.isdigit()]
    return out, names, txt


rows, colleges, spot, files, full = [], {}, {}, [], {}
for key, label, fn in PH:
    sha_ok(fn)
    got, names, txt = parse(fn)
    for c, (n, co) in names.items():
        colleges.setdefault(c, {"official": n, "id": None, "course": co, "mcc": None})
    rows += [[c, co, q, cat, key, close, None, None] for c, co, q, cat, close in got]
    with pdfplumber.open(f"{D}/KL_{fn}") as P:  # second reader: pdfplumber text, column order from each table's own header
        plines = [ln for pg in P.pages for ln in (pg.extract_text() or "").splitlines()]
    tab, hcols, sec = {}, None, "MBBS"
    for ln in plines:
        if ln.strip() in ("MBBS", "BDS"):
            sec = ln.strip()
        if re.search(r"\bType SM\b", ln):
            hcols = ln.split("Type")[1].split("Other")[0].split()
            continue
        m = re.match(rf"^([A-Z]{{3}})\b.*?\s([GS])\s+((?:[\d-]+\s+){{{len(COLS) - 1}}}[\d-]+)", ln)
        if m and hcols:
            for col, v in zip(hcols, m.group(3).split()):
                if v.isdigit():
                    tab[(m.group(1), sec, QUOTA[m.group(2)], col)] = int(v)
    mine = {(c, co, q, cat): close for c, co, q, cat, close in got}
    full_mis = sorted(set(mine.items()) ^ set(tab.items()))  # every served value vs every printed value (root rule, iteration 132)
    ok = sum(tab.get((c, co, q, cat)) == close for c, co, q, cat, close in random.Random(1260 + len(key)).sample(got, 20))
    full[key] = {"rows": len(mine), "printed": len(tab), "mismatches": len(full_mis), "examples": [list(x) for x in full_mis[:6]]}
    spot[key] = {"cells": 20, "passed": ok}
    files.append({"round": key, "title": f"KEAM 2025 {label} Allotment: LAST RANK TABLE (MBBS)", "url": REG[fn]["url"], "sha256": REG[fn]["sha256"], "bytes": REG[fn]["bytes"], "object": REG[fn]["object"]})
    print(key, len(got), "colleges", len(names), f"{ok}/20", "full-row", full[key])

# the exact official lookup (R2-17/18)
fn = "mbbsranklist.pdf"
sha_ok(fn)
pairs = set()
txt = subprocess.run(["pdftotext", "-layout", f"{D}/KL_{fn}", "-"], capture_output=True, text=True).stdout
for m in re.finditer(r"\d+\.\s+\d{6,8}\s+\d{2,3}\s+(\d+)\s+(\d+)", txt):
    pairs.add((int(m.group(1)), int(m.group(2))))
pairs = sorted(pairs)
print("lookup rows", len(pairs), pairs[:3], pairs[-2:])
assert all(pairs[i][1] <= pairs[i + 1][1] for i in range(len(pairs) - 1)), "state rank must follow NEET rank"
lk = {"format": "neet-state-lookup.v1", "state": "KL", "from": "NEET AIR", "to": "KEAM rank (state)", "rows": len(pairs),
      "air": [a for a, _ in pairs], "state_rank": [s for _, s in pairs],
      "source": {"title": "KEAM 2025 Kerala State Medical Rank List - 2025 (based on NEET (UG) 2025 rank)", "url": REG[fn]["url"], "sha256": REG[fn]["sha256"]}}
with gzip.GzipFile("/app/backend/data/rank/neet_state/KL_lookup.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(lk, separators=(",", ":")).encode())

data = {"format": "neet-state.v1", "state": "KL", "year": 2025, "rank_label": "KEAM rank (state)",
        "rule": "The last KEAM state medical rank allotted per college + type (Government / Self-financing) + category in CEE Kerala's official "
                "Last Rank Table for each phase (final versions). Category codes as CEE prints them (SM = State Merit, the rest are community quotas).",
        "rounds": [{"key": k, "label": lb, "source": REG[f]["url"]} for k, lb, f in PH], "final_round": "P3",
        "source": {"title": "CEE Kerala KEAM 2025 MBBS Last Rank Tables (Phase 1, 2, 3 final)", "url": "https://cee.kerala.gov.in/keam2025/", "label": "Official CEE Kerala (cee.kerala.gov.in)", "files": files},
        "domicile": {"text": "KEAM state quota seats are for candidates who meet the nativity (Keralite) and other conditions of the KEAM 2025 prospectus.",
                     "source": "https://cee.kerala.gov.in/keam2025/", "note": "Exact eligibility: KEAM 2025 prospectus (CEE Kerala)."},
        "legend": "SM = State Merit · EZ MU LA DV VK BH BX KN KU = community quotas · SC · ST · EW = EWS (codes as printed by CEE)",
        "lookup": {"from": "NEET AIR", "to": "KEAM rank (state)", "rows": len(pairs), "source": lk["source"]},
        "quotas": ["Government", "Self-financing"], "rows": rows, "colleges": colleges, "categories": [c for c in COLS if any(r[3] == c for r in rows)],
        "validation": {"rows": len(rows)}, "spot_check_rounds": spot,
        "full_row_check": full,
        "spot_check": {"cells": 60, "passed": sum(v["passed"] for v in spot.values()), "method": "independent re-read with pdfplumber text (row tokens in printed order); the parse used poppler layout columns"}}
with gzip.GzipFile("/app/backend/data/rank/neet_state/KL.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(rows), "colleges", len(colleges), spot)
