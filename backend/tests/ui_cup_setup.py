"""UI retest helper: `setup` makes a throwaway guest in a live 4-seat open cup; `finish <cid>` marks the guest's current match done (won)."""
import json
import sys
import time
import uuid

import pymongo
import requests
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"

if sys.argv[1] == "setup":
    g = "t18" + uuid.uuid4().hex[:12]
    h = {"X-Guest-Id": g}
    c = requests.post(f"{B}/rf/cups", headers=h, json={"kind": "open", "size": 4, "exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]}).json()
    M.rf_cups.update_one({"id": c["id"]}, {"$set": {"expires_ts": time.time() - 1}})
    for _ in range(40):
        v = requests.get(f"{B}/rf/cups/{c['id']}", headers=h).json()
        if v["status"] == "live" and v.get("my_duel"):
            break
        time.sleep(0.5)
    print(json.dumps({"guest": g, "cid": c["id"], "duel": v.get("my_duel"), "status": v["status"]}))
else:
    cid = sys.argv[2]
    c = M.rf_cups.find_one({"id": cid})
    rnd = c["round"]
    for row in c["rounds"][rnd]:
        if row["duel_id"] and not row["winner"]:
            d = M.rf_duels.find_one({"id": row["duel_id"]})
            for p in d["players"]:
                if not p.get("bot"):
                    M.rf_duels.update_one({"id": d["id"], "players.uid": p["uid"]}, {"$set": {"players.$.score": 14, "players.$.ms": 30000, "players.$.forfeit": False, "players.$.done": True,
                                                                                               "players.$.answers": [{"i": i, "outcome": "skipped", "ms": 0} for i in range(15)]}})
            print(json.dumps({"round": rnd, "duel": d["id"]}))
