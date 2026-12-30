"""Phase 135 (REQ-13504, Q-13503): Mongo commands per request on the personal list endpoints at 10 / 50 / 200 items.
Three extra perf135 accounts (sizes 10, 50, 200: that many finished sprints and battles) are seeded like seed135.py and
deleted with it at close. Counts come from the DEV-only x-perf135-q header.
    cd /app/backend && WC_ALLOW_TEST_SEED=1 python3 /app/memory/product/phase135/n1_135.py [api_port=8001]"""
import json
import sys
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/app/memory/product/phase135")
import seed135 as S  # noqa: E402

PORT = sys.argv[1] if len(sys.argv) > 1 else "8001"
SIZES = {10: ("Perf N Ten", "6000000393"), 50: ("Perf N Fifty", "6000000395"), 200: ("Perf N Twohundred", "6000000396")}
EPS = ["/rf/history?exam=JEE", "/rf/duels?exam=JEE", "/match/v1/history", "/rf/players/me", "/me/witcards", "/rf/profile", "/rf/inbox", "/rf/weak?exam=JEE"]


def get(path, tok):
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/api{path}", headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(r, timeout=30) as res:
        body = res.read()
        return int(res.headers.get("x-perf135-q", -1)), len(body), res.headers.get("server-timing", "")


def seed_size(n, name, phone):
    a = S.account(name, phone, "3519", "JEE")
    uid = f"a:{a['_id']}"
    if S.D.rf_sessions.count_documents({"user_id": uid}) < n:
        now = datetime.now(timezone.utc)
        s_tpl = S.D.rf_sessions.find_one({"user_id": "a:" + str(S.D.accounts.find_one({"phone": "6000000391"})["_id"])}, {"_id": 0})
        d_tpl = S.D.rf_duels.find_one({"players.uid": s_tpl["user_id"]}, {"_id": 0})
        S.D.rf_sessions.insert_many([{**s_tpl, "id": str(uuid.uuid4()), "user_id": uid, "request_id": "perf135-" + uuid.uuid4().hex[:12],
                                      "completed_at": (now - timedelta(hours=i)).isoformat(), "created_at": (now - timedelta(hours=i)).isoformat()} for i in range(n)])
        S.D.rf_duels.insert_many([{**d_tpl, "id": str(uuid.uuid4()), "players": [{**d_tpl["players"][0], "uid": uid}, d_tpl["players"][1]],
                                   "finished_ts": (now - timedelta(hours=i)).timestamp()} for i in range(n)])
    return S.post("/account/signin", {"phone": phone, "pin": "3519"})["token"]


if __name__ == "__main__":
    out = {}
    for n, (name, phone) in SIZES.items():
        tok = seed_size(n, name, phone)
        out[n] = {}
        for ep in EPS:
            get(ep, tok)  # warm (first-call caches)
            out[n][ep] = get(ep, tok)
    print(f"{'endpoint':28} " + " ".join(f"{'q@' + str(n):>7} {'bytes@' + str(n):>10}" for n in SIZES))
    for ep in EPS:
        print(f"{ep:28} " + " ".join(f"{out[n][ep][0]:>7} {out[n][ep][1]:>10}" for n in SIZES))
    json.dump({str(n): {ep: {"q": v[0], "bytes": v[1], "server_timing": v[2]} for ep, v in x.items()} for n, x in out.items()},
              open("/app/memory/product/phase135/runs/n1.json", "w"), indent=1)
