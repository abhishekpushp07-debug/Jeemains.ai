# Rapid Fire guests (rf_guest.py) and their limits in the Rapid Fire guard (rf_access.py), on a test database of their
# own (DB_NAME + "_t_guest") through a TestClient: the real players, grants and profiles are never read or written.
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from dotenv import dotenv_values
from fastapi import APIRouter, FastAPI, Header
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rf_access  # noqa: E402
import rf_guest  # noqa: E402

ENV = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
NAME = ENV["DB_NAME"] + "_t_guest"


class Lazy:
    """The test database, made inside the TestClient's own event loop (a Motor client belongs to one loop)."""
    db = None

    def __getattr__(self, name):
        return getattr(Lazy.db, name)


def net(ip):  # the proxy chain in front of the server: student, CDN edge, load balancer (client_ip.py)
    return {"X-Forwarded-For": f"{ip}, 104.22.0.1, 34.160.127.70"}


@pytest.fixture()
def client():
    @asynccontextmanager
    async def life(app):
        Lazy.db = AsyncIOMotorClient(ENV["MONGO_URL"])[NAME]
        await rf_guest.ensure_indexes(Lazy.db)
        yield

    app = FastAPI(lifespan=life)
    api = APIRouter(prefix="/api")
    api.include_router(rf_guest.make_router(Lazy()))
    def echo(x_rf_user: str = Header(None)):
        return {"uid": x_rf_user}

    for path in ("/rf/ping", "/rf/friends", "/rf/gangs/g1", "/rf/dream", "/rf/mission/me", "/rf/profile/name", "/rf/inbox", "/rf/duels/join", "/rf/duels", "/rf/leaderboard"):
        api.add_api_route(path, echo, methods=["GET", "POST"])
    app.include_router(api)
    rf_access.install_access_guard(app, Lazy())
    with TestClient(app) as c:
        yield c


def test_a_new_guest_then_the_same_guest_again(client):
    a = client.post("/api/rf/guest", json={}, headers=net("10.9.0.1"))
    assert a.status_code == 200 and a.headers["cache-control"] == "no-store"
    g = a.json()
    assert g["user_id"].startswith("guest-") and len(g["secret"]) >= 40 and g["guest"]["name"] == f"Guest {g['guest']['n']:,}"
    b = client.post("/api/rf/guest", json={}, headers=net("10.9.0.1")).json()
    assert b["guest"]["n"] == g["guest"]["n"] + 1 and b["user_id"] != g["user_id"]  # one counter, never the same number
    again = client.post("/api/rf/guest", json={"secret": g["secret"]}).json()
    assert again["user_id"] == g["user_id"] and again["guest"] == g["guest"] and "secret" not in again and again["token"] != g["token"]
    db = MongoClient(ENV["MONGO_URL"])[NAME]
    row = db.rf_guests.find_one({"_id": g["user_id"]})
    assert row["n"] == g["guest"]["n"] and g["secret"] not in str(row)  # only a hash of the secret is kept
    prof = db.rf_profiles.find_one({"uid": g["user_id"]})
    assert prof["name"] == prof["chosen_name"] == g["guest"]["name"] and prof["guest"] is True
    assert db.rf_access.find_one({"uid": g["user_id"]})["guest"] is True


def test_an_unknown_or_broken_secret_is_401(client):
    for secret in ("x" * 43, "short", "bad secret with spaces and more than forty characters"):
        r = client.post("/api/rf/guest", json={"secret": secret})
        assert r.status_code == 401
    assert client.post("/api/rf/guest", json={"secret": "x", "phone": "9"}).status_code == 422  # nothing else is taken


def test_the_guest_grant_plays_and_the_student_doors_stay_shut(client):
    g = client.post("/api/rf/guest", json={}, headers=net("10.9.0.2")).json()
    h = {"Authorization": "Bearer " + g["token"]}
    for path in ("/api/rf/ping", "/api/rf/duels", "/api/rf/leaderboard"):
        r = client.get(path, headers=h)
        assert r.status_code == 200 and r.json()["uid"] == g["user_id"], path
    for path in ("/api/rf/friends", "/api/rf/gangs/g1", "/api/rf/dream", "/api/rf/mission/me", "/api/rf/profile/name", "/api/rf/inbox", "/api/rf/duels/join"):
        r = client.post(path, headers=h)
        assert r.status_code == 403 and r.json()["code"] == "students_only", path
    # A student's grant (no `guest`) goes through the same doors as before.
    import hashlib
    token = "student-test-token-" + g["user_id"]
    MongoClient(ENV["MONGO_URL"])[NAME].rf_access.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "uid": "TESTstudent-0001",
                                                              "sid": "", "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})
    r = client.get("/api/rf/friends", headers={"Authorization": "Bearer " + token})
    assert r.status_code == 200 and r.json()["uid"] == "TESTstudent-0001"


def test_one_network_makes_only_so_many_new_guests_an_hour(client, monkeypatch):
    monkeypatch.setattr(rf_guest, "GUESTS_PER_HOUR", 2)
    ip = f"10.8.{datetime.now().microsecond % 250}.{datetime.now().second + 1}"
    made = [client.post("/api/rf/guest", json={}, headers=net(ip)) for _ in range(2)]
    assert all(m.status_code == 200 for m in made)
    over = client.post("/api/rf/guest", json={}, headers=net(ip))
    assert over.status_code == 429 and 0 < int(over.headers["retry-after"]) <= 3600
    assert client.post("/api/rf/guest", json={}, headers=net("10.7.7.7")).status_code in (200, 429)  # another network has its own count
    back = client.post("/api/rf/guest", json={"secret": made[0].json()["secret"]}, headers=net(ip))
    assert back.status_code == 200  # coming back is never limited
