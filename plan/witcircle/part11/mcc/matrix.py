"""Pocket 1.1.13: MCC's Round 1 seat matrices, read row by row.

Each row: state, college type (All India except central university, AIIMS, deemed ...), college as MCC writes it,
quota, course, seat category (OP/BC/EW/SC/ST with NO, or PH for PwD) and seats. Writes /app/plan/witcircle/part11/mcc/data/matrix/<doc>.jsonl.gz
and prints the seats per course, quota kind and year. Usage: python3 matrix.py [doc id ...]
"""
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402
from words import QUOTAS  # noqa: E402

OUT = Path("/app/plan/witcircle/part11/mcc/data/matrix")
COLS = {"statename": "state", "institutetype": "type", "institute": "inst", "quota": "quota", "branch": "course", "program": "course",
        "category": "cat", "totalseats": "seats", "seatgender": "gender", "description": "desc"}
# 2024 and 2025 matrices are wide: one column of seats per category, then the total.
WIDE = {"open": "OPEN", "openpwd": "OPEN-PWD", "general-ews": "EWS", "general-ewspwd": "EWS-PWD", "obc": "OBC", "obcpwd": "OBC-PWD",
        "sc": "SC", "scpwd": "SC-PWD", "st": "ST", "stpwd": "ST-PWD"}
CAT = {"OP": "OPEN", "BC": "OBC", "EW": "EWS", "SC": "SC", "ST": "ST"}


def text(c) -> str:
    return re.sub(r"\s+", " ", (c or "").replace("\n", " ")).strip()


def flat(s) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def quota_of(raw: str, course):
    """MCC's quota words, also when the 2026 matrix cuts them short ("Employees State Insurance", "...(CW) IP")."""
    f = flat(raw)
    if f in QUOTAS:
        return QUOTAS[f][0]
    hits = sorted({v[0] for k, v in QUOTAS.items() if k.startswith(f)}) if len(f) >= 12 else []
    if len(hits) == 1:
        return hits[0]
    if hits and set(hits) <= {"ESI", "EN"}:
        return "EN" if course == "BSCN" else "ESI"
    if hits and set(hits) <= {"CW", "DW", "IW"}:
        return "CW?"  # settled below from the college's own DU or IP seats
    return None


def course_of(branch: str):
    b = flat(branch)
    return "MBBS" if b.startswith("mbbs") else "BDS" if b.startswith("bds") else "BSCN" if "nursing" in b else None


def read(d: dict) -> dict:
    doc = pymupdf.open(str(local(d)))
    rows, names, bad = [], None, Counter()
    for p in range(doc.page_count):
        for tb in doc[p].find_tables().tables:
            for r in tb.extract():
                cells = [text(c) for c in r]
                keys = [COLS.get(flat(c)) or ("w:" + WIDE[flat(c)] if flat(c) in WIDE else None) for c in cells]
                if "inst" in keys and "seats" in keys:
                    names = keys
                    continue
                if not names or len(cells) != len(names):
                    continue
                v = {k: c for k, c in zip(names, cells) if k}
                if not v.get("seats", "").isdigit():
                    continue
                course = course_of(v.get("course", ""))
                q = quota_of(v.get("quota", ""), course)
                q = (q,) if q else None
                code = re.search(r"\(\s*(\d[\d ]{4,7}\d)\s*\)\s*$", v.get("inst", ""))  # MCC sometimes breaks the code: "(200 237)"
                base = {"page": p + 1, "state": v.get("state"), "type": v.get("type"), "inst": re.sub(r"\(\s*\d[\d ]{4,7}\d\s*\)\s*$", "", v.get("inst", "")).strip(),
                        "code": code.group(1).replace(" ", "") if code else None, "gender": v.get("gender")}
                if any(k and k.startswith("w:") for k in names):  # wide: one row per category with seats
                    if not (q and course):
                        bad[f"{v.get('quota')} | {v.get('course')}"] += 1
                        continue
                    parts = {k[2:]: int(c) for k, c in zip(names, cells) if k and k.startswith("w:") and c.isdigit()}
                    if sum(parts.values()) != int(v["seats"]):
                        bad[f"categories do not add up on page {p + 1}"] += 1
                    rows.extend({**base, "q": q[0], "c": course, "a": a, "seats": n} for a, n in parts.items() if n)
                    continue
                m = re.match(r"(OP|BC|EW|SC|ST)\s*(NO|PH)", v.get("cat", ""))
                if not (q and m and course):
                    bad[f"{v.get('quota')} | {v.get('cat')} | {v.get('course')}"] += 1
                    continue
                rows.append({**base, "q": q[0], "c": course, "a": CAT[m.group(1)] + ("-PWD" if m.group(2) == "PH" else ""), "seats": int(v["seats"])})
    has = {}
    for r in rows:
        has.setdefault(flat(r["inst"]), set()).add(r["q"])
    for r in rows:
        if r["q"] == "CW?":
            qs = has.get(flat(r["inst"]), set())
            r["q"] = "DW" if "DU" in qs else "IW" if "IP" in qs else "CW"
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"{d['_id']}.jsonl.gz", "wt") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    by = Counter()
    for r in rows:
        by[(r["c"], r["q"])] += r["seats"]
    return {"doc": d["_id"], "pages": doc.page_count, "rows": len(rows), "seats": sum(r["seats"] for r in rows), "by": {f"{c} {q}": n for (c, q), n in sorted(by.items())}, "unread": dict(bad)}


def main(ids):
    q = {"authority": "MCC", "kind": "seats"} if not ids else {"_id": {"$in": ids}}
    for d in db().wc_college_docs.find(q).sort([("year", 1), ("round", 1)]):
        print(json.dumps(read(d), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
