# Phase 134 cleanup: restore updated_at on NEET chapter docs that the tester's revert+reapply bumped (only when content_hash matches the release line)
import sys, json, os
sys.path.insert(0, "/app/backend")
from pymongo import MongoClient
from features.match import release as R
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
rm = json.loads((R.DIR / "manifest.json").read_text())
n = 0
for x in (d for _s, d in R._docs("chapters", rm["files"]["chapters"])):
    if not x["chapter_id"].startswith("neet-"):
        continue
    d = db[R.CHAPTERS].find_one({"chapter_id": x["chapter_id"]}, {"_id": 0})
    if d and d.get("content_hash") == x.get("content_hash") and d.get("updated_at") != x.get("updated_at"):
        n += db[R.CHAPTERS].update_one({"chapter_id": x["chapter_id"], "content_hash": x["content_hash"]}, {"$set": {"updated_at": x["updated_at"]}}).modified_count
print("restored", n)
