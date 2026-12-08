# Stories 2.0 Phase 2: story opens and button taps. POST /api/app/stories/tap on a test database of its own (counts per
# India day, story, button and card; at most 60 a minute from one address), the owner's 14-day summary there, and
# on the real server only what writes nothing (refusals, closed doors, the CEO daily shape). Nothing is deleted.
import hashlib
import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stories  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
BASE = "http://localhost:8001/api"
TOKEN = os.environ.get("CEO_API_TOKEN") or ENV.get("CEO_API_TOKEN")


@pytest.fixture()
def app():
    name = f"{ENV['DB_NAME']}_t_stories_taps"
    sync = MongoClient(ENV["MONGO_URL"])[name]
    token = secrets.token_urlsafe(32)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "who": "te***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})

    @asynccontextmanager
    async def life(a):
        a.include_router(stories.make_router(AsyncIOMotorClient(ENV["MONGO_URL"])[name]), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, {"Cookie": f"jl_owner={token}"}, sync


def n_of(sync, key):
    return (sync.story_taps.find_one({"_id": key}) or {}).get("n", 0)


def test_taps_are_counted_per_day_story_button_and_card(app):
    c, h, sync = app
    day = datetime.now(stories.IST_TZ).date().isoformat()
    before = {k: n_of(sync, f"{day}:{k}") for k in ("pyq:open", "pyq:main", "bitsat:second", "wb:card:ab12cd34")}
    for body in ({"story": "pyq", "button": "open"}, {"story": "pyq", "button": "open"}, {"story": "pyq", "button": "main"},
                 {"story": "bitsat", "button": "second"}, {"story": "wb", "button": "card", "card": "ab12cd34"}):
        assert c.post("/api/app/stories/tap", json=body, headers={"X-Forwarded-For": "203.0.113.7"}).status_code == 204
    assert n_of(sync, f"{day}:pyq:open") == before["pyq:open"] + 2 and n_of(sync, f"{day}:pyq:main") == before["pyq:main"] + 1
    assert n_of(sync, f"{day}:bitsat:second") == before["bitsat:second"] + 1 and n_of(sync, f"{day}:wb:card:ab12cd34") == before["wb:card:ab12cd34"] + 1
    doc = sync.story_taps.find_one({"_id": f"{day}:wb:card:ab12cd34"})
    assert doc["day"] == day and doc["story"] == "wb" and doc["button"] == "card" and doc["card"] == "ab12cd34"
    assert set(doc) == {"_id", "n", "day", "story", "button", "card"}  # nothing about who tapped
    r = c.get("/api/owner/stories/taps", headers=h)
    assert r.status_code == 200 and r.json()["to"] == day and len(r.json()["days"]) == 14
    pyq = next(s for s in r.json()["stories"] if s["id"] == "pyq")
    assert pyq["open"] >= 2 and pyq["main"] >= 1 and r.json()["cards"].get("ab12cd34", 0) >= 1
    assert [s["id"] for s in r.json()["stories"]] == stories.STORY_ORDER


def test_one_address_counts_at_most_sixty_a_minute(app):
    c, _, sync = app
    day = datetime.now(stories.IST_TZ).date().isoformat()
    key, ip = f"{day}:chapters:open", f"198.51.100.{secrets.randbelow(250)}"
    before = n_of(sync, key)
    for _ in range(stories.TAPS_PER_MINUTE + 15):
        assert c.post("/api/app/stories/tap", json={"story": "chapters", "button": "open"}, headers={"X-Forwarded-For": ip}).status_code == 204
    # The minute can turn during the loop; then a second minute counts up to 60 again.
    assert stories.TAPS_PER_MINUTE <= n_of(sync, key) - before <= stories.TAPS_PER_MINUTE + 15
    assert n_of(sync, key) - before < stories.TAPS_PER_MINUTE + 15


@pytest.mark.parametrize("bad", [{"story": "nope", "button": "open"}, {"story": "pyq", "button": "share"}, {"story": "pyq", "button": "card"},
                                 {"story": "pyq", "button": "card", "card": "NOT-OURS"}, {"story": "pyq", "button": "main", "card": "ab12cd34"},
                                 {"story": "pyq", "button": "open", "uid": "x"}, {"story": "pyq"}])
def test_unknown_taps_are_refused_on_the_real_server(bad):
    assert requests.post(f"{BASE}/app/stories/tap", json=bad, timeout=20).status_code == 422


def test_owner_taps_and_ceo_daily_doors():
    assert requests.get(f"{BASE}/owner/stories/taps", timeout=20).status_code == 401
    assert requests.get(f"{BASE}/ceo/stories/daily", timeout=20).status_code == 401
    assert TOKEN, "CEO_API_TOKEN not available"
    r = requests.get(f"{BASE}/ceo/stories/daily", params={"from": "2026-12-01", "to": "2026-12-07"}, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=20)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    b = r.json()
    assert b["from"] == "2026-12-01" and [x["date"] for x in b["rows"]][-1] == "2026-12-07" and len(b["rows"]) == 7
    assert list(b["rows"][0]["stories"]) == stories.STORY_ORDER
    assert set(b["rows"][0]["stories"]["pyq"]) == {"open", "main", "second", "card", "cards"}
