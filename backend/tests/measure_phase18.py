"""Q-103 Cup.Speed: seconds from an Open Cup's 40 s lobby end to its first card, 5 real tries (no app polling during the
lobby: the server's own tick starts the cup). Also Q-101: the last Cup Night draw delay after 8 pm (QA clock run)."""
import concurrent.futures as cf
import time
import uuid

import pymongo
import requests
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
TRIES = [(4, "Physics"), (4, "Chemistry"), (4, "Mathematics"), (8, "Physics"), (8, "Chemistry")]


def one(size_subject):
    size, subject = size_subject
    h = {"X-Guest-Id": "t18m" + uuid.uuid4().hex[:12]}
    c = requests.post(f"{B}/rf/cups", headers=h, json={"kind": "open", "size": size, "exam": "JEE", "picks": [{"subject": subject, "chapter": None}]}).json()
    time.sleep(c["expires_in"] + 12)  # nobody looks during the lobby
    cup = M.rf_cups.find_one({"id": c["id"]})
    did = next(m["duel_id"] for m in cup["rounds"][0] if m["duel_id"])
    d = M.rf_duels.find_one({"id": did})
    requests.post(f"{B}/rf/duels/{did}/forfeit", headers=h)
    return round(d["start_at"] - cup["expires_ts"], 2), round(cup["started_ts"] - cup["expires_ts"], 2)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(5) as ex:
        res = list(ex.map(one, TRIES))
    print("Q-103 lobby end -> first card (s):", [r[0] for r in res], "max", max(r[0] for r in res), "| lobby end -> draw (s):", [r[1] for r in res])
    n = M.rf_cup_nights.find_one({"seated_ts": {"$exists": True}}, sort=[("seated_ts", -1)])
    if n:
        print("Q-101 last Cup Night draw after start (s):", round(n["seated_ts"] - n["start_ts"], 2), n["_id"])
