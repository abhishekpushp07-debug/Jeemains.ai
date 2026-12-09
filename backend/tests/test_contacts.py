# Contacts A1, the server (contacts.py): on a test database of its own, with X-RF-User written by the test as the
# rf_access guard would. The yes, the batch (Indian mobiles only, sealed, at most 500, at most 5,000 a day), friends
# found and added, "Contacts band karo" (wiped, rows kept) and the per-phone switch. On the real server only what
# writes nothing: the closed door without a pass, the switch in /api/app/switches. Nothing is deleted.
import asyncio
import os
import secrets
import sys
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
if ENV.get("CEO_API_TOKEN"):
    os.environ.setdefault("CEO_API_TOKEN", ENV["CEO_API_TOKEN"])
import app_switches  # noqa: E402
import contacts  # noqa: E402
import social  # noqa: E402
from rf_access import rf_user, students_only  # noqa: E402

BASE = "http://localhost:8001/api"
NAME = f"{ENV['DB_NAME']}_t_contacts"


@pytest.fixture()
def app():
    sync = MongoClient(ENV["MONGO_URL"])[NAME]

    @asynccontextmanager
    async def life(a):
        db = AsyncMongoClient(ENV["MONGO_URL"])[NAME]
        await contacts.ensure_indexes(db)
        a.include_router(contacts.make_router(db, rf_user), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, sync


def student():
    return {"X-RF-User": str(uuid.uuid4())}


def yes(client, me, platform="android"):
    return client.post("/api/rf/contacts/consent", json={"version": contacts.VERSION, "platform": platform}, headers=me)


def send(client, me, items, platform="android"):
    return client.post("/api/rf/contacts/batch", json={"version": contacts.VERSION, "platform": platform, "contacts": items}, headers=me)


def hash_of(number):
    return asyncio.run(social.phone_hash(AsyncMongoClient(ENV["MONGO_URL"])[NAME], number))


def test_indian_mobiles_only():
    good = {"+91 98765 43210": "9876543210", "919876543210": "9876543210", "09876543210": "9876543210", "(987) 654-3210": "9876543210",
            "6000000000": "6000000000", "+91-70000.00000": "7000000000"}
    for raw, want in good.items():
        assert contacts.indian_mobile(raw) == want, raw
    for raw in ("5876543210", "98765 4321", "+1 415 555 0100", "+449876543210", "1800123456", "", None, "98765432101"):
        assert contacts.indian_mobile(raw) == "", raw


def test_guests_and_missing_pass_are_shut_out():
    assert students_only("/api/rf/contacts") and students_only("/api/rf/contacts/batch")  # rf_access: guests get 403
    r = requests.get(f"{BASE}/rf/contacts", params={"platform": "android"}, timeout=20)
    assert r.status_code == 401


def test_switch_in_app_switches_both_phones_everyone():
    assert app_switches.CONTACTS == {"android": "everyone", "ios": "everyone"}
    assert requests.get(f"{BASE}/app/switches", timeout=20).json()["contacts"] == {"android": "everyone", "ios": "everyone"}


def test_yes_needed_and_versioned(app):
    client, sync = app
    me = student()
    s = client.get("/api/rf/contacts", params={"platform": "ios"}, headers=me).json()
    assert s["on"] is True and s["consent"] is None and s["kept"] == 0 and s["friends"] == [] and s["version"] == contacts.VERSION
    assert send(client, me, [{"number": "9876543210", "name": "A"}]).status_code == 409
    assert client.post("/api/rf/contacts/consent", json={"version": "c0", "platform": "ios"}, headers=me).status_code == 409
    assert client.post("/api/rf/contacts/consent", json={"version": contacts.VERSION, "platform": "web"}, headers=me).status_code == 422
    assert client.get("/api/rf/contacts", params={"platform": "android"}).status_code == 401
    r = yes(client, me, "ios")
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    assert client.get("/api/rf/contacts", params={"platform": "ios"}, headers=me).json()["consent"]["version"] == contacts.VERSION
    row = sync.app_contact_consent.find_one({"uid": me["X-RF-User"]})
    assert row["action"] == "yes" and row["platform"] == "ios"


def test_batch_keeps_sealed_indian_mobiles(app):
    client, sync = app
    me = student()
    yes(client, me)
    r = send(client, me, [{"number": "+91 98765 43210", "name": "  Rahul   Bhaiya "}, {"number": "09876543210", "name": "Rahul again"},
                          {"number": "+1 415 555 0100", "name": "US"}, {"number": "7000000001", "name": ""}])
    assert r.status_code == 200 and r.json() == {"kept": 2, "skipped": 2, "left_today": contacts.DAY_MOST - 2}
    rows = list(sync.app_contacts.find({"uid": me["X-RF-User"]}))
    assert len(rows) == 2
    one = next(x for x in rows if x["hash"] == hash_of("9876543210"))
    assert "9876543210" not in str(one) and "Rahul" not in str(one)
    assert contacts.opened(one, "number") == "9876543210" and contacts.opened(one, "name") == "Rahul Bhaiya"
    blank = next(x for x in rows if x["hash"] == hash_of("7000000001"))
    assert blank["name"] is None and blank["platform"] == "android" and blank["first_ts"] == blank["last_ts"]
    again = send(client, me, [{"number": "9876543210", "name": "Rahul"}]).json()
    assert again["kept"] == 1 and sync.app_contacts.count_documents({"uid": me["X-RF-User"]}) == 2  # the same row, newer name
    assert contacts.opened(sync.app_contacts.find_one({"_id": one["_id"]}), "name") == "Rahul"
    assert send(client, me, [{"number": "9876543210"}] * 501).status_code == 422
    assert send(client, me, []).status_code == 422
    assert client.get("/api/rf/contacts", params={"platform": "android"}, headers=me).json()["kept"] == 2


def test_day_limit(app):
    client, sync = app
    me = student()
    yes(client, me)
    day = datetime.now(contacts.IST).strftime("%Y-%m-%d")
    sync.app_contact_days.insert_one({"_id": f"{me['X-RF-User']}:{day}", "uid": me["X-RF-User"], "day": day, "n": contacts.DAY_MOST - 1})
    assert send(client, me, [{"number": "9876500001"}, {"number": "9876500002"}]).json() == {"kept": 1, "skipped": 1, "left_today": 0}
    assert send(client, me, [{"number": "9876500003"}]).json() == {"kept": 0, "skipped": 1, "left_today": 0}


def test_day_limit_holds_for_two_sends_at_once(app):
    from concurrent.futures import ThreadPoolExecutor
    client, sync = app
    me = student()
    yes(client, me)
    day = datetime.now(contacts.IST).strftime("%Y-%m-%d")
    sync.app_contact_days.insert_one({"_id": f"{me['X-RF-User']}:{day}", "uid": me["X-RF-User"], "day": day, "n": contacts.DAY_MOST - 3})
    parts = [[{"number": f"98765100{i}{j}"} for j in range(3)] for i in range(2)]
    with ThreadPoolExecutor(2) as pool:
        got = [r.json() for r in pool.map(lambda part: send(client, me, part), parts)]
    assert sum(g["kept"] for g in got) == 3 and all(g["left_today"] >= 0 for g in got)
    assert sync.app_contact_days.find_one({"_id": f"{me['X-RF-User']}:{day}"})["n"] == contacts.DAY_MOST
    assert sync.app_contacts.count_documents({"uid": me["X-RF-User"]}) == 3


def test_friends_found_added_and_blocked(app):
    client, sync = app
    me, run = student(), uuid.uuid4().hex[:8].upper()
    yes(client, me)
    # Numbers of this run only: earlier runs' profiles stay in the test database (nothing is deleted).
    pal_no, foe_no, stranger_no = (f"9{secrets.randbelow(10**9):09d}" for _ in range(3))
    pal, foe, stranger = (str(uuid.uuid4()) for _ in range(3))
    pal_pid, foe_pid, stranger_pid = (social.make_pid(u) for u in (pal, foe, stranger))
    sync.rf_profiles.insert_many([
        {"uid": pal, "pid": pal_pid, "name": f"Pal {run}", "phone_hash": hash_of(pal_no), "phone_last4": pal_no[-4:]},
        {"uid": foe, "pid": foe_pid, "name": f"Foe {run}", "phone_hash": hash_of(foe_no), "phone_last4": foe_no[-4:]},
        {"uid": stranger, "pid": stranger_pid, "name": f"Stranger {run}", "phone_hash": hash_of(stranger_no), "phone_last4": stranger_no[-4:]},
    ])
    sync.rf_blocks.insert_one({"uid": foe, "bid": me["X-RF-User"], "ts": 1})
    send(client, me, [{"number": pal_no, "name": "Pal from school"}, {"number": foe_no, "name": "Foe"}])
    found = client.get("/api/rf/contacts", params={"platform": "android"}, headers=me).json()["friends"]
    assert [(f["pid"], f["saved_as"], f["friend"]) for f in found] == [(pal_pid, "Pal from school", False)]
    assert set(found[0]) == {"pid", "name", "avatar", "frame", "entry", "level", "online", "seen_ts", "crown", "friend", "saved_as"}  # no number, no check value
    assert client.post("/api/rf/contacts/friend", json={"pid": stranger_pid}, headers=me).status_code == 404  # not in my contacts
    assert client.post("/api/rf/contacts/friend", json={"pid": foe_pid}, headers=me).status_code == 403
    r = client.post("/api/rf/contacts/friend", json={"pid": pal_pid}, headers=me)
    assert r.status_code == 200 and r.json()["friend"]["pid"] == pal_pid
    assert sync.rf_friends.count_documents({"$or": [{"uid": me["X-RF-User"], "fid": pal}, {"uid": pal, "fid": me["X-RF-User"]}]}) == 2
    assert sync.rf_notices.find_one({"uid": pal, "from_uid": me["X-RF-User"], "kind": "friend_added"})["via"] == "contacts"
    assert client.get("/api/rf/contacts", params={"platform": "android"}, headers=me).json()["friends"][0]["friend"] is True


def test_stop_wipes_and_keeps_rows_then_yes_again(app):
    client, sync = app
    me = student()
    yes(client, me)
    send(client, me, [{"number": "9844444444", "name": "Gone"}, {"number": "9855555555", "name": "Gone too"}])
    r = client.post("/api/rf/contacts/stop", headers=me)
    assert r.status_code == 200 and r.json() == {"wiped": 2}
    rows = list(sync.app_contacts.find({"uid": me["X-RF-User"]}))
    assert len(rows) == 2 and all(set(x) & {"number", "name", "hash", "kid"} == set() and x["wiped_ts"] for x in rows)
    s = client.get("/api/rf/contacts", params={"platform": "android"}, headers=me).json()
    assert s["consent"] is None and s["kept"] == 0 and s["friends"] == []
    assert send(client, me, [{"number": "9844444444"}]).status_code == 409
    assert client.post("/api/rf/contacts/friend", json={"pid": social.make_pid(str(uuid.uuid4()))}, headers=me).status_code == 404
    yes(client, me)
    assert send(client, me, [{"number": "9844444444", "name": "Back"}]).json()["kept"] == 1
    assert sync.app_contacts.count_documents({"uid": me["X-RF-User"]}) == 3  # the two wiped rows stay as records
    assert [x["action"] for x in sync.app_contact_consent.find({"uid": me["X-RF-User"]}).sort("ts", 1)] == ["yes", "stop", "yes"]


def test_account_deletion_wipes_contacts(app):
    client, sync = app
    me = student()
    yes(client, me)
    send(client, me, [{"number": "9866666666", "name": "X"}])
    assert asyncio.run(contacts.erase(AsyncMongoClient(ENV["MONGO_URL"])[NAME], me["X-RF-User"], "deleted")) == 1
    assert "hash" not in sync.app_contacts.find_one({"uid": me["X-RF-User"]})
    src = open(os.path.join(os.path.dirname(contacts.__file__), "account_deletion.py")).read()
    assert 'done["contacts"] = await erase_contacts(db, uid, "deleted")' in src


def test_switch_off_and_test_only(app, monkeypatch):
    client, sync = app
    me, tester = student(), {"X-RF-User": "TEST" + uuid.uuid4().hex[:12]}
    monkeypatch.setattr(app_switches, "CONTACTS", {"android": "off", "ios": "test"})
    assert client.get("/api/rf/contacts", params={"platform": "android"}, headers=me).json()["on"] is False
    assert yes(client, me, "android").status_code == 403
    assert yes(client, me, "ios").status_code == 403
    assert yes(client, tester, "ios").status_code == 200
    assert yes(client, tester, "android").status_code == 403
    assert client.post("/api/rf/contacts/stop", headers=me).status_code == 200  # stopping always works


def test_no_token_keeps_nothing(app, monkeypatch):
    client, sync = app
    me = student()
    yes(client, me)
    monkeypatch.setenv("CEO_API_TOKEN", "")
    assert send(client, me, [{"number": "9877777777"}]).status_code == 503
    assert sync.app_contacts.count_documents({"uid": me["X-RF-User"]}) == 0
