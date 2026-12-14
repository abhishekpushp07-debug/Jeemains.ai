# Phase 30 decisions (root, CTO): (1) Dream for COMEDK and BITSAT: Rank World COMEDK marks / the COLLEGE WORLD BITSAT score
# are those Dreams' scores, each dream unlocks once, labels say estimate, guests merge once on sign-up, JEE Main unchanged.
# (2) Meri details gains the reference's optional COMEDK / BITSAT fields: old details load as before, older phones' saves keep
# them, the guest merge carries them. Via the public URL.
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
DETAILS = f"{BASE}/profile/rank-details"


def guest():
    g = "t30d" + uuid.uuid4().hex[:12]
    assert requests.get(f"{BASE}/rf/shop", headers={"X-Guest-Id": g}, timeout=30).status_code == 200
    return {"X-Guest-Id": g}, g


def sign_up(g, name):
    phone = next(p for p in (f"600000{random.randint(2000, 9999):04d}" for _ in range(200)) if not DB.accounts.find_one({"phone": p, "deleted_at": None}))
    r = requests.post(f"{BASE}/account/create", headers={"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"},
                      json={"name": name, "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g}, timeout=30)
    assert r.status_code == 201, r.text
    DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    return {"Authorization": f"Bearer {r.json()['token']}"}


def dream(exam, i, need, at):
    return {"id": f"{exam}-{i}", "exam": exam, "college": f"College {i}", "branch": "CSE", "need": need, "range": None, "note": "", "at": at}


def score(H, marks, at, exam=None):
    body = {"marks": marks, "at": at, **({"exam": exam} if exam else {})}
    r = requests.post(f"{BASE}/rank/dream/score", headers=H, json=body, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def test_points_are_named_per_exam_and_estimate():
    assert od.point(110, 1700000000000.0, "comedk") == {"id": "comedk-s1700000000000", "exam": "comedk", "score": 110.0, "max": 180, "raw": 110.0,
                                                        "rawMax": 180, "title": "Rank World COMEDK marks (estimate)", "at": 1700000000000.0}
    b = od.point(301, 1700000000001.0, "bitsat")
    assert b["max"] == 390 and b["id"] == "bitsat-s1700000000001" and b["title"].endswith("(estimate)")
    assert od.point(187.25, 1700000000123.0)["id"] == "s1700000000123"  # JEE Main exactly as Phase 29


def test_comedk_and_bitsat_unlock_once_each_and_leave_jee_alone():
    H, _ = guest()
    t = time.time() * 1000
    dreams = [dream("jee", 1, 200, t), dream("comedk", 1, 120, t), dream("bitsat", 1, 300, t)]
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": dreams, "base": []}, timeout=30)
    assert score(H, 100, t + 1, "comedk")["cheer"] == []
    c = score(H, 130, t + 2, "comedk")  # crosses the COMEDK dream only
    assert [d["id"] for d in c["cheer"]] == ["comedk-1"]
    assert score(H, 140, t + 3, "comedk")["cheer"] == []  # once per dream
    b = score(H, 310, t + 4, "bitsat")
    assert [d["id"] for d in b["cheer"]] == ["bitsat-1"] and score(H, 320, t + 5, "bitsat")["cheer"] == []
    j = score(H, 210, t + 6)  # JEE Main: the Phase 29 body, unchanged
    assert [d["id"] for d in j["cheer"]] == ["jee-1"]
    got = requests.get(f"{BASE}/rank/dream", headers=H, timeout=30).json()
    by = {e: [m["score"] for m in got["mocks"] if m["exam"] == e] for e in ("jee", "comedk", "bitsat")}
    assert by == {"jee": [210], "comedk": [140, 130, 100], "bitsat": [320, 310]}
    assert sorted(got["cheered"]) == ["bitsat-1", "comedk-1", "jee-1"]


def test_score_ranges_and_no_dream_no_point():
    H, _ = guest()
    t = time.time() * 1000
    for exam, bad in [("comedk", 181), ("comedk", -1), ("bitsat", 391), ("bitsat", -131), (None, 301), (None, -76)]:
        body = {"marks": bad, "at": t, **({"exam": exam} if exam else {})}
        assert requests.post(f"{BASE}/rank/dream/score", headers=H, json=body, timeout=30).status_code == 422, (exam, bad)
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream("jee", 2, 200, t)], "base": []}, timeout=30)
    assert score(H, 150, t + 1, "comedk") == {"mocks": [], "cheer": []}  # no COMEDK dream yet: nothing counts


def test_comedk_bitsat_points_merge_once_on_signup():
    H, g = guest()
    t = time.time() * 1000
    requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream("comedk", 3, 170, t), dream("bitsat", 3, 380, t)], "base": []}, timeout=30)
    score(H, 100, t + 1, "comedk")
    score(H, 250, t + 2, "bitsat")
    A = sign_up(g, "Tscheck Dreamother")
    got = requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()
    assert sorted((m["exam"], m["score"]) for m in got["mocks"]) == [("bitsat", 250), ("comedk", 100)]
    requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"}, timeout=30)
    assert len(requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()["mocks"]) == 2  # merged once


JEE = {"marks": "180", "pct": "", "rank": "", "level": "normal", "category": "GEN", "female": False, "pwd": False, "state": None}


def test_details_extra_fields_are_optional_and_kept():
    H, _ = guest()
    assert requests.get(DETAILS, headers=H, timeout=30).json() == {"jee": None, "at": 0}  # nothing saved: as Phase 22
    t = time.time() * 1000
    r = requests.put(DETAILS, headers=H, json={"jee": JEE, "at": t, "comedk": {"marks": "110", "rank": ""}, "bitsat": {"score": "280"}}, timeout=30)
    assert r.status_code == 200, r.text
    got = requests.get(DETAILS, headers=H, timeout=30).json()
    assert got["jee"] == JEE and got["comedk"] == {"marks": "110", "rank": ""} and got["bitsat"] == {"score": "280"}
    # an older phone (JEE Main only) saves: its JEE values win, the COMEDK / BITSAT parts stay
    requests.put(DETAILS, headers=H, json={"jee": {**JEE, "marks": "190"}, "at": t + 1}, timeout=30)
    got = requests.get(DETAILS, headers=H, timeout=30).json()
    assert got["jee"]["marks"] == "190" and got["comedk"]["marks"] == "110" and got["bitsat"]["score"] == "280"
    # cleared on purpose (sent as null): gone, and the answer has no key for it (old shape)
    requests.put(DETAILS, headers=H, json={"jee": JEE, "at": t + 2, "comedk": None, "bitsat": {"score": "280"}}, timeout=30)
    got = requests.get(DETAILS, headers=H, timeout=30).json()
    assert "comedk" not in got and got["bitsat"] == {"score": "280"}
    # an older phone's "Meri details hatao" removes everything
    requests.put(DETAILS, headers=H, json={"jee": None, "at": t + 3}, timeout=30)
    got = requests.get(DETAILS, headers=H, timeout=30).json()
    assert got["jee"] is None and "comedk" not in got and "bitsat" not in got


def test_details_extra_fields_are_checked():
    H, _ = guest()
    t = time.time() * 1000
    for part in [{"comedk": {"marks": "181", "rank": ""}}, {"comedk": {"marks": "", "rank": "0"}}, {"comedk": {"marks": "1.5", "rank": ""}},
                 {"bitsat": {"score": "391"}}, {"bitsat": {"score": "-131"}}]:
        assert requests.put(DETAILS, headers=H, json={"jee": None, "at": t, **part}, timeout=30).status_code == 422, part
    assert requests.put(DETAILS, headers=H, json={"jee": None, "at": t, "bitsat": {"score": "-20"}}, timeout=30).status_code == 200


def test_details_extra_fields_merge_with_the_guest():
    H, g = guest()
    t = time.time() * 1000
    requests.put(DETAILS, headers=H, json={"jee": None, "at": t, "comedk": {"marks": "", "rank": "4500"}, "bitsat": {"score": "300"}}, timeout=30)
    A = sign_up(g, "Tscheck Detailsother")
    got = requests.get(DETAILS, headers=A, timeout=30).json()
    assert got["comedk"] == {"marks": "", "rank": "4500"} and got["bitsat"] == {"score": "300"} and got["jee"] is None
