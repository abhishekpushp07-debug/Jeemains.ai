# T1 iteration 221 (read-only): count untidy credits (bracket space, trailing '/', anecdote) in rf_cards (served vs out) and wc_factory_items
import asyncio, os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env")
RX = r"\(\s|\s\)|/\s*·|/$|gave me advice"
async def main():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for out in (True, False):
        q = {"diagram.credit": {"$regex": RX}, "factory_out": out} if out else {"diagram.credit": {"$regex": RX}, "factory_out": {"$ne": True}}
        ids = [d["id"] async for d in db.rf_cards.find(q, {"_id": 0, "id": 1})]
        print("rf_cards untidy, factory_out", out, len(ids), ids[:6])
    n = await db.wc_factory_items.count_documents({"credit": {"$regex": RX}})
    print("wc_factory_items untidy", n, [d.get("card_id") async for d in db.wc_factory_items.find({"credit": {"$regex": RX}}, {"_id": 0, "card_id": 1, "served": 1}).limit(6)])
asyncio.run(main())
