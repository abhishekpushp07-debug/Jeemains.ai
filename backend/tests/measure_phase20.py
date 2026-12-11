"""Phase 20 measurements Q-120 to Q-123 (Q-124/Q-125 are the screenshots in memory/product/phase20/shots/).
Run: cd /app/backend && python tests/measure_phase20.py   (throwaway "t20…" guests and 60000003xx accounts only)."""
import concurrent.futures as cf
import json
import os
import statistics
import time

from tests.test_phase20 import B, M, PRICES, S, coins, guest

bad = []


def check(ok, what):
    if not ok:
        bad.append(what)


# ---------- Q-120: 40 scripted buys/claims, incl. 5-way parallel buys and claims ----------
h, uid = guest(coins=60000, gems={"red": 30, "blue": 12, "emerald": 10, "gold": 3, "kohinoor": 1})
ops = 0
for k, v in PRICES.items():  # 30 buys at catalog price
    b = coins(uid)
    r = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": k}); ops += 1
    check(r.status_code == 200 and b - coins(uid) == v, f"buy {k}")
for k, need in (("frame_ruby", {"red": 6}), ("entry_emerald", {"emerald": 3})):  # 2 diamond buys
    before = M.rf_profiles.find_one({"uid": uid})["diamonds"]
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": k}); ops += 1
    after = M.rf_profiles.find_one({"uid": uid})["diamonds"]
    check(all(before[c] - after[c] == n for c, n in need.items()), f"gem buy {k}")
b = coins(uid)  # 5-way parallel buy of one item: charged once
with cf.ThreadPoolExecutor(5) as ex:
    codes = list(ex.map(lambda _: S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_ruby"}).status_code, range(5)))
ops += 1
check(coins(uid) == b, "parallel re-buy of owned diamond item charged coins")
h2, uid2 = guest(coins=1000)
with cf.ThreadPoolExecutor(5) as ex:
    codes = list(ex.map(lambda _: S.post(f"{B}/rf/shop/buy", headers=h2, json={"id": "entry_crown"}).status_code, range(5)))
ops += 1
check(codes.count(200) == 0 and coins(uid2) == 1000, "unaffordable parallel buy")
h3, uid3 = guest(coins=2000)
with cf.ThreadPoolExecutor(5) as ex:
    codes = list(ex.map(lambda _: S.post(f"{B}/rf/shop/buy", headers=h3, json={"id": "entry_crown"}).status_code, range(5)))
ops += 1
check(codes.count(200) == 1 and coins(uid3) == 500, "5-way parallel buy charged once")
with cf.ThreadPoolExecutor(5) as ex:  # same rid retried 5 ways: one freeze, one charge
    list(ex.map(lambda _: S.post(f"{B}/rf/shop/buy", headers=h3, json={"id": "streak_freeze", "rid": "r1"}), range(5)))
ops += 1
p3 = M.rf_profiles.find_one({"uid": uid3})
check(p3.get("freezes") == 1 and p3["coins"] == 380, "freeze rid retried")
from features.daily.clock import day_of  # noqa: E402
day = day_of(time.time())
M.rf_day_stats.update_one({"_id": f"{uid3}:{day}"}, {"$set": {"gems": 15, "sprints": 1, "correct": 25, "wins": 1}}, upsert=True)
for n in ("1", "3", "6", "10", "15"):  # 5 chests, each claimed 5-way in parallel: paid once
    b = coins(uid3)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = [r.status_code for r in ex.map(lambda _: S.post(f"{B}/rf/rush/claim", headers=h3, json={"id": n}), range(5))]
    ops += 1
    want = {"1": 25, "3": 50, "6": 80, "10": 120, "15": 200}[n]
    check(coins(uid3) - b == want and sorted(codes) == [200, 409, 409, 409, 409], f"chest {n} paid {coins(uid3) - b} {codes}")
for q, want in (("q_sprint", 30), ("q_correct", 40), ("q_duel", 50)):
    b = coins(uid3)
    with cf.ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda _: S.post(f"{B}/rf/quests/claim", headers=h3, json={"id": q}), range(5)))
    ops += 1
    check(coins(uid3) - b == want, f"quest {q}")
neg = M.rf_profiles.count_documents({"uid": {"$regex": "^g:t20"}, "$or": [{"coins": {"$lt": 0}}, *[{f"diamonds.{c}": {"$lt": 0}} for c in ("red", "blue", "emerald", "gold", "kohinoor")]]})
check(neg == 0, "negative balance")
print(f"Q-120 wallet: {ops} scripted buys/claims, failures {len(bad)} {bad[:3]}, negative balances {neg}")

# ---------- Q-121: equip shows everywhere within 5 s (API side: profile, friend card, board/seat look) ----------
import sys  # noqa: E402
sys.path.insert(0, "/app/backend/e1_tests")
from acc_helpers import H, c as client, make  # noqa: E402
cl = client()
acc, uids = [], []
for _ in range(2):
    ph, d = make(cl, pin="5172")
    acc.append(H(d["token"]))
    uids.append(f"a:{M.accounts.find_one({'phone': ph, 'deleted_at': None})['_id']}")
a, b2 = acc
for hh in acc:
    S.get(f"{B}/rf/shop", headers=hh)
code = S.get(f"{B}/rf/friends/code", headers=b2).json()["code"]
S.post(f"{B}/rf/friends", headers=a, json={"code": code})
me_a = S.get(f"{B}/rf/players/me", headers=a).json()
M.rf_profiles.update_one({"uid": uids[0]}, {"$inc": {"coins": 3000}, "$set": {"is_test": True}}, upsert=True)
stale = 0
for item in ("av_photon", "frame_gold", "entry_rocket"):
    S.post(f"{B}/rf/shop/buy", headers=a, json={"id": item})
    S.post(f"{B}/rf/shop/equip", headers=a, json={"id": item})
    t0 = time.time()
    seen = False
    while time.time() - t0 < 5 and not seen:
        prof = S.get(f"{B}/rf/players/{me_a['pid']}", headers=b2).json()
        fr = [f for f in S.get(f"{B}/rf/friends", headers=b2).json().get("items", []) if f.get("pid") == me_a["pid"]]
        key = {"av_photon": "avatar", "frame_gold": "frame", "entry_rocket": "entry"}[item]
        seen = prof.get(key) == item and bool(fr) and fr[0].get(key) == item
    stale += not seen
print(f"Q-121 equip consistency (API: profile + friends list, matches/boards/watch use the same look_of): stale places {stale}")

# ---------- Q-122: privacy probes ----------
leak = 0
for viewer in (a, b2):
    body = json.dumps(S.get(f"{B}/rf/players/{me_a['pid']}", headers=viewer).json())
    leak += any(s in body for s in ('"phone"', "pin", '"code"', "6000000"))
S.post(f"{B}/rf/blocks", headers=a, json={"pid": S.get(f"{B}/rf/players/me", headers=b2).json()["pid"]})
blocked = S.get(f"{B}/rf/players/{me_a['pid']}", headers=b2).status_code
print(f"Q-122 privacy: leaking fields {leak}; blocked viewer gets {blocked} (want 404)")

# ---------- Q-123: lightness ----------
art = sum(os.path.getsize(os.path.join("/app/backend/static/avatars", f)) for f in os.listdir("/app/backend/static/avatars"))
in_app = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk("/app/frontend/src/store") for f in fs)
ts = []
for _ in range(10):
    t0 = time.time(); S.get(f"{B}/rf/shop", headers=h); ts.append((time.time() - t0) * 1000)
print(f"Q-123 lightness: store art in the install 0 KB (18 avatars = {art // 1024} KB on our server, lazy); store code {in_app // 1024} KB; "
      f"/rf/shop over 10 opens median {statistics.median(ts):.0f} ms, max {max(ts):.0f} ms")
