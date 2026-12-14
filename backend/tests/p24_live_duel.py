# Phase 24 helper: play a real 1v1 room duel test-4 (wins) vs test-5 (skips) via the public API; prints duel id.
import os, time, json, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv("/app/frontend/.env")
API = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"

def signin(phone, pin):
    r = requests.post(f"{API}/account/signin", json={"phone": phone, "pin": pin}); r.raise_for_status()
    return {"Authorization": f"Bearer {r.json()['token']}"}

a, b = signin(T.phone(4), T.pin(4)), signin(T.phone(5), T.pin(5))
me5 = requests.get(f"{API}/rf/friends/code", headers=b).json()
friends = requests.get(f"{API}/rf/friends", headers=a).json()["items"]
pid5 = [f["pid"] for f in friends if f.get("name") == "Test Esha"][0]
c = requests.post(f"{API}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pid5], "picks": [{"subject": "Physics", "chapter": None}]})
print("challenge", c.status_code, c.text[:200]); cid = c.json()["id"]
acc = requests.post(f"{API}/rf/challenges/{cid}/accept", headers=b).json()
print("accept", json.dumps(acc)[:300])
did = None
for _ in range(20):
    v = requests.get(f"{API}/rf/challenges/{cid}", headers=a).json()
    did = v.get("duel_id") or (v.get("duel") or {}).get("id")
    if did: break
    time.sleep(1)
print("duel", did)
d = requests.get(f"{API}/rf/duels/{did}", headers=a).json()
wait = d.get("start_at", 0) - d.get("server_now", 0)
print("start in", wait, "cards", len(d.get("cards") or []), "keys", list(d.keys())[:30])
time.sleep(max(0, wait) + 0.5)
n = len(d.get("cards") or []) or d.get("count", 30)
right = 0
for i in range(n):
    card = (d.get("cards") or [{}])[i] if d.get("cards") else {}
    ch = int(card["answer"]) if "answer" in card else 0
    ra = requests.post(f"{API}/rf/duels/{did}/answer", headers=a, json={"index": i, "choice": ch, "outcome": "answer"})
    rb = requests.post(f"{API}/rf/duels/{did}/answer", headers=b, json={"index": i, "choice": None, "outcome": "skipped"})
    if i < 2: print("ans", ra.status_code, ra.text[:150], rb.status_code)
    time.sleep(0.3)
time.sleep(2)
f = requests.get(f"{API}/rf/duels/{did}", headers=b).json()
print("final status", f.get("status"), "winner", f.get("winner"), [ (p.get("name"), p.get("score")) for p in f.get("players", [])])
open("/tmp/p24_duel.txt", "w").write(did)
