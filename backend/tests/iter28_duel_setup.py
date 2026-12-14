# Iter 28 helper: invite duel test-4 vs test-5; optionally answer 0..N-1 as test-4. Prints duel id + tokens as JSON.
import os, sys, time, uuid, json, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv("/app/frontend/.env")
B = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
n_answer = int(sys.argv[1]) if len(sys.argv) > 1 else 29


def tok(p, pin):
    r = requests.post(f"{B}/account/signin", json={"phone": p, "pin": pin}); r.raise_for_status(); return r.json()["token"]


t4, t5 = tok(T.phone(4), T.pin(4)), tok(T.phone(5), T.pin(5))
H4, H5 = {"Authorization": f"Bearer {t4}"}, {"Authorization": f"Bearer {t5}"}
d = requests.post(f"{B}/rf/duels", json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "mode": "invite", "count": 30, "request_id": str(uuid.uuid4())}, headers=H4)
assert d.status_code == 200, d.text
d = d.json()
j = requests.post(f"{B}/rf/duels/join", json={"code": d["code"], "exam": "JEE"}, headers=H5); assert j.status_code == 200, j.text
j = j.json()
did = d["id"]
st, now = j.get("start_at"), j.get("server_now")
if st and now and st > now:
    time.sleep(st - now + 0.3)
errs = []
for i in range(n_answer):
    r = requests.post(f"{B}/rf/duels/{did}/answer", json={"index": i, "choice": 0, "outcome": "answer"}, headers=H4)
    if r.status_code != 200:
        errs.append((i, r.status_code, r.text[:120]))
print(json.dumps({"id": did, "t4": t4, "t5": t5, "start_at": st, "server_now": now, "errs": errs[:3], "keys": sorted(j.keys())}))
