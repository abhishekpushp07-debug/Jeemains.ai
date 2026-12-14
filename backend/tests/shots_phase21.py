"""Phase 21 screenshot data (test-only, update-only): four is_test accounts that are friends, this week's and last week's
league XP, XP-board rows and one throwaway test cup for the Champions Wall (removed with `--clean`).
    cd /app/backend && set -a && . ./.env && set +a && PYTHONPATH=/app/backend python tests/shots_phase21.py [--clean]
Writes the first account's session token to /tmp/t21_token (never printed)."""
import sys
import time

sys.path.insert(0, "/app/backend/e1_tests")
from acc_helpers import H, c as client, make  # noqa: E402

from features.trophy.trophy import week_of  # noqa: E402
from tests.test_phase20 import B, M, S  # noqa: E402

if "--clean" in sys.argv:
    print("removed test cups:", M.rf_cups.delete_many({"id": {"$regex": "^t21shot"}, "is_test": True}).deleted_count)
    sys.exit(0)

cl = client()
people = [("Aarav Mehta", "av_galaxy", "frame_kohinoor"), ("Diya Rao", "av_photon", "frame_sapphire"), ("Kabir Singh", "av_samurai", "frame_gold"), ("Meera Iyer", "av_crystal", "frame_emerald")]
uids, tokens = [], []
for name, av, fr in people:
    ph, d = make(cl, pin="5172")
    acc = M.accounts.find_one({"phone": ph, "deleted_at": None})
    M.accounts.update_one({"_id": acc["_id"]}, {"$set": {"name": name}})
    uid = f"a:{acc['_id']}"
    S.get(f"{B}/rf/shop", headers=H(d["token"]))
    uids.append(uid)
    tokens.append(d["token"])
week, last = week_of(time.time()), week_of(time.time() - 7 * 86400)
for k, (uid, (name, av, fr)) in enumerate(zip(uids, people)):
    xp = [5200, 4100, 3300, 1800][k]
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"name": name, "name_set": name, "avatar": av, "owned": [av, fr], "equipped": {"frame": fr}, "xp": xp, "wins": [14, 9, 6, 2][k],
                                                     "test_player": True, "exam": "JEE", "exam_stats.JEE": {"xp": xp, "wins": [14, 9, 6, 2][k]}, "streak": 4, "best_streak": 9,
                                                     "freezes": 2, "badges": ["first_sprint", "first_win", "streak_3", "duelist_10"][: 4 - k]}})
    M.rf_week_stats.update_one({"_id": f"{uid}:{week}"}, {"$set": {"uid": uid, "week": week, "xp": [640, 910, 300, 120][k], "wins": [3, 4, 1, 0][k]}}, upsert=True)
    M.rf_week_stats.update_one({"_id": f"{uid}:{last}"}, {"$set": {"uid": uid, "week": last, "xp": [1500, 1100, 700, 200][k], "wins": [5, 3, 2, 0][k]}}, upsert=True)
for a in uids:
    for b in uids:
        if a != b:
            M.rf_friends.update_one({"uid": a, "fid": b}, {"$set": {"ts": time.time() - 15 * 86400}}, upsert=True)  # friends since before last week
import asyncio  # noqa: E402
from features.cups.clock import tonight  # noqa: E402
t = asyncio.run(tonight(time.time()))
base = t["base"] if time.time() >= t["start"] else asyncio.run(tonight(time.time() - 86400))["base"]
for k, uid in enumerate(uids[1:3]):
    M.rf_cups.update_one({"id": f"t21shot{k}"}, {"$set": {"id": f"t21shot{k}", "night": base, "night_no": k + 1, "status": "finished", "size": 8, "champion": uid, "is_test": True, "label": "PCM Mixed", "finished_ts": time.time() - 3600,
                                                         "exam": "JEE", "expires_ts": 0, "host_uid": uid, "kind": "night", "picks": [], "title_no": 1,
                                                         "rounds": [[{"a": uid, "b": uids[0], "winner": uid, "score": [20, 10], "duel_id": None}]],
                                                         "players": [{"uid": uid, "bot": False}, {"uid": uids[0], "bot": False}]}}, upsert=True)
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"cups_won": 2 - k, "cups_real": 1, "squad": ["squad_royal", "squad_gold"][k]}})
M.rf_profiles.update_one({"uid": uids[0]}, {"$set": {"cups_won": 1, "cups_real": 1}})
M.rf_cups.update_one({"id": "t21shotA"}, {"$set": {"id": "t21shotA", "night": None, "status": "finished", "size": 8, "champion": uids[0], "is_test": True, "label": "Physics · Mechanics",
                                                  "finished_ts": time.time() - 7200, "title_no": 1, "players": [{"uid": uids[0], "bot": False}, {"uid": uids[1], "bot": False}],
                                                  "exam": "JEE", "expires_ts": 0, "host_uid": uids[0], "kind": "open", "picks": [],
                                                  "rounds": [[{"a": uids[0], "b": uids[1], "winner": uids[0], "score": [20, 10], "duel_id": None}]]}}, upsert=True)
open("/tmp/t21_token", "w").write(tokens[0])
print("seeded", len(uids), "accounts; week", week, "last", last)
