# The NEET browser arena follows the neetlive.ai sign-in (rf_website.py NEETLIVE: the jeelive.ai contract on doors,
# cookies and a key of its own). A stand-in neetlive.ai (httpx.MockTransport) and a test database of its own
# (DB_NAME + "_t_nlweb"); the real websites, players, grants and profiles are never asked, read or written.
import json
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
NAME = ENV["DB_NAME"] + "_t_nlweb"
NL_KEY = "test-nl-relay-" + secrets.token_hex(16)
JL_KEY = "test-jl-relay-" + secrets.token_hex(16)
NL = "https://neet.test/api"
JL = "https://jee.test/api"
NL_SITE = rf_website.NEETLIVE


class Lazy:
    db = None

    def __getattr__(self, name):
        return getattr(Lazy.db, name)


def wrap(data):
    return {"data": data, "error": None, "meta": {"api_version": "1", "request_id": "t"}}


class Website:
    """A stand-in website: its four doors as the contract says, answering only its own key and its own return address."""
    def __init__(self, base, key, return_to):
        self.base, self.key, self.return_to = base, key, return_to
        self.codes, self.alive, self.calls = {}, {}, []

    def handle(self, request: httpx.Request):
        path = request.url.path
        self.calls.append(path)
        if path.endswith("/rapid-fire/state"):
            return httpx.Response(200, json=wrap({"one_sign_in": False}))
        if request.headers.get("x-jl-relay") != self.key:
            return httpx.Response(403, json={"data": None, "error": {"code": "http_403", "message": "no"}, "meta": {"api_version": "1"}})
        body = json.loads(request.content)
        if path.endswith("/rapid-fire/exchange"):
            c = self.codes.pop(body["code"], None)
            if not c or c["challenge"] != rf_website.challenge(body["verifier"]) or body["return_to"] != self.return_to:
                return httpx.Response(400, json={"data": None, "error": {"code": "http_400", "message": "gone"}, "meta": {"api_version": "1"}})
            link = secrets.token_urlsafe(32)
            self.alive[link] = True
            return httpx.Response(200, json=wrap({"link": link, "student": {"id": c["uid"], "name": c["name"], "mobile": "+919000000002"}}))
        if path.endswith("/rapid-fire/check"):
            return httpx.Response(200, json=wrap({"links": {i: self.alive.get(i, False) for i in body["links"]}}))
        return httpx.Response(404)

    def code_for(self, location: str, uid: str, name="Meera"):
        q = parse_qs(urlsplit(location).query)
        code = secrets.token_urlsafe(32)
        self.codes[code] = {"challenge": q["challenge"][0], "uid": uid, "name": name}
        return code, q["state"][0]


@pytest.fixture()
def sites(monkeypatch):
    nl, jl = Website(NL, NL_KEY, NL_SITE.return_to), Website(JL, JL_KEY, rf_website.RETURN_TO)

    def handler(request: httpx.Request):
        return (nl if str(request.url).startswith(NL) else jl).handle(request)

    monkeypatch.setenv("NEETLIVE_APP_KEY", NL_KEY)
    monkeypatch.setenv("NEETLIVE_API", NL)
    monkeypatch.setenv("APP_SERVER_KEY", JL_KEY)
    monkeypatch.setenv("JEELIVE_API", JL)
    monkeypatch.setattr(rf_website, "_client", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    monkeypatch.setitem(NL_SITE.reach, "at", -1e9)
    monkeypatch.setitem(rf_website.JEELIVE.reach, "at", -1e9)
    rf_website._rows.clear()
    return nl, jl


@pytest.fixture()
def client(sites):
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

    for path in ("/rf/ping", "/rf/sessions/s1/complete"):
        api.add_api_route(path, echo, methods=["GET", "POST"])
    app.include_router(api)
    rf_access.install_access_guard(app, Lazy())
    with TestClient(app, base_url="https://testserver") as c:
        c.cookies.set(rf_website.TEST_COOKIE, "1")
        yield c


def raw():
    return MongoClient(ENV["MONGO_URL"])[NAME]


def uid():
    return "TEST-nl-" + secrets.token_hex(4)


def nl_sign_in(client, nl, who, next_path="/api/arena", name="Meera"):
    a = client.get("/api/arena/neetlive-connect", params={"prompt": "none", "next": next_path}, follow_redirects=False)
    assert a.status_code == 302 and a.headers["location"].startswith(NL + "/rapid-fire/connect?")
    code, state = nl.code_for(a.headers["location"], who, name)
    back = client.get("/api/arena/neetlive-signin", params={"code": code, "state": state}, follow_redirects=False)
    return a, back


def test_without_the_key_the_neet_arena_plays_as_a_guest_and_never_bounces(client, sites, monkeypatch):
    monkeypatch.delenv("NEETLIVE_APP_KEY")
    a = client.get("/api/arena/neetlive-connect", params={"next": "/api/arena/rapid"}, follow_redirects=False)
    assert a.status_code == 303 and a.headers["location"] == "/api/arena/rapid" and "nl_rf_state" not in a.headers.get("set-cookie", "")
    s = client.get("/api/rf/nlweb/session")
    assert s.status_code == 401 and s.json()["code"] == "not_ready" and "neetlive.ai" in s.json()["detail"]
    assert client.get("/api/rf/nlweb/status").json()["state"] == "not_ready"
    assert sites[0].calls == []  # neetlive.ai was never asked


def test_the_bounce_goes_to_neetlive_with_its_own_return_address_and_cookie(client, sites):
    a = client.get("/api/arena/neetlive-connect", params={"prompt": "signup", "next": "/api/arena/rapid"}, follow_redirects=False)
    q = parse_qs(urlsplit(a.headers["location"]).query)
    assert a.headers["location"].startswith(NL + "/rapid-fire/connect?")
    assert q["return_to"] == ["https://jeelive-mobile.emergent.host/api/arena/neetlive-signin"] and q["prompt"] == ["signup"]
    assert "nl_rf_state=" in a.headers["set-cookie"] and "HttpOnly" in a.headers["set-cookie"]
    h = raw().rf_web_handoffs.find_one({"_id": rf_website._sha(q["state"][0])})
    assert h["site"] == "neetlive" and h["next"] == "/api/arena/rapid"


def test_a_neetlive_student_plays_as_nl_prefixed_player_without_their_number(client, sites):
    nl, _ = sites
    who = uid()
    _, back = nl_sign_in(client, nl, who, "/api/arena/rapid")
    assert back.status_code == 303 and back.headers["location"] == "/api/arena/rapid"
    assert any(c.startswith("nl_rf_web=") and "HttpOnly" in c for c in back.headers.get_list("set-cookie"))
    s = client.get("/api/rf/nlweb/session")
    assert s.status_code == 200 and s.json()["user_id"] == "nl-" + who
    ping = client.get("/api/rf/ping", headers={"Authorization": "Bearer " + s.json()["token"]})
    assert ping.status_code == 200 and ping.json()["uid"] == "nl-" + who
    link = raw().rf_web_links.find_one({"uid": "nl-" + who})
    assert link["site"] == "neetlive" and link["active"]
    assert "+919000000002" not in json.dumps(list(raw().student_numbers.find({}, {"_id": 0}))) if "student_numbers" in raw().list_collection_names() else True
    # the jeelive.ai doors do not see the neetlive.ai student
    assert client.get("/api/rf/web/session").json()["code"] == "no_link"


def test_a_jeelive_bounce_cannot_come_back_through_the_neetlive_door(client, sites):
    nl, jl = sites
    a = client.get("/api/arena/website-connect", follow_redirects=False)
    code, state = jl.code_for(a.headers["location"], uid())
    client.cookies.set("nl_rf_state", state, path="/api/arena")
    back = client.get("/api/arena/neetlive-signin", params={"code": code, "state": state}, follow_redirects=False)
    assert back.status_code == 303 and not any(c.startswith("nl_rf_web=") for c in back.headers.get_list("set-cookie"))
    assert raw().rf_web_handoffs.find_one({"_id": rf_website._sha(state)})["used"] is False  # still jeelive.ai's own


def test_only_neetlives_key_ends_neetlive_links(client, sites):
    nl, _ = sites
    who = uid()
    nl_sign_in(client, nl, who)
    token = client.get("/api/rf/nlweb/session").json()["token"]
    link = raw().rf_web_links.find_one({"uid": "nl-" + who})
    body = {"links_sha256": [link["_id"]], "reason": "signed_out"}
    assert client.post("/api/rf/neetlive-signout", json=body, headers={"X-JL-Relay": JL_KEY}).status_code == 401
    assert client.post("/api/rf/website-signout", json=body, headers={"X-JL-Relay": JL_KEY}).status_code == 200
    assert raw().rf_web_links.find_one({"_id": link["_id"]})["active"] is True  # jeelive.ai's notice never ends neetlive.ai's link
    assert client.post("/api/rf/neetlive-signout", json=body, headers={"X-JL-Relay": NL_KEY}).status_code == 200
    rf_website._rows.clear()
    lost = client.post("/api/rf/sessions/s1/complete", headers={"Authorization": "Bearer " + token})
    assert lost.status_code == 401 and lost.json()["code"] == "link_ended" and "neetlive.ai" in lost.json()["detail"]


def test_the_check_asks_neetlive_for_its_own_links(client, sites):
    nl, jl = sites
    who = uid()
    nl_sign_in(client, nl, who)
    token = client.get("/api/rf/nlweb/session").json()["token"]
    link = raw().rf_web_links.find_one({"uid": "nl-" + who})
    nl.alive[link["link"]] = False
    raw().rf_web_links.update_one({"_id": link["_id"]}, {"$set": {"checked_at": datetime.now(timezone.utc) - timedelta(seconds=10)}})
    rf_website._rows.clear()
    lost = client.post("/api/rf/sessions/s1/complete", headers={"Authorization": "Bearer " + token})
    assert lost.status_code == 401 and lost.json()["code"] == "link_ended"
    assert "/api/rapid-fire/check" in nl.calls and "/api/rapid-fire/check" not in jl.calls


def test_a_neetlive_without_its_doors_yet_is_never_bounced_to(client, sites, monkeypatch):
    nl, _ = sites
    real = nl.handle

    def no_door(request):
        return httpx.Response(404) if request.url.path.endswith("/rapid-fire/state") else real(request)

    monkeypatch.setattr(nl, "handle", no_door)
    a = client.get("/api/arena/neetlive-connect", params={"next": "/api/arena/rapid"}, follow_redirects=False)
    assert a.status_code == 303 and a.headers["location"] == "/api/arena/rapid"  # plays as a guest, never on a 404 page
