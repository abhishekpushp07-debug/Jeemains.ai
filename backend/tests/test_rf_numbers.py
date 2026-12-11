# Rapid Fire Phase 3: how many guests and players (rf_numbers.py). On a test database of its own the numbers are
# read before and after adding known guests and paid matches, so only the change is checked (nothing is deleted, so
# earlier runs stay there). On the real server only what writes nothing: the page's headers, closed doors, and the
# CEO answer's shape and totals against the database itself.
import asyncio
import hashlib
import os
import secrets
import sys
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import AsyncMongoClient, MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV = dotenv_values("/app/backend/.env")
TOKEN = os.environ.get("CEO_API_TOKEN") or ENV.get("CEO_API_TOKEN")
if TOKEN:
    os.environ.setdefault("CEO_API_TOKEN", TOKEN)
import rf_numbers  # noqa: E402

BASE = "http://localhost:8001/api"
IST = timezone(timedelta(hours=5, minutes=30))


@pytest.fixture()
def app():
    name = f"{ENV['DB_NAME']}_t_rf_numbers"
    sync = MongoClient(ENV["MONGO_URL"])[name]
    token = secrets.token_urlsafe(32)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "who": "te***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})

    @asynccontextmanager
    async def life(a):
        a.include_router(rf_numbers.make_router(AsyncMongoClient(ENV["MONGO_URL"])[name]), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, {"Cookie": f"jl_owner={token}"}, sync


def ist_day(ts: float) -> str:
    return datetime.fromtimestamp(ts, IST).date().isoformat()


def row(body, day):
    return next(r for r in body["rows"] if r["date"] == day)


def test_owner_door_needs_owner(app):
    client, _, _ = app
    assert client.get("/api/owner/rapid/data").status_code == 401
    assert client.get("/api/owner/rapid/data", headers={"Cookie": "jl_owner=not-a-session"}).status_code == 401


def test_owner_14_days_today_last(app):
    client, cookie, _ = app
    r = client.get("/api/owner/rapid/data", headers=cookie)
    assert r.status_code == 200 and "no-store" in r.headers["cache-control"]
    b = r.json()
    assert b["who"] == "te***@test" and len(b["rows"]) == 14
    assert b["to"] == datetime.now(IST).date().isoformat() == b["rows"][-1]["date"] and b["from"] == b["rows"][0]["date"]
    assert set(b["totals"]) == {"guests", "seen_1d", "seen_7d", "seen_30d", "guests_played"}
    assert set(b["rows"][0]) == {"date", "new_guests", "guest_players", "guest_matches", "student_players", "jee_players", "neet_players"}


def test_counts_change_by_exactly_what_was_added(app):
    client, cookie, sync = app
    now, run = time.time() - 120, secrets.token_hex(4)
    if ist_day(now) != ist_day(time.time()) or ist_day(now - 86400 - 120) == ist_day(now):
        pytest.skip("too close to India's midnight")
    today, yesterday = ist_day(now), ist_day(now - 86400)
    before = client.get("/api/owner/rapid/data", headers=cookie).json()
    utc = datetime.now(timezone.utc)
    ga, gb, gc = (f"guest-{run}{x}" for x in "abc")
    sync.rf_guests.insert_many([
        {"_id": ga, "n": 1, "digest": run + "a", "created_at": utc - timedelta(minutes=5), "seen_at": utc},
        {"_id": gb, "n": 2, "digest": run + "b", "created_at": utc - timedelta(minutes=5), "seen_at": utc},
        {"_id": gc, "n": 3, "digest": run + "c", "created_at": utc - timedelta(days=10), "seen_at": utc - timedelta(days=3)},
    ])
    real, tester = str(uuid.uuid4()), str(uuid.uuid4())
    sync.rf_profiles.insert_one({"uid": tester, "name": f"TEST rf numbers {run}"})
    sync.rf_awards.insert_many([
        {"uid": ga, "ref": f"m1-{run}", "ts": now, "reward": {"coins": 5}},
        {"uid": ga, "ref": f"m2-{run}", "ts": now, "reward": {"coins": 5}},
        {"uid": gb, "ref": f"m3-{run}", "ts": now},  # not paid: not counted
        {"uid": gc, "ref": f"m4-{run}", "ts": now - 86400, "reward": {"coins": 5}},
        {"uid": real, "ref": f"m1-{run}", "ts": now, "reward": {"coins": 5}},
        {"uid": real, "ref": f"m5-{run}", "ts": now, "reward": {"coins": 5}, "exam": "NEET"},  # the same student, in NEET too
        {"uid": tester, "ref": f"m1-{run}", "ts": now, "reward": {"coins": 5}},  # TEST name: left out by default
    ])
    after = client.get("/api/owner/rapid/data", headers=cookie).json()
    delta = {k: after["totals"][k] - before["totals"][k] for k in after["totals"]}
    assert delta == {"guests": 3, "seen_1d": 2, "seen_7d": 3, "seen_30d": 3, "guests_played": 2}, delta
    t0, t1 = row(before, today), row(after, today)
    assert {k: t1[k] - t0[k] for k in t1 if k != "date"} == {"new_guests": 2, "guest_players": 1, "guest_matches": 2, "student_players": 1,
                                                          "jee_players": 2, "neet_players": 1}
    y0, y1 = row(before, yesterday), row(after, yesterday)
    assert {k: y1[k] - y0[k] for k in y1 if k != "date"} == {"new_guests": 0, "guest_players": 1, "guest_matches": 1, "student_players": 0,
                                                          "jee_players": 1, "neet_players": 0}
    assert run not in str(after) and "digest" not in str(after)  # counts only: no guest id or secret

    if not TOKEN:
        pytest.skip("CEO_API_TOKEN not available")
    auth = {"Authorization": f"Bearer {TOKEN}"}
    plain = client.get("/api/ceo/rapid/guests", params={"from": yesterday, "to": today}, headers=auth).json()
    tests = client.get("/api/ceo/rapid/guests", params={"from": yesterday, "to": today, "include_test": 1}, headers=auth).json()
    assert [r["date"] for r in plain["rows"]] == [yesterday, today] and plain["totals"] == after["totals"]
    assert row(plain, today) == t1
    assert row(tests, today)["student_players"] - row(plain, today)["student_players"] >= 1


def test_ceo_needs_token(app):
    client, _, _ = app
    assert client.get("/api/ceo/rapid/guests").status_code == 401
    assert client.get("/api/ceo/rapid/guests", headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_real_server_page_and_doors():
    r = requests.get(f"{BASE}/owner/rapid", timeout=20)
    assert r.status_code == 200 and 'data-testid="rapid-page"' in r.text
    csp = r.headers["content-security-policy"]
    assert "script-src 'nonce-" in csp and "frame-ancestors 'none'" in csp and r.headers["x-frame-options"] == "DENY"
    assert "no-store" in r.headers["cache-control"] and r.headers["x-robots-tag"] == "noindex"
    assert requests.get(f"{BASE}/owner/rapid/data", timeout=20).status_code == 401
    assert requests.get(f"{BASE}/ceo/rapid/guests", timeout=20).status_code == 401


def test_real_server_ceo_matches_database():
    if not TOKEN:
        pytest.skip("CEO_API_TOKEN not available")
    real = MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
    r = requests.get(f"{BASE}/ceo/rapid/guests", headers={"Authorization": f"Bearer {TOKEN}"}, timeout=30)
    assert r.status_code == 200 and "no-store" in r.headers["cache-control"]
    b = r.json()
    assert len(b["rows"]) == 30 and b["rows"][-1]["date"] == b["to"]
    assert b["totals"]["guests"] == real.rf_guests.count_documents({})
    played = list(real.rf_awards.aggregate([{"$match": {"uid": {"$regex": "^guest-"}, "reward": {"$exists": True}}},
                                            {"$group": {"_id": "$uid"}}, {"$count": "n"}]))
    assert b["totals"]["guests_played"] == (played[0]["n"] if played else 0)
    assert all(r["guest_players"] <= r["guest_matches"] for r in b["rows"])  # each guest who played finished a match
    assert "digest" not in r.text and "guest-" not in r.text


def test_students_filter_leaves_test_names_out():
    db = AsyncMongoClient(ENV["MONGO_URL"])[f"{ENV['DB_NAME']}_t_rf_numbers"]
    plain, withtest = asyncio.run(rf_numbers.students(db)), asyncio.run(rf_numbers.students(db, 1))
    assert plain["$regex"] == withtest["$regex"] == rf_numbers.WEBSITE_ID and "$nin" in plain and "$nin" not in withtest
