"""NeetLive accounts inside the app (jl_sites.py; owner, 20 Dec 2026): the app's NEET section signs in and signs up with
NeetLive's number + PIN; JEE stays on jeelive.ai; a phone already signed in keeps its account's website.

What must hold:
  * a NEET run (X-JL-Site: neetlive) with no session goes to NeetLive, only while NEET is open and NeetLive's key is in;
  * the jar remembers its website: later calls follow it, whatever the phone asks; a jar without a site is jeelive.ai's;
  * a sign-in on the other website sends none of the old website's cookies, and replaces them only when it succeeds;
  * NeetLive's auth answers name the student by their player id ("nl-" + NeetLive's id); other answers pass untouched;
  * each website gets its own key and its own shield: NeetLive never sees APP_SERVER_KEY, jeelive.ai never NeetLive's;
  * Rapid Fire's pass for a NeetLive session is checked on NeetLive and is "nl-" + the id; jeelive.ai-only doors never
    read a NeetLive jar; Forgot PIN for NEET points to NeetLive.

In-process against a SCRATCH database (<DB_NAME>_neetlive_accounts_selftest, reused, never dropped); the websites are
stood in for and never called; nothing in this file deletes anything."""
import asyncio
import json
import os
import sys
import uuid

import pytest
from multidict import CIMultiDict
from starlette.requests import Request

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
import jl_proxy  # noqa: E402
import jl_sites  # noqa: E402
import jl_transport  # noqa: E402
import witcircle  # noqa: E402
from jl_transport import Upstream  # noqa: E402

NL_KEY, JL_KEY = "n" * 40, "j" * 30


def answer(status, data, cookies=()):
    headers = CIMultiDict({"content-type": "application/json"})
    for c in cookies:
        headers.add("set-cookie", c)
    return Upstream(status, headers, json.dumps({"data": data, "error": None, "meta": {"api_version": "1"}}).encode())


def asked(method, path, body=None, site=""):
    raw = json.dumps(body).encode() if body is not None else b""

    async def receive():
        return {"type": "http.request", "body": raw, "more_body": False}
    headers = [(b"content-type", b"application/json"), (b"accept", b"application/json")]
    if site:
        headers.append((b"x-jl-site", site.encode()))
    return Request({"type": "http", "method": method, "path": "/api/jl/" + path, "query_string": b"", "client": ("127.0.0.1", 1),
                    "headers": headers}, receive)


@pytest.fixture
def world(monkeypatch):
    from pymongo import AsyncMongoClient
    db = AsyncMongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + "_neetlive_accounts_selftest"]
    monkeypatch.setattr(jl_proxy, "db", db)
    monkeypatch.setenv("NEETLIVE_SERVER_KEY", NL_KEY)
    monkeypatch.setenv("APP_SERVER_KEY", JL_KEY)
    monkeypatch.setenv("NEETLIVE_API", "https://neetlive.example/api")
    monkeypatch.setenv("JEELIVE_API", "https://jeelive.example/api")
    switch = {"neet": True}

    async def public(_db):
        return dict(switch)
    monkeypatch.setattr(witcircle, "public", public)

    async def no_guard(*_a, **_k):
        return None, None
    monkeypatch.setattr(jl_proxy.login_guard, "check", no_guard)
    calls, replies = [], []

    async def stand_in(client, method, url, *, path, params, body, headers):
        calls.append({"url": url, "cookie": headers.get("Cookie", ""), "method": method})
        return replies.pop(0)
    monkeypatch.setattr(jl_proxy, "canonical_request", stand_in)
    return {"db": db, "calls": calls, "replies": replies, "switch": switch}


def sid():
    return "nl-selftest-" + uuid.uuid4().hex[:16]


def run(coro):
    return asyncio.run(coro)


def test_a_neet_sign_up_goes_to_neetlive_and_the_jar_keeps_it(world):
    async def go():
        s, nid = sid(), str(uuid.uuid4())
        world["replies"].append(answer(200, {"id": nid, "phone": "+919000107001", "role": "student", "exam": "NEET UG"},
                                       ["access_token=NA; Path=/; HttpOnly", "refresh_token=NR; Path=/; HttpOnly"]))
        out = await jl_proxy.forward_jeelive("auth/phone/signup", asked("POST", "auth/phone/signup", {"phone": "9000107001", "pin": "1071", "confirm_pin": "1071"}, "neetlive"), s)
        assert world["calls"][-1]["url"] == "https://neetlive.example/api/auth/phone/signup"
        assert out.status_code == 200 and out.headers["x-jl-site"] == "neetlive"
        assert json.loads(out.body)["data"]["id"] == "nl-" + nid, "the app knows the student by their player id"
        jar = await world["db"].jl_jars.find_one({"sid": s})
        assert jar["site"] == "neetlive" and jar["uid"] == "nl-" + nid
        # every later call follows the jar, even from a phone that no longer asks (or asks for jeelive.ai)
        world["replies"].append(answer(200, {"items": [], "total": 0}))
        out = await jl_proxy.forward_jeelive("my/tests", asked("GET", "my/tests"), s)
        assert world["calls"][-1]["url"] == "https://neetlive.example/api/my/tests" and "access_token=NA" in world["calls"][-1]["cookie"]
        assert json.loads(out.body)["data"] == {"items": [], "total": 0}, "a non-auth answer passes untouched"
        world["replies"].append(answer(200, {"user": {"id": nid, "phone": "+919000107001", "role": "student"}}))
        out = await jl_proxy.forward_jeelive("auth/session", asked("GET", "auth/session"), s)
        assert json.loads(out.body)["data"]["user"]["id"] == "nl-" + nid
    run(go())


def test_jee_and_existing_sessions_stay_on_jeelive(world):
    async def go():
        # a JEE phone with no session: jeelive.ai, its answer untouched
        s, jid = sid(), str(uuid.uuid4())
        body = {"id": jid, "phone": "+919000000001", "role": "student"}
        world["replies"].append(answer(200, body, ["access_token=JA; Path=/"]))
        out = await jl_proxy.forward_jeelive("auth/phone", asked("POST", "auth/phone", {"phone": "9000000001", "pin": "1234"}), s)
        assert world["calls"][-1]["url"] == "https://jeelive.example/api/auth/phone" and out.headers["x-jl-site"] == "jeelive"
        assert json.loads(out.body)["data"]["id"] == jid
        # an old jar (no site field) already signed in: a NEET run's calls stay on jeelive.ai (owner: "rehne do")
        old = sid()
        await world["db"].jl_jars.insert_one({"sid": old, "cookies": {"access_token": "OLD"}})
        world["replies"].append(answer(200, {"user": {"id": jid, "phone": "+919000000001", "role": "student"}}))
        out = await jl_proxy.forward_jeelive("auth/session", asked("GET", "auth/session", site="neetlive"), old)
        assert world["calls"][-1]["url"] == "https://jeelive.example/api/auth/session" and "access_token=OLD" in world["calls"][-1]["cookie"]
        assert out.headers["x-jl-site"] == "jeelive"
    run(go())


def test_neetlive_only_while_neet_is_open_and_its_key_is_in(world, monkeypatch):
    async def go():
        world["switch"]["neet"] = False
        world["replies"].append(answer(200, {"user": None}))
        await jl_proxy.forward_jeelive("auth/session", asked("GET", "auth/session", site="neetlive"), sid())
        assert world["calls"][-1]["url"].startswith("https://jeelive.example/"), "NEET switched off: jeelive.ai, as before"
        world["switch"]["neet"] = True
        monkeypatch.setenv("NEETLIVE_SERVER_KEY", "short")
        world["replies"].append(answer(200, {"user": None}))
        await jl_proxy.forward_jeelive("auth/session", asked("GET", "auth/session", site="neetlive"), sid())
        assert world["calls"][-1]["url"].startswith("https://jeelive.example/"), "no usable NeetLive key: jeelive.ai"
        monkeypatch.setenv("NEETLIVE_SERVER_KEY", NL_KEY)
        world["replies"].append(answer(200, {"user": None}))
        await jl_proxy.forward_jeelive("auth/session", asked("GET", "auth/session", site="anything-else"), sid())
        assert world["calls"][-1]["url"].startswith("https://jeelive.example/")
    run(go())


def test_a_sign_in_on_the_other_website_replaces_the_session_only_when_it_works(world):
    async def go():
        s = sid()
        await world["db"].jl_jars.insert_one({"sid": s, "cookies": {"access_token": "JA", "refresh_token": "JR", "jl_extra": "X"}, "site": "jeelive"})
        world["replies"].append(answer(401, None))
        world["replies"].append(answer(401, None))  # not a jeelive.ai number + PIN either
        out = await jl_proxy.forward_jeelive("auth/phone", asked("POST", "auth/phone", {"phone": "9000107001", "pin": "0000"}, "neetlive"), s)
        assert out.status_code == 401 and world["calls"][-2]["url"].startswith("https://neetlive.example/")
        assert world["calls"][-2]["cookie"] == "", "jeelive.ai's cookies never go to NeetLive"
        assert world["calls"][-1]["url"] == "https://jeelive.example/api/auth/phone"
        jar = await world["db"].jl_jars.find_one({"sid": s})
        assert jar["site"] == "jeelive" and jar["cookies"]["access_token"] == "JA", "a refused sign-in changes nothing"
        nid = str(uuid.uuid4())
        world["replies"].append(answer(200, {"id": nid, "phone": "+919000107001", "role": "student"}, ["access_token=NA; Path=/", "refresh_token=NR; Path=/"]))
        await jl_proxy.forward_jeelive("auth/phone", asked("POST", "auth/phone", {"phone": "9000107001", "pin": "1071"}, "neetlive"), s)
        jar = await world["db"].jl_jars.find_one({"sid": s})
        assert jar["site"] == "neetlive" and jar["cookies"] == {"access_token": "NA", "refresh_token": "NR"}, "only NeetLive's cookies are left"
    run(go())


def test_a_jee_account_signs_in_from_the_neet_section(world):
    """Owner: NEET students on jeelive.ai accounts stay on them, also when they sign in again from the NEET section."""
    async def go():
        s, jid = sid(), str(uuid.uuid4())
        world["replies"].append(answer(401, None))  # NeetLive: not its number + PIN
        world["replies"].append(answer(200, {"id": jid, "phone": "+919000000001", "role": "student"}, ["access_token=JA2; Path=/"]))
        out = await jl_proxy.forward_jeelive("auth/phone", asked("POST", "auth/phone", {"phone": "9000000001", "pin": "1234"}, "neetlive"), s)
        assert [c["url"] for c in world["calls"][-2:]] == ["https://neetlive.example/api/auth/phone", "https://jeelive.example/api/auth/phone"]
        assert out.status_code == 200 and out.headers["x-jl-site"] == "jeelive"
        assert json.loads(out.body)["data"]["id"] == jid, "a jeelive.ai answer keeps the website's own id"
        jar = await world["db"].jl_jars.find_one({"sid": s})
        assert jar["site"] == "jeelive" and jar["uid"] == jid and jar["cookies"] == {"access_token": "JA2"}
        # a sign-up from the NEET section never goes to jeelive.ai
        world["replies"].append(answer(409, None))
        n = len(world["calls"])
        await jl_proxy.forward_jeelive("auth/phone/signup", asked("POST", "auth/phone/signup", {"phone": "9000000001", "pin": "1234", "confirm_pin": "1234"}, "neetlive"), sid())
        assert len(world["calls"]) == n + 1 and world["calls"][-1]["url"].startswith("https://neetlive.example/")
    run(go())



def test_each_website_gets_its_own_key_and_shield(monkeypatch):
    monkeypatch.setenv("NEETLIVE_SERVER_KEY", NL_KEY)
    monkeypatch.setenv("APP_SERVER_KEY", JL_KEY)
    monkeypatch.setenv("NEETLIVE_API", "https://neetlive.example/api")
    monkeypatch.setenv("JEELIVE_API", "https://jeelive.example/api")
    student = {"X-Forwarded-For": "1.2.3.4"}
    nl = jl_transport.relay_headers(dict(student), "https://neetlive.example/api/auth/me")
    jl = jl_transport.relay_headers(dict(student), "https://jeelive.example/api/auth/me")
    assert nl["X-JL-Relay"] == NL_KEY and jl["X-JL-Relay"] == JL_KEY and nl["X-JeeLive-Student-IP"] == "1.2.3.4"
    assert jl_transport.relay_headers({"A": "b"})["X-JL-Relay"] == JL_KEY, "a call without an address: jeelive.ai's, as before"
    assert jl_sites.of_url("https://neetlive.example/api-other/x") is jl_sites.JEELIVE, "only NeetLive's own address is NeetLive's"
    monkeypatch.setenv("NEETLIVE_SERVER_KEY", "")
    assert "X-JL-Relay" not in jl_transport.relay_headers({"A": "b"}, "https://neetlive.example/api/x"), "no NeetLive key: no key at all"
    assert jl_sites.NEETLIVE.shield is not jl_sites.JEELIVE.shield


def test_player_ids_change_only_neetlive_account_answers():
    body = json.dumps({"data": {"id": "abc12345", "phone": "+91", "role": "student"}, "error": None, "meta": {"api_version": "1"}}).encode()
    assert json.loads(jl_sites.player_ids(jl_sites.NEETLIVE, "auth/me", body))["data"]["id"] == "nl-abc12345"
    assert jl_sites.player_ids(jl_sites.JEELIVE, "auth/me", body) == body
    assert jl_sites.player_ids(jl_sites.NEETLIVE, "attempts/1", body) == body
    twice = jl_sites.player_ids(jl_sites.NEETLIVE, "auth/me", jl_sites.player_ids(jl_sites.NEETLIVE, "auth/me", body))
    assert json.loads(twice)["data"]["id"] == "nl-abc12345", "never prefixed twice"
    assert jl_sites.player_ids(jl_sites.NEETLIVE, "auth/me", b"not json") == b"not json"
    sess = json.dumps({"data": {"user": None}, "error": None, "meta": {"api_version": "1"}}).encode()
    assert jl_sites.player_ids(jl_sites.NEETLIVE, "auth/session", sess) == sess
    assert jl_sites.NEETLIVE.uid("x" * 61) == "nl-" + "x" * 61 and len(jl_sites.NEETLIVE.uid("x" * 61)) == 64


def test_rapid_fire_pass_of_a_neetlive_session(world, monkeypatch):
    import rf_access
    from fastapi import FastAPI
    import httpx

    async def go():
        db = world["db"]
        s, nid = sid(), str(uuid.uuid4())
        await db.jl_jars.insert_one({"sid": s, "cookies": {"access_token": "NA"}, "site": "neetlive"})
        seen = []

        async def stand_in(client, method, url, *, path, params, body, headers):
            seen.append(url)
            return answer(200, {"id": nid, "phone": "+919000107001", "role": "student", "name": "Learner"})
        monkeypatch.setattr(rf_access, "canonical_request", stand_in)

        async def nothing(*_a, **_k):
            return None
        import social
        import student_numbers
        monkeypatch.setattr(social, "remember_identity", nothing)
        monkeypatch.setattr(student_numbers, "note_later", nothing)
        app = FastAPI()
        app.include_router(rf_access.make_access_router(db, lambda: None), prefix="/api")
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as c:
            r = await c.post("/api/rf/access", json={}, headers={"X-JL-Sid": s})
        assert r.status_code == 200 and r.json()["user_id"] == "nl-" + nid
        assert seen == ["https://neetlive.example/api/auth/me"]
        assert (await db.jl_jars.find_one({"sid": s}))["uid"] == "nl-" + nid
    run(go())


def test_jeelive_only_doors_never_read_a_neetlive_jar_and_forgot_pin_points_to_neetlive(world, monkeypatch):
    async def go():
        db = world["db"]
        s = sid()
        await db.jl_jars.insert_one({"sid": s, "cookies": {"access_token": "NA"}, "site": "neetlive"})
        # the same filter choice.py, high_chance.py, score200.py and shift_papers.py use
        assert await db.jl_jars.find_one({"sid": s, "site": {"$ne": "neetlive"}}) is None
        assert await jl_proxy.load_jeelive_jar(s) == {}
        assert await jl_proxy.load_jar(s) == {"access_token": "NA"}
        assert (await jl_sites.of_request(db, asked("GET", "x"))) is jl_sites.JEELIVE, "no handle: what the phone asks for"
    run(go())

    import pin_reset
    from fastapi import FastAPI
    import httpx
    import random

    async def forgot():
        from pymongo import AsyncMongoClient
        db = AsyncMongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + "_neetlive_accounts_selftest"]  # this loop's own client
        on_jeelive, owner_calls = set(), []

        async def owner_call(self, method, path, **kwargs):  # jeelive.ai's owner doors, stood in for (never called)
            owner_calls.append(path)
            if path == "admin/students":
                n = kwargs["params"]["q"]
                items = [{"id": "jee-" + n, "phone": "+91" + n, "pin_version": 1}] if n in on_jeelive else []
                return httpx.Response(200, json={"data": {"items": items}, "error": None, "meta": {"api_version": "1"}})
            return httpx.Response(200, json={"data": {"ok": True}, "error": None, "meta": {"api_version": "1"}})
        monkeypatch.setattr(pin_reset.Owner, "call", owner_call)
        app = FastAPI()
        app.include_router(pin_reset.make_pin_reset(db), prefix="/api")
        ip = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"  # a fresh address: its own limit
        phone = lambda: "6" + "".join(random.choice("0123456789") for _ in range(9))  # noqa: E731
        body = lambda n: {"phone": n, "new_pin": "1234", "confirm_pin": "1234"}  # noqa: E731
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as c:
            # signed out in the NEET section, a NeetLive-only number: NeetLive's own Forgot PIN
            r = await c.post("/api/account/forgot-pin", json=body(phone()), headers={"X-JL-Site": "neetlive", "X-Forwarded-For": ip})
            assert r.status_code == 409 and "neetlive.ai" in r.json()["detail"]
            # signed out in the NEET section, a number on jeelive.ai: its JEE PIN is made new here, as always
            n = phone()
            on_jeelive.add(n)
            r = await c.post("/api/account/forgot-pin", json=body(n), headers={"X-JL-Site": "neetlive", "X-Forwarded-For": ip})
            assert r.status_code == 200 and owner_calls[-1] == "auth/owner/student-pin-reset"
            # signed in on NeetLive: NeetLive's, and jeelive.ai is never asked
            s = sid()
            await db.jl_jars.insert_one({"sid": s, "cookies": {"access_token": "NA"}, "site": "neetlive"})
            asked_before = len(owner_calls)
            r = await c.post("/api/account/forgot-pin", json=body(n), headers={"X-JL-Sid": s, "X-Forwarded-For": ip})
            assert r.status_code == 409 and len(owner_calls) == asked_before
            # signed in on a jeelive.ai account in the NEET section: the JEE form works
            j = sid()
            await db.jl_jars.insert_one({"sid": j, "cookies": {"access_token": "JA"}})
            r = await c.post("/api/account/forgot-pin", json=body(n), headers={"X-JL-Sid": j, "X-JL-Site": "neetlive", "X-Forwarded-For": ip})
            assert r.status_code == 200
    run(forgot())
