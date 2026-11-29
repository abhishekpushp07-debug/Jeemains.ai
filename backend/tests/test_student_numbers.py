"""Students' mobile numbers for the CEO dashboard (student_numbers.py, ceo_api.py /signups, 30 Nov 2026).

What must hold:
  * the number comes only from the website's answer, is kept encrypted, and only the CEO API (CEO token) opens it;
  * a row is written only when something changed; a sign-up marks the account as made through the app;
  * a new CEO token cannot open old numbers: they are "next_open" until the student's next open keeps them again;
  * trouble while noting never raises (a sign-in is never slowed or failed by it) and never logs the number;
  * deleting the account wipes the number and the name, and deletes no row; a cancelled deletion fills it again;
  * the proxy notes sign-ins and sign-ups (after the pending-deletion check), and passes the answer on unchanged;
  * /api/ceo/signups: newest first, TEST left out unless asked, since=, first_friend; /signups/daily by IST day and exam.

Everything runs in-process against a SCRATCH database (<DB_NAME>_numbers_selftest, reused, never dropped) with made-up
uuids for each run; nothing in this file deletes anything; the website is never called (its answer is stood in for)."""
import asyncio
import json
import logging
import os
import sys
import time
import uuid

import httpx
from multidict import CIMultiDict
from starlette.requests import Request

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
import account_deletion  # noqa: E402
import ceo_api  # noqa: E402
import jl_proxy  # noqa: E402
import student_numbers as sn  # noqa: E402
from jl_transport import Upstream  # noqa: E402

PHONE = "+919000099001"


async def scratch():
    from fastapi import FastAPI
    from pymongo import AsyncMongoClient
    db = AsyncMongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + "_numbers_selftest"]
    await sn.ensure_indexes(db)
    await account_deletion.ensure_indexes(db)
    app = FastAPI()
    app.include_router(ceo_api.make_router(db), prefix="/api")
    return db, httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test")


def account(phone=PHONE, name="Asha Rao", exam="JEE Main", **more):
    return {"id": "ignored", "phone": phone, "display_name": name, "exam": exam, "name": "Learner X", **more}


def website(status, data=None, raw=None):
    body = raw if raw is not None else json.dumps({"data": data, "error": None, "meta": {"api_version": "1"}}).encode()
    return Upstream(status, CIMultiDict({"content-type": "application/json"}), body)


async def row(db, uid):
    return await db.app_students.find_one({"uid": uid}, {"_id": 0})


def run(coro):
    return asyncio.run(coro)


def test_sealed_numbers_open_only_with_the_same_token(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")
    key, kid = sn._key()
    sealed = sn.seal(key, PHONE)
    assert PHONE not in sealed and "9000099001" not in sealed
    assert sn.number_of({"phone": sealed, "phone_kid": kid}) == PHONE
    assert sn.seal(key, PHONE) != sealed, "a fresh nonce each time"
    assert sn.number_of({"phone": sealed[:-4] + "AAAA", "phone_kid": kid}) is None, "a damaged value opens to nothing"
    monkeypatch.setenv("CEO_API_TOKEN", "token-two")
    assert sn._key()[1] != kid and sn.number_of({"phone": sealed, "phone_kid": kid}) is None
    monkeypatch.setenv("CEO_API_TOKEN", "")
    assert sn._key() == (None, "") and sn.number_of({"phone": sealed, "phone_kid": kid}) is None
    for bad in (None, 9000099001, "", "abc", "+91 90000", "+91 (900) 009-9001x"):
        assert sn._number({"phone": bad}) == ""
    assert sn._number({"phone": "+91 (900) 009-9001"}) == "+919000099001"


def test_a_row_is_written_only_when_something_changed(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")

    async def go():
        db, _ = await scratch()
        uid = str(uuid.uuid4())
        await sn.note(db, uid, account())
        first = await row(db, uid)
        assert first["app_created"] is False and first["name"] == "Asha Rao" and first["exam"] == "JEE Main"
        assert "9000099001" not in json.dumps(first) and sn.number_of(first) == PHONE
        assert first["first_seen_ts"] == first["changed_ts"]
        sn.forget(uid)  # even after looking again (another process, the next day): unchanged means no write
        await sn.note(db, uid, account())
        assert await row(db, uid) == first
        await sn.note(db, uid, account(), created=True)  # the sign-up answer
        made = await row(db, uid)
        assert made["app_created"] is True and made["app_created_ts"] >= first["first_seen_ts"] and made["first_seen_ts"] == first["first_seen_ts"]
        await sn.note(db, uid, account(), created=True)
        assert (await row(db, uid))["app_created_ts"] == made["app_created_ts"], "the first sign-up time stays"
        await sn.note(db, uid, account(phone="+919000099002", name="Asha R", exam="BITSAT"))
        moved = await row(db, uid)
        assert sn.number_of(moved) == "+919000099002" and moved["name"] == "Asha R" and moved["exam"] == "BITSAT" and moved["app_created"] is True
        assert moved["first_seen_ts"] == first["first_seen_ts"]
        await sn.note(db, uid, {"id": uid, "phone": None})  # an answer without a name or an exam changes neither
        kept = await row(db, uid)
        assert sn.number_of(kept) == "+919000099002" and kept["name"] == "Asha R" and kept["exam"] == "BITSAT"
        await sn.note(db, uid, account(phone=None, name=None, exam="BITSAT"))  # the student took their name away
        assert sn.number_of(await row(db, uid)) == "+919000099002" and (await row(db, uid))["name"] is None
        # a new CEO token: the old number cannot be opened until the student's next open keeps it again
        monkeypatch.setenv("CEO_API_TOKEN", "token-two")
        assert sn.number_of(await row(db, uid)) is None
        sn.forget(uid)
        await sn.note(db, uid, account(phone="+919000099002"))
        assert sn.number_of(await row(db, uid)) == "+919000099002"
        # no token at all: the row is still noted, without any number
        monkeypatch.setenv("CEO_API_TOKEN", "")
        other = str(uuid.uuid4())
        await sn.note(db, other, account())
        assert "phone" not in await row(db, other) and (await row(db, other))["name"] == "Asha Rao"
    run(go())


def test_trouble_never_raises_and_never_logs_the_number(monkeypatch, caplog):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")

    async def go():
        db, _ = await scratch()
        uid = str(uuid.uuid4())
        caplog.set_level(logging.WARNING, logger="student_numbers")
        for answer in (website(200, raw=b"not json"), website(200, raw=b"[1, 2]"), website(200, None), None, "text", 12):
            await sn.note(db, uid, answer)
        await sn.note(db, "", account())
        await sn.note(db, None, account())
        assert await row(db, uid) is None and await db.app_students.count_documents({"uid": {"$in": ["", None]}}) == 0

        class Broken:
            app_students = None  # any database trouble
        await sn.note(Broken(), uid, account())
        assert "9000099001" not in caplog.text and "Asha" not in caplog.text
        assert "could not be noted" in caplog.text
        # the website's whole sign-in answer, read in the background
        await sn.note(db, uid, website(200, account()))
        assert sn.number_of(await row(db, uid)) == PHONE
    run(go())


def test_deleting_the_account_wipes_the_number_and_deletes_no_row(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")

    async def go():
        db, _ = await scratch()
        uid = str(uuid.uuid4())
        await sn.note(db, uid, account(), created=True)
        before = await db.app_students.count_documents({})
        erased = await account_deletion.erase_companion(db, uid)
        assert erased["mobile_number"] == 1
        wiped = await row(db, uid)
        assert await db.app_students.count_documents({}) == before, "the row stays"
        assert not {"phone", "phone_kid", "phone_mac", "name"} & set(wiped) and wiped["erased_ts"] and wiped["app_created"] is True
        assert (await account_deletion.erase_companion(db, uid))["mobile_number"] == 0, "erasing twice is safe"
        # the owner cancelled the request: the student's next open fills the row again
        await sn.note(db, uid, account())
        back = await row(db, uid)
        assert sn.number_of(back) == PHONE and back["name"] == "Asha Rao" and "erased_ts" not in back
        assert back["first_seen_ts"] == wiped["first_seen_ts"]
    run(go())


def asked(path, body):
    sent = {"done": False}

    async def receive():
        if sent["done"]:
            return {"type": "http.disconnect"}
        sent["done"] = True
        return {"type": "http.request", "body": json.dumps(body).encode(), "more_body": False}
    return Request({"type": "http", "method": "POST", "path": "/api/jl/" + path, "query_string": b"", "client": ("127.0.0.1", 1),
                    "headers": [(b"content-type", b"application/json"), (b"accept", b"application/json")]}, receive)


def test_the_proxy_notes_sign_ins_and_sign_ups_and_passes_the_answer_on(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")

    async def go():
        db, _ = await scratch()
        monkeypatch.setattr(jl_proxy, "db", db)

        async def no_guard(*_a, **_k):
            return None, None
        monkeypatch.setattr(jl_proxy.login_guard, "check", no_guard)

        def answers(answer):
            async def stand_in(client, method, url, *, path, params, body, headers):
                return answer
            monkeypatch.setattr(jl_proxy, "canonical_request", stand_in)

        async def settle():
            await asyncio.sleep(0.2)  # the note runs after the answer (later.py)

        sid = "sn-selftest-" + uuid.uuid4().hex[:12]
        made, signed = str(uuid.uuid4()), str(uuid.uuid4())
        answer = website(200, account(id=made))
        answers(answer)
        out = await jl_proxy.forward_jeelive("auth/phone/signup", asked("auth/phone/signup", {"phone": "9000099001", "pin": "1234", "confirm_pin": "1234"}), sid)
        assert out.status_code == 200 and out.body == answer.content
        await settle()
        assert (await row(db, made))["app_created"] is True and sn.number_of(await row(db, made)) == PHONE
        answers(website(200, account(id=signed, phone="+919000099003")))
        await jl_proxy.forward_jeelive("auth/phone", asked("auth/phone", {"phone": "9000099003", "pin": "1234"}), sid)
        await settle()
        assert (await row(db, signed))["app_created"] is False and sn.number_of(await row(db, signed)) == "+919000099003"
        # a refused sign-in, another path, or an account being deleted: nothing is noted
        nobody = str(uuid.uuid4())
        answers(website(401, account(id=nobody)))
        await jl_proxy.forward_jeelive("auth/phone", asked("auth/phone", {"phone": "1", "pin": "0000"}), sid)
        answers(website(200, account(id=nobody)))
        await jl_proxy.forward_jeelive("profile/other", asked("profile/other", {}), sid)
        await db.account_deletions.insert_one({"id": "DEL-" + uuid.uuid4().hex[:9], "uid": nobody, "active": True, "state": "owner_pending"})
        out = await jl_proxy.forward_jeelive("auth/phone", asked("auth/phone", {"phone": "9000099001", "pin": "1234"}), sid)
        assert out.status_code == 403
        await settle()
        assert await row(db, nobody) is None
        # trouble in our note never reaches the student
        broken = website(200, raw=b"signed in, in a shape we do not know")
        answers(broken)
        out = await jl_proxy.forward_jeelive("auth/phone", asked("auth/phone", {"phone": "9000099001", "pin": "1234"}), sid)
        assert out.status_code == 200 and out.body == broken.content
    run(go())


def test_rf_access_notes_every_app_open():
    import inspect
    import rf_access
    src = inspect.getsource(rf_access.make_access_router)
    assert src.index("pending(db, uid)") < src.index("note_later(db, uid, user)"), "only after the pending-deletion check"
    assert "if user is not None:" in src[:src.index("note_later(db, uid, user)")], "only from the website's own answer"


def test_the_ceo_list_and_days(monkeypatch):
    monkeypatch.setenv("CEO_API_TOKEN", "token-one")

    async def go():
        db, http = await scratch()
        H = {"Authorization": "Bearer token-one"}
        assert (await http.get("/api/ceo/signups")).status_code == 401
        assert (await http.get("/api/ceo/signups/daily", headers={"Authorization": "Bearer wrong"})).status_code == 401
        tag = uuid.uuid4().hex[:6]
        real, test, friend, newer = (str(uuid.uuid4()) for _ in range(4))
        await sn.note(db, friend, account(phone="+919000099010", name=f"Friend {tag}"))
        await db.app_students.update_one({"uid": friend}, {"$set": {"first_seen_ts": time.time() - 86400}})
        await sn.note(db, real, account(name=f"Real {tag}"), created=True)
        await sn.note(db, test, account(phone="+919000099011", name=f"TEST {tag}"))
        await sn.note(db, newer, account(phone="+919000099012", name=f"Newer {tag}"))
        now = time.time()
        await db.rf_friends.insert_many([{"uid": real, "fid": newer, "ts": now + 30}, {"uid": newer, "fid": real, "ts": now + 30},
                                         {"uid": real, "fid": friend, "ts": now + 60}, {"uid": friend, "fid": real, "ts": now + 60}])
        await db.rf_notices.insert_one({"uid": friend, "from_uid": real, "kind": "friend_added", "via": "link", "ts": now + 60, "done": False, "id": str(uuid.uuid4())})
        got = (await http.get("/api/ceo/signups", headers=H, params={"limit": 500})).json()
        mine = {i["uid"]: i for i in got["items"] if i["uid"] in (real, test, friend, newer)}
        assert set(mine) == {real, friend, newer}, "TEST names are left out"
        r = mine[real]
        assert r["mobile"] == PHONE and r["mobile_state"] == "kept" and r["number_verified"] is False and r["app_created"] is True
        assert r["name"] == f"Real {tag}" and r["exam"] == "JEE Main" and r["first_seen_at"] and r["app_created_at"]
        assert r["first_friend"] and r["first_friend"]["uid"] == friend and r["first_friend"]["via"] == "match_link", "the newer friend was not there before"
        assert mine[newer]["first_friend"] is None or mine[newer]["first_friend"]["uid"] == real
        assert "not verified" in got["numbers"] and "not a confirmed one" in got["first_friend"]
        everyone = (await http.get("/api/ceo/signups", headers=H, params={"limit": 500, "include_test": 1})).json()
        assert any(i["uid"] == test and i["is_test"] for i in everyone["items"]) and everyone["total"] >= got["total"] + 1
        firsts = [ceo_api.datetime.fromisoformat(i["first_seen_at"]).timestamp() for i in everyone["items"]]
        assert firsts == sorted(firsts, reverse=True), "newest first"
        later = (await http.get("/api/ceo/signups", headers=H, params={"since": "2999-01-01"})).json()
        assert later["total"] == 0
        assert (await http.get("/api/ceo/signups", headers=H, params={"since": "yesterday"})).status_code == 400
        # a new CEO token: numbers wait for the next open
        monkeypatch.setenv("CEO_API_TOKEN", "token-two")
        again = (await http.get("/api/ceo/signups", headers={"Authorization": "Bearer token-two"}, params={"limit": 500})).json()
        assert next(i for i in again["items"] if i["uid"] == real)["mobile_state"] == "next_open"
        monkeypatch.setenv("CEO_API_TOKEN", "token-one")
        today = ceo_api._ist_day(0)
        days = (await http.get("/api/ceo/signups/daily", headers=H, params={"from": today, "to": today})).json()["rows"]
        assert days[0]["date"] == today and days[0]["first_seen"] >= 2 and days[0]["app_created"] >= 1
        assert days[0]["by_exam"]["JEE Main"]["app_created"] >= 1
        with_test = (await http.get("/api/ceo/signups/daily", headers=H, params={"from": today, "to": today, "include_test": 1})).json()["rows"]
        assert with_test[0]["first_seen"] == days[0]["first_seen"] + await db.app_students.count_documents({"name": {"$regex": "^TEST"}, "first_seen_ts": {"$gte": ceo_api._window([today])[0]}})
    run(go())
