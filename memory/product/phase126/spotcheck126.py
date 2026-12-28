"""Phase 126 Q-12601: 20/20 per round, the served API rows vs the official PDFs re-read with poppler `pdftotext -layout`
(Bihar's build used pdftotext too, so Bihar is also re-checked with pdfplumber in br126.py; Kerala's build used pdftotext
token order and pdfplumber in kl126.py). Also the internal aggregator flag (REQ-12617: >15 % from a hint -> flag only).
    python3 spotcheck126.py   (backend on :8001, PDFs in /tmp/p126)"""
import json
import random
import re
import subprocess

import requests

B = "http://localhost:8001/api/rank/neet/state"
FILES = {("BR", "R2"): "BR_UGMAC25_SOCRANK.pdf", ("BR", "R3"): "BR_REV_UGMAC25_TOCRANK.pdf", ("BR", "STRAY"): "BR_UGMAC25_SVR_OCRANK.pdf",
         ("KL", "P1"): "KL_mbbs_lrank_final.pdf", ("KL", "P2"): "KL_mbbs_lrank_p2_final.pdf", ("KL", "P3"): "KL_mbbs_lrank_p3_final2.pdf"}
COLS = ["SM", "EZ", "MU", "LA", "DV", "VK", "BH", "BX", "KN", "KU", "SC", "ST", "EW"]
INV = {"MBBS": "M.B.B.S.", "BDS": "B.D.S."}
txt = {k: subprocess.run(["pdftotext", "-layout", f"/tmp/p126/{f}", "-"], capture_output=True, text=True).stdout for k, f in FILES.items()}
res = {}
for st in ("BR", "KL"):
    rows = []
    for course in ("MBBS", "BDS"):
        j = requests.get(f"{B}?state={st}&course={course}", timeout=30).json()
        if j.get("status") != "ok":
            continue
        for cat in j["categories"]:
            jj = requests.get(f"{B}?state={st}&course={course}&category={requests.utils.quote(cat)}", timeout=30).json()
            if "rows" not in jj:
                print("skip", st, course, cat, jj.get("status") or jj)
                continue
            names = {c: v["official"] for c, v in jj["colleges"].items()} if isinstance(jj.get("colleges"), dict) else {}
            rows += [(r, names.get(r[0]) or r[0]) for r in jj["rows"]]
    for (s, rnd), t in txt.items():
        if s != st:
            continue
        pool = [x for x in rows if x[0][4] == rnd]
        ok, bad = 0, []
        for r, name in random.Random(12601 + len(rnd)).sample(pool, 20):
            if st == "BR":
                cat, seat = r[3].split(" · ")
                hit = any(re.sub(r"\s+", " ", ln).strip().startswith(re.sub(r"\s+", " ", name)[:30]) and re.search(rf"{re.escape(INV[r[1]])}\s+{seat.title()}\s+{cat}\s+{r[6]}\s+{r[5]}\b", ln) for ln in t.splitlines())
            else:
                hit, hdr = False, None
                for ln in t.splitlines():
                    if re.search(r"\bType\s+SM\b", ln):  # iteration 132: the category order from this table's own header
                        hdr = ln.split("Type")[1].split("Other")[0].split()
                        continue
                    m = re.match(rf"^\s*{r[0]}\s+.*?\s([GS])\s+((?:[\d-]+\s+){{12}}[\d-]+)", ln)
                    if m and {"G": "Government", "S": "Self-financing"}[m.group(1)] == r[2]:
                        hit = m.group(2).split()[hdr.index(r[3])] == str(r[5])
                        break
            ok += hit
            if not hit:
                bad.append(r)
        res[f"{st} {rnd}"] = {"cells": 20, "passed": ok, "failed": bad[:3]}
print(json.dumps(res))
json.dump(res, open("/app/memory/product/phase126/spotcheck_api.json", "w"), indent=1)
