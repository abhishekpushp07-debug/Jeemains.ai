"""T1 helper (iteration 106): set a TEST_ guest's trial seconds. Usage: python t1_trial_set.py <TEST_guest_id> <seconds>"""
import datetime as dt
import os
import sys

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/backend/.env')
g, s = sys.argv[1], int(sys.argv[2])
assert g.startswith("TEST_")
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
now = dt.datetime.now(dt.timezone.utc)
db.guest_trials.update_one({"_id": g}, {"$set": {"seconds": s, "updated_at": now}, "$setOnInsert": {"created_at": now}}, upsert=True)
print(db.guest_trials.find_one({"_id": g}))
