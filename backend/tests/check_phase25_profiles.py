"""Phase 25 read-only profile checks with fixed TEST accounts (Asha vs Esha / Bharat)."""
import json, os, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'

def tok(phone, pin):
    r = requests.post(f"{B}/account/signin", json={"phone": phone, "pin": pin})
    r.raise_for_status()
    return {"Authorization": "Bearer " + r.json()["token"]}

a = tok(T.phone(1), T.pin(1))
me = requests.get(f"{B}/rf/players/me", headers=a).json()
print("ME", me.get("pid"), me.get("is_me"), me.get("friend_code"), me.get("friend_count"), list(me.keys()))
for pid in ["P2B296B0E", "PE2A399F7"]:
    r = requests.get(f"{B}/rf/players/{pid}", headers=a)
    p = r.json()
    print(pid, r.status_code, p.get("name"), "is_me", p.get("is_me"), "rel", p.get("relation"))
    print("  h2h", json.dumps(p.get("head_to_head"))[:400])
    s = json.dumps(p).lower()
    print("  friend_code in?", "friend_code" in p, "phone in?", "phone" in s, "6000000" in s)
    r2 = requests.get(f"{B}/rf/players/{pid}/h2h", headers=a)
    print("  /h2h", r2.status_code, len(r2.json().get("items", [])) if r2.ok else r2.text[:200])
print("self h2h", requests.get(f"{B}/rf/players/{me['pid']}/h2h", headers=a).status_code)
f = requests.get(f"{B}/rf/feed", headers=a)
print("feed", f.status_code, len(f.json().get("items", [])), json.dumps(f.json())[:300])
print("feed guest", requests.get(f"{B}/rf/feed", headers={"X-Guest-Id": "zzqa" + "1234abcd"}).status_code)
print("feed noauth", requests.get(f"{B}/rf/feed").status_code)
print("bad pid", requests.get(f"{B}/rf/players/PNOPE0000", headers=a).status_code, requests.get(f"{B}/rf/players/PNOPE0000/h2h", headers=a).status_code)
s = requests.get(f"{B}/rf/shop", headers=a).json()
print("shop coins", s.get("coins"), list(s.keys())[:15])
