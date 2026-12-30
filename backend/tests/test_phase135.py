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

