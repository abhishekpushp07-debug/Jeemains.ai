# T1 iter195: read-only snapshot of the real app_settings 'stories' document (dates + date_history), to compare
# before/after a test run. Usage: python3 tests/t1_iter195_stories_doc_snapshot.py <out.json>
import json, os, sys
from pymongo import MongoClient
env = {}
for l in open("/app/backend/.env"):
    if "=" in l: k, v = l.strip().split("=", 1); env[k] = v.strip('"')
doc = MongoClient(env["MONGO_URL"])[env["DB_NAME"]].app_settings.find_one({"_id": "stories"}) or {}
hist = doc.get("date_history") or []
snap = {"keys": sorted(doc.keys()), "dates": doc.get("dates"), "hist_len": len(hist), "hist": hist}
json.dump(snap, open(sys.argv[1], "w"), default=str, indent=1, sort_keys=True)
print("dates:", json.dumps(doc.get("dates"), default=str)[:400]); print("date_history len:", len(hist))
