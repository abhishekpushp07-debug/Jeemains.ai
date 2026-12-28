"""Phase 120b (Q-12002): seed a guest with 50 finished RF sprints + 50 finished Match rounds for the Battles speed check.
Preview DB only; the rows are marked test (guest id prefix qa120b-). Usage: python3 seed_battles.py [guest_id]"""
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from features.match.identity import _mp  # noqa: E402

gid = sys.argv[1] if len(sys.argv) > 1 else "qa120b-battles-100"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
uid = f"g:{gid}"
mp = _mp(uid)  # Match keys players by this opaque id
db.rf_sessions.delete_many({"user_id": uid, "seed120b": True})
db.match_sessions.delete_many({"player_id": mp, "seed120b": True})
now = datetime.now(timezone.utc)
from features.rapid.router import chapters_for  # noqa: E402
phy = [k for k, v in chapters_for("JEE").items() if v["subject"] == "Physics"]
cards = [d["id"] for d in db.content_cards.find({"wc.served": True, "wc.links": {"$in": phy}}, {"_id": 0, "id": 1}).limit(30)]
assert len(cards) == 30, "need 30 real served Physics card ids"
ch = db.match_v1_chapters.find_one({"exam": "JEE", "set_count": {"$gte": 6}}, {"_id": 0, "chapter_id": 1, "content_hash": 1})
for k in range(50):
    t = (now - timedelta(minutes=20 * k)).isoformat()
    db.rf_sessions.insert_one({"id": str(uuid.uuid4()), "user_id": uid, "request_id": uuid.uuid4().hex, "exam": "JEE", "mode": "fresh", "picks": [{"subject": "Physics", "chapter": None}],
                               "label": "Physics", "card_ids": cards, "links": {}, "status": "completed", "results": [], "created_at": t, "completed_at": t,
                               "summary": {"total": 30, "correct": 20, "score": 20, "accuracy": 66.7}, "seed120b": True, "is_test": True})
    db.match_sessions.insert_one({"session_id": "mr_" + uuid.uuid4().hex, "player_id": mp, "player_kind": "guest", "chapter_id": ch["chapter_id"], "chapter_ids": [ch["chapter_id"]],
                                  "chapter_key": ch["chapter_id"], "content_hashes": {ch["chapter_id"]: ch["content_hash"]}, "status": "finished", "seed120b": True,
                                  "config": {"rules_version": "2.0.0", "level": 5, "deck_set_ids": [], "seed": 1, "round_no": k},
                                  "created_at": now - timedelta(minutes=20 * k + 10), "finished_at": now - timedelta(minutes=20 * k + 10),
                                  "verified": {"score": 40 + k, "stars": k % 4, "cleared": k % 4 > 0, "time_bonus": 0, "elapsed_ms": 30000}})
print(gid, db.rf_sessions.count_documents({"user_id": uid, "status": "completed"}), db.match_sessions.count_documents({"player_id": mp, "status": "finished"}))
