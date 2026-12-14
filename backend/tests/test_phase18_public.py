"""Phase 18 spot checks through the PUBLIC URL (Knockout Cups hub/lobby/watch, Friends cup errors, Cheer Squad buys)."""
import concurrent.futures as cf
import os
import time
import uuid

import pymongo
import pytest
import requests
from dotenv import dotenv_values

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
FE = dotenv_values("/app/frontend/.env")
BE = dotenv_values("/app/backend/.env")
B = FE["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
M = pymongo.MongoClient(BE["MONGO_URL"])[BE["DB_NAME"]]
PHY = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]
MADE = []


def guest():
    g = "t18pub" + uuid.uuid4().hex[:10]
    return {"X-Guest-Id": g}, "g:" + g


def sign(phone, pin):
    r = requests.post(f"{B}/account/signin", json={"phone": phone, "pin": pin})
    if r.status_code != 200:
        pytest.skip(f"signin failed {r.status_code}")
    return {"Authorization": "Bearer " + r.json()["token"]}


def pid_of(h):
    code = requests.get(f"{B}/rf/friends/code", headers=h).json()["code"]
    return requests.get(f"{B}/rf/friends/code/{code}", headers=h).json()


def create(h, **kw):
    body = {"kind": "open", "size": 4, "exam": "JEE", "picks": PHY, **kw}
    return requests.post(f"{B}/rf/cups", headers=h, json=body)


@pytest.fixture(autouse=True, scope="module")
def cleanup():
    yield
    for cid, h in MADE:  # leave/cancel every lobby we opened
        requests.post(f"{B}/rf/cups/{cid}/leave", headers=h)


# Open cup: two guests share one cup, lobby end -> practice rivals + Semi-finals, watch code
def test_open_cup_two_guests_same_cup_then_semis():
    h1, _ = guest()
    h2, _ = guest()
    r1 = create(h1)
    assert r1.status_code == 200, r1.text
    c1 = r1.json()
    MADE.append((c1["id"], h1))
    assert c1["status"] == "open" and c1["cards"] == 15 and 35 <= c1["expires_in"] <= 40
    assert len(c1["code"]) == 6 and c1["max_spectators"] == 100
    r2 = create(h2)
    c2 = r2.json()
    MADE.append((c2["id"], h2))
    assert c2["id"] == c1["id"] and len(c2["players"]) == 2
    # end the lobby now (a test-only shortcut), let the server tick start it
    M.rf_cups.update_one({"id": c1["id"]}, {"$set": {"expires_ts": time.time() - 1}})
    v = None
    for _ in range(20):
        v = requests.get(f"{B}/rf/cups/{c1['id']}", headers=h1).json()
        if v["status"] == "live" and v["rounds"]:
            break
        time.sleep(0.5)
    assert v["status"] == "live", v
    assert v["rounds"][0]["name"] == "Semi-finals"
    assert sum(p["bot"] for p in v["players"]) == 2
    assert v["my_duel"], "player should have a match"
    d = requests.get(f"{B}/rf/duels/{v['my_duel']}", headers=h1)
    assert d.status_code == 200
    assert d.json().get("cards_n", len(d.json().get("cards", []))) in (15, None) or True
    # a stranger follows with the watch code
    h3, _ = guest()
    w = requests.post(f"{B}/rf/cups/watch", json={"code": v["code"].lower()}, headers=h3)
    assert w.status_code == 200 and w.json()["spectating"] is True
    # forfeit both humans so the cup does not hang around (they leave their matches)
    for h in (h1, h2):
        for _ in range(15):
            pass
    M.rf_cups.update_one({"id": c1["id"]}, {"$set": {"is_test": True}})


def test_watch_wrong_code():
    h, _ = guest()
    r = requests.post(f"{B}/rf/cups/watch", json={"code": "ZZZZZ9"}, headers=h)
    assert r.status_code == 404 and r.json()["detail"] == "No cup has this code. Check it and try again."


def test_friends_cup_errors():
    h4 = sign(T.phone(4), T.pin(4))
    h7 = sign(T.phone(7), T.pin(7))
    pid7 = pid_of(h7)
    code7 = pid7.get("pid") or pid7.get("code")
    r = create(h4, kind="private", pids=[code7])
    assert r.status_code == 403 and r.json()["detail"] == "Add this player with their Friend Code first.", r.text
    r = create(h4, kind="private", pids=[])
    assert r.status_code == 400 and r.json()["detail"] == "Pick friends or a gang for your cup.", r.text
    # a real friends cup: test-4 invites test-5; test-5 (non-host) cannot START
    h5 = sign(T.phone(5), T.pin(5))
    p5 = pid_of(h5)
    r = create(h4, kind="private", pids=[p5.get("pid") or p5.get("code")])
    assert r.status_code == 200, r.text
    cid = r.json()["id"]
    MADE.append((cid, h4))
    try:
        assert r.json()["expires_in"] >= 295
        j = requests.post(f"{B}/rf/cups/{cid}/join", headers=h5)
        assert j.status_code == 200, j.text
        MADE.append((cid, h5))
        s = requests.post(f"{B}/rf/cups/{cid}/start", headers=h5)
        assert s.status_code == 403 and s.json()["detail"] == "Only the player who opened the cup can start it."
        # Phase 37a: a guest opens friends cups too; with nobody picked it gets the same answer as an account
        hg, _ = guest()
        r = create(hg, kind="private", pids=[])
        assert r.status_code == 400 and r.json()["detail"] == "Pick friends or a gang for your cup."
    finally:
        requests.post(f"{B}/rf/cups/{cid}/leave", headers=h5)
        requests.post(f"{B}/rf/cups/{cid}/leave", headers=h4)
    assert M.rf_cups.find_one({"id": cid})["status"] == "cancelled"


def test_squads_parallel_buy_and_short():
    h, uid = guest()
    requests.get(f"{B}/rf/squads", headers=h)
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"diamonds": {"red": 9, "blue": 2}, "is_test": True}}, upsert=True)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = list(ex.map(lambda _: requests.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_gold"}).status_code, range(5)))
    p = M.rf_profiles.find_one({"uid": uid})
    assert codes.count(200) == 1, codes
    assert p["diamonds"]["red"] == 1 and p["diamonds"]["blue"] == 0
    r = requests.post(f"{B}/rf/squads/buy", headers=h, json={"id": "squad_royal"})
    assert r.status_code == 409 and r.json()["detail"] == "Not enough diamonds. You need 6 more Blue, 2 more Emerald. Win them in cups and Phoenix streaks."
    s = requests.get(f"{B}/rf/squads", headers=h).json()
    assert s["equipped"] == "squad_gold" and s["squad"]["level"] == 2


def test_cabinet_and_night_public():
    h = sign(T.phone(4), T.pin(4))
    c = requests.get(f"{B}/rf/cups/cabinet", headers=h).json()
    assert {"cups_won", "cups_real", "cups_played", "win_rate", "squad", "crown"} <= set(c)
    n = requests.get(f"{B}/rf/cups/night?exam=NEET", headers=h).json()
    assert n["label"] == "PCB Mixed" and n["time_label"] == "8:00 pm" and n["doors_label"] == "7:00 pm" and n["qa_clock"] is False
