# Phase 34d: the tester-account cleanup touches only old `is_test` accounts (never the fixed TEST accounts or real ones)
# and only the records that belong to them alone. On a scratch database.
import os
from datetime import datetime, timedelta, timezone

from bson import ObjectId
from dotenv import load_dotenv
from pymongo import MongoClient

from features.accounts.cleanup_tests import run

load_dotenv("/app/backend/.env")


def test_cleanup_only_old_test_accounts_and_their_own_records():
    client = MongoClient(os.environ["MONGO_URL"])
    db = client["witcards_scratch_p34d"]
    try:
        old, now = datetime.now(timezone.utc) - timedelta(days=3), datetime.now(timezone.utc)
        acc = {k: ObjectId() for k in ("old_test", "new_test", "old_real", "fixed")}
        db.accounts.insert_many([
            {"_id": acc["old_test"], "phone": "6001000001", "is_test": True, "created_at": old},
            {"_id": acc["new_test"], "phone": "6001000002", "is_test": True, "created_at": now},
            {"_id": acc["old_real"], "phone": "9876500000", "is_test": False, "created_at": old},
            {"_id": acc["fixed"], "phone": "6001999999", "is_test": True, "created_at": old},
        ])
        for k, i in acc.items():
            db.sessions.insert_one({"account_id": i})
            db.rf_profiles.insert_one({"uid": f"a:{i}"})
            db.story_seen.insert_one({"_id": f"a:{i}", "read": {}})
        db.rf_duels.insert_one({"players": [{"uid": f"a:{acc['old_test']}"}, {"uid": "g:other"}]})  # shared: kept
        dry = run(db, 1, False, {"6001999999"})
        assert dry["accounts"] == 1 and db.accounts.count_documents({}) == 4  # a dry run deletes nothing
        out = run(db, 1, True, {"6001999999"})
        assert out["accounts"] == 1 and out["records"] == {"sessions": 1, "story_seen": 1, "rf_profiles": 1}
        assert {a["phone"] for a in db.accounts.find()} == {"6001000002", "9876500000", "6001999999"}
        assert db.sessions.count_documents({}) == 3 and db.rf_duels.count_documents({}) == 1
    finally:
        client.drop_database("witcards_scratch_p34d")
