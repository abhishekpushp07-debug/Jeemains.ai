"""Pocket 1.1.21 (third look): 50 numbers per round, picked at random, found again on their own PDF page.

Both readers built the rows; this looks at the document a third way. For 50 random closing ranks of every round in the
shown build, the PDF page named in the row is opened and its plain words are searched: the closing rank and the
candidate's serial number must both be on that page, on one printed line. Any miss is listed for the owner's review.
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402

PER_ROUND = 50


def text_of(v) -> str:
    return str(int(v)) if float(v).is_integer() else str(v)


def on_one_line(words, a: str, b: str) -> bool:
    wa = [w for w in words if w[4] == a]
    wb = [w for w in words if w[4] == b]
    for x in wa:
        for y in wb:
            if abs((x[1] + x[3]) - (y[1] + y[3])) < 6 or abs((x[0] + x[2]) - (y[0] + y[2])) < 6:  # level, or level when turned
                return True
    return False


def main():
    d = db()
    b = d.wc_college_builds.find_one({"authority": "MCC", "ok": True}, sort=[("at", -1)])
    rows = defaultdict(list)
    for r in d.wc_college_cutoffs.find({"build": b["_id"]}, {"year": 1, "round": 1, "close": 1, "src": 1}):
        rows[(r["year"], r["round"])].append(r)
    rnd = random.Random(20261213)
    report, docs, pages = {"build": b["_id"], "rounds": {}}, {}, {}
    for (year, rn), rs in sorted(rows.items()):
        pick = rnd.sample(rs, min(PER_ROUND, len(rs)))
        miss, rank_only = [], 0
        for r in pick:
            s = r["src"]
            if s["doc"] not in docs:
                docs[s["doc"]] = pymupdf.open(str(local(d.wc_college_docs.find_one({"_id": s["doc"]}))))
            key = (s["doc"], s["page"])
            if key not in pages:
                pages[key] = docs[s["doc"]][s["page"] - 1].get_text("words")
            words = pages[key]
            if s.get("sno") is None:  # a few lists print no serial number column: the rank itself must be on that page
                ok = any(w[4] == text_of(r["close"]) for w in words)
                rank_only += 1
            else:
                ok = on_one_line(words, text_of(r["close"]), str(s["sno"]))
            if not ok:
                miss.append({"id": r["_id"], "close": r["close"], "src": s})
        report["rounds"][f"{year} {rn}"] = {"checked": len(pick), "found": len(pick) - len(miss), "rank_only": rank_only, "miss": miss}
        print(year, rn, f"{len(pick) - len(miss)}/{len(pick)} found on their page", f"({rank_only} by rank alone)" if rank_only else "", miss[:2] if miss else "")
    Path("/app/plan/witcircle/part11/mcc/data/spot.json").write_text(json.dumps(report, indent=1, default=str))
    d.wc_college_builds.update_one({"_id": b["_id"]}, {"$set": {"spot": {k: {x: v[x] for x in ("checked", "found", "rank_only")} for k, v in report["rounds"].items()}}})


if __name__ == "__main__":
    main()
