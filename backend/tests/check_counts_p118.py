"""P118 review: old vs new /witcards/counts pipeline give identical numbers (read-only)."""
import os

import pymongo
import requests
from dotenv import dotenv_values, load_dotenv

load_dotenv("/app/frontend/.env")
ENV = dotenv_values("/app/backend/.env")
db = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
for exam in ("JEE", "NEET"):
    old = {r["_id"]: r["n"] for r in db.witcards.aggregate([{"$match": {"hidden": {"$ne": True}}}, {"$unwind": "$links"},
                                                             {"$match": {"links": {"$regex": f"^{exam.lower()}-"}}}, {"$group": {"_id": "$links", "n": {"$sum": 1}}}])}
    api = requests.get(os.environ["EXPO_PUBLIC_BACKEND_URL"] + f"/api/witcards/counts?exam={exam}").json()
    print(exam, "old", len(old), sum(old.values()), "api", len(api), sum(api.values()), "EQUAL" if old == api else "DIFF")
