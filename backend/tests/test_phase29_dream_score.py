# Phase 29 follow-up: the Dream score (saved Meri details / Rank World marks), its chart points, the crossing rule and
# "Dream Unlocked" firing once, plus the guest merge of points. Via the public URL.
import os
import random
import time
import uuid

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

from features.rank import dream as od

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]


def guest():
    g = "t29s" + uuid.uuid4().hex[:12]
    assert requests.get(f"{BASE}/rf/shop", headers={"X-Guest-Id": g}, timeout=30).status_code == 200
    return {"X-Guest-Id": g}, g


def dream(i, need, at):
    return {"id": f"jee-{i}", "exam": "jee", "college": f"NIT {i}", "branch": "CSE", "need": need, "range": None, "note": "", "at": at}


def score(H, marks, at):
    r = requests.post(f"{BASE}/rank/dream/score", headers=H, json={"marks": marks, "at": at}, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def test_crossing_rule_unit():
    d = [dream(1, 150, 10), dream(2, 200, 10), dream(3, 120, 50)]
    assert [x["id"] for x in od.crossed(d, [], 160, 20)] == ["jee-1"]  # jee-3 was picked after this score was saved
    assert [x["id"] for x in od.crossed(d, [], 210, 60)] == ["jee-2", "jee-1", "jee-3"]  # hardest first
    assert od.crossed(d, ["jee-1", "jee-2", "jee-3"], 290, 60) == []
    assert od.point(187.25, 1700000000123.0) == {"id": "s1700000000123", "exam": "jee", "score": 187.2, "max": 300, "raw": 187.2,
                                                 "rawMax": 300, "title": "Saved marks (estimate)", "at": 1700000000123.0}


def test_score_counts_only_once_a_dream_is_set():
    H, _ = guest()
    assert score(H, 150, 1000) == {"mocks": [], "cheer": []}
    assert requests.get(f"{BASE}/rank/dream", headers=H, timeout=30).json()["mocks"] == []


def test_each_save_is_a_point_and_cheer_fires_once():
    H, _ = guest()
    t = time.time() * 1000
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(1, 180, t), dream(2, 220, t)], "base": []}, timeout=30)
    a = score(H, 150, t + 1)
    assert a["cheer"] == [] and [m["score"] for m in a["mocks"]] == [150] and a["mocks"][0]["title"].endswith("(estimate)")
    b = score(H, 185, t + 2)  # crosses NIT 1 only
    assert [d["id"] for d in b["cheer"]] == ["jee-1"] and [m["score"] for m in b["mocks"]] == [185, 150]
    c = score(H, 190, t + 3)  # still above NIT 1: no second celebration
    assert c["cheer"] == []
    d = score(H, 170, t + 4)  # drops below, then crosses again: still once per dream college
    e = score(H, 200, t + 5)
    assert d["cheer"] == [] and e["cheer"] == []
    f = score(H, 230, t + 6)  # now NIT 2
    assert [x["id"] for x in f["cheer"]] == ["jee-2"]
    assert score(H, 230, t + 6)["cheer"] == [] and len(score(H, 230, t + 6)["mocks"]) == 6  # the same save twice: one point
    got = requests.get(f"{BASE}/rank/dream", headers=H, timeout=30).json()
    assert sorted(got["cheered"]) == ["jee-1", "jee-2"] and [m["score"] for m in got["mocks"]][:2] == [230, 200]


def test_parallel_saves_fire_once():
    import concurrent.futures as cf
    H, _ = guest()
    t = time.time() * 1000
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(5, 100, t)], "base": []}, timeout=30)
    with cf.ThreadPoolExecutor(5) as ex:
        outs = list(ex.map(lambda k: score(H, 150 + k, t + 10 + k), range(5)))
    assert sum(len(o["cheer"]) for o in outs) == 1


def test_points_join_the_account_once_on_signup():
    H, g = guest()
    t = time.time() * 1000
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(7, 250, t)], "base": []}, timeout=30)
    score(H, 160, t + 1)
    score(H, 170, t + 2)
    phone = next(p for p in (f"600000{random.randint(2000, 9999):04d}" for _ in range(200)) if not DB.accounts.find_one({"phone": p, "deleted_at": None}))
    r = requests.post(f"{BASE}/account/create", headers={"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"},
                      json={"name": "Tscheck Dreamscore", "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g}, timeout=30)
    assert r.status_code == 201, r.text
    DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    A = {"Authorization": f"Bearer {r.json()['token']}"}
    got = requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()
    assert [m["score"] for m in got["mocks"]] == [170, 160] and [d["id"] for d in got["dreams"]] == ["jee-7"]
    requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"}, timeout=30)
    assert len(requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()["mocks"]) == 2  # merged once
    assert requests.get(f"{BASE}/rank/dream/cheer.m4a", timeout=30).status_code == 200
