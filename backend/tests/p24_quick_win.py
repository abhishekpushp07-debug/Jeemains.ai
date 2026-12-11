# Phase 24 helper: test-6 plays a Quick Match vs the practice rival via the public API and answers every card right
# (answers read with the server's own cards_of); prints the duel id for opening /rapid/duel?id=<id> in the browser.
import os, sys, time, uuid, asyncio, requests
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv
load_dotenv("/app/backend/.env"); load_dotenv("/app/frontend/.env")
from motor.motor_asyncio import AsyncIOMotorClient
API = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
from features.duels.duels import cards_of  # noqa: E402

H = {"Authorization": "Bearer " + requests.post(f"{API}/account/signin", json={"phone": T.phone(6), "pin": T.pin(6)}).json()["token"]}
d = requests.post(f"{API}/rf/duels", headers=H, json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "mode": "random", "count": 30, "request_id": str(uuid.uuid4())}).json()
did = d["id"]; print("duel", did, d.get("status"))
time.sleep(6); print("bot", requests.post(f"{API}/rf/duels/{did}/bot", headers=H).status_code)
for _ in range(40):
    d = requests.get(f"{API}/rf/duels/{did}", headers=H).json()
    if d.get("status") == "ready": break
    time.sleep(1)
print("status", d.get("status"), "vs_bot", d.get("vs_bot"))
async def answers():
    raw = await AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]["rf_duels"].find_one({"id": did}, {"_id": 0})
    cs = await cards_of(raw["card_ids"], raw.get("links") or {}, raw["exam"])
    return [c["answer"] for c in cs]
ans = asyncio.run(answers())
time.sleep(max(0, d.get("start_at", 0) - d.get("server_now", 0)) + 0.6)
for i, a in enumerate(ans):
    r = requests.post(f"{API}/rf/duels/{did}/answer", headers=H, json={"index": i, "choice": a, "outcome": "answer"})
    if i < 1: print("ans", r.status_code, r.text[:80])
    time.sleep(0.25)
for _ in range(60):
    f = requests.get(f"{API}/rf/duels/{did}", headers=H).json()
    if f.get("status") == "finished": break
    time.sleep(2)
print("final", f.get("status"), "winner", f.get("winner"), "you_won", f.get("you_won"), [(p.get("name"), p.get("score")) for p in f.get("players", [])])
open("/tmp/p24_quick.txt", "w").write(did)
