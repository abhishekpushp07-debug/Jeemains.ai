# T1 P133b: beacon storage check (deletes only its own doc)
import os, uuid, asyncio, requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv('/app/frontend/.env'); load_dotenv('/app/backend/.env')
BASE = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
sid = "TEST_" + uuid.uuid4().hex[:10]
r = requests.post(f"{BASE}/api/perf/v1/beacon", json={"session": sid, "screens": [
    {"s": "/subject", "ms": 321, "net": 80, "kb": 12, "names": "Rahul", "extra": 1},
    {"s": "not a path", "ms": 1, "net": 1, "kb": 1}, {"s": "/a b<x>", "ms": 1}]}, timeout=20)
print("post", r.status_code)
async def main():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    from features.perf import COL
    d = await db[COL].find_one({"session": sid}, {"_id": 1, "screens": 1})
    print("stored screens", d and d["screens"])
    if d:
        await db[COL].delete_one({"_id": d["_id"]})
    tok = os.environ.get("OWNER_ADMIN_TOKEN")
    print("owner no token", requests.get(f"{BASE}/api/perf/v1/owner/sessions", timeout=20).status_code)
    if tok:
        o = requests.get(f"{BASE}/api/perf/v1/owner/sessions", headers={"X-Owner-Token": tok}, timeout=20)
        print("owner token", o.status_code, "screens" in o.json(), str(o.json().get("screens"))[:300])
    else:
        print("no OWNER_ADMIN_TOKEN")
asyncio.run(main())
