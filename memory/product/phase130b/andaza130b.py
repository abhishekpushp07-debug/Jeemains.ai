"""Phase 130b REQ-13051 / REQ-13059 / Q-13052: the owner's research ranges (claude_closing_rank_ranges_11_states.txt, section 7 CSV)
imported as the separate `andaza` source kind, applying the doc's own rules exactly as written:
  - lo empty + lo_rule x0.88 / x0.85 / x0.6  -> lo = hi x factor
  - hi empty + hi_rule x1.35/x1.10           -> hi = lo x 1.35 (UR / OBC / EWS) or x 1.10 (SC / ST); x2.0 / x1.4 / x1.2 / x1.15 -> hi = lo x factor
  - every derived number rounded to the nearest 100; a category with lo and hi both empty is skipped
  - OBC column = the state's own OBC-type label (Bihar BC, TN BC, WB OBC-B, Gujarat SE, Punjab Backward Area); EWS column = cat3's label
  - rank_type STATE (TN): the state rank is kept, and the doc's AIR conversion (x 11 / x 14.5, rounded to 100) is stored, labelled converted
Never imported: section 5's rejected values, anything from a 2024 / 2026 table (REQ-13059).
Reader A = the owner's text file, wrapped lines re-joined (a hyphen / comma / long line = a mid-token wrap; a short line = a wrapped space).
Reader B = the owner's PDF (pdftotext -raw), every line joined with no space, cells compared space-blind. Fidelity: 0 differing cells.
    python3 /app/memory/product/phase130b/andaza130b.py"""
import gzip
import json
import re
import subprocess

D = "/app/memory/product/phase125/owner_uploads/"
TXT, PDF = D + "claude_closing_rank_ranges_11_states.txt", D + "claude_closing_rank_ranges_11_states.pdf"
STATES = {"UP", "TN", "RJ", "MP", "BR", "WB", "KL", "GJ", "KA", "PB", "MH"}
COLS = ["state", "college", "city", "type", "course", "quota", "round", "tier", "conf", "rank_type", "src", "cat3", "lo_rule", "hi_rule",
        "UR_lo", "UR_hi", "OBC_lo", "OBC_hi", "EWS_lo", "EWS_hi", "SC_lo", "SC_hi", "ST_lo", "ST_hi"]
OBC = {"BR": "BC", "TN": "BC", "WB": "OBC-B", "GJ": "SE", "PB": "Backward Area"}
# Section 5 (rejected / conflicting): value, state and why. None of these may be imported (checked cell by cell below).
REJECT = [(32397, "PB", "Collegedunia GMC Amritsar: a 2024 figure relabelled"), (393, "PB", "findmycollege GMC Patiala R3: AIQ-type figure"),
          (42320, "MH", "neetcounsellinghelp Parbhani R4: 2024 marks/AIR pair"), (79056, "KA", "Sartha Karnataka 'GM government': conflicting pool"),
          (179936, "GJ", "Sartha Gujarat 'OP government': mixed pools"), (2989, "RJ", "v4edusolution snippet for SMS UR (range starts from the agreeing values)")]
REJECT_SRC = {"v4edusolution AIQ 2026 tables", "Vedantu MP 2026 expected", "Collegedunia WB SC state-merit list"}  # not in section 7 (checked: no src key points there)


def region(lines):
    a = next(i for i, l in enumerate(lines) if l.startswith("state,college,city,type,course,quota,round"))
    b = next(i for i, l in enumerate(lines) if l.lstrip("\f").startswith("8. UPDATED FINAL"))
    return [l.replace("\f", "") for l in lines[a:b]]


def rows_from(lines, join):
    out, buf, prev = [], "", ""
    for ln in lines[2:]:  # the header is wrapped over 2 lines
        if ln[:3] in {s + "," for s in STATES} and buf.count(",") >= 23:
            out.append(buf)
            buf = ln
        else:
            buf = buf + join(prev, ln) + ln if buf else ln
        prev = ln
    out.append(buf)
    return [r.split(",") for r in out]


def join_a(prev, ln):
    return "" if prev.endswith(("-", ",")) or ln.startswith(",") or len(prev) >= 80 else " "


SRC_KEYS = {}
txt_all = open(TXT, encoding="utf-8").read()
for k, name, url in re.findall(r"\b([A-Z]{1,2}\d)\s+([^:;]+?):\s*(https?://\S+(?:-\n\S+)*)", txt_all):
    SRC_KEYS.setdefault(k, {"name": re.sub(r"\s+", " ", name).strip(), "url": url.replace("-\n", "-").replace("\n", "")})
A = rows_from(region(txt_all.split("\n")), join_a)
B = rows_from(region(subprocess.run(["pdftotext", "-raw", PDF, "-"], capture_output=True, text=True, check=True).stdout.split("\n")), lambda p, l: "")
assert all(len(r) == 24 for r in A), [r for r in A if len(r) != 24][:3]
assert all(len(r) == 24 for r in B), [r for r in B if len(r) != 24][:3]
flat = lambda rows: [[re.sub(r"\s+", "", c) for c in r] for r in rows]
raw_diff = sum(1 for x, y in zip(flat(A), flat(B)) for c, d in zip(x, y) if c != d) + abs(len(A) - len(B)) * 24
num = lambda s: int(s) if s.strip() else None
FACT = {"x0.88": 0.88, "x0.85": 0.85, "x0.6": 0.6, "x2.0": 2.0, "x1.4": 1.4, "x1.2": 1.2, "x1.15": 1.15}
r100 = lambda x: int(round(x / 100.0)) * 100


def cells(row):
    r = dict(zip(COLS, [c.strip() for c in row]))
    out, skipped = [], []
    for col in ("UR", "OBC", "EWS", "SC", "ST"):
        lo, hi = num(r[f"{col}_lo"]), num(r[f"{col}_hi"])
        rule = []
        if lo is None and hi is not None and r["lo_rule"] in FACT:
            lo, _ = r100(hi * FACT[r["lo_rule"]]), rule.append(f"lo = hi {r['lo_rule']}")
        if hi is None and lo is not None and r["hi_rule"]:
            f = (1.10 if col in ("SC", "ST") else 1.35) if r["hi_rule"] == "x1.35/x1.10" else FACT.get(r["hi_rule"])
            if f:
                hi, _ = r100(lo * f), rule.append(f"hi = lo x{f}")
        if lo is None and hi is None:
            continue
        if lo is None or hi is None:  # one end and no rule for the other: the doc gives one printed value -> a one-value range
            lo = hi = lo if lo is not None else hi
            rule.append("one value (no rule for the other end)")
        label = OBC.get(r["state"], "OBC") if col == "OBC" else (r["cat3"] or "EWS") if col == "EWS" else col
        c = {"state": r["state"], "college": r["college"], "city": r["city"], "type": r["type"], "course": r["course"], "quota": r["quota"],
             "round": r["round"], "column": col, "category": label, "low": min(lo, hi), "high": max(lo, hi), "rank_type": r["rank_type"], "tier": r["tier"],
             "conf": r["conf"], "src": [k.strip() for k in re.split(r"[;/ ]+", r["src"]) if k.strip()], "rules": rule}
        if r["rank_type"] == "STATE":  # the doc's own conversion, kept beside the state rank and labelled as converted
            c["air_low"], c["air_high"] = r100(c["low"] * 11), r100(c["high"] * 14.5)
        rej = [w for v, s, w in REJECT if s == r["state"] and v in (num(r[f"{col}_lo"]), num(r[f"{col}_hi"]))]
        (skipped if rej else out).append({**c, "rejected": rej} if rej else c)
    return out, skipped


cellsA, skipA = zip(*(cells(r) for r in A))
cellsB, _ = zip(*(cells(r) for r in B))
fa = [c for cs in cellsA for c in cs]
fb = [c for cs in cellsB for c in cs]
key = lambda c: (c["state"], re.sub(r"\s+", "", c["college"] + c["city"]), c["course"], c["quota"], c["round"], c["column"])
mb = {key(c): (c["low"], c["high"], c.get("air_low"), c.get("air_high")) for c in fb}
differ = [key(c) for c in fa if mb.get(key(c)) != (c["low"], c["high"], c.get("air_low"), c.get("air_high"))] + [k for k in mb if k not in {key(c) for c in fa}]
assert not differ, differ[:5]
assert not [c for c in fa if any(v == c[e] for v, s, _ in REJECT if s == c["state"] for e in ("low", "high"))]
unknown = sorted({k for c in fa for k in c["src"] if k not in SRC_KEYS})
for c in fa:
    c["sites"] = sorted({re.sub(r"^https?://(www\.)?", "", SRC_KEYS[k]["url"]).split("/")[0] for k in c["src"] if k in SRC_KEYS})
out = {"format": "neet-andaza.v1", "kind": "andaza", "year": 2025, "doc": "claude_closing_rank_ranges_11_states.txt (owner upload, section 7)",
       "rules": "x0.88 / x0.85 / x0.6 low rules, x1.35 (UR/OBC/EWS) / x1.10 (SC/ST) and x2.0 / x1.4 / x1.2 / x1.15 high rules, derived numbers rounded to 100",
       "sources": SRC_KEYS, "cells": fa, "skipped_section5": [c for s in skipA for c in s],
       "fidelity": {"rows_a": len(A), "rows_b": len(B), "raw_cell_diff": raw_diff, "cells": len(fa), "differing_cells": len(differ), "unknown_src_keys": unknown}}
with gzip.GzipFile("/app/backend/data/rank/neet_state/andaza_p130b.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode())
from collections import Counter
print("rows", len(A), len(B), "raw diff", raw_diff, "cells", len(fa), "differing", len(differ), "skipped(sec5)", len(out["skipped_section5"]), "unknown src", unknown)
print(Counter((c["state"], c["rank_type"]) for c in fa))
print(Counter((c["state"], c["quota"], c["round"]) for c in fa).most_common(40))
