import os  # P116: per-worker DB names
"""Phase 99a: GET /api/match/v1/stats/levels (REQ-9907) on an isolated DB: <DB_NAME>_pytest_match99 only.
Bands from verified rounds, >= 20 rounds only, test players and unknown players left out, closed exams hidden,
no personal fields, 10 min cache."""
import asyncio
from datetime import datetime, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.match import identity, portal, stats
from features.match.duels import api as D
from features.match.router import router as match_router
from features.match.store import CHAPTERS, SESSIONS

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match99"
_loops: dict = {}


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


def _round(pid, ch, level, cleared, stars, ms, tos, **kw):
    return {"session_id": f"mr_{pid}_{level}_{ms}_{tos}_{stars}", "player_id": pid, "chapter_id": ch, "status": "finished", "config": {"level": level},
            "verified": {"cleared": cleared, "stars": stars, "elapsed_ms": ms, "timeouts": [0] * tos}, "finished_at": datetime.now(timezone.utc), **kw}


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match99") and PYDB != DB_NAME
    db = MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    db[CHAPTERS].insert_many([{"chapter_id": "c-phy", "exam": "JEE", "subject": "Physics"}, {"chapter_id": "c-chem", "exam": "JEE", "subject": "Chemistry"},
                              {"chapter_id": "c-bot", "exam": "NEET", "subject": "Botany"}])
    real = [f"g:real{i}" for i in range(4)]
    db["match_exam_xp"].insert_many([{"exam": "JEE", "uid": u, "xp": 10} for u in real] + [{"exam": "JEE", "uid": "g:tscheck-x", "test_player": True, "xp": 10}])
    P = [identity.mp_of(u) for u in real]
    rows = []
    for i in range(24):  # Physics L1-10: 24 rounds, 18 cleared, stars 2 each, 30 s, 1 time-out every 4th round
        rows.append(_round(P[i % 4], "c-phy", 1 + i % 10, i < 18, 2, 30000, 1 if i % 4 == 0 else 0))
    for i in range(30):  # the same band from a test player and from an unknown player: never counted
        rows.append(_round(identity.mp_of("g:tscheck-x"), "c-phy", 5, True, 3, 1000, 0))
        rows.append(_round(identity.mp_of("g:stranger"), "c-phy", 5, True, 3, 1000, 0))
    for i in range(19):  # Chemistry L11-20: 19 rounds -> under the bar, hidden
        rows.append(_round(P[0], "c-chem", 15, True, 3, 20000, 0))
    for i in range(25):  # NEET Botany: portal closed -> hidden
        rows.append(_round(P[1], "c-bot", 5, True, 3, 20000, 0))
    for i in range(10):  # not verified (v1 / unfinished / revise) -> never counted
        rows.append({**_round(P[2], "c-phy", 5, True, 3, 1, 0), "status": "open"})
        rows.append({**_round(P[2], "c-phy", 5, True, 3, 1, 0), "revise": True})
    db[SESSIONS].insert_many([dict(r, session_id=f"{r['session_id']}_{n}") for n, r in enumerate(rows)])
    yield db
    MongoClient(MONGO_URL).drop_database(PYDB)


@pytest_asyncio.fixture
async def client(pydb, monkeypatch):
    for m in (stats, identity, portal, D):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.delenv("DEV_ROUTES", raising=False)

    async def gate(exam):
        return exam == "JEE"
    monkeypatch.setattr(D, "_gate", gate)
    stats._cache.update(at=0.0, body=None)
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1") as c:
        yield c


@pytest.mark.asyncio
async def test_levels_bands_and_filters(client):
    r = await client.get("/stats/levels")
    assert r.status_code == 200
    b = r.json()
    assert b["min_rounds"] == 20
    assert b["bands"] == [{"exam": "JEE", "subject": "Physics", "band": "L1-10", "rounds": 24, "clear_rate": 0.75, "avg_stars": 2.0,
                           "avg_time_s": 30.0, "timeouts_per_round": 0.25}]


@pytest.mark.asyncio
async def test_levels_no_personal_fields_and_cached(client, pydb):
    body = (await client.get("/stats/levels")).json()
    text = str(body)
    assert "player" not in text and "uid" not in text and "mp_" not in text and "name" not in text
    pydb[SESSIONS].insert_many([_round(identity.mp_of("g:real0"), "c-chem", 15, True, 3, 20000, 0, session_id=f"late{i}") for i in range(5)])
    assert (await client.get("/stats/levels")).json() == body  # cached for 10 min: the new rounds wait
    stats._cache.update(at=0.0)
    after = (await client.get("/stats/levels")).json()["bands"]
    assert {(x["subject"], x["band"], x["rounds"]) for x in after} == {("Physics", "L1-10", 24), ("Chemistry", "L11-20", 24)}


def test_band_of():
    assert [stats.band_of(n) for n in (1, 10, 11, 20, 95, 100)] == ["L1-10", "L1-10", "L11-20", "L11-20", "L91-100", "L91-100"]
