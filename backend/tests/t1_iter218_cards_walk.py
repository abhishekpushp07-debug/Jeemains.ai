# T1 iteration 218: walk the public GET /api/rf/cards?exam=NEET (+Biology) and list any non-200 pages; read-only DB look for datetime fields left in served card docs.
import asyncio, os, datetime, requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env"); load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
bad = []
for sub in (None, "Biology"):
    p, pages = 1, 1
    while p <= pages:
        prm = {"exam": "NEET", "page": p, "limit": 200, **({"subject": sub} if sub else {})}
        r = requests.get(f"{BASE}/api/rf/cards", params=prm, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"})
        if r.status_code != 200: bad.append((sub, p, r.status_code, r.text[:80]))
        else: pages = r.json()["pages"]
        p += 1
    print("walk", sub, "pages", pages, "bad", [b for b in bad if b[0] == sub])
async def look():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    EX = {"_id", "answer", "explain", "formula", "fix_ref", "fixed_at", "fixed_by", "retired_why", "twin_of", "added_at", "factory_fp", "factory_out", "factory_out_at"}
    found = {}
    async for d in db.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}}):
        def walk(o, path):
            if isinstance(o, datetime.datetime): found.setdefault(path, []).append(d.get("id"))
            elif isinstance(o, dict): [walk(v, f"{path}.{k}" if path else k) for k, v in o.items() if not (not path and k in EX)]
            elif isinstance(o, list): [walk(v, path + "[]") for v in o]
        walk(d, "")
    print("datetime fields left in NEET card docs:", {k: (len(v), v[:3]) for k, v in found.items()})
asyncio.run(look())
