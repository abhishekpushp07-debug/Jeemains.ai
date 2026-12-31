"""Phase 97 shared helpers: tscheck-p97 guests over HTTP against the running server.
Time seam (own fixture rows only): we backdate created_at / start_at on sessions, duels and rooms THIS test created so a bot-made log
passes the server's wall-clock check without real waiting. ends_at is pushed forward so the round is still open."""
import os, sys, time, uuid
from datetime import datetime, timezone, timedelta
import httpx
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
BASE = "http://localhost:8001/api"
M = BASE + "/match/v1"
D = M + "/duels"
CH = "jee-phy-11-laws-of-motion"
db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
MADE = {"duels": [], "rooms": [], "cups": [], "gangs": [], "uids": [], "sessions": []}


def guest(tag):
    g = f"tscheck-p97{tag}-{uuid.uuid4().hex[:8]}"
    MADE["uids"].append("g:" + g)
    return {"X-Guest-Id": g}


def uid(h):
    return "g:" + h["X-Guest-Id"]


def c():
    return httpx.Client(timeout=60)


def pid_of(h):
    with c() as x:
        x.get(BASE + "/rf/friends/code", headers=h)
    return db["rf_profiles"].find_one({"uid": uid(h)}, {"_id": 0, "pid": 1})["pid"]


def befriend(a, b):
    with c() as x:
        pid_of(a); pid_of(b)
        code = x.get(BASE + "/rf/friends/code", headers=a).json()["code"]
        r = x.post(BASE + "/rf/friends", json={"code": code}, headers=b)
        assert r.status_code == 200, r.text


def prof(h):
    return db["rf_profiles"].find_one({"uid": uid(h)}, {"_id": 0}) or {}


def rf_snapshot(h):
    p = prof(h)
    return {"exam_stats": p.get("exam_stats"), "week": sorted((str(w) for w in db["rf_week_stats"].find({"uid": uid(h)}, {"_id": 0})))}


def sets_of(cfg):
    from features.match.store import PACKS
    return db[PACKS].find_one({"content_hash": cfg["content_hash"]}, {"_id": 0})["sets"]


def botlog(cfg, seed, mistake=0.0, mean=900):
    from features.match.duels import bot
    out = bot.play(cfg, sets_of(cfg), seed, mistake, mean, jitter_ms=50)
    log = out["log"]
    tot = sum(log["ms"])
    if tot < 24000:  # stretch a fast clear past the 20 s minimum (the server replays it; same moves)
        f = 24000 / max(1, tot)
        log = dict(log, ms=[int(m * f) + 1 for m in log["ms"]])
    return log, out["result"]


def solo(h, level=40, mistake=0.0, seed=None, mean=900):
    # P140 tv7: level 40, not 20, so a perfect bot always needs >= 6 moves (a shorter clear pays nothing: "too short")
    """start + finish one verified 2.0.0 round; returns (status, body, verified)"""
    with c() as x:
        s = x.post(M + "/sessions", json={"chapter_id": CH, "level": level, "rules_version": "2.0.0"}, headers=h)
        assert s.status_code == 201, s.text
        s = s.json(); MADE["sessions"].append(s["session_id"])
        log, res = botlog(s["config"], seed or uuid.uuid4().hex, mistake, mean)
        back = sum(log["ms"]) / 1000 + 10
        db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=back)}})
        r = x.post(f"{M}/sessions/{s['session_id']}/finish", json={"log": log}, headers=h)
        return r.status_code, r.json(), res, s["session_id"]


def backdate_duel(did, secs):
    d = db["match_duels"].find_one({"duel_id": did})
    st = d["start_at"] if d["start_at"].tzinfo else d["start_at"].replace(tzinfo=timezone.utc)
    db["match_duels"].update_one({"duel_id": did}, {"$set": {"start_at": st - timedelta(seconds=secs), "ends_at": datetime.now(timezone.utc) + timedelta(seconds=90)}})


def backdate_room(rid, secs):
    d = db["match_rooms"].find_one({"room_id": rid})
    st = d["start_at"] if d["start_at"].tzinfo else d["start_at"].replace(tzinfo=timezone.utc)
    db["match_rooms"].update_one({"room_id": rid}, {"$set": {"start_at": st - timedelta(seconds=secs), "ends_at": datetime.now(timezone.utc) + timedelta(seconds=90)}})


def pair(a, b, level=40):  # P140 tv7: level 40 so a perfect bot needs >= 6 moves (shorter clears pay nothing)
    with c() as x:
        r = x.post(D + "/invite", json={"chapter_ids": [CH], "level": level}, headers=a)
        assert r.status_code == 201, r.text
        MADE["duels"].append(r.json()["duel_id"])
        j = x.post(D + "/join", json={"code": r.json()["code"]}, headers=b)
        assert j.status_code == 200, j.text
        return j.json()


def human_duel(a, b, level=40, b_forfeits=True):  # P140 tv7: level 40 (>= 6 moves; shorter clears pay 0)
    """a plays a clean verified round; b forfeits (a wins). returns (a_reward, b_reward, view)"""
    v = pair(a, b, level)
    did = v["duel_id"]
    log, res = botlog(v["config"], uuid.uuid4().hex, 0.0)
    backdate_duel(did, sum(log["ms"]) / 1000 + 8)
    with c() as x:
        fa = x.post(f"{D}/{did}/finish", json={"log": log}, headers=a)
        assert fa.status_code == 200, fa.text
        if b_forfeits:
            x.post(f"{D}/{did}/forfeit", headers=b)
        ga, gb = x.get(f"{D}/{did}", headers=a).json(), x.get(f"{D}/{did}", headers=b).json()
    return ga["result"]["reward"], gb["result"]["reward"], ga


def rival_duel(h, level=40, mistake=0.0, forfeit=False):
    # P140 tv7 (less ice): a perfect bot can clear a level-20 board in < 6 moves, which pays nothing ("too short", the
    # anti-farm minimum); level 40 always takes >= 6 moves, so every scripted rival game pays as these tests expect
    import random
    with c() as x:
        r = x.post(D + "/quick-match", json={"chapter_ids": [CH], "level": level, "rival": True}, headers=h)
        assert r.status_code in (200, 201), r.text
        v = r.json(); did = v["duel_id"]; MADE["duels"].append(did)
        if forfeit:
            x.post(f"{D}/{did}/forfeit", headers=h)
            for _ in range(20):
                g = x.get(f"{D}/{did}", headers=h).json()
                if g.get("result"):
                    return g
                time.sleep(0.5)
            return g
        log, res = botlog(v["config"], uuid.uuid4().hex, mistake, 600)
        backdate_duel(did, sum(log["ms"]) / 1000 + 400)  # bot timeline long over too
        f = x.post(f"{D}/{did}/finish", json={"log": log}, headers=h)
        assert f.status_code == 200, f.text
        for _ in range(20):
            g = x.get(f"{D}/{did}", headers=h).json()
            if g.get("result"):
                return g
            time.sleep(0.5)
        return g


def cleanup():
    u = MADE["uids"]
    if MADE["duels"]:
        db["match_duels"].delete_many({"duel_id": {"$in": MADE["duels"]}})
        db["match_duel_inbox"].delete_many({"duel_id": {"$in": MADE["duels"]}})
    if MADE["rooms"]:
        db["match_rooms"].delete_many({"room_id": {"$in": MADE["rooms"]}})
        db["match_duel_inbox"].delete_many({"room_id": {"$in": MADE["rooms"]}})
    if MADE["cups"]:
        cd = [d["duel_id"] for d in db["match_duels"].find({"cup_id": {"$in": MADE["cups"]}}, {"duel_id": 1})]
        db["match_duels"].delete_many({"duel_id": {"$in": cd}})
        db["match_cups"].delete_many({"cup_id": {"$in": MADE["cups"]}})
    if MADE["gangs"]:
        db["match_gang_record"].delete_many({"gang_id": {"$in": MADE["gangs"]}})
        db["rf_gangs"].delete_many({"id": {"$in": MADE["gangs"]}})
    if MADE["sessions"]:
        db["match_sessions"].delete_many({"session_id": {"$in": MADE["sessions"]}})
    if u:
        db["match_payouts"].delete_many({"uid": {"$in": u}})
        db["match_reward_days"].delete_many({"uid": {"$in": u}})
        db["match_reward_runs"].delete_many({"_id": {"$in": u}})
        db["match_week_stats"].delete_many({"uid": {"$in": u}})
        db["match_exam_xp"].delete_many({"uid": {"$in": u}})
        db["rf_awards"].delete_many({"uid": {"$in": u}, "src": "match"})
        db["rf_friends"].delete_many({"$or": [{"uid": {"$in": u}}, {"fid": {"$in": u}}]})
        db["rf_blocks"].delete_many({"$or": [{"uid": {"$in": u}}, {"bid": {"$in": u}}]})
        db["match_night_seats"].delete_many({"uid": {"$in": u}})
