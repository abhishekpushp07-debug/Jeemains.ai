"""Root (18 Dec): the allocation report: every chapter that went live since the $38.37 split (cards, text-box share, cost), the subject
allocations left and the projection for the queued chapters at the ledger's real average. $0 (reads the DB)."""
import json
import sys

from .core import BUCKETS, GLOBAL_CAP, Run, db

START = "2026-12-18T02:00"  # the allocation decision
TEXT = ["flow", "compare", "steps", "table", "textbox"]


def report(queue: list[str]) -> dict:
    W, S = db()["witcards"], db()["wc_spend"]
    cost: dict = {}
    for x in S.find({"at": {"$gte": START}}, {"chapter": 1, "usd": 1}):
        ch = str(x.get("chapter") or "").removesuffix("-v3").split("-refig")[0]
        cost[ch] = cost.get(ch, 0) + float(x.get("usd") or 0)
    live = []
    for ch in sorted(cost):
        q = {"chapter_id": ch, "hidden": {"$ne": True}}
        n = W.count_documents(q)
        if n >= 30:
            t = W.count_documents({**q, "figure.family": {"$in": TEXT}})
            live.append({"chapter": ch, "cards": n, "text_share": round(t / n, 3), "cost": round(cost[ch], 3)})
    done = {c["chapter"] for c in live}
    avg = {s: [c["cost"] for c in live if f"-{s[:4]}-" in c["chapter"] or (s == "biology" and "-bio-" in c["chapter"])] for s in ("chemistry", "maths", "biology")}
    est = {s: (sum(v) / len(v) if v else {"chemistry": 1.15, "maths": 1.20, "biology": 1.40}[s]) for s, v in avg.items()}
    left = {s: round(BUCKETS[s] - Run.spent_bucket(s), 2) for s in ("chemistry", "maths", "biology")}
    rest = [c for c in queue if c not in done]
    need = {s: round(est[s] * sum(1 for c in rest if (("-chem-" in c) if s == "chemistry" else ("-math-" in c) if s == "maths" else ("-bio-" in c))), 2)
            for s in est}
    return {"live_since_split": live, "avg_cost": {k: round(v, 3) for k, v in est.items()}, "left": left,
            "global_left": round(GLOBAL_CAP - Run.spent_total(), 2), "queued_need": need, "queued": len(rest)}


if __name__ == "__main__":
    print(json.dumps(report(sys.argv[1:]), indent=1))
