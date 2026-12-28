"""Pre-deploy (root): with DEV_ROUTES=1 in a production-mode backend, no dev/QA gate opens.

Production mode is forced with COLLEGES_MODE=production (features.colleges.mode). The app is driven in-process through
ASGI without its lifespan, so no bootstrap or release runs and nothing is written."""
import asyncio
import subprocess

import httpx
import pytest

from features.colleges import mode


@pytest.fixture
def prod(monkeypatch):
    monkeypatch.setenv("COLLEGES_MODE", "production")
    monkeypatch.setenv("DEV_ROUTES", "1")


def test_dev_routes_off_in_production(prod, monkeypatch):
    assert mode.production() and not mode.dev_routes()
    monkeypatch.setenv("COLLEGES_MODE", "preview")
    assert mode.dev_routes()


def test_match_gates_follow_portal_flags_only(prod, monkeypatch):
    from features.match import portal, rewards
    from features.match.duels import api as D
    from features.match.duels import cups

    async def flags(db=None):
        return {"JEE": False, "NEET": False}
    monkeypatch.setattr(portal, "portal_flags", flags)
    assert asyncio.run(D._gate("JEE")) is False
    assert asyncio.run(rewards.rewards_on(None, "JEE")) is False
    monkeypatch.setenv("MATCH_DUEL_BOT_WAIT_S", "1")
    assert D.bot_wait_s() == 20.0
    assert "mode.dev_routes()" in open(cups.__file__).read()


def test_qa_clocks_ignored_in_production(prod, monkeypatch):
    from features.cups import clock as cup_clock
    from features.daily import clock as day_clock

    def boom():
        raise AssertionError("production must not read rf_qa")
    monkeypatch.setattr(day_clock, "get_db", boom)
    monkeypatch.setattr(cup_clock, "get_db", boom)
    day_clock._cache[0] = -10.0
    cup_clock.forget()
    assert asyncio.run(day_clock.qa_on()) is False
    assert asyncio.run(cup_clock.qa_shift()) == (0.0, 0)
    day_clock._cache[0] = -10.0
    cup_clock.forget()


@pytest.mark.parametrize("cli", ["features.daily.qa_clock", "features.cups.qa_clock"])
def test_qa_clock_cli_refuses_in_production(cli):
    import os
    env = {**os.environ, "COLLEGES_MODE": "production", "DEV_ROUTES": "1"}
    r = subprocess.run(["python3", "-m", cli, "off"], cwd="/app/backend", env=env, capture_output=True, text=True, timeout=60)
    assert r.returncode != 0 and "REFUSED" in (r.stderr + r.stdout)


def test_dev_paths_404_in_production(prod):
    from server import app

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return {p: (await c.get(p)).status_code for p in ("/api/docs", "/api/openapi.json", "/api/redoc", "/api/fast",
                                                               "/api/telemetry/loop", "/api/telemetry/stalls", "/api/perf/v1/sessions",
                                                               "/api/llm/provider-check")}  # owner task: Anthropic provider check
    codes = asyncio.run(go())
    assert set(codes.values()) == {404}, codes


def test_trial_config_and_p125_not_reachable_in_production(prod):
    from server import app
    from features.trial import router as tr

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return (await c.get("/api/app/config")).json()
    cfg = asyncio.run(go())
    assert cfg["guest_trial_minutes"] == int(__import__("os").environ.get("GUEST_TRIAL_MINUTES", "10"))
    assert tr._out(True, 10 ** 6)["limit_s"] is None  # a signed-in student never has a limit
    paths = list(app.openapi()["paths"])  # every mounted API path
    assert not [p for p in paths if "hint" in p or "research" in p or "state-quota-2025" in p]
