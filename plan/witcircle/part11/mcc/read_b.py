"""Pocket 1.1.21 (second read): every MCC row read again a separate way, to check read.py.

read.py lets the table engine find the cells. This read finds them itself: the table's horizontal rules (the short line
segments MCC's report draws under each cell, gathered across the rank column) bound each row, the header's x-ranges
(found once per document, as in read.py) bound each column, and every word goes to the row and column under its centre.
Both reads must give the same candidates with the same seats; compare.py lists any difference.

Writes /app/plan/witcircle/part11/mcc/data/rows_b/<doc id>.jsonl.gz. Usage: python3 read_b.py [doc id ...]
"""
import gzip
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402
from read import RANKLIKE, layout  # noqa: E402

OUT = Path("/app/plan/witcircle/part11/mcc/data/rows_b")
_DOCS = {}


def bands(page, x_rank: float):
    """The y-ranges of the table's rows on this page: between consecutive rules that cross the rank column."""
    ys, m = set(), page.rotation_matrix  # landscape lists are stored turned: work in the page as it is read
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1] * m, it[2] * m
                if abs(a.y - b.y) < 0.6 and min(a.x, b.x) - 1 <= x_rank <= max(a.x, b.x) + 1:
                    ys.add(round(a.y, 1))
            elif it[0] == "re":
                r = it[1] * m
                if r.height < 1.2 and r.x0 - 1 <= x_rank <= r.x1 + 1:
                    ys.add(round(r.y0, 1))
    ys = sorted(ys)
    merged = []
    for y in ys:  # a double rule is one rule
        if not merged or y - merged[-1] > 2:
            merged.append(y)
    return list(zip(merged, merged[1:]))


def page_rows(task):
    path, p, cols = task
    doc = _DOCS.get(path) or _DOCS.setdefault(path, pymupdf.open(path))
    page = doc[p]
    rank_col = next(c for c in cols if c[3] == "rank")
    rows = bands(page, (rank_col[0] + rank_col[1]) / 2)
    cells = [dict() for _ in rows]
    words = []
    for x0, y0, x1, y1, word, *_ in page.get_text("words"):
        r = pymupdf.Rect(x0, y0, x1, y1) * page.rotation_matrix
        words.append((r.x0, r.y0, r.x1, r.y1, word))
    for x0, y0, x1, y1, word in sorted(words, key=lambda w: (round(w[1], 0), w[0])):
        yc, xc = (y0 + y1) / 2, (x0 + x1) / 2
        i = next((i for i, (a, b) in enumerate(rows) if a <= yc <= b), None)
        if i is None:
            continue
        inside = [c for c in cols if c[0] - 2 <= xc <= c[1] + 2]
        if not inside:
            continue
        c = inside[0]
        cells[i].setdefault((c[2], c[3]), []).append(word)
    out = []
    for got in cells:
        joined = {k: " ".join(v) for k, v in got.items()}
        rank = next((v for (g, k), v in joined.items() if k == "rank"), "")
        if not RANKLIKE.match(rank):
            continue
        groups = {}
        for (g, k), v in joined.items():
            if k not in ("sno", "rank", "roll"):
                groups.setdefault(g, {})[k] = v
        sno = next((v for (g, k), v in joined.items() if k == "sno"), None)
        out.append({"page": p + 1, "sno": int(sno) if sno and sno.isdigit() else None, "rank": rank,
                    "rounds": [groups.get(g, {}) for g in range(max(k[2] for k in cols) + 1)]})
    return p, out


def read(d: dict, pool: Pool) -> dict:
    path = str(local(d))
    doc = pymupdf.open(path)
    cols, head = layout(doc)
    rows = []
    for _, got in sorted(pool.imap_unordered(page_rows, [(path, p, cols) for p in range(head, doc.page_count)], chunksize=20)):
        rows.extend(got)
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"{d['_id']}.jsonl.gz", "wt") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return {"doc": d["_id"], "rows": len(rows)}


def main(ids):
    q = {"authority": "MCC", "kind": "result"} if not ids else {"_id": {"$in": ids}}
    with Pool(3) as pool:
        for d in db().wc_college_docs.find(q).sort([("year", 1), ("round", 1)]):
            print(json.dumps(read(d, pool)), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
