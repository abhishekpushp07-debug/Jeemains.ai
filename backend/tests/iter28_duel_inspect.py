# Iter 28 helper: inspect my answer log for a duel (read-only) and optionally forfeit as test-5. usage: file.json [forfeit]
import sys, json, os, requests
from dotenv import load_dotenv
from pymongo import MongoClient
load_dotenv("/app/frontend/.env"); load_dotenv("/app/backend/.env")
B = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
D = json.load(open(sys.argv[1]))
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
d = db.rf_duels.find_one({"id": D["id"]}, {"_id": 0})
p0 = d["players"][0]
print("status", d["status"], "keys", sorted(p0.keys()))
for k, v in p0.items():
    if isinstance(v, list) and len(v) > 5:
        print(k, json.dumps(v[25:])[:900])
if len(sys.argv) > 2:
    print(requests.post(f"{B}/rf/duels/{D['id']}/forfeit", headers={"Authorization": f"Bearer {D['t5']}"}).text)
