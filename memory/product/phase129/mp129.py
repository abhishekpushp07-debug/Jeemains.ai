"""Phase 129 (REQ-12903..12907/12910): Madhya Pradesh DME "Allotment List (Provisional) - MP State Combined NEET UG Counselling 2025"
(candidate-wise). Columns come from each table's own header row (S.NO / NEET UG 2025 AI RANK / MP STATE RANK / ALLOTTED INSTITUTE
TYPE / ALLOTTED COURSE / ALLOTTED COLLEGE / ALLOTTED CATEGORY/CLASS ...). MP prints the SEAT's allotted category, so a row is a real
seat-category closing value: per college + course + institute type + allotted category/class -> the last (highest) NEET AIR allotted,
the first and the count. Names / roll numbers are read past, never kept. Page by page, checkpoint every 25 pages.
    cd /app/backend && nice -n 15 prlimit --as=2500000000 python3 /app/memory/product/phase129/mp129.py R1=/tmp/p129/MP_final.pdf [R2=...]
"""
import gc
import json
import os
import re
import sys

import pdfplumber

CK = "/tmp/p129/ck"
os.makedirs(CK, exist_ok=True)
NEED = ["S.NO", "NEET UG 2025 AI RANK", "ALLOTTED INSTITUTE TYPE", "ALLOTTED COURSE", "ALLOTTED COLLEGE", "ALLOTTED CATEGORY/CLASS"]


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def parse(key, pdf):
    ck = f"{CK}/MP-{key}.json"
    st = json.load(open(ck)) if os.path.exists(ck) else {"next": 0, "agg": {}, "rows": 0, "not_allotted": 0, "bad": 0, "headers": [], "title": ""}
    with pdfplumber.open(pdf) as P:
        n = len(P.pages)
        for i in range(st["next"], n):
            pg = P.pages[i]
            for tb in pg.extract_tables():
                cols = None
                for r in tb:
                    c = [norm(x) for x in r]
                    if c and c[0] and "Allotment List" in c[0] and not st["title"]:
                        st["title"] = c[0]
                    if c and c[0] == "S.NO":
                        cols = c
                        h = " | ".join(cols)
                        if h not in st["headers"]:
                            st["headers"].append(h)
                        assert all(x in cols for x in NEED), cols
                        continue
                    if not cols or not c or not c[0].isdigit():
                        continue
                    if len(c) != len(cols):
                        st["bad"] += 1
                        continue
                    v = dict(zip(cols, c))
                    if v["ALLOTTED COLLEGE"] == "NOT ALLOTTED":
                        st["not_allotted"] += 1
                        continue
                    if not v["NEET UG 2025 AI RANK"].isdigit():
                        st["bad"] += 1
                        continue
                    air = int(v["NEET UG 2025 AI RANK"])
                    k = "\t".join([v["ALLOTTED COLLEGE"], v["ALLOTTED COURSE"], v["ALLOTTED INSTITUTE TYPE"], v["ALLOTTED CATEGORY/CLASS"]])
                    a = st["agg"].get(k)
                    if a is None:
                        st["agg"][k] = [air, i + 1, air, 1]
                    else:
                        if air > a[0]:
                            a[0], a[1] = air, i + 1
                        a[2] = min(a[2], air)
                        a[3] += 1
                    st["rows"] += 1
            pg.flush_cache()
            del pg
            if (i + 1) % 25 == 0 or i + 1 == n:
                st["next"], st["pages"] = i + 1, n
                json.dump(st, open(ck + ".tmp", "w"))
                os.replace(ck + ".tmp", ck)
                gc.collect()
    return st


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        key, pdf = arg.split("=", 1)
        st = parse(key, pdf)
        print(key, st["title"][:90], "| rows", st["rows"], "keys", len(st["agg"]), "not allotted", st["not_allotted"], "bad", st["bad"], "headers", len(st["headers"]), flush=True)
