# Phase 24 UI helper: seed (or clean) a Badla owed by test-1 to test-2. Usage: python3 p24_badla_seed.py seed|clean
import json, os, sys, time, uuid
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv("/app/backend/.env")
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
STATE = Path("/tmp/p24_badla_state.json")

def uid(phone):
    return "a:" + str(db.accounts.find_one({"phone": phone, "is_test": True})["_id"])

if sys.argv[1] == "seed":
    me, them = uid(T.phone(1)), uid(T.phone(2))
    print("uids", me, them)
    made, ids = [], []
    for a, b in ((me, them), (them, me)):
        if not db.rf_friends.find_one({"uid": a, "fid": b}):
            db.rf_friends.insert_one({"uid": a, "fid": b, "ts": time.time()}); made.append([a, b])
    now = time.time() + 10_000
    for k in (1, 2):
        d = {"id": f"p24test-{uuid.uuid4()}", "exam": "JEE", "label": "PCM Mixed", "status": "finished", "finished_ts": now + k, "winner": them,
             "picks": [{"subject": "Physics", "chapter": None}], "players": [{"uid": me}, {"uid": them}]}
        db.rf_duels.insert_one(d); ids.append(d["id"])
    STATE.write_text(json.dumps({"ids": ids, "made": made}))
    print("seeded", ids, made)
else:
    s = json.loads(STATE.read_text())
    print("duels deleted", db.rf_duels.delete_many({"id": {"$in": s["ids"]}}).deleted_count)
    for a, b in s["made"]:
        db.rf_friends.delete_one({"uid": a, "fid": b})
    print("friend links removed", len(s["made"]))
