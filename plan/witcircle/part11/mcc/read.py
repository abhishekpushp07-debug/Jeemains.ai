"""Pocket 1.1.3: every row of every kept MCC result, read by its column positions.

MCC's lists come in five layouts (one round; Round 2 with Round 1 beside it; Round 3 with Rounds 1 and 2 beside it;
with or without SNo; with a RollNo column in 2026's late rounds), and the table engine sometimes splits a column in two.
So each document's header row is found once, each header cell's x-range becomes a column ("Round 2 quota", "Round 3
institute" ...), and every cell on every page goes to the column under its centre. A row is one candidate.

Writes /app/plan/witcircle/part11/mcc/data/rows/<doc id>.jsonl.gz (kept in object storage by keep_rows.py) and prints per-document counts.
Usage: python3 read.py [doc id ...]   (default: every MCC document in wc_college_docs)
"""
import gzip
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from docs import CACHE, db, local  # noqa: E402

OUT = Path("/app/plan/witcircle/part11/mcc/data/rows")
SEM = {"sno": "sno", "rank": "rank", "rollno": "roll", "allottedquota": "quota", "allotedquota": "quota",
       "allottedinstitute": "inst", "allotedinstitute": "inst", "course": "course", "courseid": "course", "remarks": "remarks",
       "allotedcategory": "acat", "allottedcategory": "acat", "candidatecategory": "ccat", "optionno.": "opt", "optionno": "opt"}
RANKLIKE = re.compile(r"^\d+(\.\d+)?$")


def text(c) -> str:
    return re.sub(r"\s+", " ", (c or "").replace("\n", " ")).strip()


def layout(doc):
    """The columns of a document: [(x0, x1, group, name)], groups numbered left to right, the last is this round."""
    for p in range(min(8, doc.page_count)):
        for tb in doc[p].find_tables().tables:
            rows = tb.extract()
            for i, r in enumerate(rows):
                names = [text(c) for c in r]
                if "Rank" not in names:
                    continue
                cells = tb.rows[i].cells
                starts = []
                if i > 0:
                    for c, bb in zip(rows[i - 1], tb.rows[i - 1].cells):
                        if bb and re.match(r"Round \d", text(c)):
                            starts.append(bb[0])
                cols = []
                for name, bb in zip(names, cells):
                    if bb is None:
                        continue
                    key = SEM.get(name.lower().replace(" ", ""))
                    if key is None:
                        if name:
                            raise ValueError(f"unknown column {name!r}")
                        if cols:  # a split column: its strip belongs to the column on its left
                            x0, _, g, k = cols[-1]
                            cols[-1] = (x0, bb[2], g, k)
                        continue
                    xc = (bb[0] + bb[2]) / 2
                    g = sum(1 for s in starts if xc >= s - 1) - 1 if starts else 0
                    cols.append((bb[0], bb[2], max(g, 0), key))
                return cols, p
    raise ValueError("no header row found")


_DOCS = {}


def page_rows(task):
    path, p, cols = task
    doc = _DOCS.get(path) or _DOCS.setdefault(path, pymupdf.open(path))
    out = []
    for tb in doc[p].find_tables().tables:
        for r, row in zip(tb.extract(), tb.rows):
            vals = {}
            for c, bb in zip(r, row.cells):
                if bb is None or not text(c):
                    continue
                xc = (bb[0] + bb[2]) / 2
                inside = [k for k in cols if k[0] - 2 <= xc <= k[1] + 2]
                k = inside[0] if inside else min(cols, key=lambda k: min(abs(xc - k[0]), abs(xc - k[1])))
                vals.setdefault((k[2], k[3]), []).append(text(c))
            joined = {k: " ".join(v) for k, v in vals.items()}
            rank = next((v for (g, k), v in joined.items() if k == "rank"), "")
            if not RANKLIKE.match(rank):
                continue  # the title, the header or a page note
            groups = {}
            for (g, k), v in joined.items():
                if k in ("sno", "rank", "roll"):
                    continue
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
    for _, got in sorted(pool.imap_unordered(page_rows, [(path, p, cols) for p in range(head, doc.page_count)], chunksize=6)):
        rows.extend(got)
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"{d['_id']}.jsonl.gz", "wt") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    snos = [r["sno"] for r in rows if r["sno"] is not None]
    return {"doc": d["_id"], "pages": doc.page_count, "rows": len(rows), "groups": max(k[2] for k in cols) + 1,
            "columns": [f"{g}:{k}" for _, _, g, k in cols], "sno_ok": snos == list(range(1, len(snos) + 1)) if snos else None,
            "sno_rows": len(snos)}


def main(ids):
    q = {"authority": "MCC", "kind": "result"} if not ids else {"_id": {"$in": ids}}
    with Pool(3) as pool:  # the machine has 4 CPUs
        for d in db().wc_college_docs.find(q).sort([("year", 1), ("round", 1)]):
            print(json.dumps(read(d, pool)), flush=True)


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    main(sys.argv[1:])
