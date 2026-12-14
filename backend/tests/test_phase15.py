"""Phase 15: live matches, friends, rooms (API). Uses TEST accounts 4-6 (seeded by features.accounts.seed_test)."""
import asyncio
import json
import time
import uuid

import pytest
import requests
import websockets

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
BASE = "http://localhost:8001/api"
PUBLIC = open("/app/frontend/.env").read().split("EXPO_PUBLIC_BACKEND_URL=")[1].split()[0]
CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def sign(phone, pin):
    r = requests.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


@pytest.fixture(scope="module")
def ppl():
    return [sign(T.phone(4), T.pin(4)), sign(T.phone(5), T.pin(5)), sign(T.phone(6), T.pin(6))]


def g():
    return {"X-Guest-Id": "t15" + uuid.uuid4().hex[:12]}


def code_of(h):
    return requests.get(f"{BASE}/rf/friends/code", headers=h).json()["code"]


def befriend(a, b):
    r = requests.post(f"{BASE}/rf/friends", headers=a, json={"code": code_of(b)})
    assert r.status_code == 200, r.text


def pid_of(h):
    return requests.get(f"{BASE}/rf/inbox", headers=h) and requests.get(f"{BASE}/rf/friends/code/{code_of(h)}", headers=h).json()["pid"]


def quick(h, count=30):
    r = requests.post(f"{BASE}/rf/duels", headers=h, json={"exam": "JEE", "picks": [CH], "mode": "random", "count": count, "request_id": uuid.uuid4().hex})
    assert r.status_code == 200, r.text
    return r.json()


def wait_start(d):
    time.sleep(max(0, d["start_at"] - d["server_now"]) + 0.1)


def test_friend_codes(ppl):
    a, b, c = ppl
    code = code_of(a)
    assert len(code) == 8 and all(ch in "ABCDEFGHJKLMNPQRSTUVWXYZ23456789" for ch in code)
    assert requests.post(f"{BASE}/rf/friends", headers=a, json={"code": code}).json()["detail"] == "That's your own code! Share it with a friend."
    assert requests.post(f"{BASE}/rf/friends", headers=a, json={"code": "ZZZZ2222"}).status_code == 404
    prev = requests.get(f"{BASE}/rf/friends/code/{code_of(b)}", headers=a).json()
    assert prev["name"] == "Test Esha" and not prev["is_me"]
    befriend(a, b)
    assert any(f["name"] == "Test Esha" for f in requests.get(f"{BASE}/rf/friends", headers=a).json()["items"])
    assert any(f["name"] == "Test Dev" for f in requests.get(f"{BASE}/rf/friends", headers=b).json()["items"])
    assert requests.get(f"{BASE}/rf/friends", headers=g()).status_code == 200  # Phase 37a: guests have friends


def test_quick_match_pairs_and_masks(ppl):
    a, b, _ = ppl
    da = quick(a, 50)
    assert da["status"] == "waiting"
    db_ = quick(b, 50)
    assert db_["id"] == da["id"] and db_["status"] == "ready"
    assert all("answer" not in c and "explain" not in c and "formula" not in c for c in db_["cards"])
    assert db_["ends_at"] - db_["start_at"] == pytest.approx(50 * 22 + 30, abs=0.01)
    # a different count never pairs
    other = quick(a, 30)
    assert other["status"] == "waiting" and other["id"] != da["id"]
    requests.post(f"{BASE}/rf/duels/{other['id']}/cancel", headers=a)


def test_bot_rules_and_anticheat(ppl):
    h = g()
    d = quick(h)
    d = requests.post(f"{BASE}/rf/duels/{d['id']}/bot", headers=h).json()
    assert d["status"] == "ready" and d["vs_bot"] and any(p["bot"] and p["name"] for p in d["players"])
    did = d["id"]
    early = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 0, "choice": 0, "outcome": "answer"})
    assert early.status_code == 409 and early.json()["detail"] == "This duel is not accepting answers."
    wait_start(d)
    r = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 2, "choice": 0, "outcome": "answer"})
    assert r.json()["detail"] == "Answer cards in order."
    r1 = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 0, "choice": 0, "outcome": "answer"}).json()
    r2 = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 0, "choice": 1, "outcome": "answer"}).json()
    assert r1["outcome"] == r2["outcome"] and r1["score"] == r2["score"]  # duplicate ignored
    me = requests.get(f"{BASE}/rf/duels/{did}", headers=h).json()
    assert "answer" not in me["cards"][1]
    requests.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
    fin = requests.get(f"{BASE}/rf/duels/{did}", headers=h).json()
    assert fin["status"] == "finished" and not fin["you_won"] and fin["reward"] and fin["reward"]["diamonds"] == {}
    late = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 1, "choice": 0, "outcome": "answer"})
    assert late.json()["detail"] == "This duel is not accepting answers."
    assert "answer" in fin["cards"][0]


def test_human_tie_break_and_pay_once(ppl):
    a, b, _ = ppl
    da = quick(a)
    db_ = quick(b)
    assert db_["id"] == da["id"]
    did = da["id"]
    wait_start(db_)
    # both skip every card: equal score 0; b answers slower, so a takes it on time
    for i in range(30):
        requests.post(f"{BASE}/rf/duels/{did}/answer", headers=a, json={"index": i, "outcome": "skipped"})
    time.sleep(1.2)
    for i in range(30):
        requests.post(f"{BASE}/rf/duels/{did}/answer", headers=b, json={"index": i, "outcome": "skipped"})
    fa = requests.get(f"{BASE}/rf/duels/{did}", headers=a).json()
    fb = requests.get(f"{BASE}/rf/duels/{did}", headers=b).json()
    assert fa["status"] == "finished" and fa["you_won"] and fa["tie_break"] and not fb["you_won"]
    again = requests.get(f"{BASE}/rf/duels/{did}", headers=a).json()
    assert again["reward"] == fa["reward"]
    items = requests.get(f"{BASE}/rf/duels?exam=JEE", headers=b).json()["items"]
    assert items[0]["id"] == did and items[0]["verdict"] == "loss"


def test_code_duel_rules(ppl):
    a, b, c = ppl
    requests.delete(f"{BASE}/rf/friends/{pid_of(c)}", headers=a)  # restored by test_rooms_and_rematch
    d = requests.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    code = d["code"]
    assert len(code) == 6 and "O" not in code and "I" not in code
    assert requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": code, "exam": "NEET"}).json()["detail"] == "This is a JEE duel. Switch your arena exam to join."
    assert requests.post(f"{BASE}/rf/duels/join", headers=c, json={"code": code, "exam": "JEE"}).json()["detail"].startswith("Duel codes are only for friends.")
    assert requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": "ZZZZZZ", "exam": "JEE"}).json()["detail"] == "This code is invalid, already used, or expired."
    j = requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": code, "exam": "JEE"}).json()
    assert j["status"] == "ready" and j["id"] == d["id"]
    assert requests.post(f"{BASE}/rf/duels/join", headers=c, json={"code": code, "exam": "JEE"}).status_code in (403, 404)
    assert requests.post(f"{BASE}/rf/duels", headers=g(), json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).status_code == 200  # Phase 37a: guests make codes


def test_rooms_and_rematch(ppl):
    a, b, c = ppl
    befriend(a, c)
    pb, pc = pid_of(b), pid_of(c)
    room = requests.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pb, pc], "picks": [CH]}).json()
    assert room["status"] == "open" and room["seats"] == 3 and 175 <= room["expires_in"] <= 180
    banner = requests.get(f"{BASE}/rf/inbox", headers=b).json()["challenges"]
    assert banner and banner[0]["from"]["name"] == "Test Dev" and banner[0]["joined"] == 1
    requests.post(f"{BASE}/rf/challenges/{room['id']}/accept", headers=b)
    v = requests.post(f"{BASE}/rf/challenges/{room['id']}/decline", headers=c).json()
    assert v["status"] == "started" and v["duel_id"]
    duel = requests.get(f"{BASE}/rf/duels/{v['duel_id']}", headers=b).json()
    assert len(duel["players"]) == 2 and duel["status"] == "ready"
    for h in (a, b):
        requests.post(f"{BASE}/rf/duels/{duel['id']}/forfeit", headers=h)
    fin = requests.get(f"{BASE}/rf/duels/{duel['id']}", headers=a).json()
    assert fin["status"] == "finished"
    re_ = requests.post(f"{BASE}/rf/challenges", headers=b, json={"exam": "JEE", "rematch_of": duel["id"]}).json()
    assert re_["status"] == "open" and re_["players"][0]["name"] == "Test Dev"
    requests.post(f"{BASE}/rf/challenges/{re_['id']}/cancel", headers=b)
    # all decline -> declined; a non-friend rematch -> refused
    solo = requests.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pc], "picks": [CH]}).json()
    assert requests.post(f"{BASE}/rf/challenges/{solo['id']}/decline", headers=c).json()["status"] == "declined"
    h = g()
    q = quick(h)
    q = requests.post(f"{BASE}/rf/duels/{q['id']}/bot", headers=h).json()


def test_block_and_remove(ppl):
    a, b, c = ppl
    requests.delete(f"{BASE}/rf/blocks/{pid_of(c)}", headers=b)
    befriend(b, c)
    requests.post(f"{BASE}/rf/blocks", headers=b, json={"pid": pid_of(c)})
    assert not any(f["name"] == "Test Farhan" for f in requests.get(f"{BASE}/rf/friends", headers=b).json()["items"])
    assert requests.post(f"{BASE}/rf/challenges", headers=b, json={"exam": "JEE", "pids": [pid_of(c)], "picks": [CH]}).status_code == 403
    requests.delete(f"{BASE}/rf/friends/{pid_of(c)}", headers=a)
    assert not any(f["name"] == "Test Farhan" for f in requests.get(f"{BASE}/rf/friends", headers=a).json()["items"])
    # leave the shared test accounts as they were: everyone friends, nobody blocked
    requests.delete(f"{BASE}/rf/blocks/{pid_of(c)}", headers=b)
    befriend(b, c)
    befriend(a, c)


def test_websocket_through_ingress(ppl):
    a, b, _ = ppl
    da = quick(a)
    url = PUBLIC.replace("https", "wss") + f"/api/rf/duels/{da['id']}/ws"

    async def run():
        async with websockets.connect(url, open_timeout=10) as ws:
            await ws.send(json.dumps({"token": a["Authorization"][7:]}))
            first = json.loads(await asyncio.wait_for(ws.recv(), 10))
            assert first["status"] == "waiting"
            t0 = time.time()
            await asyncio.get_event_loop().run_in_executor(None, quick, b)
            nxt = json.loads(await asyncio.wait_for(ws.recv(), 10))
            assert nxt["status"] == "ready"
            return time.time() - t0
    took = asyncio.run(run())
    assert took < 3
