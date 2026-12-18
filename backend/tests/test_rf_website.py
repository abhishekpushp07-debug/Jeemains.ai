# Browser Rapid Fire follows the jeelive.ai sign-in (rf_website.py, website contract docs/app_reply_rf_v2): a stand-in
# website (httpx.MockTransport) and a test database of its own (DB_NAME + "_t_web"); the real website, players, grants and
# profiles are never asked, read or written.
import json
import logging
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from dotenv import dotenv_values
from fastapi import APIRouter, FastAPI, Header
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rf_access  # noqa: E402
import rf_website  # noqa: E402

ENV = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
NAME = ENV["DB_NAME"] + "_t_web"
KEY = "test-relay-" + secrets.token_hex(16)
SITE = "https://site.test/api"


class Lazy:
    db = None

    def __getattr__(self, name):
        return getattr(Lazy.db, name)


def wrap(data):
    return {"data": data, "error": None, "meta": {"api_version": "1", "request_id": "t"}}


class Site:
    """The website's four doors as the contract says (codes once, 60 s; check; the key on every server call)."""
    def __init__(self):
        self.codes, self.alive, self.down, self.calls = {}, {}, False, []

    def handler(self, request: httpx.Request):
        if self.down:
            raise httpx.ConnectError("down")
        path = request.url.path
        self.calls.append(path)
        if path.endswith("/rapid-fire/state"):
            return httpx.Response(200, json=wrap({"one_sign_in": False}))
        if request.headers.get("x-jl-relay") != KEY:
            return httpx.Response(403, json={"data": None, "error": {"code": "http_403", "message": "no"}, "meta": {"api_version": "1"}})
        body = json.loads(request.content)
        if path.endswith("/rapid-fire/exchange"):
            c = self.codes.pop(body["code"], None)
            if not c or c["challenge"] != rf_website.challenge(body["verifier"]) or body["return_to"] != rf_website.RETURN_TO:
                return httpx.Response(400, json={"data": None, "error": {"code": "http_400", "message": "gone"}, "meta": {"api_version": "1"}})
            link = secrets.token_urlsafe(32)
            self.alive[link] = True
            return httpx.Response(200, json=wrap({"link": link, "student": {"id": c["uid"], "name": c["name"], "mobile": "+919000000001"}}))
        if path.endswith("/rapid-fire/check"):
            return httpx.Response(200, json=wrap({"links": {i: self.alive.get(i, False) for i in body["links"]}}))
        return httpx.Response(404)

    def code_for(self, location: str, uid: str, name="Asha"):
        q = parse_qs(urlsplit(location).query)
        code = secrets.token_urlsafe(32)
        self.codes[code] = {"challenge": q["challenge"][0], "uid": uid, "name": name}
        return code, q["state"][0]


@pytest.fixture()
def site(monkeypatch):
    s = Site()
    monkeypatch.setenv("APP_SERVER_KEY", KEY)
    monkeypatch.setenv("JEELIVE_API", SITE)
    monkeypatch.setattr(rf_website, "_client", httpx.AsyncClient(transport=httpx.MockTransport(s.handler)))
    monkeypatch.setitem(rf_website.JEELIVE.reach, "at", -1e9)
    rf_website._rows.clear()
    return s


@pytest.fixture()
def client(site):
    @asynccontextmanager
    async def life(app):
        Lazy.db = AsyncIOMotorClient(ENV["MONGO_URL"])[NAME]
        await rf_website.ensure_indexes(Lazy.db)
        yield

    app = FastAPI(lifespan=life)
    api = APIRouter(prefix="/api")
    api.include_router(rf_website.make_router(Lazy()))

    def echo(x_rf_user: str = Header(None)):
        return {"uid": x_rf_user}

    for path in ("/rf/ping", "/rf/sessions/s1/complete", "/rf/duels/d1/answer"):
        api.add_api_route(path, echo, methods=["GET", "POST"])
    app.include_router(api)
    rf_access.install_access_guard(app, Lazy())
    with TestClient(app, base_url="https://testserver") as c:
        c.cookies.set(rf_website.TEST_COOKIE, "1")
        yield c


def raw():
    return MongoClient(ENV["MONGO_URL"])[NAME]


def sign_in(client, site, uid, next_path="/api/arena", name="Asha"):
    a = client.get("/api/arena/website-connect", params={"prompt": "none", "next": next_path}, follow_redirects=False)
    assert a.status_code == 302 and a.headers["location"].startswith(SITE + "/rapid-fire/connect?")
    code, state = site.code_for(a.headers["location"], uid, name)
    back = client.get("/api/arena/website-signin", params={"code": code, "state": state}, follow_redirects=False)
    return a, back, code, state


def uid():
    return "TEST-web-" + secrets.token_hex(4)


def test_the_bounce_carries_state_and_pkce_and_only_an_arena_address(client, site):
    a = client.get("/api/arena/website-connect", params={"prompt": "login", "next": "/api/arena/rapid/room/00000000-0000-4000-8000-000000000000"}, follow_redirects=False)
    q = parse_qs(urlsplit(a.headers["location"]).query)
    assert q["return_to"] == [rf_website.RETURN_TO] and q["prompt"] == ["login"] and len(q["state"][0]) == 43 and len(q["challenge"][0]) == 43
    assert a.headers["cache-control"] == "no-store" and a.headers["referrer-policy"] == "no-referrer"
    cookie = a.headers["set-cookie"]
    assert "jl_rf_state=" in cookie and "HttpOnly" in cookie and "Secure" in cookie and "samesite=lax" in cookie.lower()
    assert "jl_rf_back=" not in cookie  # leaving for the website is not a return
    h = raw().rf_web_handoffs.find_one({"_id": rf_website._sha(q["state"][0])})
    assert rf_website.challenge(h["verifier"]) == q["challenge"][0] and h["verifier"] not in a.headers["location"]
    assert h["next"].endswith("/rapid/room/00000000-0000-4000-8000-000000000000")
    for bad in ("https://evil.test/x", "//evil.test", "/api/arena/../owner", "/api/other", "/api/arena/%2e%2e/%2e%2e/entry",
                "/api/arena/a%2Fb", "/api/arena\\..\\entry", "/api/arena/website-connect", "/api/arena/website-signin/"):
        b = client.get("/api/arena/website-connect", params={"next": bad}, follow_redirects=False)
        state = parse_qs(urlsplit(b.headers["location"]).query)["state"][0]
        assert raw().rf_web_handoffs.find_one({"_id": rf_website._sha(state)})["next"] == "/api/arena", bad


def test_no_bounce_where_the_website_cannot_send_the_student_back(client, site):
    client.cookies.delete(rf_website.TEST_COOKIE)
    a = client.get("/api/arena/website-connect", params={"next": "/api/arena/rapid"}, follow_redirects=False)
    assert a.status_code == 303 and a.headers["location"] == "/api/arena/rapid" and "jl_rf_state" not in a.headers.get("set-cookie", "")
    note = a.headers.get("set-cookie", "")  # "straight back": the arena reads it once, so it does not ask again (no loop)
    assert note.startswith("jl_rf_back=1") and "Max-Age=60" in note and "HttpOnly" not in note and "Path=/api/arena" in note


def test_website_out_of_reach_means_no_bounce(client, site):
    site.down = True
    a = client.get("/api/arena/website-connect", follow_redirects=False)
    assert a.status_code == 303 and a.headers["location"] == "/api/arena"


def test_too_many_bounces_from_one_network_play_as_guests_at_once(client, site, monkeypatch):
    monkeypatch.setattr(rf_website, "BOUNCES_PER_MINUTE", 2)
    rf_website._bounces.clear()
    codes = [client.get("/api/arena/website-connect", follow_redirects=False).status_code for _ in range(3)]
    assert codes == [302, 302, 303]  # the third goes straight back (a guest), and no handoff is made for it
    rf_website._bounces.clear()


def test_a_signed_in_student_comes_back_with_a_clean_address_and_plays_as_themselves(client, site):
    who = uid()
    _, back, code, state = sign_in(client, site, who, "/api/arena/rapid")
    assert back.status_code == 303 and back.headers["location"] == "/api/arena/rapid"
    assert back.headers["referrer-policy"] == "no-referrer" and code not in back.headers["location"]
    cookies = back.headers.get_list("set-cookie")
    assert any(c.startswith("jl_rf_web=") and "HttpOnly" in c and "Secure" in c for c in cookies)
    assert any(c.startswith("jl_rf_back=1") and "HttpOnly" not in c for c in cookies)
    s = client.get("/api/rf/web/session")
    assert s.status_code == 200 and s.json()["user_id"] == who
    link = raw().rf_web_links.find_one({"uid": who})
    assert link["active"] and link["link"] not in json.dumps(s.json())
    ping = client.get("/api/rf/ping", headers={"Authorization": "Bearer " + s.json()["token"]})
    assert ping.status_code == 200 and ping.json()["uid"] == who
    # the same return again (a reload, a back button): nothing new, the code is not used twice
    again = client.get("/api/arena/website-signin", params={"code": code, "state": state}, follow_redirects=False)
    assert again.status_code == 303 and again.headers["location"] == "/api/arena" and not any(c.startswith("jl_rf_web=") for c in again.headers.get_list("set-cookie"))
    assert raw().rf_web_sessions.count_documents({"uid": who}) == 1


def test_a_state_that_is_not_this_browsers_changes_nothing(client, site):
    a = client.get("/api/arena/website-connect", follow_redirects=False)
    code, _ = site.code_for(a.headers["location"], uid())
    other = client.get("/api/arena/website-signin", params={"code": code, "state": "x" * 43}, follow_redirects=False)
    assert other.status_code == 303 and not any(c.startswith("jl_rf_web=") for c in other.headers.get_list("set-cookie"))
    assert client.get("/api/rf/web/session").json()["code"] == "no_link"


def test_guest_1_ends_the_browsers_student_and_a_new_student_replaces_the_old(client, site):
    first = uid()
    sign_in(client, site, first)
    assert client.get("/api/rf/web/session").json()["user_id"] == first
    second = uid()
    sign_in(client, site, second, name="Ravi")
    s = client.get("/api/rf/web/session").json()
    assert s["user_id"] == second  # the earlier student is gone from this browser
    assert raw().rf_web_sessions.find_one({"uid": first})["ended_at"] is not None
    a = client.get("/api/arena/website-connect", follow_redirects=False)
    state = parse_qs(urlsplit(a.headers["location"]).query)["state"][0]
    client.get("/api/arena/website-signin", params={"guest": "1", "state": state}, follow_redirects=False)
    assert client.get("/api/rf/web/session").json()["code"] == "no_link"


def test_the_sign_out_notice_ends_the_link_at_once(client, site):
    who = uid()
    sign_in(client, site, who)
    token = client.get("/api/rf/web/session").json()["token"]
    link = raw().rf_web_links.find_one({"uid": who})
    body = {"links_sha256": [link["_id"], "f" * 64], "reason": "signed_out"}
    assert client.post("/api/rf/website-signout", json=body).status_code == 401
    assert client.post("/api/rf/website-signout", json=body, headers={"X-JL-Relay": KEY[:-1] + "x"}).status_code == 401
    ok = client.post("/api/rf/website-signout", json=body, headers={"X-JL-Relay": KEY})
    assert ok.status_code == 200 and ok.json() == {"ok": True}
    assert client.post("/api/rf/website-signout", json=body, headers={"X-JL-Relay": KEY}).status_code == 200  # twice is fine
    ping = client.post("/api/rf/sessions/s1/complete", headers={"Authorization": "Bearer " + token})
    assert ping.status_code == 401 and ping.json()["code"] == "link_ended"
    assert client.get("/api/rf/web/status").json()["state"] in ("link_ended", "no_link")
    assert raw().rf_web_links.find_one({"_id": link["_id"]})["reason"] == "signed_out"


def test_the_check_catches_a_missed_notice_and_scores_wait_for_a_fresh_check(client, site):
    who = uid()
    sign_in(client, site, who)
    token = client.get("/api/rf/web/session").json()["token"]
    auth = {"Authorization": "Bearer " + token}
    link = raw().rf_web_links.find_one({"uid": who})
    # a check 10 s ago: a duel answer goes on without asking, a score asks the website first
    raw().rf_web_links.update_one({"_id": link["_id"]}, {"$set": {"checked_at": datetime.now(timezone.utc) - timedelta(seconds=10)}})
    rf_website._rows.clear()
    n = site.calls.count("/api/rapid-fire/check")
    assert client.post("/api/rf/duels/d1/answer", headers=auth).status_code == 200 and site.calls.count("/api/rapid-fire/check") == n
    assert client.post("/api/rf/sessions/s1/complete", headers=auth).status_code == 200 and site.calls.count("/api/rapid-fire/check") == n + 1
    # the website ended it and the notice never came: the next score finds out and is not the student's
    site.alive[link["link"]] = False
    raw().rf_web_links.update_one({"_id": link["_id"]}, {"$set": {"checked_at": datetime.now(timezone.utc) - timedelta(seconds=10)}})
    rf_website._rows.clear()
    lost = client.post("/api/rf/sessions/s1/complete", headers=auth)
    assert lost.status_code == 401 and lost.json()["code"] == "link_ended"


def test_website_out_of_reach_plays_on_for_60_s_then_as_a_guest(client, site):
    who = uid()
    sign_in(client, site, who)
    token = client.get("/api/rf/web/session").json()["token"]
    auth = {"Authorization": "Bearer " + token}
    link = raw().rf_web_links.find_one({"uid": who})
    site.down = True
    raw().rf_web_links.update_one({"_id": link["_id"]}, {"$set": {"checked_at": datetime.now(timezone.utc) - timedelta(seconds=30)}})
    rf_website._rows.clear()
    assert client.post("/api/rf/sessions/s1/complete", headers=auth).status_code == 200  # last good check 30 s ago
    raw().rf_web_links.update_one({"_id": link["_id"]}, {"$set": {"checked_at": datetime.now(timezone.utc) - timedelta(seconds=70)}})
    rf_website._rows.clear()
    late = client.get("/api/rf/ping", headers=auth)
    assert late.status_code == 401 and late.json()["code"] == "unverified"
    assert client.get("/api/rf/web/status").json()["state"] == "unverified"
    site.down = False  # a check succeeds again: the student is back
    assert client.get("/api/rf/web/status").json()["state"] == "on"


def test_the_access_log_never_shows_the_code_or_state():
    record = logging.LogRecord("uvicorn.access", logging.INFO, "", 0, '%s - "%s %s HTTP/%s" %d', ("1.2.3.4", "GET", "/api/arena/website-signin?code=abc&state=def", "1.1", 303), None)
    rf_website.RedactReturn().filter(record)
    assert "abc" not in record.getMessage() and "def" not in record.getMessage() and "[REDACTED]" in record.getMessage()
