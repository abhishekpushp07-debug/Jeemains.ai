# Stories 2.0, pocket 5 (plan/plan.md): the coming-soon stories' exam dates and pictures.
# Public: GET /api/app/stories carries dates + picture versions; GET /api/app/stories/art/<id> serves the picture.
# Owner: PUT /api/owner/stories/dates, checked on a test database of its own (the real stories settings are never
# written by this file); nothing is deleted.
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
SOON = ("comedk", "wb", "advanced")


def test_advanced_ships_with_its_official_date_and_the_others_with_none():
    d = stories.dates_of(None)
    assert d == {"comedk": {"date": None, "source": None}, "wb": {"date": None, "source": None},
                 "advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in"}}
    assert stories.dates_of("junk") == d


def test_a_saved_date_wins_and_a_removed_one_stays_removed():
    saved = {"wb": {"date": "2027-04-26", "source": "https://wbjeeb.nic.in", "by": "x"}, "advanced": {"date": None, "source": None}}
    d = stories.dates_of(saved)
    assert d["wb"] == {"date": "2027-04-26", "source": "https://wbjeeb.nic.in"}
    assert d["advanced"] == {"date": None, "source": None}  # the owner removed it: not the shipped default
    assert d["comedk"] == {"date": None, "source": None}


@pytest.mark.parametrize("date,source", [("2027-02-30", None), ("27-05-23", None), ("2027-5-23", None), ("2025-12-31", None),
                                         ("2031-01-01", None), ("2027-05-23", "http://x.org"), ("2027-05-23", "jeeadv.ac.in"),
                                         ("2027-05-23", "https://a b")])
def test_bad_dates_and_sources_are_refused(date, source):
    with pytest.raises(HTTPException) as e:
        stories.date_checked(stories.ExamDate(id="wb", date=date, source=source))
    assert e.value.status_code == 422


def test_good_dates_are_kept_and_no_date_clears_the_source():
    assert stories.date_checked(stories.ExamDate(id="comedk", date="2027-05-09", source=" https://comedk.org ")) == {"date": "2027-05-09", "source": "https://comedk.org"}
    assert stories.date_checked(stories.ExamDate(id="comedk", date="2027-05-09", source="")) == {"date": "2027-05-09", "source": None}
    assert stories.date_checked(stories.ExamDate(id="comedk", date=None, source="https://comedk.org")) == {"date": None, "source": None}


def test_only_the_three_coming_soon_stories_take_a_date():
    with pytest.raises(Exception):
        stories.ExamDate(id="pyq", date="2027-05-09")
    with pytest.raises(Exception):
        stories.ExamDate(id="wb", date="2027-05-09", extra="x")


def test_public_answer_carries_dates_and_picture_versions():
    b = requests.get(f"{BASE}/app/stories", timeout=20).json()
    assert set(b["dates"]) == set(SOON) and all(v is None or len(v) == 10 for v in b["dates"].values())
    assert set(b["art"]) == set(SOON) and all(isinstance(v, str) and len(v) == 16 for v in b["art"].values())
    assert {"version", "items", "edition", "now", "next_at"} <= set(b)


def test_pictures_are_served_small_webp_and_kept_long_only_for_their_version():
    b = requests.get(f"{BASE}/app/stories", timeout=20).json()
    for sid in SOON:
        r = requests.get(f"{BASE}/app/stories/art/{sid}", params={"v": b["art"][sid]}, timeout=30)
        assert r.status_code == 200 and r.headers["content-type"] == "image/webp"
        assert 1000 < len(r.content) <= 64_000 and r.content[:4] == b"RIFF" and r.content[8:12] == b"WEBP"
        assert "immutable" in r.headers["cache-control"] and r.headers["etag"] == f'"{b["art"][sid]}"'
        old = requests.get(f"{BASE}/app/stories/art/{sid}", params={"v": "old"}, timeout=30)
        assert old.status_code == 200 and "immutable" not in old.headers["cache-control"]
    assert requests.get(f"{BASE}/app/stories/art/pyq", timeout=20).status_code == 404
    assert requests.get(f"{BASE}/app/stories/art/..%2F..%2Fetc", timeout=20).status_code == 404


def test_owner_date_door_closed_without_sign_in():
    r = requests.put(f"{BASE}/owner/stories/dates", json={"id": "wb", "date": "2027-04-26"}, headers={"X-Owner-Panel": "1"}, timeout=20)
    assert r.status_code == 401


@pytest.fixture()
def owner():
    """The owner doors on their own: our stories router on a test database of its own (DB_NAME + "_t_stories"), so the
    write test never touches the real stories settings. A short owner session is made there; nothing is deleted."""
    name = f"{ENV['DB_NAME']}_t_stories"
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


def test_owner_sets_removes_and_phones_see_it(owner):
    c, h, sync = owner
    r = c.put("/api/owner/stories/dates", json={"id": "wb", "date": "2027-04-26", "source": "https://wbjeeb.nic.in"}, headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["dates"]["wb"]["date"] == "2027-04-26" and r.json()["dates"]["wb"]["by"] == "te***@test"
    assert c.get("/api/app/stories").json()["dates"]["wb"] == "2027-04-26"
    assert c.put("/api/owner/stories/dates", json={"id": "wb", "date": "2027-02-30"}, headers=h).status_code == 422
    assert c.put("/api/owner/stories/dates", json={"id": "wb", "date": "2027-04-26"}, headers={"Cookie": h["Cookie"]}).status_code == 403
    gone = c.put("/api/owner/stories/dates", json={"id": "wb", "date": None}, headers=h)
    assert gone.status_code == 200 and gone.json()["dates"]["wb"]["date"] is None
    assert c.get("/api/app/stories").json()["dates"]["wb"] is None
    data = c.get("/api/owner/stories/data", headers=h).json()
    assert data["dates"]["wb"]["date"] is None and data["dates"]["wb"]["by"] == "te***@test"
    hist = (sync.app_settings.find_one({"_id": "stories"}) or {}).get("date_history") or []
    assert hist[-2:][0]["date"] == "2027-04-26" and hist[-1]["id"] == "wb" and hist[-1]["date"] is None  # every change is kept


def test_a_picture_asked_again_with_its_tag_is_not_sent_again():
    b = requests.get(f"{BASE}/app/stories", timeout=20).json()
    tag = f'"{b["art"]["wb"]}"'
    r = requests.get(f"{BASE}/app/stories/art/wb", params={"v": b["art"]["wb"]}, headers={"If-None-Match": tag}, timeout=20)
    assert r.status_code == 304 and not r.content and r.headers["etag"] == tag


def test_the_row_answer_is_never_kept_by_a_cache():
    assert requests.get(f"{BASE}/app/stories", timeout=20).headers["cache-control"] == "no-store"
