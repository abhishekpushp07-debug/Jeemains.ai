# T1 iteration 219: walk served GET /api/rf/cards (NEET, Biology) and scan picture credits shown to players (read-only).
import os, re, requests
from dotenv import load_dotenv
load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
BAD = ["http", "CSIRO, CSIRO", "Peter coxhead /", "If you plan", "machine-readable", "Original:"]
p, pages, tot, pic, nocred, bad, fern = 1, 1, 0, 0, [], {}, None
while p <= pages:
    r = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"})
    assert r.status_code == 200, (p, r.status_code, r.text[:100])
    j = r.json(); pages = j["pages"]
    for c in j.get("cards") or j.get("items") or []:
        tot += 1
        if c.get("id") == "wcf-f3822c53a7b5fdb3": fern = c.get("options")
        dg = c.get("diagram") or {}
        if dg.get("kind") == "picture":
            pic += 1; cr = dg.get("credit") or ""
            if not cr.strip() or "·" not in cr: nocred.append(c.get("id"))
            if EMAIL.search(cr) or any(b.lower() in cr.lower() for b in BAD): bad.setdefault(cr, []).append(c.get("id"))
    p += 1
print("served Biology cards", tot, "picture cards", pic, f"share {pic/max(tot,1):.2%}")
print("picture cards without author/licence credit:", len(nocred), nocred[:5])
print("bad served credits:", {k[:110]: (len(v), v[:3]) for k, v in bad.items()})
print("served wcf-f3822c53a7b5fdb3 options:", fern)
# second pass: any diagram kind, and whether the 8 DB-only 'Original:' credit cards are served
EIGHT = {"wcf-4e5c1029d347a8a4","wcf-adeddd31bb2ce57d","wcf-b88d9d79c8eb8a9d","wcf-b96d64f6a6d1f884","wcf-c56b32e191366f4c","wcf-d053418061a09025","wcf-e96f62fbc7ff121d","wcf-ed131317846df5c8"}
p, pages, kinds, seen = 1, 1, {}, set()
while p <= pages:
    j = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"}).json(); pages = j["pages"]
    for c in j.get("cards") or j.get("items") or []:
        k = (c.get("diagram") or {}).get("kind"); kinds[k] = kinds.get(k, 0) + 1
        if c.get("id") in EIGHT: seen.add(c["id"]); print("served one of 8:", c["id"], (c.get("diagram") or {}).get("credit"))
    p += 1
print("diagram kinds:", kinds, "| with any diagram:", sum(v for k, v in kinds.items() if k))
print("8 'Original:' cards served:", len(seen))
