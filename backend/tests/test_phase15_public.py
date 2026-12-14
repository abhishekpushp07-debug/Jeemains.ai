# Phase 15 regression via the PUBLIC ingress: anti-cheat, tie-break, pay once, code duels, rooms, rematch (T1 iteration 22)
import os
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def sign(phone, pin):
    r = requests.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin})
    if r.status_code != 200:
        pytest.skip(f"signin failed {r.status_code} {r.text}")
    return {"Authorization": "Bearer " + r.json()["token"]}


@pytest.fixture()  # per test: fresh sign-ins (a module-wide token can be retired by other tests)
def ppl():
    return sign(T.phone(4), T.pin(4)), sign(T.phone(5), T.pin(5)), sign(T.phone(6), T.pin(6))


def guest():
    return {"X-Guest-Id": "rf-test-" + uuid.uuid4().hex[:12]}


def code_of(h):
    return requests.get(f"{BASE}/rf/friends/code", headers=h).json()["code"]


def pid_of(h):
    return requests.get(f"{BASE}/rf/friends/code/{code_of(h)}", headers=h).json()["pid"]


def wait_start(d):
    time.sleep(max(0, d["start_at"] - d["server_now"]) + 0.3)


# ---- code duel: masks, start-now/join, errors ----
def test_code_duel_join_and_mask(ppl):
    a, b, _ = ppl
    d = requests.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    code = d["code"]
    assert len(code) == 6 and "O" not in code and "I" not in code
    # different exam
    r = requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": code, "exam": "NEET"})
    assert r.status_code == 409 and r.json()["detail"] == "This is a JEE duel. Switch your arena exam to join."
    j = requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": code, "exam": "JEE"})
    assert j.status_code == 200, j.text
    j = j.json()
    assert j["status"] == "ready" and len(j["players"]) == 2
    for c in j["cards"]:
        assert "answer" not in c and "explain" not in c and "formula" not in c
    # used code → invalid for a third player
    r = requests.post(f"{BASE}/rf/duels/join", headers=ppl[2], json={"code": code, "exam": "JEE"})
    assert r.status_code == 404 and r.json()["detail"] == "This code is invalid, already used, or expired."
    for h in (a, b):
        requests.post(f"{BASE}/rf/duels/{j['id']}/forfeit", headers=h)


def test_code_errors_invalid_and_guest(ppl):
    a, _, _ = ppl
    r = requests.post(f"{BASE}/rf/duels/join", headers=a, json={"code": "ZZZZ22", "exam": "JEE"})
    assert r.status_code == 404 and r.json()["detail"] == "This code is invalid, already used, or expired."
    g = guest()
    r = requests.post(f"{BASE}/rf/duels", headers=g, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex})
    assert r.status_code == 200 and r.json().get("code")  # Phase 37a: guests make invite codes
    r = requests.get(f"{BASE}/rf/friends", headers=g)
    assert r.status_code == 200 and r.json()["items"] == []  # Phase 37a: guests have friends


# ---- anti-cheat with a practice rival ----
def test_anticheat_bot(ppl):
    h = ppl[2]
    d = requests.post(f"{BASE}/rf/duels", headers=h, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    d = requests.post(f"{BASE}/rf/duels/{d['id']}/bot", headers=h).json()
    assert d["status"] == "ready" and d["vs_bot"] and any(p["bot"] for p in d["players"])
    wait_start(d)
    did = d["id"]
    r = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 3, "choice": 0, "outcome": "answer"})
    assert r.status_code == 409 and r.json()["detail"] == "Answer cards in order."
    r1 = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 0, "choice": 0, "outcome": "answer"}).json()
    r2 = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 0, "choice": (r1["answer"] + 1) % 4, "outcome": "answer"}).json()
    assert r1["outcome"] == r2["outcome"] and r1["score"] == r2["score"]
    live = requests.get(f"{BASE}/rf/duels/{did}", headers=h).json()
    assert all("answer" not in c and "explain" not in c for c in live["cards"])
    requests.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
    fin = requests.get(f"{BASE}/rf/duels/{did}", headers=h).json()
    assert fin["status"] == "finished" and fin["you_won"] is False
    assert "answer" in fin["cards"][0]
    late = requests.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": 1, "choice": 0, "outcome": "answer"})
    assert late.status_code == 409 and late.json()["detail"] == "This duel is not accepting answers."
    rw = fin["reward"]
    print("forfeit reward", rw)
    assert rw is not None and not rw.get("diamonds")


# ---- tie-break, pay once, battles, rematch via Badla ----
def test_tie_break_pay_once_battles_badla(ppl):
    a, b, _ = ppl
    d = requests.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = requests.post(f"{BASE}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()
    wait_start(j)
    did = j["id"]
    # Interleaved, b one card behind, then b's last card 1.5 s after a finishes: every per-card gap stays far under the
    # server's 21 s cap however loaded the suite is, so b is always the slower of two equal scores.
    sa, sb = requests.Session(), requests.Session()
    skip = lambda s_, h, i: s_.post(f"{BASE}/rf/duels/{did}/answer", headers=h, json={"index": i, "outcome": "skipped"}).status_code
    for i in range(30):
        assert skip(sa, a, i) == 200
        if i: assert skip(sb, b, i - 1) == 200
    time.sleep(1.5)
    assert skip(sb, b, 29) == 200
    fa = requests.get(f"{BASE}/rf/duels/{did}", headers=a).json()
    fb = requests.get(f"{BASE}/rf/duels/{did}", headers=b).json()
    assert fa["status"] == "finished" and fa["tie_break"] is True
    assert fa["you_won"] is True and fb["you_won"] is False
    again = requests.get(f"{BASE}/rf/duels/{did}", headers=a).json()
    assert again["reward"] == fa["reward"]
    items_b = requests.get(f"{BASE}/rf/duels?exam=JEE", headers=b).json()["items"]
    assert any(it["id"] == did and it["vs"] == "Test Dev" and it["verdict"] == "loss" for it in items_b)
    room = requests.post(f"{BASE}/rf/challenges", headers=b, json={"exam": "JEE", "rematch_of": did})
    assert room.status_code == 200, room.text
    rid = room.json()["id"]
    requests.post(f"{BASE}/rf/challenges/{rid}/cancel", headers=b)


# ---- rematch vs non-friend ----
def test_rematch_non_friend_rejected(ppl):
    a = ppl[0]
    g = guest()
    for _ in range(5):  # a fresh number each try: an earlier run's account must never turn this into a skip
        phone = "600007" + f"{uuid.uuid4().int % 10000:04d}"
        r = requests.post(f"{BASE}/account/create", headers=g, json={"name": "TEST Stranger", "phone": phone, "pin": "5172", "pin2": "5172"})
        if r.status_code != 409:
            break
    if r.status_code not in (200, 201):
        pytest.skip(f"create failed {r.status_code} {r.text}")
    s = {"Authorization": "Bearer " + r.json()["token"]}
    requests.put(f"{BASE}/me/exam", headers=s, json={"exam": "JEE"})
    # stranger hosts a code; a (friend of nobody here) cannot join
    d = requests.post(f"{BASE}/rf/duels", headers=s, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    r = requests.post(f"{BASE}/rf/duels/join", headers=a, json={"code": d["code"], "exam": "JEE"})
    assert r.status_code == 403 and r.json()["detail"] == "Duel codes are only for friends. Add this player with their Friend Code first."
    requests.post(f"{BASE}/rf/duels/{d['id']}/cancel", headers=s)
    # two-player quick match between stranger and a → finished → rematch rejected
    picks = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}, {"subject": "Physics", "chapter": "jee-phy-11-work-energy-power"}]
    q1 = requests.post(f"{BASE}/rf/duels", headers=s, json={"exam": "JEE", "picks": picks, "mode": "random", "count": 30, "request_id": uuid.uuid4().hex}).json()
    q2 = requests.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": picks, "mode": "random", "count": 30, "request_id": uuid.uuid4().hex}).json()
    if q1["id"] != q2["id"]:
        for h, q in ((s, q1), (a, q2)):
            requests.post(f"{BASE}/rf/duels/{q['id']}/cancel", headers=h)
        pytest.skip("not paired (picks may be invalid)")
    requests.post(f"{BASE}/rf/duels/{q1['id']}/forfeit", headers=s)
    time.sleep(0.3)
    requests.post(f"{BASE}/rf/duels/{q1['id']}/forfeit", headers=a)
    r = requests.post(f"{BASE}/rf/challenges", headers=s, json={"exam": "JEE", "rematch_of": q1["id"]})
    assert r.status_code == 403 and r.json()["detail"] == "Rematches are for friends. Add this player with their Friend Code first."


# ---- room: 2 invites, accept, start, place; decline-all ----
def test_room_flow(ppl):
    a, b, c = ppl
    r = requests.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pid_of(b), pid_of(c)], "picks": [CH]})
    assert r.status_code == 200, r.text
    room = r.json()
    rid = room["id"]
    assert room["can_start"] is False
    inbox = requests.get(f"{BASE}/rf/inbox", headers=b).json()
    ch = next(x for x in inbox["challenges"] if x["id"] == rid)
    assert ch["from"]["name"] == "Test Dev" and ch["joined"] == 1
    print("inbox seats", ch["seats"], "expires_in", ch["expires_in"])
    acc = requests.post(f"{BASE}/rf/challenges/{rid}/accept", headers=b)
    assert acc.status_code == 200, acc.text
    v = requests.get(f"{BASE}/rf/challenges/{rid}", headers=a).json()
    assert v["can_start"] is True and v["joined"] == 2
    s = requests.post(f"{BASE}/rf/challenges/{rid}/start", headers=a).json()
    v = requests.get(f"{BASE}/rf/challenges/{rid}", headers=a).json()
    did = v.get("duel_id") or s.get("duel_id")
    assert did, v
    d = requests.get(f"{BASE}/rf/duels/{did}", headers=b).json()
    assert len(d["players"]) == 2
    for h in (a, b):
        requests.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
    # declined by all
    r = requests.post(f"{BASE}/rf/challenges", headers=a, json={"exam": "JEE", "pids": [pid_of(b), pid_of(c)], "picks": [CH]}).json()
    requests.post(f"{BASE}/rf/challenges/{r['id']}/decline", headers=b)
    requests.post(f"{BASE}/rf/challenges/{r['id']}/decline", headers=c)
    v = requests.get(f"{BASE}/rf/challenges/{r['id']}", headers=a).json()
    print("all declined status", v["status"])
    assert v["status"] != "started" and not v.get("duel_id")


# ---- Quick Match: different count or chapter never pairs; same pairs human-human ----
def test_quick_pairing_scope(ppl):
    a, b, _ = ppl
    other = {"subject": "Physics", "chapter": "jee-phy-11-kinetic-theory"}
    def q(h, picks, n):
        return requests.post(f"{BASE}/rf/duels", headers=h, json={"exam": "JEE", "picks": picks, "mode": "random", "count": n, "request_id": uuid.uuid4().hex}).json()
    d1 = q(a, [other], 30)
    d2 = q(b, [other], 50)
    d3 = q(b, [CH], 30)
    assert d1["id"] != d2["id"] and d1["id"] != d3["id"]
    assert d1["status"] == "waiting"
    for h, d in ((b, d2), (b, d3)):
        requests.post(f"{BASE}/rf/duels/{d['id']}/cancel", headers=h)
    d4 = q(b, [other], 30)
    assert d4["id"] == d1["id"] and d4["status"] == "ready" and not d4["vs_bot"]
    for h in (a, b):
        requests.post(f"{BASE}/rf/duels/{d1['id']}/forfeit", headers=h)
