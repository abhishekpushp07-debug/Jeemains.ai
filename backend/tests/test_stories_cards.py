# Stories 2.0 Phase 2 (plan/plan.md): the owner's own story cards. Owner: PUT /api/owner/stories/cards, checked on a test
# database of its own (the real stories settings are never written by this file); public: GET /api/app/stories carries
# the cards that are on, with only what a phone needs. Nothing is deleted.
import hashlib
import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import pytest
import requests
from dotenv import dotenv_values
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stories  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
BASE = "http://localhost:8001/api"
GOOD = {"story": "pyq", "title": "  Naya   paper ", "line": "Ek line", "label": "Kholo", "to": "rank"}


def checked(**k):
    return stories.cards_checked(stories.Cards(items=[{**GOOD, **k}]))


def test_a_good_card_is_tidied_and_given_an_id():
    [c] = checked()
    assert c["title"] == "Naya paper" and stories.CARD_ID.match(c["id"]) and c["when"] == "all" and c["on"] is True
    assert c["start"] is None and c["end"] is None
    assert checked(id="ab12cd34")[0]["id"] == "ab12cd34"  # a saved card keeps its id
    assert checked(id="NOT-OURS")[0]["id"] != "NOT-OURS"


@pytest.mark.parametrize("bad", [{"story": "nope"}, {"to": "https://x.org"}, {"to": "admin"}, {"title": "   "}, {"label": " "},
                                 {"title": "a\x07b"}, {"start": "2027-02-30"}, {"start": "27-1-1"}, {"end": "2031-01-01"},
                                 {"start": "2027-03-02", "end": "2027-03-01"}])
def test_bad_cards_are_refused(bad):
    with pytest.raises(HTTPException) as e:
        checked(**bad)
    assert e.value.status_code == 422


@pytest.mark.parametrize("bad", [{"title": "x" * 41}, {"line": "x" * 121}, {"label": "x" * 23}, {"when": "noon"}, {"extra": 1}])
def test_too_long_or_unknown_fields_are_refused(bad):
    with pytest.raises(Exception):
        stories.Cards(items=[{**GOOD, **bad}])


def test_at_most_eight_cards_and_two_with_one_id_get_two_ids():
    with pytest.raises(Exception):
        stories.Cards(items=[GOOD] * 9)
    two = stories.cards_checked(stories.Cards(items=[{**GOOD, "id": "ab12cd34"}, {**GOOD, "id": "ab12cd34"}]))
    assert two[0]["id"] == "ab12cd34" and two[1]["id"] != "ab12cd34"


def test_unreadable_saved_cards_are_left_out():
    assert stories.cards_of(None) == [] and stories.cards_of("x") == []
    ok = {"id": "ab12cd34", "story": "pyq", "to": "rank"}
    assert stories.cards_of([ok, {"id": 1, "story": "pyq", "to": "rank"}, {"id": "x", "story": "zz", "to": "rank"}, "junk"]) == [ok]


def test_public_answer_carries_a_cards_list():
    b = requests.get(f"{BASE}/app/stories", timeout=20).json()
    assert isinstance(b["cards"], list)
    assert all(set(c) == set(stories.CARD_PUBLIC) for c in b["cards"])


def test_owner_card_door_closed_without_sign_in():
    r = requests.put(f"{BASE}/owner/stories/cards", json={"items": [GOOD]}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 401


@pytest.fixture()
def owner():
    """Our stories router on a test database of its own (DB_NAME + "_t_stories_cards"), with a short owner session."""
    name = f"{ENV['DB_NAME']}_t_stories_cards"
    sync = MongoClient(ENV["MONGO_URL"])[name]
    token = secrets.token_urlsafe(32)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "who": "te***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})

    @asynccontextmanager
    async def life(app):
        app.include_router(stories.make_router(AsyncIOMotorClient(ENV["MONGO_URL"])[name]), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, {"Cookie": f"jl_owner={token}", "X-Owner-Panel": "1"}, sync


def test_owner_saves_cards_and_phones_see_only_the_ones_on(owner):
    c, h, sync = owner
    items = [{**GOOD, "when": "morning", "start": "2027-01-01", "end": "2027-01-31"}, {**GOOD, "story": "wb", "to": "story", "on": False}]
    r = c.put("/api/owner/stories/cards", json={"items": items}, headers=h)
    assert r.status_code == 200, r.text
    saved = r.json()["cards"]
    assert len(saved) == 2 and saved[0]["when"] == "morning" and saved[1]["on"] is False
    pub = c.get("/api/app/stories").json()["cards"]
    assert [x["id"] for x in pub] == [saved[0]["id"]] and set(pub[0]) == set(stories.CARD_PUBLIC)
    assert c.get("/api/owner/stories/data", headers=h).json()["cards"] == saved
    # Saving again with the ids keeps them; the old version stays in the history.
    again = c.put("/api/owner/stories/cards", json={"items": [{**saved[0], "title": "Badla"}]}, headers=h).json()["cards"]
    assert [x["id"] for x in again] == [saved[0]["id"]] and again[0]["title"] == "Badla"
    hist = (sync.app_settings.find_one({"_id": "stories"}) or {}).get("cards_history") or []
    assert len(hist[-1]["cards"]) == 1 and len(hist[-2]["cards"]) == 2 and hist[-1]["by"] == "te***@test"
    assert c.put("/api/owner/stories/cards", json={"items": items}, headers={"Cookie": h["Cookie"]}).status_code == 403
    assert c.put("/api/owner/stories/cards", json={"items": [{**GOOD, "to": "evil"}]}, headers=h).status_code == 422
