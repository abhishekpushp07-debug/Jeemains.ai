"""Phase 129: Madhya Pradesh from DME's OFFICIAL opening/closing reports (dme.mponline.gov.in DMEUG/2025/), one per round:
R1 = "Revised First Round Allotment Opening Closing" (V002_34; V001_30 superseded by it), R2 = "Second Round Allotment Opening
Closing" (SR_REPORT_65), MOPUP = "MOP UP Round Allotment Opening Closing" (V2_93, 05.11.2025). The reports print the SEAT's
allotted category/class and NEET AI ranks, so a row is the official opening / closing AIR per institute + course + institute type +
MP-domicile status + category/class.
Build reader: pdfplumber table cells, columns named by each table's header row (printed rotated: decoded by reversing the letters).
Second reader (full row, REQ-12907): poppler - the column order from each page's `pdftotext -raw` header words, the values from the
page's `pdftotext -layout` rows (read right-to-left after the course). Writes data/rank/neet_state/MP.json.gz (NEW: served only once
the P129 flag turns MP ON), fullcheck.json and spot_mp.json.
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase129/mpbuild129.py"""
import gzip
import json
import random
import re
import subprocess

import pdfplumber

D = "/tmp/p129"
REG = {f["url"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "MP" and f.get("stored")}
B = "https://dme.mponline.gov.in/ql_dme/DMECounselling_Public/DMEUG/2025/"
ROUNDS = [("R1", "Round 1 (revised)", B + "2025_DME_UG_%20Revised%20First%20Round%20Allotment%20Opening%20Closing%20_FR_V002_34.pdf"),
          ("R2", "Round 2", B + "Display%20Second%20Round%20Allotment%20Opening%20Closing%202025_DME_UG_SR_REPORT_65.pdf"),
          ("MOPUP", "Mop-up Round", B + "DISPLAY_OPENING_CLOSING%20MOPUP%20ROUND%20V2_93.pdf")]
OUT = "/app/backend/data/rank/neet_state/MP.json.gz"
PRINTED, TWO = {}, {}  # two-row seat groups: the printed text per value, and the printed rows (for the served full-row check)


def pdf_of(url):
    return f"{D}/MP_{REG[url]['object'].split('/')[-1][:13]}.pdf"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def build(url):
    rows, title, heads = {}, "", set()
    with pdfplumber.open(pdf_of(url)) as P:
        for pg in P.pages:
            for tb in pg.extract_tables():
                cols = None
                for r in tb:
                    c = [norm(x) for x in r]
                    if "Opening Closing" in c[0] and not title:
                        title = c[0]
                    if re.sub(r"\s+", "", r[0] or "")[::-1] == "INST_CODE":
                        cols = [re.sub(r"\s+", "", x or "")[::-1] for x in r]  # rotated header, letters come out reversed
                        heads.add(" | ".join(cols))
                        continue
                    if cols and c[0].isdigit():
                        v = dict(zip(cols, c))
                        k = (v["INST_CODE"], v["COURSE"], f"{v['INST_TYPE']} · MP domicile {('YES' if v['MPDOMICILESTATUS'] in ('YES', 'Y') else 'NO')}", v["ALLOTTEDCATEGORY/CLASS"])
                        val = (int(v["CLOSINGAIRANK"]), int(v["OPENINGAIRANK"]), int(v["TOTALALLOTTED"]), v["INST_NAME"])
                        # root (29 Dec): the mop-up report prints some seat groups on two rows - kept as printed, never combined
                        rows.setdefault(k, []).append(val)
            pg.flush_cache()
    return rows, title, sorted(heads)


def second(url):
    pdf, out = pdf_of(url), {}
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    for p in range(1, n + 1):
        raw = subprocess.run(["pdftotext", "-raw", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout.split()
        i = raw.index("COURSE")
        hdr = " ".join(raw[i + 1: raw.index("STATUS") + 1])  # OPENING AI RANK CLOSING AI RANK OPENING NEET AI SCORE ... STATUS
        labels = re.findall(r"OPENING AI RANK|CLOSING AI RANK|OPENING NEET AI SCORE|CLOSING NEET AI SCORE|CATEGORY/CLASS|TOTAL ALLOTTED|MP DOMICILE STATUS", hdr)
        assert len(labels) == 7, hdr
        for ln in subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout.splitlines():
            m = re.match(r"^\s*(\d{3})\s+(\S+)\s+.*?\s(MBBS|BDS)\s+(.+)$", ln)
            if not m:
                continue
            vals = m.group(4).split()
            if len(vals) == 6 and re.fullmatch(r"\d+(Y|N|YES|NO)", vals[-1]):  # R2 prints TOTAL and the domicile flag with no gap ("5Y")
                vals = vals[:-1] + re.findall(r"\d+|[A-Z]+", vals[-1])
            if len(vals) != 7:
                continue
            v = dict(zip(labels, vals))
            k = (m.group(1), m.group(3), f"{m.group(2)} · MP domicile {('YES' if v['MP DOMICILE STATUS'] in ('YES', 'Y') else 'NO')}", v["CATEGORY/CLASS"])
            out.setdefault(k, []).append((int(v["CLOSING AI RANK"]), int(v["OPENING AI RANK"]), int(v["TOTAL ALLOTTED"])))
    return {k: tuple(v) for k, v in out.items()}


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/app/memory/product/phase127")
    from fullcheck127 import compare
    allrows, names, files, fc, spot = [], {}, [], {}, {}
    for key, label, url in ROUNDS:
        rows, title, heads = build(url)
        for (code, course, quota, cat), vals in sorted(rows.items()):
            top = max(vals, key=lambda x: x[0])  # the fit band uses the larger printed closing AIR
            allrows.append([code, course, quota, cat, key, top[0], top[1], top[2]])
            names.setdefault(code, top[3])
            if len(vals) > 1:  # both printed values shown as-is
                two = "|".join(map(str, (code, course, quota, cat, key)))
                PRINTED[two] = [" · ".join(f"{x[0]:,}" for x in vals) + " (do rows printed)", " · ".join(f"{x[1]:,}" for x in vals)]
                TWO[two] = [list(x[:3]) for x in vals]
        sec = second(url)
        fc[key] = compare({k: tuple(x[:3] for x in v) for k, v in rows.items()}, sec) | {"header_orders": heads}
        sample = random.Random(1290 + len(key)).sample(sorted(rows), 20)
        spot[key] = {"cells": 20, "passed": sum(sec.get(k) == tuple(x[:3] for x in rows[k]) for k in sample)}
        r = REG[url]
        files.append({"round": key, "title": title, "url": url, "sha256": r["sha256"], "pages": r["pages"], "object": r["object"]})
        fc[key]["two_printed_rows"] = sum(len(v) > 1 for v in rows.values())
        print(key, title[:80], "two-row groups", fc[key]["two_printed_rows"], "rows", len(rows), "full-row", fc[key]["served"], fc[key]["printed"], fc[key]["mismatches"], "spot", spot[key]["passed"])
    cats = sorted({r[3] for r in allrows})
    main = [c for c in ("UR/X/OP", "EWS/X/OP", "OBC/X/OP", "SC/X/OP", "ST/X/OP") if c in cats]
    data = {"format": "neet-state.v1", "state": "MP", "year": 2025, "rank_label": "AIR",
            "rule": "Opening / closing NEET AI rank per institute + course + institute type + MP-domicile status + allotted category/class, as printed in "
                    "DME Madhya Pradesh's official opening/closing report of that round (the seat's category, e.g. UR/X/OP).",
            "rounds": [{"key": k, "label": lb, "source": u, "title": f"DME Madhya Pradesh · {lb} · 2025 · {files[i]['title'].split(' - ')[0]}",
                        "dated": ("printed " + m.group(1)) if (m := re.search(r"Date:-\s*([\d.]+)", files[i]["title"])) else ""}
                       for i, (k, lb, u) in enumerate(ROUNDS)],
            "final_round": "MOPUP",
            "source": {"title": "DME Madhya Pradesh · MP State Combined NEET UG Counselling 2025 · Allotment Opening Closing reports",
                       "url": "https://dme.mponline.gov.in/", "label": "Official DME MP (dme.mponline.gov.in)", "files": files},
            "domicile": {"text": "", "source": "https://dme.mponline.gov.in/", "note": "DME MP's official 2025 counselling rules"},
            "legend": "Category/class as printed: category / sub-category (X = none, FF, PH, SN, GS ...) / OP or F",
            "info": "Mop-up report kuch seat groups do lines me chhaapti hai (fresh / upgrade alag nahi likha) - dono values jaise chhapi hain waise dikhti hain; fit band bada closing rank leta hai",
            "printed_ranks": PRINTED, "printed_rows": TWO,
            "quotas": sorted({r[2] for r in allrows}), "rows": allrows,
            "colleges": {c: {"official": n, "id": None, "mcc": None} for c, n in names.items()},
            "categories": main + [c for c in cats if c not in main],
            "full_row_check": {k: {kk: vv for kk, vv in v.items() if kk != "examples"} for k, v in fc.items()},
            "spot_check_rounds": spot}
    with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as g:
        g.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode())
    json.dump(fc, open("/app/memory/product/phase129/fullcheck.json", "w"), indent=1)
    json.dump(spot, open("/app/memory/product/phase129/spot_mp.json", "w"), indent=1)
    print("rows", len(allrows), "colleges", len(names), "categories", len(cats))
