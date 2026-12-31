"""Phase 113: Match launch quality - server result checks (REQ-11310), the W12 fact-id fix (REQ-11302) and the feel files (REQ-11307)."""
import os
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.match import api_v1, identity, portal, rounds
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS, SESSIONS

PYDB = "pytest_match_p113"
CH = "jee-phy-11-laws-of-motion"
G = {"X-Guest-Id": "pytest-guest-113-one"}


@pytest.fixture(scope="module")
def pydb():
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    yield db
    MongoClient(MONGO_URL).drop_database(PYDB)


@pytest_asyncio.fixture
async def api(pydb, monkeypatch):
    mdb = AsyncIOMotorClient(MONGO_URL)[PYDB]
    for m in (api_v1, identity, portal, rounds):
        monkeypatch.setattr(m, "get_db", lambda: mdb)
    monkeypatch.setattr(portal, "_indexed", [False])
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1") as c:
        yield c, pydb


async def _round(c, db):
    r = await c.post("/sessions", json={"chapter_id": CH, "level": 1, "rules_version": "2.0.0"}, headers=G)
    assert r.status_code == 201, r.text
    s = r.json()
    db[SESSIONS].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=400)}})  # phase 140: 300 s rounds
    lim = s["config"]["time_limit_s"] * 1000
    tos = [-(-(lim + k * 15_000) // 80) - 1 for k in range(5)]
    n = tos[-1] + 1  # the entry that crosses the 5th limit ends the round on lives
    return s, {"rules_version": s["config"]["rules_version"], "config": s["config"], "moves": "Z" * n, "ms": [80] * n, "tail_ms": 0, "timeouts": tos}


@pytest.mark.asyncio
async def test_duplicate_submit_returns_the_first_answer_and_books_nothing_twice(api):
    c, db = api
    s, log = await _round(c, db)
    url = f"/sessions/{s['session_id']}/finish"
    first = await c.post(url, json={"log": log}, headers=G)
    assert first.status_code == 200, first.text
    again = await c.post(url, json={"log": log}, headers=G)
    assert again.status_code == 200, again.text
    a, b = first.json(), again.json()
    assert b["duplicate"] is True and "duplicate" not in a
    assert (a["score"], a["stars"], a["cleared"], a["next_level"]) == (b["score"], b["stars"], b["cleared"], b["next_level"])
    assert db[SESSIONS].count_documents({"session_id": s["session_id"], "status": "finished"}) == 1
    other = dict(log, moves=log["moves"][:-1] + "U")  # a different log for a finished session is still refused
    r = await c.post(url, json={"log": other}, headers=G)
    assert r.status_code == 409 and r.json()["error"]["code"] == "already_finished"


def test_range_check_rejects_results_no_round_can_have():
    cfg = {"deck_set_ids": ["a", "b"], "lives": 5}
    ok = {"score": 10, "stars": 2, "sets_completed": ["a"], "elapsed_ms": 1000, "time_bonus": 0, "cleared": False, "over": "lives", "lives_left": 0}
    assert rounds.range_problem(ok, cfg) is None
    for bad in ({"score": -1}, {"stars": 4}, {"sets_completed": ["zz"]}, {"elapsed_ms": -5}, {"cleared": True, "over": "lives"}, {"lives_left": 6}):
        assert rounds.range_problem({**ok, **bad}, cfg), bad


def test_no_published_set_has_a_malformed_fact_id():
    """P110 health found 3 published sets with "<set>.fN-w10" ids; the schema's tail is [A-Za-z0-9]+"""
    import re
    db = MongoClient(MONGO_URL)[DB_NAME]
    rx = re.compile(r"^(md|m3|mq|mf)-[A-Za-z0-9-]+\.[A-Za-z0-9]+$")
    bad = [f["fact_id"] for x in db["match_v1_sets"].find({"status": "published"}, {"_id": 0, "fact_pool.fact_id": 1}) for f in x["fact_pool"] if not rx.match(f["fact_id"])]
    assert bad == []


def test_match_sounds_are_tiny_local_files():
    root = "/app/frontend/assets/sfx"
    total = sum(os.path.getsize(f"{root}/{n}") for n in ("correct.m4a", "wrong.m4a", "win.m4a"))
    assert total <= 30 * 1024, total
    src = open("/app/frontend/src/match/state/feel.ts").read()
    assert 'SOUNDS_KEY, false' in src and "sounds: false" in src  # off by default


def test_every_icon_name_in_the_app_is_in_the_subset_font():
    """Phase 113b: the icon font is subset; an icon name used in code but missing from mdiGlyphs.ts would draw '?'"""
    import glob
    import json
    import re
    fe = "/app/frontend"
    full = json.load(open(f"{fe}/node_modules/@react-native-vector-icons/material-design-icons/glyphmaps/MaterialDesignIcons.json"))
    sub = json.loads(open(f"{fe}/src/jl/components/mdiGlyphs.ts").read().split("= ")[1].rstrip(";\n"))
    used = set()
    for f in glob.glob(f"{fe}/src/**/*.ts*", recursive=True) + glob.glob(f"{fe}/app/**/*.tsx", recursive=True):
        if not f.endswith("mdiGlyphs.ts"):
            used |= {m for m in re.findall(r"""["'`]([a-z0-9-]{2,40})["'`]""", open(f, encoding="utf-8").read()) if m in full}
    assert used <= set(sub), sorted(used - set(sub))
