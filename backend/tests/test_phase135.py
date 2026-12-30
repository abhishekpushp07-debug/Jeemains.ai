# Phase 135: the DEV-only meter stays out of production (headers, route, listener).
import asyncio

import httpx
import pytest

from core import perf135
from features.colleges import mode


def test_meter_is_off_in_production(monkeypatch):
    monkeypatch.setattr(mode, "production", lambda: True)
    monkeypatch.setenv("DEV_ROUTES", "1")
    assert perf135.enabled() is False and perf135.listeners() == []

    class App:
        def __init__(self):
            self.mw, self.routes = [], []

        def include_router(self, *a, **k):
            self.routes.append(a)

        def add_middleware(self, *a, **k):
            self.mw.append(a)
    app = App()
    perf135.install(app)
    assert app.mw == [] and app.routes == []  # no headers, no route


def test_meter_log_route_is_locked_in_production(monkeypatch):
    from server import app
    monkeypatch.setattr(mode, "production", lambda: True)

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return await c.get("/api/dev/perf135/log")
    assert asyncio.run(go()).status_code == 404


def test_meter_counts_commands_in_preview():
    if not perf135.enabled():
        pytest.skip("DEV_ROUTES=1 preview only")
    from server import app

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return await c.get("/api/app/bootstrap")
    r = asyncio.run(go())
    assert r.status_code == 200 and int(r.headers["x-perf135-q"]) >= 1 and "app;dur=" in r.headers["server-timing"]



def test_meter_is_off_on_the_preview_without_its_own_flag(monkeypatch):
    monkeypatch.setattr(mode, "production", lambda: False)
    monkeypatch.setenv("DEV_ROUTES", "1")
    monkeypatch.delenv("PERF135_METER", raising=False)
    assert perf135.enabled() is False and perf135.listeners() == []
    monkeypatch.setenv("PERF135_METER", "1")
    assert perf135.enabled() is True


def test_meter_log_keeps_no_query_strings_or_bodies(monkeypatch):
    monkeypatch.setenv("PERF135_METER", "1")
    monkeypatch.setattr(mode, "production", lambda: False)
    monkeypatch.setenv("DEV_ROUTES", "1")

    async def inner(scope, receive, send):
        await receive()
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"{}"})

    async def go():
        msgs = [{"type": "http.request", "body": b'{"phone":"6000000391","pin":"3519"}'}]
        sent = []

        async def receive():
            return msgs.pop(0)

        async def send(m):
            sent.append(m)
        scope = {"type": "http", "path": "/api/account/signin", "method": "POST", "query_string": b"token=abc&phone=6000000391", "headers": []}
        await perf135.Meter(inner)(scope, receive, send)
        return sent
    perf135.LOG.clear()
    asyncio.run(go())
    rec = perf135.LOG[-1]
    assert set(rec) == {"path", "method", "at", "status", "ms", "q", "db_ms", "cmds"}
    flat = repr(rec)
    assert "6000000391" not in flat and "3519" not in flat and "token" not in flat
