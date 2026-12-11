"""T1 iteration 204: verifies the NEET leaderboard fix (gamify board_locks KeyError 'NEET' -> 500).
Sets the preview server's neet on (logged by 'qa-preview testing agent'), checks, sets it back off. Nothing deleted."""
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import dotenv_values
from pymongo import MongoClient

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
BENV = dotenv_values("/app/backend/.env")
DB = MongoClient(BENV["MONGO_URL"])[BENV["DB_NAME"]]
BY = "qa-preview testing agent"
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}


def switch(on):
    DB.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on}}, upsert=True)
    DB.wc_switch_log.insert_one({"changes": {"neet": on}, "at": datetime.now(timezone.utc), "by": BY})


g = requests.post(URL + "/api/rf/guest", json={}).json()
auth = {"Authorization": "Bearer " + g["token"], "X-RF-User": g["user_id"]}
print("JEE leaderboard:", requests.get(URL + "/api/rf/leaderboard", params={"exam": "JEE"}, headers=auth).status_code)
print("NEET leaderboard, neet off (expect 410):", requests.get(URL + "/api/rf/leaderboard", params={"exam": "NEET"}, headers={**auth, **WC}).status_code)
switch(True)
try:
    time.sleep(33)
    r = requests.get(URL + "/api/rf/leaderboard", params={"exam": "NEET"}, headers={**auth, **WC})
    print("NEET leaderboard, neet on (expect 200):", r.status_code, r.text[:160])
    print("unmarked NEET leaderboard (expect 410):", requests.get(URL + "/api/rf/leaderboard", params={"exam": "NEET"}, headers=auth).status_code)
finally:
    switch(False)
    print("neet back off:", DB.wc_settings.find_one({"_id": "switches"}))
