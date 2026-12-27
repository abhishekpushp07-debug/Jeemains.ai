"""P118 restore: put back the P113 Match fixes that the accidental production-mode start (12:52 UTC) reverted to the 22 Dec
release. Source of truth: each chapter's newest immutable pack made before 12:50 UTC (packs are insert-only snapshots of
the published sets). Never deletes. Dry by default; --apply writes."""
import sys, re, json
from datetime import datetime, timezone
from pymongo import MongoClient
sys.path.insert(0, "/app/backend")
from features.match.store import refresh_chapter, SETS, CHAPTERS, PACKS
db = MongoClient("mongodb://localhost:27017/")["test_database"]
APPLY = "--apply" in sys.argv
CUT = "2026-12-27T12:50:00"
at = datetime.now(timezone.utc).isoformat()
out = {"chapters": 0, "sets_restored": 0, "sets_quarantined": 0, "renamed_retired": 0, "hash_ok": 0, "hash_bad": []}
for c in list(db[CHAPTERS].find({}, {"_id": 0, "chapter_id": 1, "content_hash": 1})):
    p = db[PACKS].find_one({"chapter_id": c["chapter_id"], "created_at": {"$lt": CUT}}, {"_id": 0}, sort=[("created_at", -1)])
    if not p or p["content_hash"] == c["content_hash"]:
        continue
    out["chapters"] += 1
    ps = {x["set_id"]: x for x in p["sets"]}
    pub = [x["set_id"] for x in db[SETS].find({"chapter_id": c["chapter_id"], "status": "published"}, {"set_id": 1})]
    gone = [s for s in pub if s not in ps]
    out["sets_restored"] += len(ps); out["sets_quarantined"] += len(gone)
    if APPLY:
        for sid, doc in ps.items():
            db[SETS].replace_one({"set_id": sid}, doc, upsert=False)
        if gone:
            db[SETS].update_many({"set_id": {"$in": gone}, "status": "published"},
                                 {"$set": {"status": "quarantined", "p118_restore": {"at": at, "why": "P113 had quarantined it; the 12:52 release re-publish was undone"}}})
        row = refresh_chapter(db, c["chapter_id"])
        if row["content_hash"] == p["content_hash"]:
            out["hash_ok"] += 1
        else:
            out["hash_bad"].append(c["chapter_id"])
# the 2 retired sets P113 renamed ("<set>.fN-w10" -> "<set>.fNw10"); published ones come back from the packs above
for x in db[SETS].find({"status": {"$ne": "published"}, "fact_pool.fact_id": {"$regex": "-w10$"}}, {"_id": 0, "set_id": 1, "fact_pool": 1}):
    out["renamed_retired"] += 1
    if APPLY:
        pool = [{**f, "fact_id": f["fact_id"][:-4] + "w10"} if f["fact_id"].endswith("-w10") else f for f in x["fact_pool"]]
        db[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"fact_pool": pool}})
print(json.dumps(out))
