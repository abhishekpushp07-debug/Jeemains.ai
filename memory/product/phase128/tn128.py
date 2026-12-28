"""Phase 128 (REQ-12801..12804, 12813): Tamil Nadu Selection Committee 2025 MBBS/BDS provisional allotment lists (candidate-wise).
Columns are taken from each table's own header row (the lists differ: Management Quota R2 has no COMMUNITY, 7.5 % has no CATEGORY).
Derived aggregate only: per college + course + college type + quota + community (as printed) + special category (as printed) -> the last
(highest) GRANK allotted, the first and the count. Names / ARNO never leave this process. Page by page, checkpoints every 25 pages.
    cd /app/backend && nice -n 15 prlimit --as=2500000000 python3 /app/memory/product/phase128/tn128.py
"""
import gc
import json
import os
import re
import sys

import pdfplumber

D = "/tmp/p128"
CK = f"{D}/ck"
os.makedirs(CK, exist_ok=True)
# key, quota as printed in the file's title, round label, file, printed date
FILES = [
    ("GQ-R2", "Government Quota", "Round 2", "24092025032122.pdf", "24.09.2025"),
    ("GQ-R3", "Government Quota", "Round 3", "03112025085045.pdf", "03.11.2025"),
    ("G75-R2", "7.5% Reservation", "Round 2", "24092025032550.pdf", "24.09.2025"),
    ("MQ-R1", "Management Quota", "Round 1", "18082025015708.pdf", "18.08.2025"),
    ("MQ-R2", "Management Quota", "Round 2", "24092025031752.pdf", "24.09.2025"),
    ("MQ-S", "Management Quota", "Stray Round", "17112025002649.pdf", "17.11.2025"),
]
NAMES = ["SNO", "GRANK", "ARNO", "NAME", "COMMUNITY", "T.MARK", "ALLOTTED FROM", "ALLOTTED TO", "CATEGORY", "STATUS"]


RANK = re.compile(r"^(\d+)([A-Z]?)$")


def rkey(r: str):
    """'701A' sorts after '701' and before '702' (the list's tie order)."""
    m = RANK.match(r)
    return (int(m.group(1)), m.group(2))


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()


def header_cols(h):
    """'SNO GRANK ARNO NAME COMMUNITY T.MARK ALLOTTED FROM ALLOTTED TO CATEGORY Status' -> the column names in printed order."""
    t, out = h.upper(), []
    for n in sorted(NAMES, key=lambda n: t.find(n) if t.find(n) >= 0 else 10 ** 6):
        if n in t and not (n == "ALLOTTED TO" and "ALLOTTED TO" not in t):
            out.append(n)
    return out


def seat(cell):
    """'GQ_MBBS (Govt. Colleges)\\nMADRAS MEDICAL COLLEGE, CHENNAI' -> ('MBBS', 'Govt. Colleges', 'MADRAS MEDICAL COLLEGE, CHENNAI', 'GQ')."""
    first, _, rest = (cell or "").partition("\n")
    m = re.match(r"^(?:([A-Z0-9]+)_)?(MBBS|BDS)\s*\(([^)]*)\)\s*$", first.strip())  # GQ_ / MQ_ / NRI_ / A1_ (ESIC) / none (7.5 %)
    return (m.group(2), m.group(3), norm(rest), m.group(1) or "") if m else None


def parse(key, fn):
    ck = f"{CK}/{key}.json"
    st = json.load(open(ck)) if os.path.exists(ck) else {"next": 0, "agg": {}, "rows": 0, "skipped": 0, "status": {}, "headers": [], "category": {}}
    with pdfplumber.open(f"{D}/TN_{fn}") as pdf:
        n = len(pdf.pages)
        for i in range(st["next"], n):
            pg = pdf.pages[i]
            for tb in pg.extract_tables():
                cols = None
                for r in tb:
                    if r and r[0] and r[0].upper().startswith("SNO"):
                        cols = header_cols(r[0] if r[1] is None else " ".join(norm(x) for x in r if x))
                        if " | ".join(cols) not in st["headers"]:
                            st["headers"].append(" | ".join(cols))
                        continue
                    if not cols:
                        continue
                    c = [x for x in r]
                    # the table's cells line up with the header names (NAME / ARNO cells are read past, never kept)
                    if len(c) != len(cols) or not (norm(c[0]).isdigit() and RANK.match(norm(c[1]))):  # tie ranks print a suffix: 701A (iteration 113)
                        st["skipped"] += 1
                        continue
                    v = dict(zip(cols, c))
                    s = seat(v.get("ALLOTTED TO"))
                    status = norm(v.get("STATUS"))
                    st["status"][status] = st["status"].get(status, 0) + 1
                    if not s:
                        st["skipped"] += 1
                        continue
                    course, ctype, college, code = s
                    comm = norm(v.get("COMMUNITY")) or "-"
                    cat = norm(v.get("CATEGORY")) or "-"
                    st["category"][cat] = st["category"].get(cat, 0) + 1
                    rank = norm(v["GRANK"])
                    k = "\t".join([college, course, ctype, code, comm, cat])
                    a = st["agg"].get(k)
                    if a is None:
                        st["agg"][k] = [rank, i + 1, rank, 1]
                    else:
                        if rkey(rank) > rkey(a[0]):
                            a[0], a[1] = rank, i + 1
                        a[2] = min(a[2], rank, key=rkey)
                        a[3] += 1
                    st["rows"] += 1
            pg.flush_cache()
            del pg
            if (i + 1) % 25 == 0 or i + 1 == n:
                st["next"] = i + 1
                st["pages"] = n
                json.dump(st, open(ck + ".tmp", "w"))
                os.replace(ck + ".tmp", ck)
                gc.collect()
                print(key, i + 1, "/", n, "rows", st["rows"], flush=True)
    return st


if __name__ == "__main__":
    for key, quota, label, fn, dated in FILES:
        st = parse(key, fn)
        print(key, "rows", st["rows"], "keys", len(st["agg"]), "skipped", st["skipped"], "headers", st["headers"], "status", st["status"],
              "category", st["category"], flush=True)
    sys.exit(0)
