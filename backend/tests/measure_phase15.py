"""Phase 15 measurements: Q-80 (fairness, 30 scripted matches), Q-81 (live sync latency over the public WebSocket),
Q-82 (socket killed 5x mid-match), Q-84 (privacy probes). Run: cd /app/backend && python tests/measure_phase15.py"""
import asyncio
import json
import statistics
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

import requests
import websockets
from pymongo import MongoClient

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
BASE = "http://localhost:8001/api"
PUBLIC = open("/app/frontend/.env").read().split("EXPO_PUBLIC_BACKEND_URL=")[1].split()[0]
ENV = dict(line.split("=", 1) for line in open("/app/backend/.env").read().split("\n") if "=" in line)
DB = MongoClient(ENV["MONGO_URL"].strip('"'))[ENV["DB_NAME"].strip('"')]
CH = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
ACC = [(T.phone(4), T.pin(4)), (T.phone(5), T.pin(5)), (T.phone(6), T.pin(6)), (T.phone(1), T.pin(1)), (T.phone(3), T.pin(3))]
fails: list = []
S = requests.Session()
S.mount("http://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=32))


def sign(phone, pin):
    return {"Authorization": "Bearer " + S.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin}).json()["token"]}


def code_of(h):
    return S.get(f"{BASE}/rf/friends/code", headers=h).json()["code"]


def pid_of(h):
    return S.get(f"{BASE}/rf/friends/code/{code_of(h)}", headers=h).json()["pid"]


def check(ok, what):
    if not ok:
        fails.append(what)


def expected(doc):
    """Independent winner rule (REQ-300/301)."""
    ps = doc["players"]
    order = sorted(ps, key=lambda p: (bool(p.get("forfeit")), -p["score"], p["ms"]))
    if len(ps) > 2:
        a, b = order[:2]
        if a.get("forfeit"):
            return "tie"
        return "tie" if not b.get("forfeit") and (a["score"], a["ms"]) == (b["score"], b["ms"]) else a["uid"]
    a, b = ps
    if any(p.get("bot") for p in ps):
        h, bot = (b, a) if a.get("bot") else (a, b)
        return bot["uid"] if h.get("forfeit") else "tie" if h["score"] == bot["score"] else h["uid"] if h["score"] > bot["score"] else bot["uid"]
    if a.get("forfeit") != b.get("forfeit"):
        return b["uid"] if a.get("forfeit") else a["uid"]
    if a["score"] != b["score"]:
        return a["uid"] if a["score"] > b["score"] else b["uid"]
    if a["ms"] != b["ms"]:
        return a["uid"] if a["ms"] < b["ms"] else b["uid"]
    return "tie"


def verify(did):
    doc = DB.rf_duels.find_one({"id": did})
    check(doc["status"] == "finished", f"{did} not finished")
    check(doc["winner"] == expected(doc), f"{did} wrong winner")
    for p in doc["players"]:
        if not p.get("bot"):
            n = DB.rf_awards.count_documents({"uid": p["uid"], "ref": "duel:" + did})
            check(n == 1, f"{did} paid {n}x")


def play(h, did, n, mode, gap=0.0):
    for i in range(n):
        if mode == "skip":
            body = {"index": i, "outcome": "skipped"}
        else:
            body = {"index": i, "choice": (i * 7 + mode) % 4, "outcome": "answer"}
        r = S.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json=body)
        check(r.status_code == 200, f"answer {r.status_code} {r.text[:80]}")
        if gap:
            time.sleep(gap)


def code_duel(a, b):
    d = S.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = S.post(f"{BASE}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()
    time.sleep(max(0, j["start_at"] - j["server_now"]) + 0.05)
    return d["id"]


def scenario(k, P):
    a, b = P[k % 2], P[1 - k % 2]
    did = code_duel(a, b)
    kind = k % 5
    tampers = 0
    if kind == 0:  # both answer, different picks
        play(a, did, 30, 1); play(b, did, 30, 2)
    elif kind == 1:  # tie on score (all skipped), b slower: tie-break by time
        play(a, did, 30, "skip"); time.sleep(0.3); play(b, did, 30, "skip")
    elif kind == 2:  # a forfeits after 3 answers
        play(a, did, 3, 1); S.post(f"{BASE}/rf/duels/{did}/forfeit", headers=a); play(b, did, 30, 3)
    elif kind == 3:  # tampering: out of order, duplicate, bad choice, other player's index, late
        r = S.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": 5, "choice": 0, "outcome": "answer"}); tampers += r.status_code == 200
        play(a, did, 1, 0)
        before = S.get(f"{BASE}/rf/duels/{did}", headers=a).json()
        r = S.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": 0, "choice": 3, "outcome": "answer"})
        after = S.get(f"{BASE}/rf/duels/{did}", headers=a).json()
        tampers += [p["score"] for p in before["players"]] != [p["score"] for p in after["players"]]
        r = S.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": 1, "choice": 9, "outcome": "answer"}); tampers += r.status_code == 200
        play(a, did, 0, 0)
        for i in range(1, 30):
            S.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": i, "outcome": "skipped"})
        play(b, did, 30, "skip")
        r = S.post(f"{BASE}/rf/duels/{did}/answer", headers=b, json={"index": 29, "choice": 0, "outcome": "answer"})
        tampers += r.status_code == 200 and r.json().get("outcome") != "skipped"
        stranger = {"X-Guest-Id": "m15" + uuid.uuid4().hex[:10]}
        tampers += S.post(f"{BASE}/rf/duels/{did}/answer", headers=stranger, json={"index": 0, "choice": 0, "outcome": "answer"}).status_code == 200
    else:  # parallel resends of the last answer and of the result
        play(a, did, 29, 0); play(b, did, 30, 1)
        with ThreadPoolExecutor(5) as ex:
            list(ex.map(lambda _: S.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": 29, "choice": 0, "outcome": "answer"}), range(5)))
        with ThreadPoolExecutor(5) as ex:
            list(ex.map(lambda _: S.get(f"{BASE}/rf/duels/{did}", headers=a), range(5)))
    for h in (a, b):
        S.get(f"{BASE}/rf/duels/{did}", headers=h)
    check(tampers == 0, f"{did} accepted {tampers} tampered answers")
    verify(did)


def room5(P):
    host, rest = P[0], P[1:5]
    room = S.post(f"{BASE}/rf/challenges", headers=host, json={"exam": "JEE", "pids": [pid_of(h) for h in rest], "picks": CH}).json()
    for h in rest:
        S.post(f"{BASE}/rf/challenges/{room['id']}/accept", headers=h)
    v = S.get(f"{BASE}/rf/challenges/{room['id']}", headers=host).json()
    check(v["status"] == "started", f"room not started {v['status']}")
    did = v["duel_id"]
    d = S.get(f"{BASE}/rf/duels/{did}", headers=host).json()
    check(len(d["players"]) == 5, "room seats")
    time.sleep(max(0, d["start_at"] - d["server_now"]) + 0.05)
    with ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda kh: play(kh[1], did, 30, kh[0] if kh[0] else "skip"), enumerate(P[:5])))
    S.get(f"{BASE}/rf/duels/{did}", headers=host)
    verify(did)


async def live_latency(a, b, n=20):
    """Q-81: b answers; a's socket shows b's new score. Q-82: a's socket is killed 5x mid-match; the match still pays."""
    did = await asyncio.to_thread(code_duel, a, b)
    url = PUBLIC.replace("https", "wss") + f"/api/rf/duels/{did}/ws"
    lat = []
    ws = await websockets.connect(url)
    await ws.send(json.dumps({"token": a["Authorization"][7:]}))
    await asyncio.wait_for(ws.recv(), 10)
    kills = 0
    for i in range(n):
        t0 = time.time()
        await asyncio.to_thread(S.post, f"{BASE}/rf/duels/{did}/answer", headers=b, json={"index": i, "outcome": "skipped"})
        while True:
            v = json.loads(await asyncio.wait_for(ws.recv(), 10))
            them = next(p for p in v["players"] if not p["you"])
            if them["answered"] >= i + 1:
                lat.append((time.time() - t0) * 1000)
                break
        if i in (3, 7, 11, 15, 18):  # kill the socket and reconnect
            await ws.close()
            kills += 1
            ws = await websockets.connect(url)
            await ws.send(json.dumps({"token": a["Authorization"][7:]}))
            await asyncio.wait_for(ws.recv(), 10)
    await ws.close()
    await asyncio.to_thread(play, b, did, 0, 0)
    for i in range(n, 30):
        await asyncio.to_thread(S.post, f"{BASE}/rf/duels/{did}/answer", headers=b, json={"index": i, "outcome": "skipped"})
    await asyncio.to_thread(play, a, did, 30, "skip")
    await asyncio.to_thread(S.get, f"{BASE}/rf/duels/{did}", headers=a)
    verify(did)
    return lat, kills


def privacy(P):
    a, b, c = P[0], P[1], P[2]
    leaks = 0
    S.delete(f"{BASE}/rf/friends/{pid_of(c)}", headers=a)
    d = S.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    leaks += S.post(f"{BASE}/rf/duels/join", headers=c, json={"code": d["code"], "exam": "JEE"}).status_code == 200
    leaks += S.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pid_of(c)], "picks": CH}).status_code == 200
    room = S.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pid_of(b)], "picks": CH}).json()
    leaks += S.post(f"{BASE}/rf/challenges/{room['id']}/accept", headers=c).status_code == 200
    leaks += S.get(f"{BASE}/rf/challenges/{room['id']}", headers=c).status_code == 200
    S.post(f"{BASE}/rf/challenges/{room['id']}/cancel", headers=a)
    q = S.post(f"{BASE}/rf/duels", headers=b, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = S.post(f"{BASE}/rf/duels/join", headers=a, json={"code": q["code"], "exam": "JEE"}).json()
    leaks += any(k in card for card in j["cards"] for k in ("answer", "explain", "formula"))
    leaks += S.get(f"{BASE}/rf/duels/{j['id']}", headers=c).status_code == 200
    for h in (a, b):
        S.post(f"{BASE}/rf/duels/{j['id']}/forfeit", headers=h)
    S.post(f"{BASE}/rf/friends/{pid_of(b)}/remove", headers=c)
    leaks += S.post(f"{BASE}/rf/challenges", headers=c, json={"exam": "JEE", "rematch_of": j["id"]}).status_code == 200  # c never played it
    return leaks


def main():
    P = [sign(*x) for x in ACC]
    for i in range(5):
        S.delete(f"{BASE}/rf/blocks/{pid_of(P[i])}", headers=P[0])
        for k in range(5):
            if i != k:
                S.delete(f"{BASE}/rf/blocks/{pid_of(P[k])}", headers=P[i])
    for i in range(5):
        for k in range(i + 1, 5):
            S.post(f"{BASE}/rf/friends", headers=P[i], json={"code": code_of(P[k])})
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda k: scenario(k, P[:2]), range(25)))
    for _ in range(5):
        room5(P)
    print(f"Q-80: 30 matches (25 x 1v1 incl. ties/forfeits/tampering/resends, 5 x 5-player rooms) in {time.time() - t0:.0f} s -> failures: {len(fails)} {fails[:5]}")
    lat, kills = asyncio.run(live_latency(P[0], P[1]))
    print(f"Q-81: live sync over public wss, 20 answers: median {statistics.median(lat):.0f} ms, max {max(lat):.0f} ms")
    print(f"Q-82: socket killed {kills}x mid-match -> failures after: {len(fails)}")
    print(f"Q-84: privacy leaks: {privacy(P)}")


if __name__ == "__main__":
    main()
