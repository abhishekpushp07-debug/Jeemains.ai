"""98a: p95 of GET /learning/due on the preview (a throwaway guest with 200 queue rows, 60 due; removed afterwards)."""
import statistics
import sys
import time

import httpx
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from core.config import DB_NAME, MONGO_URL  # noqa: E402
from features.match.identity import mp_of  # noqa: E402

BASE = sys.argv[1].rstrip("/") + "/api/match/v1"
G = "pytest-lr-perf-98a"
db = MongoClient(MONGO_URL)[DB_NAME]
CH = "jee-phy-11-laws-of-motion"
ids = sorted(db.match_v1_sets.distinct("set_id", {"chapter_id": CH, "status": "published"}))
pid = mp_of(f"g:{G}")
db.match_set_srs.insert_many([{"player_id": pid, "set_id": f"{ids[i % len(ids)]}" if i < len(ids) else f"perf-{i}", "chapter_id": CH if i % 2 == 0 else "jee-phy-11-motion-in-a-plane",
                               "anchor": "a", "box": 1, "due_day": "2026-12-01" if i < 120 else "2027-01-30", "status": "queued", "history": []} for i in range(200)])
try:
    c = httpx.Client(timeout=30)
    ms = []
    for _ in range(31):
        t = time.perf_counter()
        r = c.get(BASE + "/learning/due", params={"chapter_ids": f"{CH},jee-phy-11-motion-in-a-plane"}, headers={"X-Guest-Id": G})
        ms.append((time.perf_counter() - t) * 1000)
        assert r.status_code == 200, r.text
    ms = sorted(ms[1:])
    print("due_count", r.json()["due_count"], "next", r.json()["next_due_day"], "p50 %.0f ms  p95 %.0f ms  max %.0f ms" % (statistics.median(ms), ms[int(0.95 * len(ms)) - 1], ms[-1]))
    print(db.match_set_srs.find({"player_id": pid, "status": "queued", "chapter_id": {"$in": [CH]}, "due_day": {"$lte": "2026-12-22"}}).explain()["queryPlanner"]["winningPlan"].get("inputStage", {}).get("indexName"))
finally:
    print("cleanup", db.match_set_srs.delete_many({"player_id": pid}).deleted_count)
