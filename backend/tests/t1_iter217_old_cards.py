# T1 iteration 217: read-only: are all old (non-factory) NEET Biology cards still served? x (old) + y (new) = z share. Never writes.
import asyncio
import os
import sys

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")


async def main():
    import wc_neet
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    held = set(await wc_neet.held(db, fresh=True))
    allb = old = old_ret = old_held = old_scope = 0
    new_served = new_pic = old_pic = 0
    all_served = set()
    for subj in ("Botany", "Zoology"):
        scope = await wc_neet.open_scope(db, "NEET", subj)
        served_ids = set()
        async for c in db.rf_cards.find({"$and": [{"exam": "NEET"}, scope, {"retired": {"$ne": True}}]}, {"_id": 0, "id": 1, "diagram": 1}):
            served_ids.add(c["id"]); all_served.add(c["id"])
            if str(c["id"]).startswith("wcf-"):
                new_served += 1; new_pic += bool(c.get("diagram"))
            else:
                old_pic += bool(c.get("diagram"))
        async for c in db.rf_cards.find({"exam": "NEET", "subject": "Biology"} if subj == "Zoology" else {"id": None}, {"_id": 0, "id": 1, "retired": 1, "chapter": 1}):
            allb += 1
            if str(c["id"]).startswith("wcf-"):
                continue
            old += 1
            old_ret += c.get("retired") is True
            old_held += c["id"] in held
            old_scope += c["id"] in all_served
    print(f"NEET Botany+Zoology docs={allb} old(non-wcf)={old} old retired={old_ret} old held={old_held} old served={old_scope}")
    print(f"served: old={old_scope} (with picture {old_pic}) new wcf={new_served} (with picture {new_pic}) z={old_scope + new_served} pics={old_pic + new_pic}")
    if old_scope < old:
        miss = []
        async for c in db.rf_cards.find({"exam": "NEET", "subject": "Biology", "id": {"$not": {"$regex": "^wcf-"}}}, {"_id": 0, "id": 1, "chapter": 1, "retired": 1}):
            if c["id"] not in all_served:
                miss.append((c["id"], c.get("chapter"), c.get("retired"), c["id"] in held))
        print("old not served sample:", miss[:13])


asyncio.run(main())
