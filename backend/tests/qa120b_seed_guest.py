"""T1 helper: give a browser guest one completed RF sprint and one finished Match round. Usage: python qa120b_seed_guest.py <guest_id>"""
import datetime as dt
import json
import os
import sys
import uuid

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
g = sys.argv[1]
h = {"X-Guest-Id": g}
s = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "count": 30, "picks": [{"subject": "Physics"}]}, headers=h, timeout=30).json()
res = [{"card_id": c["id"], "outcome": "correct" if k < 10 else "incorrect", "choice": c.get("answer", 0) if k < 10 else 0, "ms": 2500} for k, c in enumerate(s["cards"])]
requests.post(f"{BASE}/rf/sessions/{s['id']}/complete", json={"results": res}, headers=h, timeout=30).raise_for_status()
cat = requests.get(f"{BASE}/match/v1/catalog", timeout=30).json()
ch = next(c["chapter_id"] for e in cat["exams"] for sb in e["subjects"] for c in sb["chapters"] if c.get("set_count", 0) >= 6 and c["chapter_id"].startswith("jee-"))
m = requests.post(f"{BASE}/match/v1/sessions", json={"chapter_id": ch, "level": 2, "rules_version": "2.0.0"}, headers=h, timeout=30).json()
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
db.match_sessions.update_one({"session_id": m["session_id"]}, {"$set": {"status": "finished", "finished_at": dt.datetime.now(dt.timezone.utc), "verified": {
    "score": 37, "stars": 2, "cleared": True, "time_bonus": 2, "elapsed_ms": 22000, "limit_ms": 34000, "sets_completed": m["deck_set_ids"][:2]}}})
print(json.dumps({"rf_id": s["id"], "rf_first_prompt": s["cards"][0].get("prompt"), "rf_card_ids": s["card_ids"][:3], "match_id": m["session_id"], "match_seed": m["seed"], "deck": m["deck_set_ids"]}))
