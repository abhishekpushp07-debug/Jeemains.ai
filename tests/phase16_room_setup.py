# Phase 16 helper: create (or cancel) a 2-player room for the active START check. Usage: python phase16_room_setup.py create|cancel <id>
import os, sys, json, requests
from dotenv import load_dotenv
import sys as _sys
_sys.path.insert(0, "/app/backend")
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')

def tok(phone, pin):
    return requests.post(f"{B}/api/account/signin", json={"phone": phone, "pin": pin}).json()["token"]

t4, t6 = tok(T.phone(4), T.pin(4)), tok(T.phone(6), T.pin(6))
h4, h6 = {"Authorization": f"Bearer {t4}"}, {"Authorization": f"Bearer {t6}"}
if sys.argv[1] in ("create", "create_open"):
    r = requests.post(f"{B}/api/rf/challenges", headers=h4, json={"exam": "JEE", "pids": ["P42AE7E84", "P2B296B0E"], "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]})
    print(r.status_code, r.text[:200])
    cid = r.json().get("id") or r.json().get("challenge", {}).get("id")
    if sys.argv[1] == "create":
        a = requests.post(f"{B}/api/rf/challenges/{cid}/accept", headers=h6)
        print("accept", a.status_code, a.text[:150])
    json.dump({"id": cid, "t4": t4, "t6": t6}, open("/tmp/p16room.json", "w"))
    print("ROOM", cid)
else:
    r = requests.post(f"{B}/api/rf/challenges/{sys.argv[2]}/cancel", headers=h4)
    print("cancel", r.status_code, r.text[:200])
