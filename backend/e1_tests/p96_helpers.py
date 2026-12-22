"""Phase 96 shared helpers: tscheck-p96 guests over HTTP against the running server."""
import os, sys, time, uuid
from datetime import datetime, timezone
import httpx
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
BASE = "http://localhost:8001/api"
D = BASE + "/match/v1/duels"
CH = "jee-phy-11-laws-of-motion"
_db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
CREATED = []  # duel ids we made


def guest(tag):
    return {"X-Guest-Id": f"tscheck-p96{tag}-{uuid.uuid4().hex[:8]}"}


def c():
    return httpx.Client(timeout=30)


def pid_of(h):
    with c() as x:
        x.get(BASE + "/rf/friends/code", headers=h)
    uid = "g:" + h["X-Guest-Id"]
    p = _db["rf_profiles"].find_one({"uid": uid}, {"_id": 0, "pid": 1})
    return p["pid"]


def befriend(a, b):
    with c() as x:
        pid_of(a); pid_of(b)
        code = x.get(BASE + "/rf/friends/code", headers=a).json()["code"]
        r = x.post(BASE + "/rf/friends", json={"code": code}, headers=b)
        assert r.status_code == 200, r.text


def track(did):
    CREATED.append(did)
    return did


def pair_code(a, b, level=20):
    with c() as x:
        r = x.post(D + "/invite", json={"chapter_ids": [CH], "level": level}, headers=a)
        assert r.status_code == 201, r.text
        track(r.json()["duel_id"])
        j = x.post(D + "/join", json={"code": r.json()["code"]}, headers=b)
        assert j.status_code == 200, j.text
        return j.json()


def log_for(view, seed=1, mistake=0.0, mean=90):
    from features.match.duels import bot
    from features.match.store import PACKS
    cfg = view["config"]
    sets = _db[PACKS].find_one({"content_hash": cfg["content_hash"]}, {"_id": 0})["sets"]
    out = bot.play(cfg, sets, seed, mistake, mean, jitter_ms=5)
    return out["log"], out["result"]


def wait_wall(view, ms):
    st = datetime.fromisoformat(view["start_at"])
    while (datetime.now(timezone.utc) - st).total_seconds() * 1000 < ms + 300:
        time.sleep(0.25)


def cleanup():
    if CREATED:
        _db["match_duels"].delete_many({"duel_id": {"$in": list(CREATED)}})
        _db["match_duel_inbox"].delete_many({"duel_id": {"$in": list(CREATED)}})
