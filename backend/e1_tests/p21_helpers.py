"""Phase 21 helpers: throwaway tscheck-p21 guests; QA daily clock always switched back off by callers."""
import subprocess, sys, time, uuid
import httpx, pymongo
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
C = httpx.Client(timeout=30)


def guest(xp=0, wins=0, exam="JEE", name=None):
    g = "tscheck-p21-" + uuid.uuid4().hex[:10]
    h = {"X-Guest-Id": g}
    C.get(f"{B}/rf/profile", headers=h)
    M.rf_profiles.update_one({"uid": "g:" + g}, {"$set": {"name": name or "TSC " + g[-4:], "xp": xp, "wins": wins, "test_player": True,
                                                         f"exam_stats.{exam}": {"xp": xp, "wins": wins}}}, upsert=True)
    return h, "g:" + g


def befriend(a, b):
    for x, y in ((a, b), (b, a)):
        M.rf_friends.update_one({"uid": x, "fid": y}, {"$set": {"ts": time.time() - 60}}, upsert=True)


def week_xp(uid, week, xp, wins=0):
    M.rf_week_stats.update_one({"_id": f"{uid}:{week}"}, {"$set": {"uid": uid, "week": week, "xp": xp, "wins": wins}}, upsert=True)


def clock(arg):
    subprocess.run([sys.executable, "-m", "features.daily.qa_clock", arg], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.5)


def coins(uid):
    return (M.rf_profiles.find_one({"uid": uid}) or {}).get("coins", 0)
