# T1 iteration 221 (read-only): release credits tidy (no '( ' / ' )', no trailing '/', no 'which gave me advice'),
# 8 Locomotion rf_cards carry tidied credit with old version in wc_card_versions; served share + served credits tidy.
import asyncio, json, os, re, requests
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv("/app/backend/.env"); load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
LOCO = ["wcf-4e5c1029d347a8a4", "wcf-adeddd31bb2ce57d", "wcf-b88d9d79c8eb8a9d", "wcf-b96d64f6a6d1f884", "wcf-c56b32e191366f4c", "wcf-d053418061a09025", "wcf-e96f62fbc7ff121d", "wcf-ed131317846df5c8"]
def bad(c):
    out = []
    if re.search(r"\(\s|\s\)", c): out.append("bracket-space")
    if re.search(r"/\s*(·|;|$)", c): out.append("trailing-slash")
    if re.search(r"gave me advice|which gave", c, re.I): out.append("anecdote")
    if "Original:" in c or "Vectorization" in c: out.append("old-form")
    if not c.strip(): out.append("empty")
    return out
def walk(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "credit" and isinstance(v, str): acc.append(v)
            else: walk(v, acc)
    elif isinstance(o, list):
        for v in o: walk(v, acc)
async def main():
    rel = json.load(open("/app/backend/wc_cards_sourced.json")); creds = []; walk(rel, creds)
    probs = [(c, bad(c)) for c in creds if bad(c)]
    print("release credits", len(creds), "| problems", len(probs)); [print("  ", p) for p in probs[:10]]
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    for cid in LOCO:
        d = await db.rf_cards.find_one({"id": cid}, {"_id": 0, "diagram.credit": 1, "factory_out": 1})
        vs = await db.wc_card_versions.find({"$or": [{"card_id": cid}, {"id": cid}]}, {"_id": 0}).to_list(20)
        old = [json.dumps(v, ensure_ascii=False)[:160] for v in vs]
        cr = (d or {}).get("diagram", {}).get("credit", "")
        print(cid, "| out", (d or {}).get("factory_out"), "| bad", bad(cr), "| versions", len(vs), "|", old[:1])
    n = await db.rf_cards.count_documents({"diagram.credit": {"$regex": r"\(\s|\s\)|gave me advice|Original:|Vectorization"}})
    print("rf_cards credits with bracket space/anecdote/old form:", n)
    # served walk
    total = fig = pics = nocred = badserved = 0; p = pages = 1
    while p <= pages:
        j = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"}).json()
        pages = j["pages"]
        for c in (j.get("cards") or j.get("items") or []):
            total += 1; d = c.get("diagram")
            if d:
                fig += 1
                if d.get("kind") == "picture":
                    pics += 1; cr = d.get("credit") or ""
                    if "·" not in cr: nocred += 1
                    if bad(cr): badserved += 1
        p += 1
    print(f"served Biology {total} | figure {fig} = {100*fig/max(total,1):.2f}% | pictures {pics} | no author·licence {nocred} | bad credit {badserved}")
asyncio.run(main())
