# T1 iteration 220 (read-only): wc_factory_items credits: 'Original:' count, credit_was on the 8 Locomotion items, served flag
import asyncio, os, json
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env")
async def main():
    m = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    f = m.wc_factory_items
    print("factory items", await f.count_documents({}), "| credit 'Original:'", await f.count_documents({"credit": {"$regex": "Original:"}}),
          "| with credit_was", await f.count_documents({"credit_was": {"$exists": True}}))
    async for x in f.find({"credit_was": {"$exists": True}}, {"_id": 0}).limit(10):
        print(x["card_id"], x.get("chapter"), sorted(k for k in x if k not in ("explain", "prompt", "options")), "\n  was:", x["credit_was"][:100], "\n  now:", x["credit"][:100])
    x = await f.find_one({"card_id": "wcf-4e5c1029d347a8a4"}, {"_id": 0, "explain": 0})
    print(json.dumps(x, default=str, ensure_ascii=False)[:900])
asyncio.run(main())
