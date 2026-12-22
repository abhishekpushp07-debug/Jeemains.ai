"""One-off (root, 97 report): delete phase 96/97 tester leftovers on the PREVIEW DB. Only rows tied to tscheck-p96*/p97* guests.
Usage: python3 cleanup_97_testers.py [--apply]"""
import re
import sys

sys.path.insert(0, "/app/backend")
from pymongo import MongoClient  # noqa: E402

from core.config import DB_NAME, MONGO_URL  # noqa: E402
from features.match.identity import mp_of  # noqa: E402

APPLY = "--apply" in sys.argv
db = MongoClient(MONGO_URL)[DB_NAME]
RX = re.compile(r"^g:tscheck-p9[67]")
GANGS = ["G85E602860B", "GB157F698E7"]
NIGHT = "mnight:2026-12-22-qa302:JEE"


def mine(uid):
    return bool(uid) and bool(RX.match(uid))


U = set()
for col in ("rf_profiles", "match_payouts", "match_reward_days", "match_week_stats", "match_exam_xp", "rf_awards", "rf_notices", "rf_friends"):
    U |= set(db[col].distinct("uid", {"uid": RX}))
for col, f in (("match_duels", "seats.uid"), ("match_rooms", "seats.uid"), ("match_cups", "players.uid")):
    U |= {u for u in db[col].distinct(f) if mine(u)}
for g in GANGS:
    U |= {m["uid"] for m in (db.rf_gangs.find_one({"id": g}) or {}).get("members", []) if mine(m["uid"])}
MP = [mp_of(u) for u in U]
plan, kept = {}, {}


def rm(col, q):
    plan[col] = plan.get(col, 0) + db[col].count_documents(q)
    if APPLY:
        db[col].delete_many(q)


for col in ("match_payouts", "match_reward_days", "match_week_stats", "match_exam_xp"):
    rm(col, {"uid": {"$in": list(U)}})
rm("match_reward_runs", {"_id": RX})
rm("rf_awards", {"uid": {"$in": list(U)}, "ref": {"$regex": "^match:"}})
rm("match_duel_inbox", {"player_id": {"$in": MP}})
rm("rf_notices", {"uid": {"$in": list(U)}, "kind": "match_cup_night"})
for col, arr, key in (("match_duels", "seats", "uid"), ("match_rooms", "seats", "uid"), ("match_cups", "players", "uid")):
    ids, mixed = [], 0
    for d in db[col].find({f"{arr}.uid": {"$in": list(U)}}, {"_id": 1, arr: 1}):
        humans = [s.get(key) for s in d.get(arr, []) if not s.get("bot")]
        if humans and all(mine(h) for h in humans):
            ids.append(d["_id"])
        else:
            mixed += 1
    kept[col + " (has a non-tscheck human, kept)"] = mixed
    rm(col, {"_id": {"$in": ids}})
gm = [m["uid"] for g in GANGS for m in (db.rf_gangs.find_one({"id": g}) or {}).get("members", [])]
assert all(mine(u) for u in gm), gm
rm("rf_friends", {"uid": {"$in": gm, "$regex": RX.pattern}, "fid": {"$regex": RX.pattern}})
rm("rf_gangs", {"id": {"$in": GANGS}})
rm("match_gang_record", {"_id": {"$in": GANGS}})
rm("match_cup_nights", {"_id": NIGHT})
# rf_profiles: delete only guests with no Rapid Fire activity of their own (every award a match:* ref, now gone)
rf_active = set(db.rf_awards.distinct("uid", {"uid": {"$in": list(U)}, "ref": {"$not": re.compile("^match:")}}))
kept["rf_profiles (guest has own RF awards, kept)"] = db.rf_profiles.count_documents({"uid": {"$in": list(rf_active)}})
rm("rf_profiles", {"uid": {"$in": list(U - rf_active)}})
print("APPLIED" if APPLY else "DRY RUN", "guests:", len(U))
for k, v in plan.items():
    print(f"  {k}: {v}")
for k, v in kept.items():
    print(f"  {k}: {v}")
