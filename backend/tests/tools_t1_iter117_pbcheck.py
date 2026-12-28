# T1 iteration 117: independent Punjab (BFUHS) full-row check. Own reader: pdfplumber WORDS (not tables, not poppler) placed in
# ruled columns (vertical lines) + header-named columns per page (header reused on pages that print none); rows split by horizontal
# rules. Seat = Shifted cells when printed else Allotted. Compares every served PB group (closing/opening/count) with the live API.
# Names / roll numbers are never kept or printed.
import json
import os
import re
import sys
from collections import defaultdict

import pdfplumber
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
D = "/tmp/p129"
FILES = {"R1": "PB_1stRoundFinalAllotmentNEETUG-2025_Final1.pdf", "R2": "PB_RevisedProvisionalAllotmentList2nd.pdf.pdf",
         "R3": "PB_FinalAllotmentR3AfterWeedingOut03.11.202.pdf", "STRAY": "PB_ProvisionalResultStrayVacancyRound18.11..pdf"}
CO = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS", "B.D.S": "BDS", "MBBS": "MBBS", "BDS": "BDS"}
SERVED_CO = {"MBBS": "MBBS", "B.D.S": "BDS", "BDS": "BDS"}  # API stores BDS as printed "B.D.S" (bug, iteration 117)


def cl(vals, tol=3):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > tol:
            out.append(v)
    return out


def hname(s):
    s = re.sub(r"[^A-Z]", "", s.upper())
    if "RANK" in s:
        return "RANK"
    for pre in ("ALLOTTED", "SHIFTED"):
        if s.startswith(pre):
            for k in ("COLLEGE", "COURSE", "QUOTA", "CATEGORY"):
                if k in s:
                    return pre + k
    return "MNO" if s == "MNO" else s


def read(pdf):
    seats, stats = [], defaultdict(int)
    cols = None
    with pdfplumber.open(pdf) as P:
        for pg in P.pages:
            vx = cl([e["x0"] for e in pg.edges if e["orientation"] == "v"])
            hy = cl([e["top"] for e in pg.edges if e["orientation"] == "h"])
            chars = [ch for ch in pg.chars if ch["text"].strip()]
            pg.flush_cache()
            grid = defaultdict(list)
            for ch in chars:  # per CHARACTER (a printed word can overflow a ruled cell; iteration 117)
                cx, cy = (ch["x0"] + ch["x1"]) / 2, (ch["top"] + ch["bottom"]) / 2
                ci = next((i for i in range(len(vx) - 1) if vx[i] <= cx < vx[i + 1]), None)
                ri = next((i for i in range(len(hy) - 1) if hy[i] <= cy < hy[i + 1]), None)
                if ci is not None and ri is not None:
                    grid[(ri, ci)].append(ch)

            def t(r, c):
                lines = defaultdict(list)
                for ch in grid.get((r, c), []):
                    lines[round(ch["top"] / 3)].append(ch)
                out = []
                for _, cs in sorted(lines.items()):
                    cs.sort(key=lambda z: z["x0"])
                    w = cs[0]["text"]
                    for a, b in zip(cs, cs[1:]):
                        w += (" " if b["x0"] - a["x1"] > 1.2 else "") + b["text"]
                    out.append(w)
                return " ".join(out)
            hr = next((r for r in range(len(hy) - 1) if any(hname(t(r, c)) == "MNO" for c in range(len(vx) - 1))), None)
            if hr is not None:
                cols = {hname(t(hr, c)): c for c in range(len(vx) - 1) if t(hr, c)}
                stats["header_pages"] += 1
                start = hr + 1
            else:
                start = 0
            if not cols:
                continue
            for r in range(start, len(hy) - 1):
                v = {k: t(r, c) for k, c in cols.items()}
                rk = v.get("RANK", "").replace(" ", "")
                if not rk.isdigit():
                    if any(v.values()):
                        stats["nonrank_rows"] += 1
                    continue
                stats["rows"] += 1
                sh = v.get("SHIFTEDCOLLEGE", "").strip()
                if sh:
                    stats["shifted"] += 1
                p = "SHIFTED" if sh else "ALLOTTED"
                c, co, q, ca = (re.sub(r"\s+", " ", v.get(p + k, "")).strip() for k in ("COLLEGE", "COURSE", "QUOTA", "CATEGORY"))
                if not (c and co and q and ca):
                    stats["incomplete_seat"] += 1
                    continue
                seats.append((c, CO.get(co, co), q, ca, int(rk)))
    return seats, dict(stats), sorted(cols or {})


def main():
    out = {}
    for key, fn in FILES.items():
        seats, stats, hdr = read(f"{D}/{fn}")
        mine = {}
        for c, co, q, ca, air in seats:
            a = mine.setdefault((c, co, q, ca), [0, 10 ** 9, 0])
            a[0], a[1], a[2] = max(a[0], air), min(a[1], air), a[2] + 1
        served = {}
        for course in ("MBBS", "BDS", "B.D.S"):
            j = requests.get(f"{BASE}/api/rank/neet/state", params={"state": "PB", "course": course, "round": key}, timeout=30).json()
            assert j["status"] == "ok", j
            for r in j["rows"]:
                served[(j["colleges"][r[0]]["official"], SERVED_CO[r[1]], r[2], r[3])] = [r[5], r[6], r[7]]
        mism = [(k, served[k], mine[k]) for k in served if k in mine and served[k] != mine[k]]
        missing = [k for k in mine if k not in served]
        extra = [k for k in served if k not in mine]
        close_mism = [k for k in served if k in mine and served[k][0] != mine[k][0]]
        out[key] = {"pdf_rows": stats, "header_cols": hdr, "groups_mine": len(mine), "groups_served": len(served),
                    "closing_mismatches": len(close_mism), "full_mismatches": len(mism), "missing_in_api": len(missing), "extra_in_api": len(extra),
                    "examples": [[list(k), s, m] for k, s, m in mism[:5]] + [["missing", list(k)] for k in missing[:3]] + [["extra", list(k)] for k in extra[:3]]}
        print(key, json.dumps({k: v for k, v in out[key].items() if k != "header_cols"}, ensure_ascii=False))
    json.dump(out, open("/app/test_reports/pytest/t1_iter117_pbcheck.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    sys.exit(main())
