"""Pocket 1.1.21: the two reads of every MCC list must agree, row for row.

For each document: the same number of rows, the same ranks in the same order, and in every round the same quota,
course, categories and institute (compared without spaces, since the two reads join wrapped words differently).
Prints a line per document and up to 5 differences; writes /app/plan/witcircle/part11/mcc/data/compare.json.
"""
import gzip
import json
import re
import sys
from pathlib import Path

A, B = Path("/app/plan/witcircle/part11/mcc/data/rows"), Path("/app/plan/witcircle/part11/mcc/data/rows_b")


def load(p: Path):
    return [json.loads(line) for line in gzip.open(p, "rt")]


def flat(s: str) -> str:
    return re.sub(r"\s+", "", s or "").lower()


def key(r):
    return (r["rank"], tuple(tuple(flat(g.get(k, "")) for k in ("quota", "inst", "course", "acat", "ccat", "remarks")) for g in r["rounds"]))


def main(ids):
    report = {}
    names = ids or sorted(p.name[:-9] for p in A.glob("*.jsonl.gz") if (B / p.name).exists())
    for name in names:
        a, b = load(A / f"{name}.jsonl.gz"), load(B / f"{name}.jsonl.gz")
        diffs = []
        for i in range(max(len(a), len(b))):
            ka = key(a[i]) if i < len(a) else None
            kb = key(b[i]) if i < len(b) else None
            if ka != kb:
                diffs.append({"i": i, "a": a[i] if i < len(a) else None, "b": b[i] if i < len(b) else None})
        report[name] = {"a": len(a), "b": len(b), "differences": len(diffs), "first": diffs[:5]}
        print(name, len(a), len(b), "differences", len(diffs), flush=True)
        for d in diffs[:3]:
            print("   A", json.dumps(d["a"], ensure_ascii=False)[:400])
            print("   B", json.dumps(d["b"], ensure_ascii=False)[:400])
    out = Path("/app/plan/witcircle/part11/mcc/data/compare.json")
    kept = json.loads(out.read_text()) if out.exists() else {}
    kept.update(report)  # every document's last comparison stays in the one report
    out.write_text(json.dumps(kept, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
