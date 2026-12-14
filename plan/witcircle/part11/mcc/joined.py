"""Pocket 1.1.7 (anchor): MCC's own college codes for 2026, from its "Admitted / joined candidates up to Round 3" list.

2024 and 2025 seat matrices carry each college's MCC code; 2026's matrix does not, but this official 2026 list gives
the code beside the college written exactly as in 2026's allotment lists. Writes /app/plan/witcircle/part11/mcc/data/codes_2026.json
{code: [full names]} and keeps the list itself as an MCC document (kind "joined").
"""
import json
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402
from read_b import bands  # noqa: E402

_DOC = {}


def columns(doc):
    """The x-ranges of the code and institute columns, from the header row (the table engine, once)."""
    for tb in doc[0].find_tables().tables:
        for r, row in zip(tb.extract(), tb.rows):
            names = [re.sub(r"\s+", "", (c or "")).lower() for c in r]
            if "institutecode" in names:
                at = {n: bb for n, bb in zip(names, row.cells) if bb}
                return at["air"], at["institutecode"], at["institute"]
    raise ValueError("no header")


def page(task):
    """Rows between the table's rules (as read_b.py), words to the column under their centre."""
    path, p, (air, code_bb, inst_bb) = task
    doc = _DOC.get(path) or _DOC.setdefault(path, pymupdf.open(path))
    pg = doc[p]
    rows = bands(pg, (air[0] + air[2]) / 2)
    got = [{"code": [], "inst": []} for _ in rows]
    for x0, y0, x1, y1, w, *_ in pg.get_text("words"):
        r = pymupdf.Rect(x0, y0, x1, y1) * pg.rotation_matrix
        yc, xc = (r.y0 + r.y1) / 2, (r.x0 + r.x1) / 2
        i = next((i for i, (a, b) in enumerate(rows) if a <= yc <= b), None)
        if i is None:
            continue
        if code_bb[0] - 2 <= xc <= code_bb[2] + 2:
            got[i]["code"].append(w)
        elif inst_bb[0] - 2 <= xc <= inst_bb[2] + 2:
            got[i]["inst"].append((round(r.y0), r.x0, w))
    out = []
    for g in got:
        code = "".join(g["code"])
        if re.fullmatch(r"\d{5,6}", code):
            out.append((code, " ".join(w for *_, w in sorted(g["inst"]))))
    return out


def main():
    d = db().wc_college_docs.find_one({"_id": "mcc_2026_JOINED_R3"})
    path = str(local(d))
    doc = pymupdf.open(path)
    n, cols = doc.page_count, columns(doc)
    codes = defaultdict(set)
    with Pool(3) as pool:
        for got in pool.imap_unordered(page, [(path, p, cols) for p in range(n)], chunksize=30):
            for c, name in got:
                codes[c].add(name)
    Path("/app/plan/witcircle/part11/mcc/data/codes_2026.json").write_text(json.dumps({c: sorted(v) for c, v in codes.items()}, ensure_ascii=False, indent=0))
    print(len(codes), "codes from", n, "pages")


if __name__ == "__main__":
    main()
