"""Phase 135 (REQ-13522/13523): two heavy-user TEST accounts marked perf135, preview only.
    cd /app/backend && WC_ALLOW_TEST_SEED=1 python3 /app/memory/product/phase135/seed135.py seed     # idempotent
    cd /app/backend && python3 /app/memory/product/phase135/seed135.py count
    cd /app/backend && python3 /app/memory/product/phase135/seed135.py delete   # at "close phase 135": every perf135 doc
Each account: 500 completed Rapid Fire sprints (3,000 answers) over 8 weeks, 200 finished battles (rf_duels), 56 day stats,
8 week stats, 300 favourite cards / 50 chapters / 3,000 seen cards, 5 + 5 dream colleges (the app's max per exam) and a
college dream. Every document carries perf135: true (the accounts too), so delete removes exactly these."""
import json
import os
import random
import sys
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from bson import ObjectId  # noqa: E402
from pymongo import MongoClient  # noqa: E402

from features.colleges import mode  # noqa: E402

D = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
ACC = [("Perf Student A", "6000000391", "3519", "JEE"), ("Perf Student B", "6000000352", "4628", "NEET")]
COLS = ["rf_sessions", "rf_duels", "rf_day_stats", "rf_week_stats", "witcard_marks", "rank_dreams", "college_dream", "rf_profiles"]
API = "http://localhost:8001/api"


def post(path, body):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"}, method="POST")
    try:
        return json.loads(urllib.request.urlopen(r, timeout=20).read())
    except urllib.error.HTTPError as e:
        return {"error": e.code, "body": e.read().decode()[:200]}


def account(name, phone, pin, exam):
    assert not D.accounts.find_one({"phone": phone, "perf135": {"$ne": True}}), f"{phone} belongs to another account: pick a new number"
    a = D.accounts.find_one({"phone": phone, "deleted_at": None})
    if not a:
        print(phone, post("/account/create", {"name": name, "phone": phone, "pin": pin, "pin2": pin, "exam": exam}).get("error", "created"))
        a = D.accounts.find_one({"phone": phone, "deleted_at": None})
    D.accounts.update_one({"_id": a["_id"]}, {"$set": {"is_test": True, "perf135": True, "exam": exam}})
    return a


def seed():
    assert not mode.production() and os.environ.get("WC_ALLOW_TEST_SEED") == "1", "preview only, WC_ALLOW_TEST_SEED=1"
    rnd = random.Random(135)
    now = datetime.now(timezone.utc)
    s_tpl = D.rf_sessions.find_one({"status": "completed", "results.5": {"$exists": True}, "user_id": {"$regex": "^g:"}}, {"_id": 0})
    d_tpl = D.rf_duels.find_one({"status": "finished", "vs_bot": True, "players.1.answers.14": {"$exists": True}}, {"_id": 0})
    cards = [c["id"] for c in D.witcards.find({"exam": "JEE"}, {"id": 1}).limit(3000)]
    chapters = D.witcards.distinct("chapter_id")[:50]
    for name, phone, pin, exam in ACC:
        a = account(name, phone, pin, exam)
        uid = f"a:{a['_id']}"
        if D.rf_sessions.count_documents({"user_id": uid, "perf135": True}) >= 500:
            print(uid, "already seeded")
            continue
        prof = D.rf_profiles.find_one({"uid": uid}) or {}
        pid = prof.get("pid") or "P" + uuid.uuid4().hex[:8].upper()
        D.rf_profiles.update_one({"uid": uid}, {"$setOnInsert": {"uid": uid, "name": name, "pid": pid, "perf135": True},
                                                "$set": {"xp": 42000, "coins": 3100, "cards_correct": 2100, "streak": 12, "best_streak": 30,
                                                         "sessions": 500, "exam_stats": {exam: {"xp": 42000, "wins": 120}}}}, upsert=True)
        docs = []
        for i in range(500):
            t = now - timedelta(minutes=rnd.randint(5, 56 * 24 * 60))
            res = [{**r, "outcome": rnd.choice(["correct", "correct", "incorrect"])} for r in s_tpl["results"][:6]]
            c = sum(r["outcome"] == "correct" for r in res)
            docs.append({**s_tpl, "id": str(uuid.uuid4()), "user_id": uid, "exam": exam, "request_id": "perf135-" + uuid.uuid4().hex[:12], "results": res,
                         "summary": {**s_tpl["summary"], "correct": c, "incorrect": 6 - c, "score": c, "accuracy": round(c / 6 * 100, 1)},
                         "created_at": t.isoformat(), "completed_at": t.isoformat(), "played_at": t.isoformat(), "offline": False, "perf135": True})
        D.rf_sessions.insert_many(docs)
        duels = []
        for i in range(200):
            ts = (now - timedelta(minutes=rnd.randint(5, 56 * 24 * 60))).timestamp()
            me = {**d_tpl["players"][0], "uid": uid, "pid": pid, "name": name, "done": True, "score": rnd.randint(4, 15), "ms": 240000,
                  "answers": [{"i": k, "outcome": rnd.choice(["correct", "incorrect"])} for k in range(15)]}
            bot = d_tpl["players"][1]
            duels.append({**d_tpl, "id": str(uuid.uuid4()), "exam": exam, "players": [me, bot], "created_ts": ts - 400, "start_at": ts - 360,
                          "ends_at": ts, "finished_ts": ts, "winner": uid if me["score"] > bot["score"] else bot["uid"], "request_ids": ["perf135"],
                          "challenge_id": None, "cup_id": None, "mode": "random", "perf135": True})
        D.rf_duels.insert_many(duels)
        for k in range(56):
            day = (now - timedelta(days=k)).date().isoformat()
            D.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"correct": rnd.randint(5, 60), "gems": rnd.randint(0, 30), "sprints": rnd.randint(1, 15),
                                                                          "wins": rnd.randint(0, 5), "is_test": True, "perf135": True}}, upsert=True)
        for k in range(8):
            y, w, _ = (now - timedelta(weeks=k)).isocalendar()
            D.rf_week_stats.update_one({"_id": f"{uid}:{y}-W{w:02d}"}, {"$set": {"uid": uid, "week": f"{y}-W{w:02d}", "wins": rnd.randint(5, 30),
                                                                                 "xp": rnd.randint(2000, 9000), "perf135": True}}, upsert=True)
        D.witcard_marks.update_one({"account_id": a["_id"]}, {"$set": {"fav_cards": cards[:300], "fav_chapters": chapters, "seen": cards, "perf135": True}}, upsert=True)
        dreams = [{"id": f"{e}-{n}", "exam": e, "college": f"College {e.upper()} {n}", "branch": "Computer Science", "need": 180.0, "range": [170.0, 195.0],
                   "note": "perf135", "at": now.timestamp() * 1000 + n} for e in ("jee", "neet") for n in range(1, 6)]
        D.rank_dreams.update_one({"_id": uid}, {"$set": {"rev": 1, "dreams": dreams, "ts": now.timestamp(), "perf135": True}}, upsert=True)
        D.college_dream.update_one({"_id": uid}, {"$set": {"college_id": "iit-bombay", "at": now.timestamp() * 1000, "ts": now.timestamp(), "perf135": True}}, upsert=True)
        print(uid, "seeded")


def count():
    accs = list(D.accounts.find({"perf135": True}, {"_id": 1}))
    out = {"accounts": len(accs), **{c: D[c].count_documents({"perf135": True}) for c in COLS}}
    print(out)
    return out


def delete():
    assert not mode.production()
    accs = [a["_id"] for a in D.accounts.find({"perf135": True}, {"_id": 1})]
    uids = [f"a:{x}" for x in accs]
    out = {c: D[c].delete_many({"perf135": True}).deleted_count for c in COLS}
    # what the app itself wrote for these accounts while they were measured (sessions, sprints, stats, tokens)
    out["app_written"] = {c: D[c].delete_many(q).deleted_count for c, q in [
        ("sessions", {"account_id": {"$in": accs}}), ("rf_sessions", {"user_id": {"$in": uids}}), ("rf_profiles", {"uid": {"$in": uids}}),
        ("rf_day_stats", {"_id": {"$regex": "^(" + "|".join(uids or ["-"]) + "):"}}), ("rf_week_stats", {"uid": {"$in": uids}})]}
    # the harnesses' own guests (j135 p135-*, load135 perf135load*) and probe sprints (request_id perf135-*)
    out["harness"] = {c: D[c].delete_many(q).deleted_count for c, q in [
        ("rf_sessions", {"$or": [{"user_id": {"$regex": "^g:(p135|perf135load)"}}, {"request_id": {"$regex": "^perf135-"}}]}),
        ("guests", {"guest_id": {"$regex": "^p135"}}), ("rf_profiles", {"uid": {"$regex": "^g:(p135|perf135load)"}}),
        ("rf_day_stats", {"_id": {"$regex": "^g:(p135|perf135load)"}}), ("rf_week_stats", {"uid": {"$regex": "^g:(p135|perf135load)"}})]}
    out["accounts"] = D.accounts.delete_many({"_id": {"$in": accs}}).deleted_count
    print(out)
    return out


if __name__ == "__main__":
    {"seed": seed, "count": count, "delete": delete}[sys.argv[1] if len(sys.argv) > 1 else "count"]()
