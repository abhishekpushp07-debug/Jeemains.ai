"""Phase 130b REQ-13063 / Q-13055: Rajasthan 2025 state quota from the board's own allotment lists (rajugneet2025.in, Wayback,
SHA-256 = register). Lists on Wayback: stray vacancy round (17.11.2025), round 5 BDS only (16.12.2025), special stray vacancy round
(26.12.2025). Value = the highest NEET AIR allotted in the round for course + college + seat type + allotted category, as printed.
Names / Reg.ID / roll numbers are never read into the output.
Reader 1: header-driven columns (x positions of "Category Allotted", "Gender", "Course and College" on each page's header).
Reader 2: right-anchored tokens (percentile, state merit, AIR, "MBBS|BDS, college") + the allotted category after the considered one.
Every row must agree (full-row, 0 mismatches) before the file is written.
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase130b/rj130.py"""
import gzip
import hashlib
import json
import re
import subprocess
from collections import defaultdict

REG = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "RJ" and f["outcome"] == "fetched"}
B = "https://rajugneet2025.in/docs_upd/"
SRC = [("STRAY", "Stray vacancy round", B + "allottment%20list_r4_17112025%20for%20web.pdf", "RJ_R4", "printed 17.11.2025"),
       ("R5", "Round 5 (BDS only)", B + "allotted_list_web_r5_16122025.pdf", "RJ_R5", "printed 16.12.2025"),
       ("SPECIAL", "Special stray vacancy round", B + "allotted_list_web_r6_26122025.pdf", "RJ_R6", "printed 26.12.2025")]
D = "/tmp/p130b"
CAT = r"(GEN|OBC|EWS|SC|ST|MBC)"
ROW = re.compile(r"^\s*(\d+)\s+RM\d+\s")


def text(f):
    return subprocess.run(["pdftotext", "-layout", f"{D}/{f}.pdf", "-"], capture_output=True, text=True, check=True).stdout


def college(t):
    t = re.sub(r"\s+", " ", t).strip()
    m = re.match(r"^(MBBS|BDS),\s*(.*?)\s*\(([^()]*Seat)\)", t)
    return (m.group(1), m.group(2).strip(" ,"), re.sub(r"\.?\s*Seat$", ". Seat", m.group(3))) if m else None  # "Gen Seat" = "Gen. Seat"


def reader1(f):
    out, cur, xs, pend = [], None, None, 0
    for page in text(f).split("\f"):
        for ln in page.splitlines():
            if "Course and College" in ln:
                c2 = [m.start() for m in re.finditer(r"Category", ln)]
                xs = {"cat": c2[1], "gender": ln.index("Gender"), "course": ln.index("Course and College")}
                continue
            if xs and (ROW.match(ln) or pend) and not re.findall(r"\b\d+\b(?!\.)", ln[xs["gender"]:xs["course"] + 6]):
                if ROW.match(ln):
                    pend = int(ROW.match(ln).group(1))  # a long name pushes the row's columns to the next line
                continue
            if xs and (ROW.match(ln) or pend):
                sno, pend = (int(ROW.match(ln).group(1)) if ROW.match(ln) else pend), False
                cx = xs["course"] - 2 + (re.search(r"(MBBS|BDS),", ln[xs["course"] - 2:]) or re.search("", "")).start()  # a 7-digit AIR pushes the course column right
                cur = {"sno": sno, "cat": " ".join(ln[xs["cat"] - 2:xs["gender"] - 1].split()[:2]), "air": int(re.findall(r"\b\d+\b(?!\.)", ln[xs["gender"]:cx])[-1]),
                       "col": ln[cx:]}
                out.append(cur)
            elif cur is not None and xs and ln.strip() and len(ln) > xs["course"] - 2 and not ln.strip().startswith(("Office of", "MBBS & BDS", "Provisional", "Page ")):
                cur["col"] += " " + ln[xs["course"] - 2:]
    return {r["sno"]: (r["cat"], r["air"], college(r["col"])) for r in out}


def reader2(f):
    out, cur, pend = [], None, 0
    for ln in text(f).splitlines():
        m = re.search(r"(\d+\.\d+)\s+(\d+)\s+(\d+)\s+((?:MBBS|BDS),.*)$", ln)
        c = re.search(rf"\b{CAT} ([A-Z]{{2,4}})\b(?: -)?\s{{2,}}(?:MALE|FEMALE|TRANSGENDER)\b", ln)  # allotted category: the one before the gender
        if (ROW.match(ln) or pend) and m and c:
            cur, pend = {"sno": int(ROW.match(ln).group(1)) if ROW.match(ln) else pend, "cat": f"{c.group(1)} {c.group(2)}", "air": int(m.group(3)), "col": m.group(4)}, False
            out.append(cur)
        elif ROW.match(ln):
            pend = int(ROW.match(ln).group(1))  # a long name pushes the row's columns to the next line
        elif cur is not None and ln.strip() and not ROW.match(ln):
            cells = [(x.start(), x.group()) for x in re.finditer(r"\S+(?: \S+)*", ln)]
            right = [t for x, t in cells if x > 100]  # the college column is the right-most text; the name continuation sits at the left
            if right and not ln.strip().startswith(("Office of", "Page ")):
                cur["col"] += " " + right[-1]
            if "Office of" in ln:
                cur = None
    return {r["sno"]: (r["cat"], r["air"], college(r["col"])) for r in out}


rows, checks, files = defaultdict(lambda: [0, 0]), {}, []
for key, label, url, f, dated in SRC:
    assert hashlib.sha256(open(f"{D}/{f}.pdf", "rb").read()).hexdigest() == REG[url]["sha256"], url
    a, b = reader1(f), reader2(f)
    printed = sorted({int(m.group(1)) for m in map(ROW.match, text(f).splitlines()) if m})
    bad = [k for k, x in a.items() if x[2] is None] + [k for k, x in b.items() if x[2] is None]
    diff = [n for n in printed if a.get(n) != b.get(n) or n not in a]
    checks[key] = {"printed_rows": len(printed), "rows_reader1": len(a), "rows_reader2": len(b), "unparsed": len(bad), "mismatches": len(diff),
                   "examples": [[n, a.get(n), b.get(n)] for n in diff][:5]}
    a = list(a.values())
    files.append({"round": key, "url": url, "sha256": REG[url]["sha256"], "wayback_ts": REG[url]["wayback_ts"]})
    for cat, air, (course, name, seat) in [x for x in a if x[2]]:
        k = (name, course, seat, cat, key)
        rows[k][0] = max(rows[k][0], air)
        rows[k][1] += 1
print(json.dumps(checks)[:1500])
assert all(v["mismatches"] == 0 and v["unparsed"] == 0 for v in checks.values()), checks
names = sorted({k[0] for k in rows})
code = {n: f"R{i + 1:03d}" for i, n in enumerate(names)}
order = [s[0] for s in SRC]
out = sorted(([code[n], c, s, cat, r, close, None, cnt] for (n, c, s, cat, r), (close, cnt) in rows.items()), key=lambda r: (order.index(r[4]), r[0], r[1], r[2], r[3]))
BOARD = "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)"
data = {"format": "neet-state.v1", "state": "RJ", "year": 2025, "rank_label": "NEET AIR", "close_label": "Last rank allotted", "final_round": "SPECIAL",
        "view_label": BOARD,
        "rule": "The board's allotment lists print each allotted candidate's NEET AIR, seat type and allotted category. Value = the highest NEET AIR allotted "
                "in that round for the college + course + seat type + allotted category, as printed. Only the rounds on the board site's archive are shown.",
        "rounds": [{"key": k, "label": lb, "source": u, "title": f"Rajasthan board · {lb} · provisional allotment list", "dated": dt} for k, lb, u, _, dt in SRC],
        "source": {"title": "NEET UG Medical & Dental Admission/Counseling Board-2025 (SMS Medical College, Jaipur): allotment lists", "url": "https://rajugneet2025.in/",
                   "label": "rajugneet2025.in (archived on web.archive.org)", "files": files, "board_page": {"url": "https://rajugneet2025.in/", "wayback_ts": "20250814033749",
                   "says": "Office of the Chairman, NEET UG Medical & Dental Admission/Counseling Board-2025 SMS Medical College, JLN Marg Jaipur"}},
        "domicile": {"text": "", "source": "https://rajugneet2025.in/", "note": "the board's 2025 notification (rajugneet2025.in, archived)"},
        "legend": "Category as printed: allotted category + seat code (e.g. GEN URB / GEN URG / OBC OBB)",
        "quotas": sorted({r[2] for r in out}), "categories": sorted({r[3] for r in out}), "rows": out,
        "colleges": {code[n]: {"official": n, "id": None, "course": ""} for n in names},
        "full_row_check": checks}
# 20/20 supplementary spot check: a sampled served cell's closing AIR must print on one line of that round's PDF text together with
# its course, its allotted category and the first word of its college (plain substring search, no reader)
import random
spots = []
for r in random.Random(13063).sample(out, 20):
    t = text(dict((k, f) for k, _, _, f, _ in SRC)[r[4]])
    name = next(n for n, c in code.items() if c == r[0])
    hit = [ln for ln in t.splitlines() if re.search(rf"\s{r[5]}\s+{r[1]},", ln) and r[3].split()[1] in ln and name.split(",")[0].split()[0] in ln]
    spots.append({"cell": [name, r[1], r[2], r[3], r[4], r[5]], "ok": bool(hit)})
data["spot_check"] = {"cells": 20, "passed": sum(s["ok"] for s in spots), "checks": spots}
assert data["spot_check"]["passed"] == 20, [s for s in spots if not s["ok"]]
with gzip.GzipFile("/app/backend/data/rank/neet_state/RJ_p130b.json.gz", "wb", compresslevel=9, mtime=0) as g:
    g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
print("rows", len(out), "colleges", len(names), "quotas", data["quotas"], "cats", data["categories"])
