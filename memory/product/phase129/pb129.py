"""Phase 129: Punjab (BFUHS, official) NEET UG 2025 MBBS/BDS allotment lists (candidate-wise). Builds data/rank/neet_state/PB.json.gz
(NEW; served only once the P129 flag turns PB ON) + the full-row check + the 20/20 sample.
The seat a candidate holds after the round = the "Shifted College / Course / Quota / Category" cells when printed, else the "Allotted ..."
cells (later rounds print both). Closing = the last (highest) NEET AIR holding that college + course + quota + allotted category (the
SEAT's category, as printed). Names / roll / Mno / RegNo are read past, never kept.
Build reader: pdfplumber table cells, columns named by each table's header row. Second reader (full row): poppler `-bbox` words placed in
the table's ruled cells (pdfplumber edges = geometry only), each column named by the header words printed inside it on that page.
    cd /app/backend && nice -n 12 prlimit --as=2500000000 python3 /app/memory/product/phase129/pb129.py"""
import gzip
import html
import json
import random
import re
import subprocess
import sys
from collections import defaultdict

import pdfplumber

sys.path.insert(0, "/app/memory/product/phase127")
from fullcheck127 import compare  # noqa: E402

D = "/tmp/p129"
B = "https://bfuhs.ac.in/MBBS2025/"
ROUNDS = [("R1", "Round 1", "1stRoundFinalAllotmentNEETUG-2025_Final14.08.2025.pdf", "PB_1stRoundFinalAllotmentNEETUG-2025_Final1.pdf"),
          ("R2", "Round 2", "RevisedProvisionalAllotmentList2nd.pdf", "PB_RevisedProvisionalAllotmentList2nd.pdf.pdf"),
          ("R3", "Round 3", "FinalAllotmentR3AfterWeedingOut03.11.2025.pdf", "PB_FinalAllotmentR3AfterWeedingOut03.11.202.pdf"),
          ("STRAY", "Stray Vacancy Round", "ProvisionalResultStrayVacancyRound18.11.2025.pdf", "PB_ProvisionalResultStrayVacancyRound18.11..pdf")]
REG = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "PB" and f.get("stored")}
COURSE = {"M.B.B.S.": "MBBS", "M.B.B.S": "MBBS", "B.D.S.": "BDS", "B.D.S": "BDS", "MBBS": "MBBS", "BDS": "BDS"}  # "B.D.S" printed without the final dot (iteration 117)
OUT = "/app/backend/data/rank/neet_state/PB.json.gz"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def canon(h):
    h = norm(h).replace(" ", "").upper()
    return {"NEETAIRANK": "RANK", "NEETRANK": "RANK"}.get(h, h)


def seat(v):
    pre = "SHIFTED" if v.get("SHIFTEDCOLLEGE") else "ALLOTTED"
    c, co, q, ca = (norm(v.get(pre + k)) for k in ("COLLEGE", "COURSE", "QUOTA", "CATEGORY"))
    return (c, COURSE.get(co, co), q, ca) if c and co else None


def build(pdf):
    agg, title, heads = {}, "", set()
    with pdfplumber.open(pdf) as P:
        for i, pg in enumerate(P.pages):
            if i == 0:
                title = " ".join(norm(x) for x in (pg.extract_text() or "").splitlines()[:3])
            for tb in pg.extract_tables():
                cols = None
                for r in tb:
                    c = [canon(x) for x in r]
                    if "MNO" in c and "RANK" in c:
                        cols = c
                        heads.add(" | ".join(cols))
                        continue
                    if not cols or len(r) != len(cols):
                        continue
                    v = dict(zip(cols, r))
                    if not norm(v.get("RANK")).isdigit():
                        continue
                    s = seat(v)
                    if not s:
                        continue
                    air = int(norm(v["RANK"]))
                    a = agg.setdefault(s, [air, air, 0])
                    a[0], a[1], a[2] = max(a[0], air), min(a[1], air), a[2] + 1
            pg.flush_cache()
    return agg, title, sorted(heads)


def cluster(vals):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > 2:
            out.append(v)
    return out


W = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>')


def second(pdf):
    agg = defaultdict(lambda: [0, 10 ** 9, 0])
    with pdfplumber.open(pdf) as P:
        n = len(P.pages)
        for f in range(1, n + 1, 20):
            out = subprocess.run(["pdftotext", "-bbox", "-f", str(f), "-l", str(min(n, f + 19)), pdf, "-"], capture_output=True, text=True).stdout
            for pi, page in enumerate(out.split("<page ")[1:]):
                pg = P.pages[f - 1 + pi]
                vx = cluster([e["x0"] for e in pg.edges if e["orientation"] == "v"])
                hy = cluster([e["top"] for e in pg.edges if e["orientation"] == "h"])
                pg.flush_cache()
                cells = defaultdict(list)
                for x, y, x2, t in W.findall(page):
                    x, y, x2 = float(x), float(y), float(x2)
                    cx, cy = (x + x2) / 2, y + 3
                    ci = next((i for i in range(len(vx) - 1) if vx[i] <= cx < vx[i + 1]), None)
                    ri = next((i for i in range(len(hy) - 1) if hy[i] <= cy < hy[i + 1]), None)
                    if ci is not None and ri is not None:
                        cells[(ri, ci)].append((y, x, html.unescape(t)))
                txt = lambda ri, ci: " ".join(t for y, x, t in sorted(cells.get((ri, ci), [])))
                hr = next((ri for ri in range(len(hy) - 1) if any(canon(txt(ri, ci)) == "MNO" for ci in range(len(vx) - 1))), None)
                if hr is None:
                    continue
                name = {canon(txt(hr, ci)): ci for ci in range(len(vx) - 1) if txt(hr, ci)}
                for ri in range(hr + 1, len(hy) - 1):
                    v = {k: txt(ri, ci) for k, ci in name.items()}
                    if not v.get("RANK", "").isdigit():
                        continue
                    s = seat(v)
                    if s:
                        a = agg[s]
                        air = int(v["RANK"])
                        a[0], a[1], a[2] = max(a[0], air), min(a[1], air), a[2] + 1
    return agg


if __name__ == "__main__":
    rows, codes, files, fc, spot = [], {}, [], {}, {}
    built = {k: build(f"{D}/{fn}") for k, _, _, fn in ROUNDS}
    for name in sorted({s[0] for agg, _, _ in built.values() for s in agg}):
        codes[name] = f"PB{len(codes) + 1:02d}"
    for key, label, url, fn in ROUNDS:
        agg, title, heads = built[key]
        sec = second(f"{D}/{fn}")
        fc[key] = compare({k: tuple(v) for k, v in agg.items()}, {k: tuple(v) for k, v in sec.items()}) | {"header_orders": heads}
        sample = random.Random(1291 + len(key)).sample(sorted(agg), min(20, len(agg)))
        spot[key] = {"cells": len(sample), "passed": sum(tuple(sec.get(k, ())) == tuple(agg[k]) for k in sample)}
        for (c, co, q, ca), (cl, op, n) in sorted(agg.items()):
            rows.append([codes[c], co, q, ca, key, cl, op, n])
        m = re.search(r"[Dd]ated\s*:?\s*([\d.]+)", title)
        r = REG[B + url]
        files.append({"round": key, "title": title[:240], "url": B + url, "sha256": r["sha256"], "pages": r["pages"], "object": r["object"], "dated": m.group(1) if m else ""})
        print(key, "rows", len(agg), "full-row", fc[key]["served"], fc[key]["printed"], fc[key]["mismatches"], "spot", spot[key], "dated", files[-1]["dated"], fc[key]["examples"][:2])
    assert {r[1] for r in rows} == {"MBBS", "BDS"}, {r[1] for r in rows}  # served course codes are the app's (iteration 117)
    cats = sorted({r[3] for r in rows})
    data = {"format": "neet-state.v1", "state": "PB", "year": 2025, "rank_label": "AIR", "close_label": "Last rank allotted",
            "rule": "Last rank allotted: the highest NEET AIR holding a seat per college + course + quota + allotted category (the seat's category, as "
                    "printed; a shifted seat counts where it was shifted to) in BFUHS's official allotment list of that round (interpreted from the "
                    "candidate-wise list; R3 is the list after weeding out joined candidates).",
            "rounds": [{"key": k, "label": lb, "source": B + u, "title": f"BFUHS · {lb} · 2025 · MBBS/BDS allotment list", "dated": ("printed " + f["dated"]) if f["dated"] else "",
                        "line": f"Last rank allotted · {lb} · official allotment list"} for (k, lb, u, _), f in zip(ROUNDS, files)],
            "final_round": "R3",  # the stray list holds only its 26 seat groups: the latest regular round is the default (as MH, P127)
            "source": {"title": "BFUHS Faridkot · NEET UG 2025 MBBS/BDS online counselling allotment lists", "url": "https://bfuhs.ac.in/", "label": "Official BFUHS (bfuhs.ac.in)", "files": files},
            "domicile": {"text": "", "source": "https://bfuhs.ac.in/", "note": "BFUHS's official 2025 MBBS/BDS notification"},
            "quotas": sorted({r[2] for r in rows}), "rows": rows, "colleges": {c: {"official": n, "id": None, "mcc": None} for n, c in codes.items()},
            "categories": (["Open"] if "Open" in cats else []) + [c for c in cats if c != "Open"],
            "full_row_check": {k: {kk: vv for kk, vv in v.items() if kk != "examples"} for k, v in fc.items()}, "spot_check_rounds": spot}
    with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
    json.dump(fc, open("/app/memory/product/phase129/fullcheck_pb.json", "w"), indent=1, ensure_ascii=False)
    json.dump(spot, open("/app/memory/product/phase129/spot_pb.json", "w"), indent=1)
    print("rows", len(rows), "colleges", len(codes), "categories", cats)
