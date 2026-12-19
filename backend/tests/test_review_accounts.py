"""Store review logins (review_accounts.py, 30 Nov 2026).

What must hold:
  * A (the full review login): Change PIN, Forgot PIN and Delete account are refused with the review sentence, and the
    website is never asked to change anything; nothing is erased or recorded as a deletion;
  * B and C (the stores' deletion tests): Forgot PIN is refused; Change PIN and Delete account work as for anybody;
  * everybody else: exactly as before;
  * the list names website account ids only: no phone number, no PIN.

In-process only, against SCRATCH databases (reused, never dropped), with made-up account ids put in for each test; the
website is never called (its answers are stood in for). This file calls no delete itself; B's deletion (the feature under
test) erases only the row this test made for B in the deletion suite's scratch database."""
import asyncio
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone

import httpx
from multidict import CIMultiDict
from starlette.requests import Request

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
import account_deletion  # noqa: E402
import jl_proxy  # noqa: E402
import pin_reset  # noqa: E402
import review_accounts as ra  # noqa: E402
from jl_transport import Upstream  # noqa: E402

A, B, OTHER = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
LIST = {A: {"label": "A", "blocks": ["pin_change", "forgot_pin", "delete"]}, B: {"label": "B", "blocks": ["forgot_pin"]}}


async def scratch(name):
    from pymongo import AsyncMongoClient
    return AsyncMongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + name]


def test_the_list_holds_ids_only_and_the_sentences():
    raw = open(os.path.join(os.path.dirname(ra.__file__), "review_accounts.json")).read()
    assert not re.search(r"\d{8,}", re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "", raw)), "no phone number in the list"
    assert all(re.fullmatch(r"[0-9a-f-]{36}", uid) and set(v["blocks"]) <= {"pin_change", "forgot_pin", "delete"} for uid, v in ra.ACCOUNTS.items())
    assert "PIN" not in json.dumps({k: v for k, v in json.loads(raw).items() if k != "note"})


def test_who_may_do_what(monkeypatch):
    monkeypatch.setattr(ra, "ACCOUNTS", LIST)
    assert ra.refusal(A, "pin_change") == ra.refusal(A, "forgot_pin") == ra.refusal(A, "delete") == ra.DEMO
    assert ra.DEMO == ("This is the review demo account. Its PIN cannot be changed and it cannot be deleted. "
                       "To test account deletion, use the second login in the review notes.")
    assert ra.refusal(B, "forgot_pin") == ra.NO_RESET and ra.refusal(B, "pin_change") == "" and ra.refusal(B, "delete") == ""
    for nobody in (OTHER, "", None, 12, {"id": A}):
        assert all(ra.refusal(nobody, act) == "" for act in ("pin_change", "forgot_pin", "delete"))


def asked(method, path, body):
    sent = {"done": False}

    async def receive():
        if sent["done"]:
            return {"type": "http.disconnect"}
        sent["done"] = True
        return {"type": "http.request", "body": json.dumps(body).encode(), "more_body": False}
    return Request({"type": "http", "method": method, "path": "/api/jl/" + path, "query_string": b"", "client": ("127.0.0.1", 1),
                    "headers": [(b"content-type", b"application/json"), (b"accept", b"application/json")]}, receive)


def test_change_pin_through_the_proxy(monkeypatch):
    monkeypatch.setattr(ra, "ACCOUNTS", LIST)

    async def go():
        db = await scratch("_review_selftest")
        monkeypatch.setattr(jl_proxy, "db", db)
        calls = []

        async def stand_in(client, method, url, *, path, params, body, headers):
            calls.append((method, path))
            data = {"id": A} if path == "auth/me" and "who=A" in headers.get("Cookie", "") else {"ok": True}
            return Upstream(200, CIMultiDict({"content-type": "application/json"}), json.dumps({"data": data, "error": None, "meta": {"api_version": "1"}}).encode())
        monkeypatch.setattr(jl_proxy, "canonical_request", stand_in)

        async def no_guard(*_a, **_k):
            return None, None
        monkeypatch.setattr(jl_proxy.login_guard, "check", no_guard)
        sids = {}
        for who in (A, B, OTHER):
            sids[who] = "rv-selftest-" + uuid.uuid4().hex[:12]
            await db.jl_jars.update_one({"sid": sids[who]}, {"$set": {"uid": who, "cookies": {}, "seen_at": datetime.now(timezone.utc)}}, upsert=True)
        body = {"phone": "9000000000", "new_pin": "1234", "confirm_pin": "1234"}
        out = await jl_proxy.forward_jeelive("auth/pin", asked("POST", "auth/pin", body), sids[A])
        assert out.status_code == 403 and json.loads(out.body)["error"] == {"code": "review_account", "message": ra.DEMO}
        assert calls == [], "the website is never asked to change A's PIN"
        for who in (B, OTHER):
            out = await jl_proxy.forward_jeelive("auth/pin", asked("POST", "auth/pin", body), sids[who])
            assert out.status_code == 200
        unknown = "rv-selftest-" + uuid.uuid4().hex[:12]  # a session nobody is known for: the website decides, as before
        assert (await jl_proxy.forward_jeelive("auth/pin", asked("POST", "auth/pin", body), unknown)).status_code == 200
        assert (await jl_proxy.forward_jeelive("auth/me", asked("GET", "auth/me", {}), sids[A])).status_code == 200, "A keeps using the app"
        assert calls == [("POST", "auth/pin")] * 3 + [("GET", "auth/me")]
        # A jar that does not say whose it is: the website is asked (auth/me) and A is still refused, by account id
        calls.clear()
        silent = "rv-selftest-" + uuid.uuid4().hex[:12]
        await db.jl_jars.update_one({"sid": silent}, {"$set": {"cookies": {"who": "A"}, "seen_at": datetime.now(timezone.utc)}}, upsert=True)
        out = await jl_proxy.forward_jeelive("auth/pin", asked("POST", "auth/pin", body), silent)
        assert out.status_code == 403 and calls == [("GET", "auth/me")], "asked whose it is, never sent the PIN change"
        other = "rv-selftest-" + uuid.uuid4().hex[:12]
        await db.jl_jars.update_one({"sid": other}, {"$set": {"cookies": {"who": "someone"}, "seen_at": datetime.now(timezone.utc)}}, upsert=True)
        assert (await jl_proxy.forward_jeelive("auth/pin", asked("POST", "auth/pin", body), other)).status_code == 200
        assert calls[-2:] == [("GET", "auth/me"), ("POST", "auth/pin")]
    asyncio.run(go())


def test_forgot_pin(monkeypatch):
    monkeypatch.setattr(ra, "ACCOUNTS", LIST)
    resets = []
    phones = {"9000000001": A, "9000000002": B, "9000000003": OTHER}

    async def call(self, method, path, **kwargs):
        if path == "admin/students":
            number = kwargs["params"]["q"]
            data = {"items": [{"id": phones[number], "phone": "+91" + number, "pin_version": 1}]}
        else:
            resets.append(kwargs["json"]["phone"])
            data = {"ok": True}
        return httpx.Response(200, json={"data": data, "error": None, "meta": {"api_version": "1"}})
    monkeypatch.setattr(pin_reset.Owner, "call", call)

    async def go():
        from fastapi import FastAPI
        db = await scratch("_review_selftest")
        app = FastAPI()
        app.include_router(pin_reset.make_pin_reset(db), prefix="/api")
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as http:
            ask = lambda n: http.post("/api/account/forgot-pin", json={"phone": n, "new_pin": "2468", "confirm_pin": "2468"})  # noqa: E731
            r = await ask("9000000001")
            assert r.status_code == 403 and r.json()["detail"] == ra.DEMO
            r = await ask("9000000002")
            assert r.status_code == 403 and r.json()["detail"] == ra.NO_RESET
            assert resets == [], "no PIN of a review login is ever reset"
            assert (await ask("9000000003")).status_code == 200 and resets == ["+919000000003"]
    asyncio.run(go())


def test_delete_account(monkeypatch):
    monkeypatch.setattr(ra, "ACCOUNTS", LIST)
    a, b = str(uuid.uuid4()), str(uuid.uuid4())
    monkeypatch.setattr(ra, "ACCOUNTS", {a: LIST[A], b: LIST[B]})
    users = {"9000000011": {"id": a, "name": "TEST Review", "phone": "+919000000011"}, "9000000012": {"id": b, "name": "TEST Delete", "phone": "+919000000012"}}

    async def sign_in(db, client, request, phone, pin, api=None):
        return users[phone], ""

    async def website_delete(client, request, cookie, pin, api=None):
        raise AssertionError("a review login's website account is never deleted")

    async def end_session(client, cookie, api=None):
        return None
    monkeypatch.setattr(account_deletion, "sign_in", sign_in)
    monkeypatch.setattr(account_deletion, "website_delete", website_delete)
    monkeypatch.setattr(account_deletion, "end_session", end_session)

    async def go():
        from fastapi import FastAPI
        db = await scratch("_deletion_selftest")  # the deletion suite's own scratch database
        await account_deletion.ensure_indexes(db)
        app = FastAPI()
        app.include_router(account_deletion.make_router(db, lambda: None), prefix="/api")
        for uid in (a, b):
            await db.rf_profiles.insert_one({"uid": uid, "pid": "PRV" + uid[-6:], "name": "TEST Review", "coins": 5, "ts": time.time()})
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as http:
            r = await http.post("/api/account/delete-request", json={"phone": "9000000011", "pin": "1234", "confirm": "DELETE"})
            assert r.status_code == 403 and r.json()["detail"] == ra.DEMO
            assert await db.account_deletions.count_documents({"uid": a}) == 0 and await db.rf_profiles.count_documents({"uid": a}) == 1, "nothing erased for A"
            r = await http.post("/api/account/delete-request", json={"phone": "9000000012", "pin": "1234", "confirm": "DELETE"})
            assert r.status_code == 200 and r.json()["state"] == "owner_pending", "B may be deleted: that is its job"
            assert await db.rf_profiles.count_documents({"uid": b}) == 0
    asyncio.run(go())
