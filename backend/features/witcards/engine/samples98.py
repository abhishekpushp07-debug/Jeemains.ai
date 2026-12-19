"""Root (iteration 98): 3 sample card ids per chapter for the independent check - deepened chapters (cards depth added) and breadth
chapters live since iteration 95, plus NEET-plus cards. Deterministic (seeded), live cards only."""
import json
import random
import sys
from datetime import datetime

from .core import db

SINCE95 = datetime(2026, 12, 18, 21, 0)


def pick(q: dict, n: int = 3, seed: str = "") -> list:
    ids = sorted(c["id"] for c in db()["witcards"].find({**q, "hidden": {"$ne": True}}, {"id": 1}))
    random.Random(seed or json.dumps(q, default=str)).shuffle(ids)
    return ids[:n]


def main():
    W = db()["witcards"]
    out = {"depth": {}, "breadth_since_iter95": {}, "neet_plus": {}}
    prog = json.load(open("/app/memory/product/phase62/depth_progress.json"))
    for d in prog:
        out["depth"][d["chapter"]] = pick({"chapter_id": d["chapter"], "created_at": {"$gte": datetime.fromisoformat(d["start"])},
                                           "beyond_ncert": {"$ne": True}}, seed=d["chapter"])
    for ch in sorted(W.distinct("chapter_id", {"hidden": {"$ne": True}})):
        first = W.find_one({"chapter_id": ch}, {"created_at": 1}, sort=[("created_at", 1)])
        if first and first.get("created_at") and first["created_at"] >= SINCE95 and ch not in out["depth"]:
            out["breadth_since_iter95"][ch] = pick({"chapter_id": ch}, seed=ch)
    for sub in sorted(W.distinct("subtopic_id", {"beyond_ncert": True, "hidden": {"$ne": True}})):
        out["neet_plus"][sub] = pick({"subtopic_id": sub, "beyond_ncert": True}, seed=sub)
    json.dump(out, open("/app/memory/product/phase62/samples98.json", "w"), indent=1)
    for k, v in out.items():
        print(k)
        for ch, ids in v.items():
            print("  ", ch, ids)


if __name__ == "__main__":
    main()
    sys.exit(0)
