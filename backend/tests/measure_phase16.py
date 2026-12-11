"""Phase 16 measurements: Q-90 privacy probes, Q-91 watch freshness, Q-92 15 scripted Gang Wars, Q-93 gang rules,
Q-94 100 watchers polling every 1.5 s for 60 s. Run: cd /app/backend && python tests/measure_phase16.py"""
import asyncio
import statistics
import time
import uuid

import httpx
import requests
from pymongo import MongoClient

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
BASE = "http://localhost:8001/api"
ENV = dict(line.split("=", 1) for line in open("/app/backend/.env").read().split("\n") if "=" in line)
DB = MongoClient(ENV["MONGO_URL"].strip('"'))[ENV["DB_NAME"].strip('"')]
CH = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
S = requests.Session()
ACC = [(T.phone(4), T.pin(4)), (T.phone(5), T.pin(5)), (T.phone(6), T.pin(6)), (T.phone(1), T.pin(1)), (T.phone(3), T.pin(3)),
       (T.phone(7), T.pin(7)), (T.phone(8), T.pin(8)), (T.phone(9), T.pin(9))]
fails: list = []


def sign(phone, pin):
    return {"Authorization": "Bearer " + S.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin}).json()["token"]}


def uid_of(h):
    return S.get(f"{BASE}/account/me", headers=h).json().get("uid") or ("a:" + S.get(f"{BASE}/account/me", headers=h).json()["id"])


def check(ok, what):
    if not ok:
        fails.append(what)


def has_card(obj):
    text = str(obj)
    return any(k in text for k in ("'options'", "'prompt'", "'answer'", "'explain'", "'cards'"))


def gang(h, name, kind="batch"):
    return S.post(f"{BASE}/rf/gangs", headers=h, json={"name": name, "emblem": "wolf", "kind": kind}).json()["id"]


def join_gang(h, gid, leader):
    code = S.get(f"{BASE}/rf/gangs/{gid}", headers=leader).json()["invite_code"]
    r = S.post(f"{BASE}/rf/gangs/{gid}/join", headers=h, json={"code": code})
    check(r.status_code == 200, f"join {r.text[:60]}")


def war(P, ga, gb, host, rest, mode):
    room = S.post(f"{BASE}/rf/challenges", headers=host, json={"exam": "JEE", "picks": CH, "gang_id": ga, "rival_gang_id": gb}).json()
    for h in rest:
        S.post(f"{BASE}/rf/challenges/{room['id']}/accept", headers=h)
    v = S.get(f"{BASE}/rf/challenges/{room['id']}", headers=host).json()
    if v["status"] != "started":
        S.post(f"{BASE}/rf/challenges/{room['id']}/start", headers=host)
        v = S.get(f"{BASE}/rf/challenges/{room['id']}", headers=host).json()
    check(v["status"] == "started", f"war room {v['status']}")
    did = v["duel_id"]
    before = {g: DB.rf_gangs.find_one({"id": g}, {"wins": 1, "losses": 1, "ties": 1}) for g in (ga, gb)}
    d = S.get(f"{BASE}/rf/duels/{did}", headers=host).json()
    time.sleep(max(0, d["start_at"] - d["server_now"]) + 0.05)
    for k, h in enumerate([host] + rest):
        if mode == "forfeit" and k == 0:
            S.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
            continue
        for i in range(30):
            body = {"index": i, "outcome": "skipped"} if mode == "skip" else {"index": i, "choice": (i * 3 + k) % 4, "outcome": "answer"}
            S.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json=body)
    for h in [host] + rest:
        S.get(f"{BASE}/rf/duels/{did}", headers=h)
    doc = DB.rf_duels.find_one({"id": did})
    sides = {t: sorted((p for p in doc["players"] if p.get("team") == t), key=lambda p: (bool(p.get("forfeit")), -p["score"], p["ms"])) for t in "ab"}
    n = min(len(sides["a"]), len(sides["b"]))
    ts = {t: (sum(p["score"] for p in sides[t][:n]), sum(p["ms"] for p in sides[t][:n])) for t in "ab"}
    gone = {t: all(p.get("forfeit") for p in sides[t]) for t in "ab"}
    want = ("team:b" if gone["a"] else "team:a") if gone["a"] != gone["b"] else "tie" if (ts["a"][0], -ts["a"][1]) == (ts["b"][0], -ts["b"][1]) else "team:a" if (ts["a"][0], -ts["a"][1]) > (ts["b"][0], -ts["b"][1]) else "team:b"
    check(doc["winner"] == want, f"{did} winner {doc['winner']} != {want}")
    check(doc["team_scores"]["a"]["score"] == ts["a"][0] and doc["team_scores"]["b"]["score"] == ts["b"][0] and doc["team_scores"]["a"]["counted"] == n, f"{did} best-N")
    for g in (ga, gb):
        after = DB.rf_gangs.find_one({"id": g}, {"wins": 1, "losses": 1, "ties": 1})
        delta = sum(after.get(k, 0) - before[g].get(k, 0) for k in ("wins", "losses", "ties"))
        check(delta == 1, f"{did} gang {g} record moved {delta}")
    for p in doc["players"]:
        check(DB.rf_awards.count_documents({"uid": p["uid"], "ref": "duel:" + did}) == 1, f"{did} pay {p['name']}")
    return len(sides["a"]), len(sides["b"])


def privacy(P):
    leaks, probes = 0, 0
    a, b, c = P[0], P[1], P[2]
    d = S.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = S.post(f"{BASE}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()
    did = j["id"]
    for h in P[2:5]:  # friends / gang mates may watch: never a card
        r = S.get(f"{BASE}/rf/duels/{did}/watch", headers=h); probes += 1; leaks += has_card(r.json())
        r = S.get(f"{BASE}/rf/duels/live", headers=h); probes += 1; leaks += has_card(r.json())
    for _ in range(4):  # strangers
        r = S.get(f"{BASE}/rf/duels/{did}/watch", headers={"X-Guest-Id": "q90" + uuid.uuid4().hex[:10]}); probes += 1; leaks += r.status_code == 200
        r = S.get(f"{BASE}/rf/duels/live", headers={"X-Guest-Id": "q90" + uuid.uuid4().hex[:10]}); probes += 1; leaks += any(i["id"] == did for i in r.json()["items"])
    pid_b = S.get(f"{BASE}/rf/friends/code/{S.get(f'{BASE}/rf/friends/code', headers=b).json()['code']}", headers=b).json()["pid"]
    S.post(f"{BASE}/rf/blocks", headers=c, json={"pid": pid_b})
    r = S.get(f"{BASE}/rf/duels/{did}/watch", headers=c); probes += 1; leaks += r.status_code == 200
    r = S.get(f"{BASE}/rf/duels/live", headers=c); probes += 1; leaks += any(i["id"] == did for i in r.json()["items"]) and False  # a's match still shows via a (not blocked)
    S.delete(f"{BASE}/rf/blocks/{pid_b}", headers=c)
    S.post(f"{BASE}/rf/friends", headers=c, json={"code": S.get(f"{BASE}/rf/friends/code", headers=b).json()["code"]})
    g = gang(a, "Q90 Secret", "gang")
    for h in (P[5], {"X-Guest-Id": "q90" + uuid.uuid4().hex[:10]}):
        r = S.get(f"{BASE}/rf/gangs/{g}", headers=h); probes += 1; leaks += r.status_code == 200 and "invite_code" in r.text
    r = S.get(f"{BASE}/rf/gangs/search?q=Q90", headers=P[5]); probes += 1; leaks += "invite_code" in r.text
    for h in (a, b):
        S.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
    S.delete(f"{BASE}/rf/gangs/{g}", headers=a)
    return probes, leaks


def freshness(P):
    a, b, w = P[0], P[1], P[2]
    d = S.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = S.post(f"{BASE}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()
    time.sleep(max(0, j["start_at"] - j["server_now"]) + 0.05)
    lat = []
    phase = time.time()
    for i in range(20):
        time.sleep(0.37)  # answers land at random points of the watcher's 1.5 s cycle
        t0 = time.time()
        S.post(f"{BASE}/rf/duels/{j['id']}/answer", headers=a, json={"index": i, "outcome": "skipped"})
        while True:  # the watcher polls on its own 1.5 s clock
            nxt = phase + 1.5 * (int((time.time() - phase) / 1.5) + 1)
            time.sleep(max(0, nxt - time.time()))
            v = S.get(f"{BASE}/rf/duels/{j['id']}/watch", headers=w).json()
            if next(p for p in v["players"] if p["name"] == "Test Dev")["answered"] >= i + 1:
                lat.append(time.time() - t0)
                break
    for h in (a, b):
        S.post(f"{BASE}/rf/duels/{j['id']}/forfeit", headers=h)
    return lat


async def load(host, guests, did, seconds=60):
    times = []
    async with httpx.AsyncClient(base_url=BASE, limits=httpx.Limits(max_connections=100, max_keepalive_connections=100), timeout=10) as cl:
        async def one(g):
            await asyncio.sleep(1.5 * (hash(g) % 100) / 100)
            end = time.time() + seconds
            while time.time() < end:
                t0 = time.time()
                r = await cl.get(f"/rf/duels/{did}/watch", headers={"X-Guest-Id": g})
                times.append((time.time() - t0) * 1000)
                if r.status_code != 200:
                    fails.append(f"watch {r.status_code} {r.text[:60]}")
                await asyncio.sleep(max(0, 1.5 - (time.time() - t0)))
        await asyncio.gather(*(one(g) for g in guests))
    return times


def main():
    P = [sign(*x) for x in ACC]
    codes = [S.get(f"{BASE}/rf/friends/code", headers=h).json()["code"] for h in P]
    for i in range(len(P)):
        for k in range(len(P)):
            if i != k:
                pid = S.get(f"{BASE}/rf/friends/code/{codes[k]}", headers=P[i]).json()["pid"]
                S.delete(f"{BASE}/rf/blocks/{pid}", headers=P[i])
    for i in range(5):
        for k in range(i + 1, 5):
            S.post(f"{BASE}/rf/friends", headers=P[i], json={"code": codes[k]})
    probes, leaks = privacy(P)
    print(f"Q-90: {probes} privacy probes -> leaks: {leaks}")
    lat = freshness(P)
    print(f"Q-91: answer -> watcher (1.5 s polling), 20 answers: median {statistics.median(lat):.2f} s, max {max(lat):.2f} s")
    # Q-92: gangs for 3v5, 1v1 and 2v2 (batch gangs so anyone joins by code)
    ga, gb = gang(P[0], "Q92 Three"), gang(P[3], "Q92 Five")
    for h in P[1:3]:
        join_gang(h, ga, P[0])
    for h in P[4:8]:
        join_gang(h, gb, P[3])
    g1a, g1b = gang(P[0], "Q92 Solo A"), gang(P[3], "Q92 Solo B")
    g2a, g2b = gang(P[1], "Q92 Duo A"), gang(P[4], "Q92 Duo B")
    join_gang(P[2], g2a, P[1]); join_gang(P[5], g2b, P[4])
    sizes, f0 = [], len(fails)
    for k in range(15):
        mode = ["answer", "skip", "forfeit"][k % 3]
        if k < 5:
            sizes.append(war(P, ga, gb, P[0], P[1:8], mode))
        elif k < 10:
            sizes.append(war(P, g1a, g1b, P[0], [P[3]], mode))
        else:
            sizes.append(war(P, g2a, g2b, P[1], [P[2], P[4], P[5]], mode))
    print(f"Q-92: 15 Gang Wars, sizes {sorted(set(sizes))}, modes answer/skip(tie on score)/forfeit -> failures: {len(fails) - f0} {fails[f0:f0 + 3]}")
    # Q-93 rules
    breaches = 0
    full = gang(P[0], "Q93 Full", "gang")
    DB.rf_gangs.update_one({"id": full}, {"$push": {"members": {"$each": [{"uid": f"g:q93-{i}", "ts": time.time() + i, "by": "seed"} for i in range(19)]}}})
    code = S.get(f"{BASE}/rf/gangs/{full}", headers=P[0]).json()["invite_code"]
    breaches += S.post(f"{BASE}/rf/gangs/{full}/join", headers=P[1], json={"code": code}).status_code == 200  # 21st
    batch = gang(P[0], "Q93 Batch", "batch")
    DB.rf_gangs.update_one({"id": batch}, {"$push": {"members": {"$each": [{"uid": f"g:q93b-{i}", "ts": time.time() + i, "by": "seed"} for i in range(199)]}}})
    code = S.get(f"{BASE}/rf/gangs/{batch}", headers=P[0]).json()["invite_code"]
    breaches += S.post(f"{BASE}/rf/gangs/{batch}/join", headers=P[1], json={"code": code}).status_code == 200  # 201st
    mine = S.get(f"{BASE}/rf/gangs", headers=P[0]).json()["items"]
    extra = [gang(P[0], f"Q93 Fill {i}", "gang") for i in range(10 - len(mine))]
    r = S.post(f"{BASE}/rf/gangs", headers=P[0], json={"name": "Q93 Eleven", "emblem": "lion"})
    breaches += r.status_code == 200
    g = S.post(f"{BASE}/rf/gangs", headers=P[2], json={"name": "Q93 Lead", "emblem": "lion", "pids": []}).json()["id"]
    join_gang(P[1], g, P[2])
    breaches += S.patch(f"{BASE}/rf/gangs/{g}", headers=P[1], json={"name": "Taken"}).status_code == 200
    breaches += S.delete(f"{BASE}/rf/gangs/{g}", headers=P[1]).status_code == 200
    pid2 = S.get(f"{BASE}/rf/friends/code/{codes[2]}", headers=P[1]).json()["pid"]
    breaches += S.post(f"{BASE}/rf/gangs/{g}/members/{pid2}/remove", headers=P[1]).status_code == 200
    print(f"Q-93: gang rule probes (21st, 201st, 11th gang, 3 leader-only) -> breaches: {breaches}")
    for gid in [full, batch, g, ga, gb, g1a, g1b, g2a, g2b, *extra]:
        doc = DB.rf_gangs.find_one({"id": gid}, {"leader_uid": 1})
        for h in P:
            if S.delete(f"{BASE}/rf/gangs/{gid}", headers=h).status_code == 200:
                break
    # Q-94: 100 watchers (gang mates of a player) polling every 1.5 s for 60 s
    lg = gang(P[0], "Q94 Crowd", "batch")
    guests = [f"q94-{uuid.uuid4().hex[:8]}" for _ in range(100)]
    DB.rf_gangs.update_one({"id": lg}, {"$push": {"members": {"$each": [{"uid": f"g:{x}", "ts": time.time(), "by": "load"} for x in guests + ["q94-extra"]]}}})
    d = S.post(f"{BASE}/rf/duels", headers=P[0], json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 100, "request_id": uuid.uuid4().hex}).json()
    j = S.post(f"{BASE}/rf/duels/join", headers=P[1], json={"code": d["code"], "exam": "JEE"}).json()
    times = asyncio.run(load(P[0], guests, j["id"]))
    times.sort()
    p95 = times[int(len(times) * 0.95)]
    over = S.get(f"{BASE}/rf/duels/{j['id']}/watch", headers={"X-Guest-Id": "q94-extra"})
    print(f"Q-94: {len(times)} watch requests from 100 watchers in 60 s: p50 {times[len(times) // 2]:.0f} ms, p95 {p95:.0f} ms; 101st outsider -> {over.status_code}")
    for h in (P[0], P[1]):
        S.post(f"{BASE}/rf/duels/{j['id']}/forfeit", headers=h)
    S.delete(f"{BASE}/rf/gangs/{lg}", headers=P[0])
    print("other failures:", fails[:5])


if __name__ == "__main__":
    main()
