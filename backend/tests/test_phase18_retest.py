"""Phase 18 retest of iteration 29 fixes, via the public URL: unique rival names, Open-cup start 403, short watch code 400, crown in the won cup."""
import time
import uuid

import pymongo
import requests
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
S = requests.Session()
PHY = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def guest():
    g = "t18" + uuid.uuid4().hex[:12]
    return {"X-Guest-Id": g}, "g:" + g


def create(h, size=4):
    r = S.post(f"{B}/rf/cups", headers=h, json={"kind": "open", "size": size, "exam": "JEE", "picks": PHY})
    assert r.status_code == 200, r.text
    return r.json()


def view(cid, h):
    return S.get(f"{B}/rf/cups/{cid}", headers=h).json()


def wait(cid, h, ok, secs=25):
    end = time.time() + secs
    while time.time() < end:
        v = view(cid, h)
        if ok(v):
            return v
        time.sleep(0.5)
    raise AssertionError(f"cup {cid} stuck: {v.get('status')}")


def finish_matches(cid, h):
    """Mark the human winning every match quickly; the server's own settle path moves the cup."""
    for _ in range(6):
        c = M.rf_cups.find_one({"id": cid})
        if c["status"] == "finished":
            return c
        rnd = c["round"]
        for row in (c.get("rounds") or [[]] * (rnd + 1))[rnd] if len(c.get("rounds") or []) > rnd else []:
            if row["duel_id"] and not row["winner"]:
                d = M.rf_duels.find_one({"id": row["duel_id"]})
                for p in d["players"]:
                    if not p.get("bot"):
                        M.rf_duels.update_one({"id": d["id"], "players.uid": p["uid"]}, {"$set": {"players.$.score": 14, "players.$.ms": 30000, "players.$.forfeit": False, "players.$.done": True,
                                                                                                   "players.$.answers": [{"i": i, "outcome": "skipped", "ms": 0} for i in range(15)]}})
        wait(cid, h, lambda v: v["status"] == "finished" or v["round"] > rnd, 40)
    raise AssertionError("cup did not finish")


# Fix: no duplicate practice-rival names within one cup (8 and 16 seats, real 40 s lobby closed by expires_ts)
def test_unique_rival_names():
    for size in (16, 16, 8):
        h, uid = guest()
        c = create(h, size)
        M.rf_cups.update_one({"id": c["id"]}, {"$set": {"expires_ts": time.time() - 1}})
        v = wait(c["id"], h, lambda v: v["status"] == "live")
        names = [p["name"] for p in v["players"]]
        assert len(names) == size
        assert len(set(names)) == len(names), f"duplicate names {names}"
        S.post(f"{B}/rf/cups/{c['id']}/leave", headers=h)


# Fix: POST /rf/cups/{id}/start on an Open cup -> 403
def test_start_open_cup_forbidden():
    h1, _ = guest()
    h2, _ = guest()
    c = create(h1, 8)
    j = S.post(f"{B}/rf/cups", headers=h2, json={"kind": "open", "size": 8, "exam": "JEE", "picks": PHY}).json()
    r = S.post(f"{B}/rf/cups/{c['id']}/start", headers=h1)
    try:
        assert r.status_code == 403, r.text
        assert view(c["id"], h1)["status"] == "open"
    finally:
        for h, cid in ((h1, c["id"]), (h2, j["id"])):
            S.post(f"{B}/rf/cups/{cid}/leave", headers=h)


# Fix: short watch code -> friendly 400
def test_watch_short_code():
    h, _ = guest()
    r = S.post(f"{B}/rf/cups/watch", headers=h, json={"code": "AB"})
    assert r.status_code == 400 and r.json()["detail"] == "Enter the cup\u2019s 6-letter watch code."
    r = S.post(f"{B}/rf/cups/watch", headers=h, json={"code": "ZZZZZZ"})
    assert r.status_code == 404


# Fix: the champion's crown shows in the cup they just won (first title)
def test_crown_in_won_cup():
    h, uid = guest()
    c = create(h, 4)
    M.rf_cups.update_one({"id": c["id"]}, {"$set": {"expires_ts": time.time() - 1}})
    wait(c["id"], h, lambda v: v["status"] == "live")
    done = finish_matches(c["id"], h)
    assert done["champion"] == uid
    v = view(c["id"], h)
    me = next(p for p in v["players"] if p["you"])
    assert me["crown"] == {"won": 1, "real": 0}, me
    assert v["first_title"] is True
