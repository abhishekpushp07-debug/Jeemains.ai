# T1 iteration 219: credit cleanliness in wc_cards_sourced.json + read-only DB look at wcf-f3822c53a7b5fdb3 (Tree fern) and served credits.
import asyncio, json, os, re
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env")
d = json.load(open("/app/backend/wc_cards_sourced.json"))
creds = [("pic", p["id"], p.get("credit", "")) for p in d["pictures"]] + [("att", a["card"], a["diagram"].get("credit", "")) for a in d["attach"]]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
BAD = ["http", "CSIRO, CSIRO", "Peter coxhead /", "If you plan", "machine-readable", "Original:"]
print("credits total", len(creds), "| empty", sum(1 for c in creds if not c[2].strip()))
print("email:", [c for c in creds if EMAIL.search(c[2])][:5])
for b in BAD:
    h = [c for c in creds if b.lower() in c[2].lower()]
    print(f"{b!r}:", len(h), h[:3])
for k in ("viva.pressbooks", "sgharvey", "Samuel Blanc", "CSIRO", "Peter Coxhead", "Peter coxhead", "www.", ".com", ".org"):
    h = sorted({c[2] for c in creds if k.lower() in c[2].lower()})
    print(f"contains {k!r}:", len(h), h[:4])
# credit shape: author · licence · site
odd = sorted({c[2] for c in creds if c[2].count("·") < 1})
print("credits without ' · ' separator:", len(odd), odd[:5])
lic = re.compile(r"CC|Public domain|PD|GFDL|CC0|OGL|licen", re.I)
nolic = sorted({c[2] for c in creds if not lic.search(c[2])})
print("credits with no licence word:", len(nolic), nolic[:8])
long_auth = sorted({c[2] for c in creds if len(c[2].split("·")[0].strip()) > 60})
print("author part > 60 chars:", len(long_auth), long_auth[:5])
weird = sorted({c[2] for c in creds if re.search(r"[<>{}\[\]|]|\s{2,}|^\W|User:|\(talk\)", c[2])})
print("weird chars/User:/talk in credit:", len(weird), weird[:8])

async def db():
    m = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    c = await m.rf_cards.find_one({"id": "wcf-f3822c53a7b5fdb3"}, {"_id": 0})
    print("DB card:", None if not c else {k: c.get(k) for k in ("options", "answer", "retired", "fixed_at", "fix_ref", "batch")})
    if c:
        print("DB card diagram credit:", (c.get("diagram") or {}).get("credit"))
    fac = await m.list_collection_names()
    fcol = [n for n in fac if "factory" in n]
    print("factory collections:", fcol)
    for n in fcol:
        x = await m[n].find_one({"$or": [{"card_id": "wcf-f3822c53a7b5fdb3"}, {"id": "wcf-f3822c53a7b5fdb3"}, {"card": "wcf-f3822c53a7b5fdb3"}]}, {"_id": 0})
        if x: print(n, "->", json.dumps(x, default=str, ensure_ascii=False)[:600])
    bad = 0; nb = 0; tot = 0
    async for c in m.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}, "diagram.credit": {"$exists": True}}, {"_id": 0, "id": 1, "diagram.credit": 1}):
        tot += 1; cr = c["diagram"]["credit"]
        if EMAIL.search(cr) or any(b.lower() in cr.lower() for b in BAD): bad += 1; print(" bad DB credit", c["id"], cr[:120]) if bad < 6 else None
        if not cr.strip(): nb += 1
    print("DB live NEET cards with diagram.credit:", tot, "| bad:", bad, "| empty:", nb)
    fern = await m.rf_cards.count_documents({"options": "Free fern"})
    print("DB cards with option 'Free fern':", fern)
asyncio.run(db())
