"""iter183: read-only — the Dream meter's account copy (rf_dreams) for TEST account 4281 (uid a438d4bb...): counts only, no writes."""
import os
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
db = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
for d in db.rf_dreams.find({"uid": {"$regex": "a438d4bb"}}, {"_id": 0}):
    print("uid", d.get("uid"), "dreams", len(d.get("dreams") or []), "mocks", [(m.get("id"), m.get("title"), m.get("score")) for m in (d.get("mocks") or [])])
print("docs:", db.rf_dreams.count_documents({"uid": {"$regex": "a438d4bb"}}))
