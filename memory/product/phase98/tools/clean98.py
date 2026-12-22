# Phase 98b smoke cleanup: every Match row of the tscheck-p98u-* guests used (player_id = mp_ hash of g:<guest>).
import asyncio, hashlib, os, sys
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
GUESTS = sys.argv[1:]
mp = lambda g: "mp_" + hashlib.sha256(f"witcards:g:{g}".encode()).hexdigest()[:24]

async def main():
    db = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    ids = [mp(g) for g in GUESTS] + (__import__("json").load(open(os.environ["EXTRA"])) if os.environ.get("EXTRA") else [])  # + player ids found by the smoke note
    out = {}
    for c in await db.list_collection_names():
        if not c.startswith("match"): continue
        n = (await db[c].delete_many({"player_id": {"$in": ids}})).deleted_count
        if n: out[c] = n
    left = {c: await db[c].count_documents({"player_id": {"$in": ids}}) for c in ("match_sessions", "match_set_srs", "match_reports")}
    print("deleted", out, "left", left)
asyncio.run(main())
