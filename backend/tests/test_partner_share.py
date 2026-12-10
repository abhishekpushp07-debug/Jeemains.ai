# Shared students (partner_share.py): a stand-in jeelive.ai website and a stand-in partner app on this machine,
# our router on its own test database. Nothing here reaches the real website.
import asyncio
import json
import time
import uuid

import aiohttp
import httpx
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer
from dotenv import dotenv_values
from fastapi import FastAPI
from pymongo import AsyncMongoClient, MongoClient

import os  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # run from /app too (tests/regress_all.sh)
import account_deletion
import partner_share as ps

ENV = dotenv_values("/app/backend/.env")
NAME = f"{ENV['DB_NAME']}_t_partner_share"
assert NAME.endswith("_t_partner_share") and NAME != ENV["DB_NAME"]  # only its own test database
KEY = "jls_inbound_test_key_0123456789abcdef"
OUT_KEY = "their_key_for_jeelive_0123456789"


def answer(data, status=200, error=None):
    """The real website's envelope: {"data", "error", "meta": {"api_version"}} (account_deletion._unwrap reads it)."""
    return web.json_response({"data": data, "error": error, "meta": {"api_version": "1"}}, status=status)


class Site:
    def __init__(self):
        self.accounts = {"9000000001": ("1111", {"id": "u1", "name": "Asha", "exam": "JEE", "class_level": 12})}
        self.calls, self.logouts, self.signups, self.names = [], [], [], []

    def app(self):
        a = web.Application()
        a.router.add_post("/auth/phone", self.sign_in)
        a.router.add_post("/auth/logout", self.logout)
        a.router.add_get("/app-relay/phone-status", self.status)
        a.router.add_post("/auth/phone/signup", self.signup)
        a.router.add_put("/profile/display-name", self.name)
        return a

    async def sign_in(self, req):
        b = await req.json()
        self.calls.append(("sign_in", b["phone"]))
        acc = self.accounts.get(b["phone"])
        if not acc or acc[0] != b["pin"]:
            return answer(None, 401, {"code": "http_401", "message": "Mobile number or PIN is incorrect."})
        r = answer(acc[1])
        r.set_cookie("sess", "s-" + b["phone"])
        return r

    async def logout(self, req):
        self.logouts.append(req.headers.get("Cookie", ""))
        return answer({"ok": True})

    async def status(self, req):
        self.calls.append(("status", req.query["phone"]))
        return answer({"known": req.query["phone"] in self.accounts})

    async def signup(self, req):
        b = await req.json()
        self.signups.append({"body": b, "channel": req.headers.get("X-JL-Channel")})
        self.accounts[b["phone"]] = (b["pin"], {"id": "u-" + b["phone"], "name": "", "exam": None})
        r = answer(self.accounts[b["phone"]][1], 201)
        r.set_cookie("sess", "new-" + b["phone"])
        return r

    async def name(self, req):
        self.names.append(((await req.json())["name"], req.headers.get("Cookie", "")))
        return answer({"display_name": "x"})


class Partner:
    def __init__(self):
        self.asked = []

    def app(self):
        a = web.Application()
        a.router.add_post("/verify", self.verify)
        return a

    async def verify(self, req):
        b = await req.json()
        self.asked.append({"phone": b["phone"], "auth": req.headers.get("Authorization"), "rid": req.headers.get("X-Request-Id")})
        if b["phone"] == "9000000002" and b["pin"] == "2222":
            return web.json_response({"valid": True, "student": {"name": "Ravi Kumar", "exam": "JEE", "class": "12"}})
        return web.json_response({"valid": False})


async def world():
    site, partner = Site(), Partner()
    s1, s2 = TestServer(site.app(), host="127.0.0.1"), TestServer(partner.app(), host="127.0.0.1")
    await s1.start_server()
    await s2.start_server()
    session = aiohttp.ClientSession()
    mongo = AsyncMongoClient(ENV["MONGO_URL"])
    db = mongo[NAME]
    await ps.ensure_indexes(db)
    old = (ps.API, account_deletion.API)
    ps.API = account_deletion.API = str(s1.make_url("")).rstrip("/")
    app = FastAPI()
    app.include_router(ps.make_router(db, lambda: session), prefix="/api")
    http = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://testserver")

    async def close():
        ps.API, account_deletion.API = old
        await http.aclose()
        await session.close()
        await s1.close()
        await s2.close()
        await mongo.close()
    return site, partner, db, session, http, str(s2.make_url("/verify")), close


def call(http, phone, pin, rid=None, ts=None, key=KEY):
    return http.post("/api/partner/v1/students/verify", json={"phone": phone, "pin": pin, "timestamp": int(ts or time.time())},
                     headers={"Authorization": f"Bearer {key}", "X-Request-Id": rid or str(uuid.uuid4())})


@pytest.fixture(autouse=True)
def fresh():
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)
    yield
    MongoClient(ENV["MONGO_URL"]).drop_database(NAME)


def test_inbound_verify():
    async def go():
        site, partner, db, session, http, _, close = await world()
        try:
            assert (await call(http, "9000000001", "1111")).status_code == 503  # off by default
            import hashlib
            await db.partner_settings.insert_one({"_id": "share", "inbound_on": True, "inbound_key_sha256": hashlib.sha256(KEY.encode()).hexdigest()})
            assert (await call(http, "9000000001", "1111", key="jls_wrong_wrong_wrong_wrong_wrong")).status_code == 401
            r = await http.post("/api/partner/v1/students/verify", json={"phone": "9000000001", "pin": "1111", "timestamp": int(time.time())},
                                headers={"Authorization": f"Bearer {KEY}"})
            assert r.status_code == 400  # no request id
            assert (await call(http, "9000000001", "1111", ts=time.time() - 600)).status_code == 400  # old timestamp
            rid = str(uuid.uuid4())
            ok = await call(http, "+91 90000 00001", "1111", rid=rid)
            assert ok.status_code == 200 and ok.headers["cache-control"] == "no-store"
            assert ok.json() == {"contract_version": ps.CONTRACT, "valid": True, "student": {"name": "Asha", "exam": "JEE", "class": "12"}}
            assert site.logouts and "sess=s-9000000001" in site.logouts[-1]  # the throwaway session was ended
            assert (await call(http, "9000000001", "1111", rid=rid)).status_code == 409  # the same request again
            assert (await call(http, "6000000017", "1234")).json()["valid"] is False  # unknown number: just no
            for _ in range(4):
                assert (await call(http, "9000000001", "0000")).json() == {"contract_version": ps.CONTRACT, "valid": False}
            ph = hashlib.sha256(b"9000000001").hexdigest()
            assert await db.login_fails.count_documents({"phone": ph}) == 4  # wrong PINs count toward JEELIVE's own limit too
            keyed = await ps.phone_hash(db, "9000000001")
            assert keyed != ph and await db.partner_share_fails.count_documents({"phone": ph}) == 0  # a keyed hash, not a plain one
            assert await db.partner_share_fails.count_documents({"phone": keyed, "cleared": {"$ne": True}}) == 4
            await call(http, "9000000001", "0000")
            paused = await call(http, "9000000001", "1111")  # 5 wrong: a wait, even with the right PIN
            assert paused.status_code == 429 and int(paused.headers["retry-after"]) > 0
            burst = await asyncio.gather(*(call(http, "9000000002", "0000") for _ in range(8)))  # 8 wrong PINs at the same moment
            counted = await db.partner_share_fails.count_documents({"phone": await ps.phone_hash(db, "9000000002"), "cleared": {"$ne": True}})
            assert counted <= 5 and sum(r.status_code == 429 for r in burst) >= 3
            kept = []
            for coll in ("partner_share_fails", "login_fails", "partner_share_days", "partner_share_nonces"):
                kept += await db[coll].find({}, {"_id": 0}).to_list(None)
            blob = json.dumps(kept, default=str)
            # no PIN as a value and no number in clear (hashes and timestamps may hold the same digits by chance)
            assert '"1111"' not in blob and '"0000"' not in blob and "9000000001" not in blob
            assert not partner.asked  # inbound never asks the partner
        finally:
            await close()
    asyncio.run(go())


def test_outbound_join():
    async def go():
        site, partner, db, session, http, verify_url, close = await world()
        try:
            body = lambda p, n: json.dumps({"phone": p, "pin": n}).encode()  # noqa: E731
            headers = {"Content-Type": "application/json", "Accept": "application/json", "Cookie": "jar=1"}
            assert await ps.join(db, session, body("9000000002", "2222"), headers) is None  # off by default
            await db.partner_settings.insert_one({"_id": "share", "outbound_on": True, "outbound_url": verify_url, "outbound_key": OUT_KEY})
            # a JEELIVE student who mistyped the PIN: the partner is never asked
            assert await ps.join(db, session, body("9000000001", "9999"), headers) is None and not partner.asked
            # not in either app: asked, no, nothing made
            assert await ps.join(db, session, body("9000000003", "3333"), headers) is None and len(partner.asked) == 1 and not site.signups
            r = await ps.join(db, session, body("9000000002", "2222"), headers)
            assert r is not None and r.status_code == 201 and account_deletion.signed_in_uid(r) == "u-9000000002"
            assert partner.asked[-1]["auth"] == f"Bearer {OUT_KEY}" and partner.asked[-1]["rid"]
            assert site.signups == [{"body": {"phone": "9000000002", "pin": "2222", "confirm_pin": "2222"}, "channel": "partner"}]
            assert site.names and site.names[0][0] == "Ravi Kumar" and "sess=new-9000000002" in site.names[0][1]
            day = await db.partner_share_days.find_one({"direction": "out"})
            assert day["joined"] == 1 and day["no"] == 1 and "9000000002" not in json.dumps(day, default=str)
            # once the account exists the website knows it: the next wrong PIN stays a plain 401
            assert await ps.join(db, session, body("9000000002", "0000"), headers) is None and len(partner.asked) == 2
        finally:
            await close()
    asyncio.run(go())


def test_phone_forms():
    assert ps.phone_of("+91 98765 43210") == "9876543210" and ps.phone_of("919876543210") == "9876543210"
    assert ps.phone_of("5876543210") == "" and ps.phone_of(12) == ""
