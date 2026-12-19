"""T1 Phase 20 review via the PUBLIC URL: store, equip, look propagation, vault, rush/quests, names, player profiles.
Throwaway t20 guests and 600000xxxx throwaway accounts only."""
import concurrent.futures as cf
import random
import threading
import uuid

import pymongo
import pytest
import requests
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = dotenv_values("/app/frontend/.env")["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
LOCAL = "http://localhost:8001/api"
S = requests.Session()


def guest(coins=0, gems=None, prefix="t20"):
    g = prefix + "t1" + uuid.uuid4().hex[:10]
    h = {"X-Guest-Id": g}
    assert S.get(f"{B}/rf/shop", headers=h).status_code == 200
    M.rf_profiles.update_one({"uid": "g:" + g}, {"$set": {"coins": coins, "diamonds": gems or {}, "is_test": True}}, upsert=True)
    return h, "g:" + g


def prof(uid):
    return M.rf_profiles.find_one({"uid": uid}) or {}


def account():
    rng = random.SystemRandom()  # iteration 93: never the global generator (another module's random.seed made this repeat run after run)
    for _ in range(50):
        p = f"600000{rng.randint(2000, 9999):04d}"
        if not M.accounts.find_one({"phone": p, "deleted_at": None}):
            break
    hdr = {"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"}
    r = S.post(f"{B}/account/create", json={"name": "TEST Tone Acc", "phone": p, "pin": "5172", "pin2": "5172"}, headers=hdr)
    assert r.status_code == 201, r.text
    M.accounts.update_one({"phone": p, "deleted_at": None}, {"$set": {"is_test": True}})
    d = r.json()
    return {"Authorization": "Bearer " + d["token"]}, "a:" + str(M.accounts.find_one({"phone": p, "deleted_at": None})["_id"])


# Shop catalog
def test_shop_shape():
    h, _ = guest()
    d = S.get(f"{B}/rf/shop", headers=h).json()
    assert set(["coins", "freezes", "diamonds", "items", "look", "theme"]) <= set(d)
    av = [i for i in d["items"] if i["slot"] == "avatar"]
    assert len(av) == 18 and {"av_owl", "av_nova"} <= {a["id"] for a in av}
    assert d["look"] == {"avatar": "av_robo", "frame": None, "entry": None}
    assert all(set(d["diamonds"]) == {"red", "blue", "emerald", "gold", "kohinoor"} for _ in [0])


# Avatar art served lazily
def test_avatar_art():
    r = S.get(f"{B}/rf/art/avatar/av_owl.webp")
    assert r.status_code == 200 and r.headers["content-type"] == "image/webp" and len(r.content) > 500
    assert S.get(f"{B}/rf/art/avatar/av_panda.webp").status_code == 404
    assert S.get(f"{B}/rf/art/avatar/..%2Fserver.py").status_code == 404


# Buy rid retry sequential: charged once, returns 200
def test_rid_retry_sequential():
    h, uid = guest(coins=500)
    a = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": "x1"})
    b = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": "x1"})
    assert a.status_code == 200 and b.status_code == 200
    assert prof(uid)["coins"] == 380 and prof(uid)["freezes"] == 1 and b.json()["freezes"] == 1


# Parallel buy of a coin item with 5 different rids is charged once (not owned twice)
def test_parallel_diff_rids_nonconsumable():
    h, uid = guest(coins=2000)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = [r.status_code for r in ex.map(lambda i: requests.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_fire", "rid": f"p{i}"}), range(5))]
    assert codes.count(200) == 1 and prof(uid)["coins"] == 1350


# Errors
def test_buy_equip_errors():
    h, _ = guest(coins=10)
    assert S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "nope"}).status_code == 404
    assert S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "av_owl"}).status_code == 409
    assert S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "streak_freeze"}).status_code == 404
    assert S.post(f"{B}/rf/shop/equip", headers=h, json={"id": None, "slot": "avatar"}).status_code == 400
    assert S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_gold", "x": 1}).status_code == 422
    r = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "theme_gold"})
    assert r.status_code == 409 and "900" in r.json()["detail"]


# Equip theme + frame; look and theme returned
def test_equip_theme_frame():
    h, uid = guest(coins=1000)
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "theme_ocean"})
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_gold"})
    S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "theme_ocean"})
    d = S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "frame_gold"}).json()
    assert d["theme"] == "theme_ocean" and d["look"]["frame"] == "frame_gold"
    assert [i for i in d["items"] if i["id"] == "frame_gold"][0]["equipped"] is True
    d = S.post(f"{B}/rf/shop/equip", headers=h, json={"id": None, "slot": "theme"}).json()
    assert d["theme"] is None and d["look"]["frame"] == "frame_gold"


# Look in profile + duel seat
def test_look_in_profile_and_duel_seat():
    h, uid = account()
    S.get(f"{B}/rf/shop", headers=h)
    M.rf_profiles.update_one({"uid": uid}, {"$set": {"coins": 1000, "is_test": True}}, upsert=True)
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_neon"})
    S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "frame_neon"})
    S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "av_owl"})
    me = S.get(f"{B}/rf/players/me", headers=h).json()
    assert me["avatar"] == "av_owl" and me["frame"] == "frame_neon" and me["you"] is True and me["h2h"] is None
    r = S.post(f"{B}/rf/duels", headers=h, json={"exam": "JEE", "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}], "mode": "invite", "count": 30,
                                                 "request_id": uuid.uuid4().hex})
    assert r.status_code in (200, 201), r.text
    seat = [p for p in r.json()["players"] if p.get("pid") == me["pid"]][0]
    assert seat["avatar"] == "av_owl" and seat["frame"] == "frame_neon"
    did = r.json()["id"]
    S.post(f"{B}/rf/duels/{did}/cancel", headers=h)


# Look in friends list; profile friend state; blocked both ways 404; unknown pid 404; privacy
def test_friends_look_and_block():
    a, ua = account()
    b, ub = account()
    code = S.get(f"{B}/rf/friends/code", headers=b).json()["code"]
    assert S.post(f"{B}/rf/friends", headers=a, json={"code": code}).status_code in (200, 201)
    M.rf_profiles.update_one({"uid": ub}, {"$set": {"avatar": "av_galaxy", "equipped.frame": "frame_kohinoor", "is_test": True}})
    fr = S.get(f"{B}/rf/friends", headers=a).json()
    items = fr.get("items", fr if isinstance(fr, list) else [])
    row = [x for x in items if x.get("name") == "TEST Tone Acc"][0]
    assert row["avatar"] == "av_galaxy" and row["frame"] == "frame_kohinoor"
    pid = row["pid"]
    p = S.get(f"{B}/rf/players/{pid}", headers=a)
    assert p.status_code == 200 and p.json()["friend"] is True and p.json()["h2h"] == {"you": 0, "them": 0, "played": 0}
    txt = p.text
    assert code not in txt and "60000" not in txt and "5172" not in txt and "friend_code" not in txt
    assert S.get(f"{B}/rf/players/ZZZZZZZZ", headers=a).status_code == 404
    M.rf_blocks.insert_one({"uid": ua, "bid": ub, "is_test": True})  # a blocks b: b cannot see a, a cannot see b
    try:
        apid = S.get(f"{B}/rf/players/me", headers=a).json()["pid"]
        assert S.get(f"{B}/rf/players/{pid}", headers=a).status_code == 404
        r = S.get(f"{B}/rf/players/{apid}", headers=b)
        assert r.status_code == 404 and r.json()["detail"] == "Player not found."
    finally:
        M.rf_blocks.delete_one({"uid": ua, "bid": ub, "is_test": True})


# Names
@pytest.mark.parametrize("bad", ["f.u.c.k", "Ch_tiya", "FUCK", "B1tch Queen", "ph u c k", "madarchod", "Bh0sdike"])
def test_name_abuse(bad):
    h, _ = guest()
    r = S.post(f"{B}/rf/profile/name", headers=h, json={"name": bad})
    assert r.status_code == 400 and r.json()["detail"] == "Please pick a different name.", (bad, r.text)


def test_name_ok_and_persist_account():
    h, uid = guest()
    assert S.post(f"{B}/rf/profile/name", headers=h, json={"name": "  Night   Owl  "}).json()["name"] == "Night Owl"
    assert S.get(f"{B}/rf/players/me", headers=h).json()["name"] == "Night Owl"
    a, ua = account()
    assert S.post(f"{B}/rf/profile/name", headers=a, json={"name": "TEST Renamed"}).status_code == 200
    assert S.get(f"{B}/me", headers=a).json()["name"] == "TEST Renamed"
    assert S.get(f"{B}/rf/players/me", headers=a).json()["name"] == "TEST Renamed"


# Rush/quest 409 before reached and once-only even after many other paid refs (eviction from paid_refs slice)
def test_rush_once_after_many_refs():
    h, uid = guest(coins=6000)
    day = S.get(f"{B}/rf/rush", headers=h).json()["day"]
    r = S.post(f"{B}/rf/quests/claim", headers=h, json={"id": "q_duel"})
    assert r.status_code == 409
    M.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"gems": 1, "is_test": True}}, upsert=True)
    assert S.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"}).status_code == 200
    c1 = prof(uid)["coins"]
    assert c1 == 6025
    for i in range(41):  # 41 freeze buys with rid (legit user actions that each record a paid ref)
        S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": f"e{i}"})
    c2 = prof(uid)["coins"]

    rr = S.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"})

    assert prof(uid)["coins"] == c2, "Bronze chest paid twice the same day after paid_refs slice evicted the rush ref"


# iter34: 5-way parallel rush and quest claims pay once
def test_parallel_claims_once():
    h, uid = guest(coins=0)
    day = S.get(f"{B}/rf/rush", headers=h).json()["day"]
    M.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"gems": 15, "wins": 1, "sprints": 1, "correct": 30, "is_test": True}}, upsert=True)
    with cf.ThreadPoolExecutor(10) as ex:
        rs = list(ex.map(lambda x: requests.post(f"{B}/rf/rush/claim", headers=h, json={"id": "15"}), range(5)))
        qs = list(ex.map(lambda x: requests.post(f"{B}/rf/quests/claim", headers=h, json={"id": "q_duel"}), range(5)))
    assert sorted(r.status_code for r in rs) == [200, 409, 409, 409, 409] and sorted(r.status_code for r in qs) == [200, 409, 409, 409, 409]  # a repeat says "already claimed"
    p = prof(uid)
    assert p["coins"] == 250 and p["diamonds"].get("gold", 0) == 1, p
    assert [c for c in S.get(f"{B}/rf/rush", headers=h).json()["chests"] if c["n"] == 15][0]["claimed"] is True
    assert [q for q in S.get(f"{B}/rf/quests", headers=h).json()["items"] if q["id"] == "q_duel"][0]["claimed"] is True


# iter34: quest once after 41 paid refs; old buy rid never charges again
def test_quest_and_old_rid_once_after_many_refs():
    h, uid = guest(coins=6000)
    day = S.get(f"{B}/rf/rush", headers=h).json()["day"]
    M.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"sprints": 1, "is_test": True}}, upsert=True)
    assert S.post(f"{B}/rf/quests/claim", headers=h, json={"id": "q_sprint"}).status_code == 200
    for i in range(42):
        S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": f"r{i}"})
    c = prof(uid)["coins"]
    assert c == 6030 - 42 * 120
    S.post(f"{B}/rf/quests/claim", headers=h, json={"id": "q_sprint"})
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": "r0"})
    assert prof(uid)["coins"] == c and prof(uid)["freezes"] == 42


# iter34: parallel same rid charges once; failed buy (no coins) frees the rid
def test_parallel_same_rid_and_failed_rid_reuse():
    h, uid = guest(coins=500)
    # Phase 34d: the 5 buys race on the app server itself (not through the preview ingress, whose occasional 502 under a
    # busy suite made this flaky), released together by a barrier so they truly overlap; any failure says what it got.
    gate = threading.Barrier(5)

    def buy(_):
        gate.wait(timeout=10)
        return requests.post(f"{LOCAL}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": "same"}, timeout=30)
    with cf.ThreadPoolExecutor(5) as ex:
        rs = list(ex.map(buy, range(5)))
    assert all(r.status_code == 200 for r in rs), [(r.status_code, r.text[:120]) for r in rs]
    assert prof(uid)["coins"] == 380 and prof(uid)["freezes"] == 1
    h2, uid2 = guest(coins=50)
    assert S.post(f"{B}/rf/shop/buy", headers=h2, json={"id": "streak_freeze", "rid": "k"}).status_code == 409
    M.rf_profiles.update_one({"uid": uid2}, {"$set": {"coins": 200}})
    assert S.post(f"{B}/rf/shop/buy", headers=h2, json={"id": "streak_freeze", "rid": "k"}).status_code == 200
    assert prof(uid2)["coins"] == 80


# iter34: Shiitake allowed
@pytest.mark.parametrize("ok", ["Shiitake", "Scunthorpe", "Harshit"])
def test_name_false_positive(ok):
    h, _ = guest()
    r = S.post(f"{B}/rf/profile/name", headers=h, json={"name": ok})
    assert r.status_code == 200 and r.json()["name"] == ok, r.text


# iter34: daily board rows always have pid
def test_board_rows_have_pid():
    h, _ = guest(prefix="t19")
    for ex_ in ("JEE", "NEET"):
        r = S.get(f"{B}/rf/daily/board", headers=h, params={"exam": ex_})
        assert r.status_code == 200, r.text
        d = r.json()
        rows = d.get("rows") or d.get("items") or d.get("top") or []
        assert all(x.get("pid") for x in rows if isinstance(x, dict)), [x for x in rows if not x.get("pid")][:3]
