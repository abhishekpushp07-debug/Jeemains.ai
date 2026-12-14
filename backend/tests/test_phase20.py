"""Phase 20 wallet, equip, rush/quests, names and profile privacy through the API. Throwaway "t20…" guests only; coins and
diamonds are given to those throwaway profiles directly (test data, marked is_test)."""
import concurrent.futures as cf
import uuid

import pymongo
import requests
from dotenv import dotenv_values

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
S = requests.Session()
PRICES = {"streak_freeze": 120, "frame_gold": 250, "frame_neon": 400, "frame_fire": 650, "frame_diamond": 1200, "entry_rocket": 300, "entry_lightning": 500, "entry_tornado": 600,
          "entry_supercar": 800, "entry_meteor": 900, "entry_crown": 1500, "entry_dragon": 1800, "entry_phoenix": 2000, "entry_galaxy": 2500, "entry_blackhole": 3000,
          "theme_inferno": 350, "theme_ocean": 350, "theme_gold": 900, "av_photon": 300, "av_atom": 300, "av_ninja": 400, "av_rocket": 400, "av_thunder": 700, "av_crystal": 700,
          "av_samurai": 800, "av_ice": 800, "av_phoenix": 1500, "av_dragon": 1500, "av_galaxy": 2000, "av_nova": 2000}


def guest(coins=0, gems=None):
    g = "t20" + uuid.uuid4().hex[:12]
    h = {"X-Guest-Id": g}
    S.get(f"{B}/rf/shop", headers=h)
    M.rf_profiles.update_one({"uid": "g:" + g}, {"$set": {"coins": coins, "diamonds": gems or {}, "is_test": True}}, upsert=True)
    return h, "g:" + g


def coins(uid):
    return M.rf_profiles.find_one({"uid": uid}).get("coins", 0)


def test_catalog_prices_and_every_buy_once():
    h, uid = guest(coins=40000)
    items = {i["id"]: i for i in S.get(f"{B}/rf/shop", headers=h).json()["items"]}
    assert len([i for i in items.values() if i["slot"] == "avatar"]) == 18 and "av_panda" not in items and "av_einstein" not in items
    assert all(items[k]["price"] == v for k, v in PRICES.items())
    spent = 0
    for k, v in PRICES.items():  # 30 buys, each charged once at the catalog price
        before = coins(uid)
        assert S.post(f"{B}/rf/shop/buy", headers=h, json={"id": k}).status_code == 200, k
        assert before - coins(uid) == v
        spent += v
    again = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_gold"})
    assert again.status_code == 409 and again.json()["detail"] == "You already own this."
    free = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "entry_spark"})
    assert free.json()["detail"] == "You already own this. It is free for everyone."
    assert coins(uid) == 40000 - spent and M.rf_profiles.find_one({"uid": uid})["freezes"] == 1


def test_parallel_buys_and_short_wallet():
    h, uid = guest(coins=1000)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = [r.status_code for r in ex.map(lambda _: requests.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_neon"}), range(5))]
    assert codes.count(200) == 1 and coins(uid) == 600
    with cf.ThreadPoolExecutor(5) as ex:  # the same freeze buy retried 5 times at once (one rid): one charge
        list(ex.map(lambda _: requests.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": "r1"}), range(5)))
    assert coins(uid) == 480 and M.rf_profiles.find_one({"uid": uid})["freezes"] == 1
    S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze"})  # stackable
    assert M.rf_profiles.find_one({"uid": uid})["freezes"] == 2
    r = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "frame_diamond"})
    assert r.json()["detail"] == "Not enough coins — you need 1200. Earn more in sprints and duels." and coins(uid) == 360
    g = S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "av_ruby"})
    assert g.json()["detail"] == "Not enough diamonds. You need 8 Red, 2 Blue. Win them with Phoenix streaks."
    assert min(coins(uid), 0) == 0


def test_gems_equip_unequip():
    h, uid = guest(gems={"red": 8, "blue": 2})
    with cf.ThreadPoolExecutor(5) as ex:
        codes = [r.status_code for r in ex.map(lambda _: requests.post(f"{B}/rf/shop/buy", headers=h, json={"id": "av_ruby"}), range(5))]
    p = M.rf_profiles.find_one({"uid": uid})
    assert codes.count(200) == 1 and p["diamonds"]["red"] == 0 and p["diamonds"]["blue"] == 0
    assert S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "frame_gold"}).json()["detail"] == "Buy this item first."
    assert S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "av_galaxy"}).json()["detail"] == "Buy this avatar first."
    look = S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "av_ruby"}).json()["look"]
    assert look["avatar"] == "av_ruby"
    S.post(f"{B}/rf/shop/equip", headers=h, json={"id": "entry_spark"})
    assert S.get(f"{B}/rf/shop", headers=h).json()["look"]["entry"] == "entry_spark"
    assert S.post(f"{B}/rf/shop/equip", headers=h, json={"id": None, "slot": "entry"}).json()["look"]["entry"] is None
    v = S.get(f"{B}/rf/vault", headers=h).json()
    assert v["total"] == 10 and [r["label"] for r in v["rows"]][0] == "Red Diamond"


def test_rush_and_quests_once_per_day():
    h, uid = guest()
    day = S.get(f"{B}/rf/rush", headers=h).json()["day"]
    assert S.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"}).status_code == 409
    M.rf_day_stats.update_one({"_id": f"{uid}:{day}"}, {"$set": {"gems": 15, "sprints": 1, "correct": 25, "wins": 1, "is_test": True}}, upsert=True)
    with cf.ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda c: requests.post(f"{B}/rf/rush/claim", headers=h, json={"id": c}), ["1", "1", "3", "6", "10", "15", "15", "6"]))
        list(ex.map(lambda q: requests.post(f"{B}/rf/quests/claim", headers=h, json={"id": q}), ["q_sprint", "q_sprint", "q_correct", "q_duel", "q_duel"]))
    p = M.rf_profiles.find_one({"uid": uid})
    assert p["coins"] == 25 + 50 + 80 + 120 + 200 + 30 + 40 + 50 and p.get("freezes") == 1 and p["diamonds"].get("blue") == 1 and p["diamonds"].get("gold") == 1
    assert all(c["claimed"] for c in S.get(f"{B}/rf/rush", headers=h).json()["chests"])


def test_names_and_profile_privacy():
    h, uid = guest()
    assert S.post(f"{B}/rf/profile/name", headers=h, json={"name": "   "}).json()["detail"] == "Name required."
    assert S.post(f"{B}/rf/profile/name", headers=h, json={"name": "F*ck Boy"}).json()["detail"] == "Please pick a different name."
    assert S.post(f"{B}/rf/profile/name", headers=h, json={"name": "  Riya   Sharma  the very long topper name  "}).json()["name"] == "Riya Sharma the very lon"
    a = {"Authorization": "Bearer " + S.post(f"{B}/account/signin", json={"phone": T.phone(4), "pin": T.pin(4)}).json()["token"]}
    pid = S.get(f"{B}/rf/friends/code/{S.get(f'{B}/rf/friends/code', headers=a).json()['code']}", headers=a).json()["pid"]
    r = S.get(f"{B}/rf/players/{pid}", headers=h)
    body = r.text
    assert r.status_code == 200 and T.phone(4) not in body and "code" not in r.json() and "phone" not in body and "pin" not in body.lower()
    assert r.json()["friend"] is False and r.json()["stats"]["matches"] >= 0
    M.rf_blocks.insert_one({"uid": "a:" + M.accounts.find_one({"phone": T.phone(4)})["_id"].__str__(), "bid": uid, "is_test": True})
    b = S.get(f"{B}/rf/players/{pid}", headers=h)
    assert b.status_code == 404 and b.json()["detail"] == "Player not found."
    M.rf_blocks.delete_one({"bid": uid, "is_test": True})  # this test's own block row only


def test_chest_never_pays_twice_after_many_other_payments():
    from features.daily.clock import day_of
    import time as _t
    h, uid = guest(coins=10000)
    M.rf_day_stats.update_one({"_id": f"{uid}:{day_of(_t.time())}"}, {"$set": {"gems": 1}}, upsert=True)
    assert S.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"}).status_code == 200
    for k in range(45):  # many later once-only payments must not push the chest's claim out
        S.post(f"{B}/rf/shop/buy", headers=h, json={"id": "streak_freeze", "rid": f"x{k}"})
    before = coins(uid)
    S.post(f"{B}/rf/rush/claim", headers=h, json={"id": "1"})
    assert coins(uid) == before
