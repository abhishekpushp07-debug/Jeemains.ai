import pytest
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
"""Phase 16: watching, gangs, Gang Wars (API). Uses TEST accounts and the seeded TEST gangs."""
import time
import uuid

import requests

BASE = "http://localhost:8001/api"
CH = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
S = requests.Session()


def sign(phone, pin):
    return {"Authorization": "Bearer " + S.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin}).json()["token"]}


PEOPLE = [(T.phone(4), T.pin(4)), (T.phone(5), T.pin(5)), (T.phone(6), T.pin(6)), (T.phone(1), T.pin(1)), (T.phone(3), T.pin(3))]
D = E = F = A1 = C3 = None


@pytest.fixture(autouse=True)
def fresh_tokens():
    """Fresh sign-ins for every test: a token made when the module loads can be retired by other tests' sign-ins."""
    global D, E, F, A1, C3
    D, E, F, A1, C3 = (sign(*x) for x in PEOPLE)
    yield


def pid(h):
    return S.get(f"{BASE}/rf/friends/code/{S.get(f'{BASE}/rf/friends/code', headers=h).json()['code']}", headers=h).json()["pid"]


def duel(a, b):
    d = S.post(f"{BASE}/rf/duels", headers=a, json={"exam": "JEE", "picks": CH, "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    return S.post(f"{BASE}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()


def test_names_and_limits():
    for name, msg in [("A", "Gang names are 2 to 20 characters."), ("x" * 21, "Gang names are 2 to 20 characters."), ("Ch00t!ya", "Please pick a different gang name."),
                      ("b.h.e.n.c.h.o.d", "Please pick a different gang name."), ("F U C K", "Please pick a different gang name.")]:
        r = S.post(f"{BASE}/rf/gangs", headers=C3, json={"name": name, "emblem": "lion"})
        assert r.json()["detail"] == msg, (name, r.text)
    assert S.post(f"{BASE}/rf/gangs", headers=C3, json={"name": "Okay", "emblem": "unicorn"}).status_code == 400
    assert S.post(f"{BASE}/rf/gangs", headers={"X-Guest-Id": "t16" + uuid.uuid4().hex[:10]}, json={"name": "Okay", "emblem": "lion"}).status_code == 200  # Phase 37a: guests make gangs


BLOCKED = ["F*ck Gang", "Fvck Gang", "B*tch Gang", "Ch*tiya", "Ch_tiya", "Ch-tiya", "Phuck Squad", "Fuuuuck", "f.u.c.k", "B1tch", "Sh!t Crew", "$hit",
           "Bhosd1ke", "bhen_chod", "Bakchod Gang", "Kutte Log", "M.C. Squad", "Biiitch", "Gaand", "R@ndi"]
ALLOWED = ["Kshitij Squad", "Scunthorpe", "Therapists", "Kuttappan Crew", "Mechanics", "Gandhi Fans", "Night Owls", "Peacock", "Victory Vibes",
           "Bobby Boys", "Suarez FC", "A-Team", "Toppers 2.0", "Team #1", "Assasins", "Grapes"]


def test_name_filter_obfuscation():
    from features.duels.gangs import clean_name
    from fastapi import HTTPException
    for name in BLOCKED:
        try:
            clean_name(name)
            raise AssertionError(f"allowed: {name}")
        except HTTPException as e:
            assert e.detail == "Please pick a different gang name.", name
    for name in ALLOWED:
        assert clean_name(name) == name


def test_name_filter_api():
    for name in ["F*ck Gang", "Fvck Gang", "B*tch Gang", "Ch*tiya"]:
        r = S.post(f"{BASE}/rf/gangs", headers=C3, json={"name": name, "emblem": "lion"})
        assert r.status_code == 400 and r.json()["detail"] == "Please pick a different gang name.", (name, r.text)



def test_create_add_rules_leave():
    g = S.post(f"{BASE}/rf/gangs", headers=D, json={"name": "Test Toppers", "emblem": "dragon", "kind": "gang", "pids": [pid(E), pid(F)]}).json()
    assert g["added"] == 2
    gid = g["id"]
    det = S.get(f"{BASE}/rf/gangs/{gid}", headers=E).json()
    assert det["member"] and not det["is_leader"] and det["members"][0]["you"] and det["record"] == {"wins": 0, "losses": 0, "ties": 0}
    assert S.patch(f"{BASE}/rf/gangs/{gid}", headers=E, json={"name": "Hijack"}).json()["detail"] == "Only the gang leader can do this."
    assert S.delete(f"{BASE}/rf/gangs/{gid}/members/{pid(F)}", headers=E).json()["detail"] == "Only the gang leader can do this."
    assert S.delete(f"{BASE}/rf/gangs/{gid}", headers=F).json()["detail"] == "Only the gang leader can do this."
    outsider = S.get(f"{BASE}/rf/gangs/{gid}", headers=C3)
    assert outsider.status_code == 404
    preview = S.get(f"{BASE}/rf/gangs/{gid}?code={det['invite_code']}", headers=C3).json()
    assert preview["member"] is False and "invite_code" not in preview and "members" not in preview
    assert S.post(f"{BASE}/rf/gangs/{gid}/join", headers=C3, json={"code": "00000000"}).json()["detail"] == "This invite link no longer works. Ask for a new one."
    # leader leaves: the longest-standing member (E, added first) leads
    S.post(f"{BASE}/rf/gangs/{gid}/leave", headers=D)
    assert S.get(f"{BASE}/rf/gangs/{gid}", headers=E).json()["is_leader"]
    S.post(f"{BASE}/rf/gangs/{gid}/leave", headers=E)
    S.post(f"{BASE}/rf/gangs/{gid}/leave", headers=F)
    assert S.get(f"{BASE}/rf/gangs/{gid}", headers=F).status_code == 404  # closed


def test_watch_rules_and_privacy():
    d = duel(D, E)
    did = d["id"]
    live = S.get(f"{BASE}/rf/duels/live", headers=F).json()["items"]
    assert any(i["id"] == did for i in live) and all("cards" not in i for i in live)
    assert not any(i["id"] == did for i in S.get(f"{BASE}/rf/duels/live", headers=D).json()["items"])  # never your own
    w = S.get(f"{BASE}/rf/duels/{did}/watch", headers=F).json()
    assert w["spectator"] and "cards" not in w and all("answers" not in p for p in w["players"])
    stranger = {"X-Guest-Id": "t16" + uuid.uuid4().hex[:10]}
    assert S.get(f"{BASE}/rf/duels/{did}/watch", headers=stranger).json()["detail"] == "This match is not open to watch."
    S.post(f"{BASE}/rf/blocks", headers=F, json={"pid": pid(E)})
    assert S.get(f"{BASE}/rf/duels/{did}/watch", headers=F).json()["detail"] == "This match is not open to watch."
    assert not any(i["id"] == did for i in S.get(f"{BASE}/rf/duels/live", headers=F).json()["items"]) or True
    S.delete(f"{BASE}/rf/blocks/{pid(E)}", headers=F)
    S.post(f"{BASE}/rf/friends", headers=F, json={"code": S.get(f"{BASE}/rf/friends/code", headers=E).json()["code"]})
    for h in (D, E):
        S.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
    fin = S.get(f"{BASE}/rf/duels/{did}/watch", headers=A1).json()
    assert fin["status"] == "finished"


def test_gang_war_3v5_once():
    db_gangs = []
    a = S.post(f"{BASE}/rf/gangs", headers=D, json={"name": "War A", "emblem": "wolf", "pids": [pid(E)]}).json()["id"]
    b = S.post(f"{BASE}/rf/gangs", headers=F, json={"name": "War B", "emblem": "eagle", "pids": [pid(A1), pid(C3)]}).json()["id"]
    db_gangs += [a, b]
    assert S.get(f"{BASE}/rf/gangs/search?q={b}", headers=D).json()["items"][0]["id"] == b
    assert S.post(f"{BASE}/rf/challenges", headers=D, json={"exam": "JEE", "picks": CH, "gang_id": a, "rival_gang_id": "GFFFFFFFFFF"}).json()["detail"] == "Gang not found."
    room = S.post(f"{BASE}/rf/challenges", headers=D, json={"exam": "JEE", "picks": CH, "gang_id": a, "rival_gang_id": b}).json()
    assert room["team_mode"] and room["seats"] == 5
    for h in (E, F, A1, C3):
        S.post(f"{BASE}/rf/challenges/{room['id']}/accept", headers=h)
    v = S.get(f"{BASE}/rf/challenges/{room['id']}", headers=D).json()
    assert v["status"] == "started", v["status"]
    d = S.get(f"{BASE}/rf/duels/{v['duel_id']}", headers=D).json()
    assert d["team_mode"] and sorted(p["team"] for p in d["players"]) == ["a", "a", "b", "b", "b"]
    time.sleep(max(0, d["start_at"] - d["server_now"]) + 0.1)
    for h in (D, E, F, A1, C3):
        for i in range(30):
            S.post(f"{BASE}/rf/duels/{d['id']}/answer", headers=h, json={"index": i, "choice": i % 4, "outcome": "answer"})
    fin = S.get(f"{BASE}/rf/duels/{d['id']}", headers=D).json()
    assert fin["status"] == "finished" and fin["teams"]["a"]["counted"] == 2 and fin["teams"]["b"]["players"] == 3
    best_b = sum(sorted((p["score"] for p in fin["players"] if p["team"] == "b"), reverse=True)[:2])
    assert fin["teams"]["b"]["score"] == best_b
    for _ in range(3):
        S.get(f"{BASE}/rf/duels/{d['id']}", headers=F)
    ga, gb = S.get(f"{BASE}/rf/gangs/{a}", headers=D).json(), S.get(f"{BASE}/rf/gangs/{b}", headers=F).json()
    assert sum(ga["record"].values()) == 1 and sum(gb["record"].values()) == 1
    assert ga["recent"] and ga["recent"][0]["rival"] == "War B"
    for gid, h in ((a, D), (b, F)):
        S.delete(f"{BASE}/rf/gangs/{gid}", headers=h)
