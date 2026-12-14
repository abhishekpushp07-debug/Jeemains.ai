"""Phase 16 review tests (T1) via the public URL: gang names, join/invite rules, leader handover, search, list/duo watch privacy."""
import os
import time
import uuid

import pytest
import requests
from dotenv import load_dotenv

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
CH = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
S = requests.Session()


def sign(phone, pin):
    r = S.post(f"{BASE}/account/signin", json={"phone": phone, "pin": pin})
    if r.status_code != 200:
        pytest.skip(f"signin failed {phone}: {r.text}")
    return {"Authorization": "Bearer " + r.json()["token"]}


PEOPLE = [(T.phone(4), T.pin(4)), (T.phone(5), T.pin(5)), (T.phone(6), T.pin(6)), (T.phone(1), T.pin(1)), (T.phone(7), T.pin(7))]
D = E = F = A1 = G7 = None


@pytest.fixture(autouse=True)
def fresh_tokens():
    """Fresh sign-ins for every test: a token made when the module loads can be retired by other tests' sign-ins."""
    global D, E, F, A1, G7
    D, E, F, A1, G7 = (sign(*x) for x in PEOPLE)
    yield
GUEST = {"X-Guest-Id": "t16r" + uuid.uuid4().hex[:10]}


def pid(h):
    return S.get(f"{BASE}/rf/friends/code/{S.get(f'{BASE}/rf/friends/code', headers=h).json()['code']}", headers=h).json()["pid"]


# Gang names: length + profanity (EN + Hinglish) and a good name accepted
@pytest.mark.parametrize("name,msg", [("A", "Gang names are 2 to 20 characters."), ("x" * 21, "Gang names are 2 to 20 characters."),
                                      ("Ch00tiya", "Please pick a different gang name."), ("bhen_chod", "Please pick a different gang name."),
                                      ("F U C K", "Please pick a different gang name.")])
def test_bad_names(name, msg):
    r = S.post(f"{BASE}/rf/gangs", headers=A1, json={"name": name, "emblem": "lion"})
    assert r.status_code == 400 and r.json()["detail"] == msg


def test_mechanics_ok_and_mine_lists_it():
    r = S.post(f"{BASE}/rf/gangs", headers=A1, json={"name": "TEST Mechanics", "emblem": "rocket", "kind": "batch"})
    assert r.status_code == 200, r.text
    gid = r.json()["id"]
    mine = S.get(f"{BASE}/rf/gangs", headers=A1).json()["items"]
    row = next(i for i in mine if i["id"] == gid)
    assert row["kind"] == "batch" and row["leader"] and row["members"] == 1
    det = S.get(f"{BASE}/rf/gangs/{gid}", headers=A1).json()
    assert det["max"] == 200 and det["board"] == [] and det["recent"] == []
    assert S.delete(f"{BASE}/rf/gangs/{gid}", headers=A1).json()["ok"]


# Seeded gangs visible on My gangs
def test_seeded_gangs():
    mine = {i["name"]: i for i in S.get(f"{BASE}/rf/gangs", headers=D).json()["items"]}
    assert "Wit Toppers" in mine and set(["wins", "losses", "ties", "emblem"]) <= set(mine["Wit Toppers"])
    prev = S.get(f"{BASE}/rf/gangs/G7E5700000A?code=7E570A0A", headers=F).json()
    assert prev["member"] is False and prev["name"] == "Wit Toppers" and "invite_code" not in prev
    bad = S.get(f"{BASE}/rf/gangs/G7E5700000A?code=00000000", headers=F)
    assert bad.status_code == 404 and bad.json()["detail"] == "This invite link no longer works. Ask for a new one."


# Search by name / code / none
def test_search():
    assert any(i["id"] == "G7E5700000B" for i in S.get(f"{BASE}/rf/gangs/search?q=Formula", headers=D).json()["items"])
    assert S.get(f"{BASE}/rf/gangs/search?q=g7e5700000b", headers=D).json()["items"][0]["name"] == "Formula Force"
    assert S.get(f"{BASE}/rf/gangs/search?q=zzqqxxnomatch", headers=D).json()["items"] == []


# Join via invite: friend joins, stranger blocked by friendship rule, guest 401; non-leader actions; leader handover
def test_join_and_handover():
    g = S.post(f"{BASE}/rf/gangs", headers=D, json={"name": "TEST Joiners", "emblem": "crown", "pids": [pid(E)]}).json()
    gid = g["id"]
    try:
        code = S.get(f"{BASE}/rf/gangs/{gid}", headers=D).json()["invite_code"]
        r7 = S.post(f"{BASE}/rf/gangs/{gid}/join", headers=G7, json={"code": code})
        assert r7.status_code == 403 and "friends" in r7.json()["detail"].lower()
        assert S.post(f"{BASE}/rf/gangs/{gid}/join", headers=GUEST, json={"code": code}).status_code == 403  # Phase 37a: a guest stranger meets the same friends rule
        assert S.post(f"{BASE}/rf/gangs/{gid}/join", headers=F, json={"code": code}).json() == {"ok": True}
        det = S.get(f"{BASE}/rf/gangs/{gid}", headers=F).json()
        assert det["member"] and len(det["members"]) == 3 and det["members"][0]["you"]
        for r in (S.patch(f"{BASE}/rf/gangs/{gid}", headers=F, json={"name": "Hijack"}), S.post(f"{BASE}/rf/gangs/{gid}/new-link", headers=F),
                  S.delete(f"{BASE}/rf/gangs/{gid}/members/{pid(E)}", headers=F), S.delete(f"{BASE}/rf/gangs/{gid}", headers=F)):
            assert r.status_code == 403 and r.json()["detail"] == "Only the gang leader can do this."
        assert S.post(f"{BASE}/rf/gangs/{gid}/report", headers=F, json={"reason": "TEST"}).json()["ok"]
        lv = S.post(f"{BASE}/rf/gangs/{gid}/leave", headers=D).json()
        assert lv["leader"] and S.get(f"{BASE}/rf/gangs/{gid}", headers=E).json()["is_leader"]
    finally:
        S.delete(f"{BASE}/rf/gangs/{gid}", headers=E)
        S.delete(f"{BASE}/rf/gangs/{gid}", headers=D)


BANNED = ("question", "options", "answer\"", "correct_index", "cards", "explanation", "card_ids")


# 3-player room watch is list-shaped and leaks nothing
def test_room_watch_list_no_leak():
    room = S.post(f"{BASE}/rf/challenges", headers=D, json={"exam": "JEE", "pids": [pid(E), pid(A1)], "picks": CH})
    assert room.status_code == 200, room.text
    cid = room.json()["id"]
    for h in (E, A1):
        S.post(f"{BASE}/rf/challenges/{cid}/accept", headers=h)
    v = S.get(f"{BASE}/rf/challenges/{cid}", headers=D).json()
    if v["status"] != "started":
        S.post(f"{BASE}/rf/challenges/{cid}/start", headers=D)
        v = S.get(f"{BASE}/rf/challenges/{cid}", headers=D).json()
    assert v["status"] == "started", v
    did = v["duel_id"]
    try:
        w = S.get(f"{BASE}/rf/duels/{did}/watch", headers=F)
        assert w.status_code == 200 and len(w.json()["players"]) == 3 and not w.json()["team_mode"]
        low = w.text.lower()
        assert not any(b in low for b in BANNED), low[:400]
        assert S.get(f"{BASE}/rf/duels/{did}/watch", headers=G7).json()["detail"] == "This match is not open to watch."
    finally:
        for h in (D, E, A1):
            S.post(f"{BASE}/rf/duels/{did}/forfeit", headers=h)
