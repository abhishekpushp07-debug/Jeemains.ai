"""P117 security hardening: JRN-11701 (PIN/recovery limits, no account-exists leak), JRN-11703/11704 (production lockdown, CORS,
headers - the middleware run in production mode in-process, so the preview server is never switched), JRN-11705 (write rate and
body limits on the live server, from fake forwarded addresses), JRN-11706 (duel and room WebSockets reject forged players)."""
import asyncio
import json
import random
import uuid

import httpx
import pymongo
import pytest
import requests
import websockets
from dotenv import dotenv_values
from fastapi import FastAPI

from core import abuse, lockdown

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
CH = "jee-phy-11-laws-of-motion"


def guest():
    return {"X-Guest-Id": "t117" + uuid.uuid4().hex[:12]}


def ip():
    return f"203.0.{random.randint(1, 254)}.{random.randint(1, 254)}"


def phone():
    return "9" + "".join(random.choice("0123456789") for _ in range(9))


# ---------- JRN-11701 ----------
def test_wrong_pins_lock_with_backoff_and_never_say_if_the_account_exists():
    real, ghost, net = phone(), phone(), {"X-Real-IP": ip()}
    M.accounts.delete_many({"phone": {"$in": [real, ghost]}})
    r = requests.post(f"{B}/account/create", headers=net, json={"name": "Tee Seventeen", "phone": real, "pin": "4826", "pin2": "4826"})
    assert r.status_code == 201, r.text
    answers = {}
    for who in (real, ghost):
        out = [requests.post(f"{B}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": who, "pin": "1111"}) for _ in range(7)]
        answers[who] = [(x.status_code, x.json().get("detail")) for x in out]
    assert answers[real] == answers[ghost]  # same codes and words for a real and a missing number
    assert [c for c, _ in answers[real]][:4] == [401] * 4 and all(c == 429 for c, _ in answers[real][4:])
    assert requests.post(f"{B}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": real, "pin": "4826"}).status_code == 429  # locked
    M.auth_limits.update_one({"key": f"pin:{real}"}, {"$set": {"lock_s": 1}})  # the cooldown has run out
    import time
    time.sleep(1.5)
    assert requests.post(f"{B}/account/signin", headers={"X-Real-IP": ip()}, json={"phone": real, "pin": "4826"}).status_code == 200
    M.accounts.delete_many({"phone": real})


def test_forgot_pin_answers_the_same_for_a_missing_number():
    real, ghost = phone(), phone()
    M.accounts.delete_many({"phone": {"$in": [real, ghost]}})
    assert requests.post(f"{B}/account/create", headers={"X-Real-IP": ip()}, json={"name": "Tee Reset", "phone": real, "pin": "4826", "pin2": "4826"}).status_code == 201
    a = requests.post(f"{B}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": real, "pin": "5937", "pin2": "5937"})
    b = requests.post(f"{B}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": ghost, "pin": "5937", "pin2": "5937"})
    assert (a.status_code, a.json()) == (b.status_code, b.json()) == (200, {"ok": True, "message": a.json()["message"]})
    assert not M.accounts.find_one({"phone": ghost})
    # per number: 3 resets a day, then 429 for real and missing numbers alike
    for who in (real, ghost):
        codes = [requests.post(f"{B}/account/forgot-pin", headers={"X-Real-IP": ip()}, json={"phone": who, "pin": "5937", "pin2": "5937"}).status_code for _ in range(3)]
        assert codes[-1] == 429, codes
    M.accounts.delete_many({"phone": real})
    M.auth_limits.delete_many({"key": {"$in": [f"reset:{real}", f"reset:{ghost}"]}})


# ---------- JRN-11703 / 11704 (production mode, in-process) ----------
def _app():
    app = FastAPI()

    @app.get("/api/docs")
    async def docs():
        return {"ok": 1}

    @app.get("/api/perf/v1/owner/sessions")
    async def owner():
        return {"ok": 1}

    @app.get("/api/home")
    async def home():
        return {"ok": 1}
    from starlette.middleware.cors import CORSMiddleware
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "PUT"], allow_headers=["*"])
    app.add_middleware(lockdown.Lockdown)
    return app


@pytest.mark.parametrize("prod", [True, False])
def test_production_lockdown_cors_and_headers(monkeypatch, prod):
    monkeypatch.setattr(lockdown.mode, "production", lambda: prod)

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=_app()), base_url="https://app.witcards.test") as c:
            dev = await c.get("/api/docs")
            owner = await c.get("/api/perf/v1/owner/sessions")
            own = await c.get("/api/home", headers={"Origin": "https://app.witcards.test"})
            evil = await c.get("/api/home", headers={"Origin": "https://evil.example"})
            pre = await c.options("/api/home", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
            plain = await c.get("/api/home", headers={"X-Forwarded-Proto": "https"})
            return dev, owner, own, evil, pre, plain
    dev, owner, own, evil, pre, plain = asyncio.run(run())
    assert dev.status_code == (404 if prod else 200) and owner.status_code == 200
    assert own.headers.get("access-control-allow-origin") and own.status_code == 200
    if prod:
        assert "access-control-allow-origin" not in evil.headers and pre.status_code == 403
    else:
        assert evil.headers.get("access-control-allow-origin") == "*"
    h = plain.headers
    assert h["x-content-type-options"] == "nosniff" and h["referrer-policy"] == "strict-origin-when-cross-origin" and h["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in h["content-security-policy"] and h["strict-transport-security"].startswith("max-age=")


def test_dev_route_list_matches_the_live_routes():
    paths = requests.get(f"{B}/openapi.json").json()["paths"]
    for p in lockdown.DEV_PATHS:
        if p not in ("/api/docs", "/api/openapi.json", "/api/redoc") and p not in lockdown.FLAG_GATED:
            assert p in paths, f"{p} is no longer a route: update core/lockdown.DEV_PATHS"


# ---------- JRN-11705 ----------
def test_write_flood_is_rate_limited_and_honest_traffic_is_not():
    flood, honest = ip(), ip()
    codes = [requests.post(f"{B}/perf/v1/beacon", headers={"X-Real-IP": flood}, json={}).status_code for _ in range(abuse.RATE["/api/perf/v1/beacon"] + 5)]
    assert codes.count(429) == 5 and set(codes[:abuse.RATE["/api/perf/v1/beacon"]]) == {204}
    assert requests.post(f"{B}/perf/v1/beacon", headers={"X-Real-IP": honest}, json={}).status_code == 204
    r = requests.post(f"{B}/perf/v1/beacon", headers={"X-Real-IP": flood}, json={})
    assert r.status_code == 429 and int(r.headers["retry-after"]) >= 1


def test_oversized_bodies_are_refused_before_the_route():
    big = json.dumps({"x": "y" * (70 * 1024)})
    assert requests.post(f"{B}/perf/v1/beacon", headers={"X-Real-IP": ip(), "content-type": "application/json"}, data=big).status_code == 413
    huge = "y" * (1024 * 1024 + 10)
    assert requests.post(f"{B}/rf/sessions", headers={"X-Real-IP": ip(), **guest(), "content-type": "application/json"}, data=huge).status_code == 413

    def chunks():
        for _ in range(80):
            yield b"z" * 16384
    assert requests.post(f"{B}/match/v1/sessions", headers={"X-Real-IP": ip(), **guest(), "content-type": "application/json"}, data=chunks()).status_code == 413


# ---------- JRN-11706 ----------
async def _ws_close(url, hello):
    async with websockets.connect(url) as s:
        await s.send(json.dumps(hello))
        try:
            msg = await asyncio.wait_for(s.recv(), timeout=5)
            return ("msg", msg[:40])
        except websockets.ConnectionClosed as e:
            return ("closed", e.rcvd.code if e.rcvd else None)


def test_websockets_reject_forged_players():
    a = guest()
    d = requests.post(f"{B}/rf/duels", headers=a, json={"exam": "JEE", "picks": [{"subject": "Physics"}], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    room = requests.post(f"{B}/match/v1/rooms", headers=a, json={"chapter_ids": [CH], "level": 1}).json()
    pid_a = next(s["pid"] for s in d["players"]) if d.get("players") else None
    ws = "ws://localhost:8001/api"

    async def run():
        return {
            "rf_owner": await _ws_close(f"{ws}/rf/duels/{d['id']}/ws", {"guest": a["X-Guest-Id"]}),
            "rf_other": await _ws_close(f"{ws}/rf/duels/{d['id']}/ws", {"guest": guest()["X-Guest-Id"]}),
            "rf_pid_as_guest": await _ws_close(f"{ws}/rf/duels/{d['id']}/ws", {"guest": pid_a or "x"}),
            "rf_bad_token": await _ws_close(f"{ws}/rf/duels/{d['id']}/ws", {"token": "forged"}),
            "room_owner": await _ws_close(f"{ws}/match/v1/rooms/{room['room_id']}/ws", {"guest": a["X-Guest-Id"]}),
            "room_other": await _ws_close(f"{ws}/match/v1/rooms/{room['room_id']}/ws", {"guest": guest()["X-Guest-Id"]}),
            "room_watch_lobby": await _ws_close(f"{ws}/match/v1/rooms/{room['room_id']}/ws", {"guest": guest()["X-Guest-Id"], "watch": True}),
        }
    got = asyncio.run(run())
    assert got["rf_owner"][0] == "msg" and got["room_owner"][0] == "msg", got
    for k in ("rf_other", "rf_pid_as_guest", "rf_bad_token", "room_other", "room_watch_lobby"):
        assert got[k][0] == "closed" and got[k][1] in (4401, 4404), (k, got[k])
