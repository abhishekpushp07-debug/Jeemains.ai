# Contacts A2: the CEO dashboard's GET /api/ceo/contacts (contacts_ceo.py). On the contacts test database, the numbers
# are counted for this run's students only (the `who` filter), so earlier runs (kept: nothing is deleted) do not change
# them. On the real server only what writes nothing: closed doors and the answer's shape.
import asyncio
import os
import secrets
import sys
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime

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
import contacts  # noqa: E402
import contacts_ceo  # noqa: E402
import social  # noqa: E402
from rf_access import rf_user  # noqa: E402

BASE = "http://localhost:8001/api"
NAME = f"{ENV['DB_NAME']}_t_contacts"
pytestmark = pytest.mark.skipif(not TOKEN, reason="CEO_API_TOKEN not available")


@pytest.fixture()
def app():
    sync = MongoClient(ENV["MONGO_URL"])[NAME]
    holder = {}

    @asynccontextmanager
    async def life(a):
        db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
        holder["db"] = db
        await contacts.ensure_indexes(db)
        a.include_router(contacts.make_router(db, rf_user), prefix="/api")
        a.include_router(contacts_ceo.make_router(db), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, sync, holder


def mobile():
    return f"9{secrets.randbelow(10**9):09d}"


def test_counts_for_this_run(app):
    client, sync, holder = app
    a, b, c = (str(uuid.uuid4()) for _ in range(3))
    shared, a1, c1, b1 = mobile(), mobile(), mobile(), mobile()
    star = str(uuid.uuid4())
    hashed = asyncio.run(social.phone_hash(AsyncMongoClient(ENV["MONGO_URL"])[NAME], shared))
    sync.rf_profiles.insert_one({"uid": star, "pid": social.make_pid(star), "name": f"Star {shared[-4:]}", "phone_hash": hashed})
    for uid, numbers in ((a, [shared, a1]), (b, [shared, b1]), (c, [shared, c1])):
        h = {"X-RF-User": uid}
        assert client.post("/api/rf/contacts/consent", json={"version": contacts.VERSION, "platform": "android"}, headers=h).status_code == 200
        assert client.post("/api/rf/contacts/batch", json={"version": contacts.VERSION, "platform": "android",
                                                            "contacts": [{"number": n, "name": "Saved"} for n in numbers]}, headers=h).json()["kept"] == 2
    time.sleep(0.01)
    assert client.post("/api/rf/contacts/stop", headers={"X-RF-User": b}).json() == {"wiped": 2}
    today = datetime.now(contacts.IST).strftime("%Y-%m-%d")
    out = asyncio.run(contacts_ceo.numbers(AsyncMongoClient(ENV["MONGO_URL"])[NAME], [today], {"$in": [a, b, c]}, 10))
    assert out["totals"] == {"students_yes": 2, "students_stopped": 1, "contacts_kept": 4, "numbers": 3, "numbers_on_jeelive": 1}, out["totals"]
    assert out["rows"] == [{"date": today, "yes": 3, "stops": 1, "contacts_added": 6, "students_sent": 3}], out["rows"]
    top = out["top"]
    assert top[0] == {"number": shared, "students": 2, "student": True, "name": f"Star {shared[-4:]}"}, top[0]
    assert sorted((t["number"], t["students"], t["student"], t["name"]) for t in top[1:]) == sorted([(a1, 1, False, None), (c1, 1, False, None)])
    assert b1 not in str(out) and "Saved" not in str(out)  # wiped numbers are gone; saved names never shown here
    assert out["version"] == contacts.VERSION


def test_shared_list_for_this_run(app):
    client, sync, holder = app
    a, b = str(uuid.uuid4()), str(uuid.uuid4())
    shared, other = mobile(), mobile()
    star = str(uuid.uuid4())
    hashed = asyncio.run(social.phone_hash(AsyncMongoClient(ENV["MONGO_URL"])[NAME], shared))
    sync.rf_profiles.insert_one({"uid": star, "pid": social.make_pid(star), "name": f"Star {shared[-4:]}", "phone_hash": hashed})
    sync.rf_profiles.insert_one({"uid": a, "pid": social.make_pid(a), "name": f"Asha {a[:4]}"})
    for uid, numbers in ((a, [shared, other]), (b, [shared])):
        h = {"X-RF-User": uid}
        client.post("/api/rf/contacts/consent", json={"version": contacts.VERSION, "platform": "ios"}, headers=h)
        client.post("/api/rf/contacts/batch", json={"version": contacts.VERSION, "platform": "ios",
                                                     "contacts": [{"number": n, "name": "Saved Name"} for n in numbers]}, headers=h)
    client.post("/api/rf/contacts/stop", headers={"X-RF-User": b})
    out = asyncio.run(contacts_ceo.shared_list(AsyncMongoClient(ENV["MONGO_URL"])[NAME], {"$in": [a, b]}, 1, 10))
    assert out["total"] == 2 and out["pages"] == 1, out  # b stopped: b's row holds no number any more
    got = {i["phone"]: i for i in out["items"]}
    assert got[shared]["already_student"] is True and got[shared]["name"] == f"Star {shared[-4:]}"
    assert got[other]["already_student"] is False and got[other]["name"] is None
    assert got[shared]["shared_by"] == {"uid": a, "name": f"Asha {a[:4]}"} and got[shared]["shared_at"].endswith("Z")
    assert "Saved Name" not in str(out)  # the name a student saved in their phone never leaves


def test_list_door(app):
    client, _, _ = app
    assert client.get("/api/ceo/contacts/list").status_code == 401
    assert client.get("/api/ceo/contacts/list", params={"limit": 501}, headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 422
    r = client.get("/api/ceo/contacts/list", params={"limit": 2}, headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200 and "no-store" in r.headers["cache-control"]
    assert r.json()["contract_version"] == "jeelive.ceo.execution.v1" and len(r.json()["data"]["items"]) <= 2


def test_door_needs_the_token(app):
    client, _, _ = app
    assert client.get("/api/ceo/contacts").status_code == 401
    assert client.get("/api/ceo/contacts", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert client.get("/api/ceo/contacts", params={"top": 500}, headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 422
    r = client.get("/api/ceo/contacts", params={"top": 3}, headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200 and "no-store" in r.headers["cache-control"] and len(r.json()["top"]) <= 3 and len(r.json()["rows"]) == 30


def test_real_server_closed_and_shape():
    assert requests.get(f"{BASE}/ceo/contacts", timeout=20).status_code == 401
    r = requests.get(f"{BASE}/ceo/contacts", headers={"Authorization": f"Bearer {TOKEN}"}, params={"include_test": 1}, timeout=30)
    assert r.status_code == 200
    b = r.json()
    assert set(b) == {"from", "to", "version", "totals", "top", "rows", "at"} and len(b["rows"]) == 30
    assert set(b["totals"]) == {"students_yes", "students_stopped", "contacts_kept", "numbers", "numbers_on_jeelive"}
    assert all(t["number"] is None or (len(t["number"]) == 10 and t["number"].isdigit()) for t in b["top"])
