# Stories 2.0 Phase 2: the owner's own picture for a coming-soon story. art_webp (any WebP/PNG/JPEG -> 800x600 WebP, at
# most 64 KB); PUT /api/owner/stories/art/{sid} and .../previous on a test database of its own, with the storage put
# replaced (nothing goes to the real storage or the real stories settings from this file). Nothing is deleted.
import hashlib
import io
import os
import random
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
from PIL import Image
from pymongo import MongoClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stories  # noqa: E402

ENV = dotenv_values("/app/backend/.env")
BASE = "http://localhost:8001/api"


def picture(w=1600, h=1200, fmt="PNG", mode="RGB", noise=False):
    im = Image.new(mode, (w, h))
    px = im.load()
    rnd = random.Random(7)
    for x in range(0, w, 4):
        for y in range(0, h, 4):
            c = (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) if noise else (x * 255 // w, y * 255 // h, 120)
            for dx in range(4):
                for dy in range(4):
                    if x + dx < w and y + dy < h:
                        px[x + dx, y + dy] = c + ((200,) if mode == "RGBA" else ())
    out = io.BytesIO()
    im.save(out, fmt)
    return out.getvalue()


def test_a_big_png_becomes_a_small_800_by_600_webp():
    data = stories.art_webp(picture())
    im = Image.open(io.BytesIO(data))
    assert im.format == "WEBP" and im.size == (800, 600) and len(data) <= 64_000


def test_a_tall_jpeg_is_cut_from_the_middle_and_a_see_through_png_keeps_it():
    assert Image.open(io.BytesIO(stories.art_webp(picture(600, 1400, "JPEG")))).size == (800, 600)
    im = Image.open(io.BytesIO(stories.art_webp(picture(900, 700, "PNG", "RGBA"))))
    assert im.size == (800, 600) and im.mode == "RGBA"


@pytest.mark.parametrize("raw,words", [(b"not a picture", "not a picture"), (picture(300, 200), "at least"),
                                       (picture(900, 700, "GIF"), "not a picture"), (picture(800, 600, noise=True), "fine detail")])
def test_what_cannot_be_a_story_picture_is_refused(raw, words):
    with pytest.raises(HTTPException) as e:
        stories.art_webp(raw)
    assert e.value.status_code == 422 and words in e.value.detail


def test_owner_picture_door_closed_without_sign_in():
    r = requests.put(f"{BASE}/owner/stories/art/wb", data=picture(), headers={"X-Owner-Panel": "1", "Content-Type": "image/png"}, timeout=20)
    assert r.status_code == 401


@pytest.fixture()
def owner(monkeypatch):
    name = f"{ENV['DB_NAME']}_t_stories_art_owner"
    sync = MongoClient(ENV["MONGO_URL"])[name]
    token = secrets.token_urlsafe(32)
    sync.owner_sessions.insert_one({"digest": hashlib.sha256(token.encode()).hexdigest(), "who": "te***@test",
                                    "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)})
    stored = []

    async def fake_store(path, data, storage):
        stored.append((path, data))
        return path

    monkeypatch.setattr(stories, "store_object", fake_store)
    sid = random.choice(stories.SOON_IDS)

    @asynccontextmanager
    async def life(app):
        app.include_router(stories.make_router(AsyncIOMotorClient(ENV["MONGO_URL"])[name]), prefix="/api")
        yield

    with TestClient(FastAPI(lifespan=life)) as client:
        yield client, {"Cookie": f"jl_owner={token}", "X-Owner-Panel": "1"}, sync, stored, sid


def test_owner_puts_a_picture_and_can_bring_the_earlier_one_back(owner):
    c, h, sync, stored, sid = owner
    before = len((sync.story_art.find_one({"_id": sid}) or {}).get("history") or [])
    one = c.put(f"/api/owner/stories/art/{sid}", content=picture(), headers={**h, "Content-Type": "image/png"})
    assert one.status_code == 200, one.text
    a1 = one.json()["art"][sid]
    path1, data1 = stored[-1]
    assert path1.startswith(f"jeelive-ai/stories/{sid}-") and path1.endswith(".webp") and a1["sha"] == hashlib.sha256(data1).hexdigest()[:16]
    assert c.get("/api/app/stories").json()["art"][sid] == a1["sha"]
    pic = c.get(f"/api/app/stories/art/{sid}?v={a1['sha']}")
    assert pic.status_code == 200 and pic.content == data1 and "immutable" in pic.headers["cache-control"]
    two = c.put(f"/api/owner/stories/art/{sid}", content=picture(1000, 750, "JPEG"), headers={**h, "Content-Type": "image/jpeg"}).json()["art"][sid]
    assert two["sha"] != a1["sha"] and two["earlier"] is True and stored[-1][0] != path1  # a new path: nothing overwritten
    back = c.put(f"/api/owner/stories/art/{sid}/previous", headers=h)
    assert back.status_code == 200 and back.json()["art"][sid]["sha"] == a1["sha"]
    doc = sync.story_art.find_one({"_id": sid})
    assert doc["path"] == path1 and len(doc["history"]) == before + 3 and doc["by"] == "te***@test"


def test_owner_picture_refusals(owner):
    c, h, _, stored, sid = owner
    n = len(stored)
    assert c.put("/api/owner/stories/art/friends", content=picture(), headers={**h, "Content-Type": "image/png"}).status_code == 404
    assert c.put(f"/api/owner/stories/art/{sid}", content=picture(), headers={**h, "Content-Type": "image/gif"}).status_code == 415
    assert c.put(f"/api/owner/stories/art/{sid}", content=b"x" * 3_000_001, headers={**h, "Content-Type": "image/png"}).status_code == 413
    assert c.put(f"/api/owner/stories/art/{sid}", content=b"junk", headers={**h, "Content-Type": "image/png"}).status_code == 422
    assert c.put(f"/api/owner/stories/art/{sid}", content=picture(), headers={"Cookie": h["Cookie"], "Content-Type": "image/png"}).status_code == 403
    assert len(stored) == n  # nothing was stored for any of them
