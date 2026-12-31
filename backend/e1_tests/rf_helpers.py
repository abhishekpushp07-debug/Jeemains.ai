import os, uuid, httpx
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
API = "http://localhost:8001/api"
_db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]


def registered(h):
    """Phase 71/118 rule (since 20 Dec): an offline round pays only a REGISTERED guest (POST /guest, 5 a network a day) and
    at most 6 paid offline rounds a day per network. Register THIS test's guest from its own made-up network and return
    headers that keep its offline rounds on that network, so the real limits are untouched (as p71_abuse does)."""
    ip = f"10.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}"
    gid = h["X-Guest-Id"]
    r = httpx.post(f"{API}/guest", json={"guest_id": gid, "exam": "JEE"}, headers={"X-Forwarded-For": ip})
    assert r.status_code == 200, r.text[:200]
    return {**h, "X-Forwarded-For": ip}


def age(sid, secs=60):
    """Time seam (own fixture rows only, as p97_helpers): since 20 Dec the server checks its own clock, so a round can't be
    answered faster than MIN_MS a card. A scripted round answers instantly, so it backdates THIS test's sprint start
    instead of really waiting."""
    _db["rf_sessions"].update_one({"id": sid}, {"$set": {"created_at": (datetime.now(timezone.utc) - timedelta(seconds=secs)).isoformat()}})
LOM = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def guest():
    return {"X-Guest-Id": f"rf-test-tscheck-{uuid.uuid4().hex[:10]}"}


def rid():
    return f"tscheck-{uuid.uuid4().hex}"


def sprint(c, h, picks=LOM, count=30):
    r = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": count, "request_id": rid(), "picks": picks})
    assert r.status_code == 200, r.text[:300]
    age(r.json()["id"])
    return r.json()


def finish(c, h, s, n=5):
    res = [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 900} for x in s["cards"][:n]]
    r = c.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json={"results": res})
    assert r.status_code == 200, r.text[:300]
    return r.json()
