"""97 diagnosis: time the RF Trophy-tab endpoints as test-4, cold and warm, before and after a Match game."""
import statistics
import sys
import time

import httpx

BASE = sys.argv[1].rstrip("/") + "/api"
EPS = ["/rf/profile", "/rf/players/me", "/rf/quests", "/rf/rush", "/rf/trophy/board?exam=JEE", "/rf/league/friends", "/rf/league/gangwar",
       "/rf/duels?exam=JEE", "/rf/history?exam=JEE", "/rf/inbox"]
c = httpx.Client(timeout=30)
tok = c.post(BASE + "/account/signin", json={"phone": "6000000104", "pin": "4826"}).json()["token"]
H = {"Authorization": f"Bearer {tok}"}


def sweep(label, n=1):
    out = {}
    for ep in EPS:
        ms, code = [], None
        for _ in range(n):
            t = time.perf_counter()
            r = c.get(BASE + ep, headers=H)
            ms.append((time.perf_counter() - t) * 1000)
            code = r.status_code
        out[ep] = (code, round(statistics.median(ms)), len(r.content))
    print(label)
    for ep, (code, m, size) in out.items():
        print(f"  {ep:32s} {code}  {m:5d} ms  {size} B")


sweep("cold (first call after backend restart)")
sweep("warm (median of 5)", 5)
# one Match game: Quick Match with an immediate practice rival, then forfeit (settles the duel, runs the Match reward path)
d = c.post(BASE + "/match/v1/duels/quick-match", headers=H, json={"chapter_ids": ["jee-phy-11-laws-of-motion"], "level": 1, "rival": True}).json()
did = d.get("duel_id") or (d.get("duel") or {}).get("duel_id")
f = c.post(BASE + f"/match/v1/duels/{did}/forfeit", headers=H, json={})
print("match game:", did, f.status_code)
sweep("after a Match game (median of 5)", 5)
