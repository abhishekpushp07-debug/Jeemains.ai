"""iter34 UI setup: a throwaway t20 guest with coins, a few diamonds, rush/quest progress today. Prints guest id and test-4 token."""
import json
import uuid

import pymongo
import requests
from dotenv import dotenv_values

import sys as _sys
_sys.path.insert(0, "/app/backend")
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"

g = "t20t1ui" + uuid.uuid4().hex[:8]
h = {"X-Guest-Id": g}
requests.get(f"{B}/rf/shop", headers=h).raise_for_status()
day = requests.get(f"{B}/rf/rush", headers=h).json()["day"]
M.rf_profiles.update_one({"uid": "g:" + g}, {"$set": {"coins": 1000, "diamonds": {"red": 3, "blue": 1}, "is_test": True}}, upsert=True)
M.rf_day_stats.update_one({"_id": f"g:{g}:{day}"}, {"$set": {"gems": 3, "sprints": 1, "correct": 5, "is_test": True}}, upsert=True)
tok = requests.post(f"{B}/account/signin", json={"phone": T.phone(4), "pin": T.pin(4)}).json().get("token")
print(json.dumps({"guest": g, "token4": tok}))
