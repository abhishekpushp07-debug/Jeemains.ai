# T1 iteration 220 (read-only): release JSON 0 'Original:' credits, 'vector version' rewrites, the 8 Locomotion DB cards fixed in place
# with credit_was kept, factory items, served share and served credits; nothing deleted (counts only).
import asyncio, json, os, re
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env")
d = json.load(open("/app/backend/wc_cards_sourced.json"))
creds = [("pic", p["id"], p.get("credit", "")) for p in d["pictures"]] + [("att", a["card"], a["diagram"].get("credit", "")) for a in d["attach"]]
print("release credits", len(creds), "| 'Original:'", sum(1 for c in creds if "original:" in c[2].lower()),
      "| 'Vectorization'", sum(1 for c in creds if "vectorization" in c[2].lower()), "| empty", sum(1 for c in creds if not c[2].strip()))
vv = sorted({c[2] for c in creds if "vector version" in c[2]})
print("'vector version' credits:", len(vv), vv[:6])
print("malformed ('; vector version:' with empty side):", [x for x in vv if re.search(r"^\s*;|;\s*vector version:\s*(·|$)", x)][:5])
EIGHT = ["wcf-4e5c1029d347a8a4","wcf-adeddd31bb2ce57d","wcf-b88d9d79c8eb8a9d","wcf-b96d64f6a6d1f884","wcf-c56b32e191366f4c","wcf-d053418061a09025","wcf-e96f62fbc7ff121d","wcf-ed131317846df5c8"]
async def db():
    m = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for cid in EIGHT:
        c = await m.rf_cards.find_one({"id": cid}, {"_id": 0})
        if not c: print("MISSING (deleted?)", cid); continue
        dg = c.get("diagram") or {}
        was = dg.get("credit_was") or c.get("credit_was")
        print(cid, c.get("chapter"), "| factory_out", c.get("factory_out"), "| retired", c.get("retired"), "| expiry", {k: c[k] for k in c if "expir" in k or k == "ttl"}, "\n   credit:", dg.get("credit"), "\n   was:", (was or "")[:110])
    tot = 0; bad = []
    async for c in m.rf_cards.find({"diagram.credit": {"$regex": "Original:|Vectorization", "$options": "i"}}, {"_id": 0, "id": 1, "diagram.credit": 1}):
        tot += 1; bad.append(c["id"])
    print("DB rf_cards with 'Original:'/'Vectorization' in diagram.credit:", tot, bad[:8])
    print("DB rf_cards total", await m.rf_cards.count_documents({}), "| NEET", await m.rf_cards.count_documents({"exam": "NEET"}),
          "| with expiry-like field", await m.rf_cards.count_documents({"$or": [{"expires_at": {"$exists": True}}, {"expireAt": {"$exists": True}}, {"ttl": {"$exists": True}}]}))
    idx = [i for i in await m.rf_cards.index_information().values() if "expireAfterSeconds" in i] if False else [v for v in (await m.rf_cards.index_information()).values() if "expireAfterSeconds" in v]
    print("TTL indexes on rf_cards:", idx)
    for n in [x for x in await m.list_collection_names() if "factory" in x]:
        for cid in EIGHT[:2]:
            x = await m[n].find_one({"$or": [{"card_id": cid}, {"id": cid}, {"card": cid}]}, {"_id": 0})
            if x: print(n, cid, "->", json.dumps(x, default=str, ensure_ascii=False)[:400])
asyncio.run(db())
