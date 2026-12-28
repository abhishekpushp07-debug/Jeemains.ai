"""Phase 127 (REQ-12703/12705/12706): West Bengal WBMCC UG 2025 Round 1-3 provisional seat allotment results (candidate-wise,
484/509/551 pages, no names). Derived aggregate only: per institute + course + allotted quota + allotted category as printed, the
last (highest) AIR allotted, the first (lowest) and the count. Nothing candidate-wise is written anywhere.
Streams page by page (pdfplumber, cache flushed per page) and checkpoints every 25 pages (Q-12705: 0 pod restarts):
    cd /app/backend && nice -n 15 prlimit --as=2500000000 python3 /app/memory/product/phase127/wb127.py
"""
import gc
import hashlib
import json
import os
import re
import sys

import pdfplumber

D = "/tmp/p127"
CK = f"{D}/wb_ckpt"
os.makedirs(CK, exist_ok=True)
REG = {f["round"]: f for f in json.load(open("/app/memory/product/phase125/register.json"))["files"] if f["state"] == "WB" and f.get("pages")}
RN = [("R1", "Round 1", "round-1"), ("R2", "Round 2", "round-2"), ("R3", "Round 3", "round-3")]
HEAD = ["ROUND", "ALL INDIA RANK", "CHOICE NO.", "INSTITUTE", "COURSE", "ALLOTTED QUOTA", "ALLOTTED CATEGORY", "CANDIDATE CATEGORY", "STATUS"]


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def fn_of(reg):
    return f"{D}/WB_{reg['object'].split('/')[-1]}"


def parse(key, reg):
    """-> {agg_key: [max_air, page_of_max, min_air, count]}, meta. Restart-safe via the per-round checkpoint."""
    ck = f"{CK}/{key}.json"
    st = json.load(open(ck)) if os.path.exists(ck) else {"next": 0, "agg": {}, "rows": 0, "bad": 0, "status": {}, "round_col": {}}
    fn = fn_of(reg)
    assert hashlib.sha256(open(fn, "rb").read()).hexdigest() == reg["sha256"], fn
    with pdfplumber.open(fn) as pdf:
        n = len(pdf.pages)
        for i in range(st["next"], n):
            pg = pdf.pages[i]
            for tb in pg.extract_tables():
                for r in tb:
                    c = [norm(x) for x in r]
                    if len(c) != 9 or c[0] == "ROUND":
                        if len(c) == 9 and c != HEAD:
                            st["bad"] += 1
                        continue
                    if not (c[0].isdigit() and c[1].isdigit()):
                        st["bad"] += 1
                        continue
                    air = int(c[1])
                    k = "\t".join([c[3], c[4], c[5], c[6]])
                    a = st["agg"].get(k)
                    if a is None:
                        st["agg"][k] = [air, i + 1, air, 1]
                    else:
                        if air > a[0]:
                            a[0], a[1] = air, i + 1
                        a[2] = min(a[2], air)
                        a[3] += 1
                    st["rows"] += 1
                    st["status"][c[8]] = st["status"].get(c[8], 0) + 1
                    st["round_col"][c[0]] = st["round_col"].get(c[0], 0) + 1
            pg.flush_cache()
            del pg
            if (i + 1) % 25 == 0 or i + 1 == n:
                st["next"] = i + 1
                json.dump(st, open(ck + ".tmp", "w"))
                os.replace(ck + ".tmp", ck)
                gc.collect()
                print(key, i + 1, "/", n, "rows", st["rows"], flush=True)
    st["pages"] = n
    return st


if __name__ == "__main__":
    for key, label, rk in RN:
        st = parse(key, REG[rk])
        print(key, "rows", st["rows"], "keys", len(st["agg"]), "bad", st["bad"], "status", st["status"], "round col", st["round_col"], flush=True)
    sys.exit(0)
