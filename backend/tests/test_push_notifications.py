"""Notifications through the owner's own Firebase and Apple (push_send.py, push_devices.py, push_panel.py, 30 Nov 2026).

What must hold:
  * Google (FCM HTTP v1) and Apple (APNs) are called directly, in the shape expo-notifications reads (`screen` and
    `send` under "body"); each answer is sorted into ok / dead / failed, and only a gone address is "dead";
  * an iPhone address from a development build is tried once on Apple's sandbox host and remembered;
  * a key that is not set switches only its own platform off; a .p8 key pasted on one line still works;
  * a phone joins only for the verified account (X-RF-User from the Rapid Fire guard), at most 10 phones stay on per
    account, turning off needs the same account, and account deletion switches the phones off and takes the account
    off the rows; nothing is deleted;
  * the owner's page: a test goes to one account's phones found by mobile number; a send to many needs SEND and a test
    of the same message that reached a phone; one send at a time; only the chosen exam's phones get an exam send.

In-process only, against a SCRATCH database (<DB_NAME>_push_selftest, reused, never dropped) with made-up ids for each
run; Google and Apple are stood in for (httpx MockTransport); nothing in this file deletes anything."""
import asyncio
import hashlib
import json
import os
import secrets
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone

import httpx
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
import push_devices  # noqa: E402
import push_panel  # noqa: E402
import push_send  # noqa: E402
import student_numbers as sn  # noqa: E402

NOTE = {"title": "AITS Day 3", "body": "Aaj ka paper 9 baje tak.", "screen": "series", "send": "N-TEST"}
ANDROID = "fcm-token-" + "a" * 40
IOS = "ab" * 32


def run(coro):
    return asyncio.run(coro)


def p8() -> str:
    key = ec.generate_private_key(ec.SECP256R1())
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()


def stand_in(handler):
    push_send._http = httpx.AsyncClient(transport=httpx.MockTransport(handler))


def google_ready(monkeypatch, project="jeelive-test"):
    async def token():
        return "google-oauth-token"
    monkeypatch.setattr(push_send.google, "token", token)
    monkeypatch.setattr(push_send.google, "project", project)


def apple_ready(monkeypatch, key=None):
    monkeypatch.setenv("APNS_KEY_P8", key or p8())
    monkeypatch.setenv("APNS_KEY_ID", "KEY1234567")
    monkeypatch.setenv("APNS_TEAM_ID", "TEAM123456")
    push_send.apple.of = ""


def test_fcm_shape_and_answers(monkeypatch):
    google_ready(monkeypatch)
    seen = []
    answers = iter([httpx.Response(200, json={"name": "projects/x/messages/1"})])

    def handler(request):
        seen.append(request)
        return next(answers)
    stand_in(handler)
    assert run(push_send.send_fcm(ANDROID, NOTE)) == ("ok", "")
    r = seen[0]
    assert str(r.url) == "https://fcm.googleapis.com/v1/projects/jeelive-test/messages:send"
    assert r.headers["authorization"] == "Bearer google-oauth-token"
    body = json.loads(r.content)
    m = body["message"]
    assert "validate_only" not in body and m["token"] == ANDROID and m["notification"] == {"title": NOTE["title"], "body": NOTE["body"]}
    assert json.loads(m["data"]["body"]) == {"screen": "series", "send": "N-TEST"}, "the shape expo-notifications reads as data"
    assert m["android"] == {"priority": "high", "notification": {"channel_id": "default", "sound": "default"}}

    def answer(*responses):
        it = iter(responses)
        stand_in(lambda request: next(it))
        return run(push_send.send_fcm(ANDROID, NOTE))
    assert answer(httpx.Response(404, json={"error": {"status": "NOT_FOUND", "details": [{"errorCode": "UNREGISTERED"}]}})) == ("dead", "unregistered")
    assert answer(httpx.Response(400, json={"error": {"status": "INVALID_ARGUMENT", "message": "The registration token is not a valid FCM registration token"}})) == ("dead", "bad_address")
    assert answer(httpx.Response(400, json={"error": {"status": "INVALID_ARGUMENT", "message": "Invalid JSON payload"}})) == ("failed", "bad_message"), "a bad message is not a dead phone"
    assert answer(httpx.Response(403, json={"error": {"status": "PERMISSION_DENIED", "details": [{"errorCode": "SENDER_ID_MISMATCH"}]}})) == ("dead", "other_firebase_project")
    assert answer(httpx.Response(401, json={"error": {"status": "UNAUTHENTICATED"}})) == ("failed", "firebase_key_refused")
    google_ready(monkeypatch)
    assert answer(httpx.Response(503, headers={"retry-after": "0"}), httpx.Response(200, json={})) == ("ok", ""), "busy once, then sent"
    assert answer(httpx.Response(503, headers={"retry-after": "0"}), httpx.Response(503, headers={"retry-after": "0"})) == ("failed", "busy")


def test_fcm_key_missing_and_check(monkeypatch):
    monkeypatch.delenv("FCM_SERVICE_ACCOUNT_JSON", raising=False)
    push_send.google.raw = None
    assert push_send.ready()["android"] is False
    assert run(push_send.send_fcm(ANDROID, NOTE)) == ("failed", "firebase_key_missing")
    monkeypatch.setenv("FCM_SERVICE_ACCOUNT_JSON", "not json")
    assert push_send.google.ready() is False, "a broken key only keeps Android off"
    google_ready(monkeypatch)
    monkeypatch.setattr(push_send.google, "ready", lambda: True)
    seen = []

    def handler(request):
        seen.append(json.loads(request.content))
        return httpx.Response(400, json={"error": {"status": "INVALID_ARGUMENT", "message": "The registration token is not a valid FCM registration token"}})
    stand_in(handler)
    monkeypatch.delenv("APNS_KEY_P8", raising=False)
    out = run(push_send.check_keys())
    assert out["android"]["state"] == "ready" and out["ios"] == {"state": "not_set"}
    assert seen[0]["validate_only"] is True, "checking the key never sends anything"


def test_apns_shape_sandbox_and_answers(monkeypatch):
    key = p8()
    apple_ready(monkeypatch, key)
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, headers={"apns-id": "1"})
    stand_in(handler)
    assert run(push_send.send_apns(IOS.upper(), NOTE)) == ("ok", "", "production")
    r = seen[0]
    assert str(r.url) == f"https://api.push.apple.com/3/device/{IOS}"
    assert r.headers["apns-topic"] == "com.emergent.jeelivemobile.kt2g15" and r.headers["apns-push-type"] == "alert" and r.headers["apns-priority"] == "10"
    claims = jwt.decode(r.headers["authorization"].removeprefix("bearer "), options={"verify_signature": False})
    assert claims["iss"] == "TEAM123456" and jwt.get_unverified_header(r.headers["authorization"][7:])["kid"] == "KEY1234567"
    body = json.loads(r.content)
    assert body["aps"]["alert"] == {"title": NOTE["title"], "body": NOTE["body"]} and body["body"] == {"screen": "series", "send": "N-TEST"}

    hosts = []

    def dev_build(request):
        hosts.append(request.url.host)
        return httpx.Response(400, json={"reason": "BadDeviceToken"}) if request.url.host == "api.push.apple.com" else httpx.Response(200)
    stand_in(dev_build)
    assert run(push_send.send_apns(IOS, NOTE)) == ("ok", "", "sandbox") and hosts == ["api.push.apple.com", "api.sandbox.push.apple.com"]
    stand_in(lambda request: httpx.Response(400, json={"reason": "BadDeviceToken"}))
    assert run(push_send.send_apns(IOS, NOTE))[:2] == ("dead", "bad_address")
    stand_in(lambda request: httpx.Response(410, json={"reason": "Unregistered"}))
    assert run(push_send.send_apns(IOS, NOTE))[:2] == ("dead", "unregistered")
    stand_in(lambda request: httpx.Response(403, json={"reason": "InvalidProviderToken"}))
    assert run(push_send.send_apns(IOS, NOTE))[:2] == ("failed", "apple_key_refused")
    # the .p8 pasted as one line, without its first and last lines: still the same key
    one_line = "".join(key.strip().splitlines()[1:-1])
    apple_ready(monkeypatch, one_line)
    assert jwt.decode(push_send.apple.token(), options={"verify_signature": False})["iss"] == "TEAM123456"
    monkeypatch.setenv("APNS_TEAM_ID", "")
    assert push_send.ready()["ios"] is False and run(push_send.send_apns(IOS, NOTE))[:2] == ("failed", "apple_key_missing")


async def scratch():
    from fastapi import FastAPI
    from pymongo import AsyncMongoClient
    db = AsyncMongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + "_push_selftest"]
    await push_devices.ensure_indexes(db)
    await sn.ensure_indexes(db)
    app = FastAPI()
    app.include_router(push_devices.make_router(db), prefix="/api")
    app.include_router(push_panel.make_router(db), prefix="/api")
    return db, httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test")


def token(n=0):
    return f"fcm-{uuid.uuid4().hex}-{n}" + "x" * 20


def test_phones_join_only_for_the_verified_account():
    async def go():
        db, c = await scratch()
        a, b = str(uuid.uuid4()), str(uuid.uuid4())
        t = token()
        assert (await c.post("/api/rf/push/device", json={"platform": "android", "token": t})).status_code == 401, "no grant, no phone"
        assert (await c.post("/api/rf/push/device", headers={"X-RF-User": a}, json={"platform": "ios", "token": "not-hex-at-all-here-xx"})).status_code == 400
        r = await c.post("/api/rf/push/device", headers={"X-RF-User": a}, json={"platform": "android", "token": t, "app": "1.0.0"})
        assert r.status_code == 200
        row = await db.push_devices.find_one({"key": push_devices.key_of(t)}, {"_id": 0})
        assert row["uid"] == a and row["on"] is True and row["platform"] == "android" and row["env"] == "production" and row["app"] == "1.0.0"
        # another account signs in on the same phone: the phone is theirs now
        await c.post("/api/rf/push/device", headers={"X-RF-User": b}, json={"platform": "android", "token": t})
        assert (await db.push_devices.find_one({"key": push_devices.key_of(t)}))["uid"] == b
        await c.post("/api/rf/push/device/off", headers={"X-RF-User": a}, json={"token": t})
        assert (await db.push_devices.find_one({"key": push_devices.key_of(t)}))["on"] is True, "only its own account turns a phone off"
        await c.post("/api/rf/push/device/off", headers={"X-RF-User": b}, json={"token": t, "why": "signed_out"})
        off = await db.push_devices.find_one({"key": push_devices.key_of(t)})
        assert off["on"] is False and off["off_why"] == "signed_out"
        await c.post("/api/rf/push/device", headers={"X-RF-User": b}, json={"platform": "android", "token": t})
        back = await db.push_devices.find_one({"key": push_devices.key_of(t)})
        assert back["on"] is True and "off_why" not in back, "turning on again"
        many = str(uuid.uuid4())
        tokens = [token(i) for i in range(push_devices.MOST_PHONES + 2)]
        for t2 in tokens:
            await c.post("/api/rf/push/device", headers={"X-RF-User": many}, json={"platform": "android", "token": t2})
            await asyncio.sleep(0.002)
        assert await db.push_devices.count_documents({"uid": many, "on": True}) == push_devices.MOST_PHONES
        assert {r["key"] async for r in db.push_devices.find({"uid": many, "on": False, "off_why": "too_many"})} == {push_devices.key_of(x) for x in tokens[:2]}
        # account deletion: every phone off, the rows stay without the account
        rows = await db.push_devices.count_documents({})
        assert await push_devices.turn_off_account(db, many) == push_devices.MOST_PHONES + 2
        assert await db.push_devices.count_documents({"uid": many}) == 0 and await db.push_devices.count_documents({}) == rows, "nothing deleted"
        left = [await db.push_devices.find_one({"key": push_devices.key_of(x)}) for x in tokens]
        assert all(not r["on"] and "token" not in r and r["off_why"] == "deleted" for r in left), "off, and the address is not kept"
    run(go())


async def owner(db):
    cookie = secrets.token_urlsafe(32)
    await db.owner_sessions.insert_one({"digest": hashlib.sha256(cookie.encode()).hexdigest(), "who": "ow***@test", "expires_at": datetime.now(timezone.utc) + timedelta(hours=1)})
    return {"Cookie": "jl_owner=" + cookie, "X-Owner-Panel": "1"}


def test_owner_test_then_send(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "push-selftest-token")
    sent = []

    async def fcm(tok, note, validate=False):
        sent.append((tok, note["send"]))
        return ("dead", "unregistered") if tok.endswith("gone") else ("ok", "")
    monkeypatch.setattr(push_send, "send_fcm", fcm)

    async def go():
        db, c = await scratch()
        await db.rf_meta.update_one({"_id": "push:lock"}, {"$set": {"until": 0}}, upsert=True)  # an earlier run's pause is over
        h = await owner(db)
        digits = str(9000000000 + secrets.randbelow(99_999_999))
        me, other = str(uuid.uuid4()), str(uuid.uuid4())
        exam = "Exam-" + uuid.uuid4().hex[:6]
        await sn.note(db, me, {"phone": "+91" + digits, "display_name": "Owner", "exam": "JEE Main"})
        await sn.note(db, other, {"phone": "+91" + str(int(digits) + 1)[-10:], "display_name": "Other", "exam": exam})
        mine = token()
        await c.post("/api/rf/push/device", headers={"X-RF-User": me}, json={"platform": "android", "token": mine})
        theirs = [token(1), token(2)[:-4] + "gone"]
        for t in theirs:
            await c.post("/api/rf/push/device", headers={"X-RF-User": other}, json={"platform": "android", "token": t})
        run_mark = uuid.uuid4().hex[:6]  # this run's own message: an earlier run's test of it never counts
        note = {"title": f"  AITS   Day 3 {run_mark} ", "body": "Aaj ka paper.", "screen": "series"}
        assert (await c.get("/api/owner/notify/data")).status_code == 401
        assert (await c.post("/api/owner/notify/test", json={**note, "mobile": digits}, headers={"Cookie": h["Cookie"]})).status_code == 403, "changes need the page's header"
        assert (await c.post("/api/owner/notify/test", json={**note, "screen": "nowhere", "mobile": digits}, headers=h)).status_code == 400
        assert (await c.post("/api/owner/notify/test", json={**note, "mobile": "9999999999"}, headers=h)).status_code == 404
        # sending to many before a test of this message: refused
        r = await c.post("/api/owner/notify/send", json={**note, "audience": "all", "confirm": "SEND"}, headers=h)
        assert r.status_code == 409 and "test" in r.json()["detail"]
        r = await c.post("/api/owner/notify/test", json={**note, "mobile": "+91 " + digits}, headers=h)
        assert r.status_code == 200 and r.json()["phones"] == 1 and r.json()["ok"] == 1 and sent == [(mine, r.json()["id"])], "only that account's phone"
        row = await db.push_sends.find_one({"id": r.json()["id"]}, {"_id": 0})
        assert row["kind"] == "test" and row["audience"] == "number ending " + digits[-4:] and row["title"] == f"AITS Day 3 {run_mark}" and digits not in json.dumps(row, default=str)
        assert (await c.post("/api/owner/notify/send", json={**note, "audience": "all", "confirm": "send it"}, headers=h)).status_code == 400
        assert (await c.post("/api/owner/notify/send", json={**note, "body": "Another text.", "audience": "all", "confirm": "SEND"}, headers=h)).status_code == 409, "the test was of another message"
        sent.clear()
        r = await c.post("/api/owner/notify/send", json={**note, "audience": exam, "confirm": "SEND"}, headers=h)
        assert r.status_code == 200 and r.json()["phones"] == 2
        again = await c.post("/api/owner/notify/send", json={**note, "audience": exam, "confirm": "SEND"}, headers=h)
        assert again.status_code == 409, "one send at a time, and a pause after it: a double tap never sends twice"
        for _ in range(100):
            done = await db.push_sends.find_one({"id": r.json()["id"]}, {"_id": 0})
            if done["state"] != "sending":
                break
            await asyncio.sleep(0.05)
        assert done["state"] == "done" and done["ok"] == 1 and done["dead"] == 1 and done["reasons"] == {"unregistered": 1}
        assert sorted(t for t, _ in sent) == sorted(theirs), "only that exam's phones"
        gone = await db.push_devices.find_one({"key": push_devices.key_of(theirs[1])})
        assert gone["on"] is False and gone["off_why"] == "dead" and "token" not in gone, "a gone address switches its phone off and is not kept"
        data = (await c.get("/api/owner/notify/data", headers={"Cookie": h["Cookie"]})).json()
        assert data["sends"][0]["id"] == r.json()["id"] and "digest" not in data["sends"][0] and "token" not in json.dumps(data)
        assert {s["id"] for s in data["screens"]} == push_panel.SCREEN_IDS and "home" in push_panel.SCREEN_IDS
        page = await c.get("/api/owner/notify")
        assert page.status_code == 200 and "notify-page" in page.text and "nonce-" in page.headers["content-security-policy"]
    run(go())
