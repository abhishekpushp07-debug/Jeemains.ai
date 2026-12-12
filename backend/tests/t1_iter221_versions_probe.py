# T1 iteration 221 (read-only): wc_card_versions schema + which rf_cards still hold untidy credit
import asyncio, json, os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env")
async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    print("collections with 'version':", [c for c in await db.list_collection_names() if "version" in c])
    print("wc_card_versions count", await db.wc_card_versions.count_documents({}))
    async for v in db.wc_card_versions.find({}, {"_id": 0}).sort([("$natural", -1)]).limit(2): print(" sample", json.dumps(v, ensure_ascii=False, default=str)[:400])
    n = await db.wc_card_versions.count_documents({"$text": {"$search": "wcf-4e5c1029d347a8a4"}}) if False else None
    for f in ("card_id", "id", "card", "cardId", "of"):
        c = await db.wc_card_versions.count_documents({f: "wcf-4e5c1029d347a8a4"})
        if c: print(" field", f, "matches", c)
    async for v in db.wc_card_versions.find({}, {"_id": 0}):
        s = json.dumps(v, default=str)
        if "wcf-4e5c1029d347a8a4" in s: print(" found Loco version:", s[:500]); break
    async for d in db.rf_cards.find({"diagram.credit": {"$regex": r"\(\s|\s\)|gave me advice|Original:|Vectorization"}}, {"_id": 0, "id": 1, "chapter": 1, "exam": 1, "factory_out": 1, "retired": 1, "status": 1, "diagram.credit": 1}):
        print(" untidy rf_card", json.dumps(d, ensure_ascii=False)[:400])
asyncio.run(main())
