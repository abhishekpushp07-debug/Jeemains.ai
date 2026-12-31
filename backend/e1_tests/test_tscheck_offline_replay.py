"""JRN-499 / JRN-500: offline sprint replay counts once; sign-up after offline carries once (HTTP against running server)."""
import os
import random
import sys
import uuid
from datetime import datetime, timezone

import httpx
from pymongo import MongoClient

B = "http://localhost:8001/api"
sys.path.insert(0, os.path.dirname(__file__))
from rf_helpers import registered  # noqa: E402
DB = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]


def _env():
    p = "/app/backend/.env"
    for line in open(p):
        if "=" in line:
            k, v = line.strip().split("=", 1)
            os.environ.setdefault(k, v.strip('"'))


_env()
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def batch():
    cards = list(DB["content_cards"].find({"wc.served": True, "wc.links": {"$regex": "^jee-"}}, {"_id": 0, "id": 1, "answer": 1}).limit(6))
    assert len(cards) == 6
    res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 4000} for c in cards[:5]]
    res.append({"card_id": cards[5]["id"], "outcome": "incorrect", "choice": (cards[5]["answer"] + 1) % 4, "ms": 5000})
    return {"request_id": "tscheck-off-" + uuid.uuid4().hex[:12], "exam": "JEE", "card_ids": [c["id"] for c in cards],
            # played just now: the server pays offline rounds played within the last 7 days only (a fixed date aged out)
            "results": res, "played_at": datetime.now(timezone.utc).isoformat()}


def prof(h):
    r = httpx.get(f"{B}/rf/profile", headers=h)
    assert r.status_code == 200, r.text
    p = r.json()
    return p["coins"], p["xp"], p["streak"], p["sessions"]


def test_replay_counts_once():
    h = registered({"X-Guest-Id": "t19tscheck" + uuid.uuid4().hex[:10]})
    b = batch()
    r1 = httpx.post(f"{B}/rf/sessions/offline", headers=h, json=b)
    assert r1.status_code == 200, r1.text
    once = prof(h)
    assert once[3] == 1 and (once[0] > 0 or once[1] > 0), once
    r2 = httpx.post(f"{B}/rf/sessions/offline", headers=h, json=b)
    assert r2.status_code == 200 and r2.json() == r1.json()
    assert prof(h) == once


def test_signup_after_offline_carries_once():
    gid = "t19tscheck" + uuid.uuid4().hex[:10]
    g = registered({"X-Guest-Id": gid})
    for _ in range(2):
        assert httpx.post(f"{B}/rf/sessions/offline", headers=g, json=batch()).status_code == 200
    gc, gx, _, gs = prof(g)
    for _ in range(5):
        phone = "60000003" + f"{random.randint(0, 99):02d}"
        r = httpx.post(f"{B}/account/create", json={"name": "tscheck Merge", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid})
        if r.status_code != 409:
            break
    assert r.status_code in (200, 201), r.text
    DB["accounts"].update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    a = {"Authorization": "Bearer " + r.json()["token"]}
    after = prof(a)
    assert after[3] == 2 and after[0] >= gc and after[1] >= gx, (after, gc, gx)
    m = httpx.post(f"{B}/account/merge", headers=a, json={"guest_id": gid, "exam": "JEE"})
    assert m.status_code == 200 and m.json().get("merged") is False, m.text
    assert prof(a) == after
