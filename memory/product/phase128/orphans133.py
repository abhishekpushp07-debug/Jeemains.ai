"""Root (iteration 133, item 2): 4 NEET copies were marked duplicate_of a JEE card that P114's RF-JEE audit later quarantined
(two right options). The copy is the same question, so it carries the same defect: neither served, the copy pointing at an
unserved original ("orphan"). Root-cause fix, no deletion: quarantine each copy with the original's reason, clear duplicate_of
(it is no longer "hidden because a served twin exists") and stamp wc.removed / wc.synced so the bundle re-sync carries it to production.
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase128/orphans133.py"""
import os
from datetime import datetime, timezone

from pymongo import MongoClient

db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
now = datetime.now(timezone.utc).isoformat()
done = []
for d in db.content_cards.find({"wc.served": False, "wc.duplicate_of": {"$ne": None}}, {"_id": 0, "id": 1, "wc": 1}):
    orig = db.content_cards.find_one({"id": d["wc"]["duplicate_of"]}, {"_id": 0, "id": 1, "wc": 1})
    if not orig or orig["wc"].get("served"):
        continue
    why = (orig["wc"].get("removed") or {}).get("reason") or "original not served"
    reason = f"p133 orphan fix: same card as {orig['id']}, which is quarantined ({why})"
    db.content_cards.update_one({"id": d["id"]}, {"$set": {"wc.duplicate_of": None, "wc.quarantined_copy_of": orig["id"],
                                                           "wc.removed": {"at": now, "reason": reason}, "wc.synced": {"at": now}},
                                                  "$push": {"wc.history": {"at": now, "event": "p133 orphan fix", "why": [reason]}}})
    done.append(d["id"])
print("quarantined copies", len(done), done)
