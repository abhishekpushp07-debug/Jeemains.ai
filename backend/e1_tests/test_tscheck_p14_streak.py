"""Streak via controlled DB state on the test's own throwaway guest profile (rf_profiles uid g:<guest>)."""
import time, httpx
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
import os
from p14_helpers import play, profile, guest

IST = timezone(timedelta(hours=5, minutes=30))
db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]


def day(n):
    return (datetime.now(IST) - timedelta(days=n)).strftime("%Y-%m-%d")


def setup(c, streak, last, freezes=0, best=None):
    h = guest()
    play(c, h, "c")
    db.rf_profiles.update_one({"uid": f"g:{h['X-Guest-Id']}"}, {"$set": {"streak": streak, "last_day": last, "freezes": freezes, "best_streak": best or streak}})
    return h


def test_streak_cases():
    with httpx.Client(timeout=30) as c:
        h = setup(c, 2, day(1)); _, d = play(c, h, "c")
        assert d["reward"]["streak"] == 3 and "On Fire" in [b["title"] for b in d["reward"]["new_badges"]]
        h = setup(c, 4, day(2)); _, d = play(c, h, "c"); assert d["reward"]["streak"] == 1
        h = setup(c, 4, day(2), freezes=1); _, d = play(c, h, "c")
        assert d["reward"]["streak"] == 5 and d["reward"]["freeze_used"] is True and profile(c, h)["freezes"] == 0
        h = setup(c, 6, day(3), best=9); p = profile(c, h)
        assert p["streak"] == 0 and p["best_streak"] == 9
        h = setup(c, 4, day(0)); _, d = play(c, h, "c"); assert d["reward"]["streak"] == 4
