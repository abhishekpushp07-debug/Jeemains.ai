"""Phase 95 (JEE playable), backend: the portal flag in the catalog, session history, calibration events, "Open card".
Every write goes to its own <DB_NAME>_pytest_match95 database (the live DB is only read, to copy one chapter row + pack)."""
import os
import subprocess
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

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match95"
CH = "jee-phy-11-laws-of-motion"
G1, G2 = {"X-Guest-Id": "pytest-guest-95-one"}, {"X-Guest-Id": "pytest-guest-95-two"}


@pytest.fixture(scope="module")
def pydb():
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db["witcards"].insert_many([
        {"id": "wc-t95-live", "chapter_id": CH, "title": "Live card", "aliases": ["wc-t95-old-alias"]},
        {"id": "wc-t95-retired", "chapter_id": CH, "title": "Retired", "hidden": True, "alias_of": "wc-t95-live"},
        {"id": "wc-t95-gone", "chapter_id": CH, "title": "Gone", "hidden": True}])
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


async def _pid(h):
    return (await identity.player(None, h["X-Guest-Id"]))["player_id"]


@pytest.mark.asyncio
async def test_catalog_portal_flag_default_off_then_orchestrator_toggle_changes_etag(api):
    c, db = api
    r = await c.get("/catalog")
    assert r.json()["features"]["portal"] == {"JEE": False, "NEET": False}
    tag = r.headers["etag"]
    assert (await c.get("/catalog", headers={"If-None-Match": tag})).status_code == 304
    assert portal.set_portal(db, "JEE", True, "pytest") == {"JEE": True, "NEET": False}
    r2 = await c.get("/catalog", headers={"If-None-Match": tag})  # the old ETag no longer matches: clients see the flip
    assert r2.status_code == 200 and r2.json()["features"]["portal"]["JEE"] is True and r2.headers["etag"] != tag
    portal.set_portal(db, "JEE", False, "pytest")
    assert (await c.get("/catalog")).json()["features"]["portal"]["JEE"] is False
    assert db[portal.FLAGS_LOG].count_documents({}) == 2
    assert not [r for r in match_router.routes if "flag" in getattr(r, "path", "") or "portal" in getattr(r, "path", "")]  # no HTTP write path


def test_cli_refuses_neet_and_bad_usage_without_writing():
    env = dict(os.environ)
    r = subprocess.run(["python3", "-m", "features.match.portal", "set", "NEET", "on", "--by", "pytest"], cwd="/app/backend", env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "REFUSED" in r.stderr
    r = subprocess.run(["python3", "-m", "features.match.portal", "set", "JEE", "on"], cwd="/app/backend", env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "usage" in r.stderr  # --by is required


@pytest.mark.asyncio
async def test_history_last_rounds_and_best_per_chapter(api):
    c, db = api
    assert (await c.get("/history")).status_code == 401
    p1, p2 = await _pid(G1), await _pid(G2)
    t0 = datetime.now(timezone.utc) - timedelta(hours=1)
    docs = []
    for k in range(7):  # 7 finished timed rounds for p1
        docs.append({"session_id": f"mr_{k:032x}", "player_id": p1, "status": "finished", "chapter_ids": [CH], "chapter_key": CH,
                     "config": {"rules_version": "2.0.0", "level": 10 + k}, "finished_at": t0 + timedelta(minutes=k),
                     "verified": {"score": 100 + k, "stars": k % 4, "cleared": k % 2 == 0, "time_bonus": 2 * k}})
    docs += [{"session_id": "mr_" + "e" * 32, "player_id": p1, "status": "open", "chapter_ids": [CH], "config": {"rules_version": "2.0.0", "level": 5}},
             {"session_id": "ms_" + "f" * 32, "player_id": p1, "status": "finished", "chapter_ids": [CH], "config": {"rules_version": "1.0.1", "level": 5},
              "finished_at": t0 + timedelta(hours=2), "verified": {"score": 9}},
             {"session_id": "mr_" + "d" * 32, "player_id": p2, "status": "finished", "chapter_ids": [CH], "config": {"rules_version": "2.0.0", "level": 3},
              "finished_at": t0, "verified": {"score": 1, "stars": 1, "cleared": True}}]
    db[SESSIONS].insert_many(docs)
    db[portal.BEST].insert_many([{"player_id": p1, "chapter_key": CH, "score": 106, "stars": 3, "level": 16, "at": t0},
                                 {"player_id": p1, "chapter_key": f"{CH},jee-phy-11-work-energy-and-power", "score": 50, "stars": 1, "level": 4, "at": t0},
                                 {"player_id": p2, "chapter_key": CH, "score": 1, "stars": 1, "level": 3, "at": t0}])
    r = (await c.get("/history", headers=G1)).json()
    assert [x["session_id"] for x in r["rounds"]] == [f"mr_{k:032x}" for k in (6, 5, 4, 3, 2)]  # last 5, newest first, v2 + finished + own only
    x = r["rounds"][0]
    assert (x["level"], x["score"], x["stars"], x["cleared"], x["chapter_titles"]) == (16, 106, 2, True, ["Laws of Motion"]) and x["finished_at"]
    assert {tuple(b["chapter_ids"]) for b in r["best"]} == {(CH,), (CH, "jee-phy-11-work-energy-and-power")}
    assert len((await c.get("/history?limit=50", headers=G1)).json()["rounds"]) == 7
    f = (await c.get("/history", params={"chapter": "jee-phy-11-work-energy-and-power"}, headers=G1)).json()
    assert f["rounds"] == [] and [b["score"] for b in f["best"]] == [50]
    assert (await c.get("/history", headers=G2)).json()["rounds"][0]["score"] == 1
    assert (await c.get("/history?limit=0", headers=G1)).status_code == 422


@pytest.mark.asyncio
async def test_events_privacy_safe_idempotent_rate_limited(api):
    c, db = api
    ev = {"session_id": "mr_" + "1" * 32, "chapter_ids": [CH], "level": 12, "cleared": True, "stars": 3, "time_used_ms": 28400, "traps_hit": 0,
          "sets_completed": ["mf-wc-phy11-lom-v3-001"], "sets_unfinished": ["md-wc-phy11-lom-07"]}
    assert (await c.post("/events", json=ev)).status_code == 401
    r = await c.post("/events", json=ev, headers=G1)
    assert r.status_code == 202 and r.json()["duplicate"] is False
    r2 = await c.post("/events", json=ev, headers=G1)
    assert r2.status_code == 202 and r2.json() == {"accepted": True, "event_id": r.json()["event_id"], "duplicate": True}
    stored = db[portal.EVENTS].find_one({"event_id": r.json()["event_id"]}, {"_id": 0})
    assert set(stored) == {"event_id", "player_id", "at", "kind", "session_id", "rules_version", "chapter_ids", "level", "cleared", "stars", "time_used_ms",
                           "traps_hit", "sets_completed", "sets_unfinished", "offline"} and stored["player_id"].startswith("mp_")
    for bad in ({**ev, "email": "a@b.c"}, {**ev, "note": "free text"}, {**ev, "stars": 4}, {**ev, "chapter_ids": []}, {**ev, "session_id": "x"}):
        assert (await c.post("/events", json=bad, headers=G1)).status_code == 422
    assert (await c.post("/events", json={**ev, "session_id": None, "chapter_ids": ["Bad Id!"]}, headers=G1)).json()["error"]["code"] == "bad_ids"
    db[SESSIONS].insert_one({"session_id": "mr_" + "2" * 32, "player_id": await _pid(G2), "status": "open"})
    assert (await c.post("/events", json={**ev, "session_id": "mr_" + "2" * 32}, headers=G1)).status_code == 403
    off = {**ev, "session_id": None, "offline": True}
    p1 = await _pid(G1)
    n = db[portal.EVENTS].count_documents({"player_id": p1})
    db[portal.EVENTS].insert_many([{"event_id": f"me_fill{k}", "player_id": p1, "at": datetime.now(timezone.utc)} for k in range(portal.EVENTS_PER_HOUR - n)])
    r = await c.post("/events", json=off, headers=G1)
    assert r.status_code == 429 and r.headers["retry-after"] and r.json()["error"]["code"] == "rate_limited"
    assert (await c.post("/events", json=off, headers=G2)).status_code == 202  # per player


@pytest.mark.asyncio
async def test_open_card_resolves_live_retired_and_alias(api):
    c, _ = api
    r = (await c.get("/cards", params={"ids": "wc-t95-live,wc-t95-retired,wc-t95-old-alias,wc-t95-gone,wc-nope"})).json()
    assert [(x["requested_card_id"], x["card_id"]) for x in r["cards"]] == [("wc-t95-live", "wc-t95-live"), ("wc-t95-retired", "wc-t95-live"), ("wc-t95-old-alias", "wc-t95-live")]
    assert r["missing"] == ["wc-t95-gone", "wc-nope"]
    x = r["cards"][1]
    assert x["route"] == {"pathname": "/chapter-stories/[id]", "params": {"id": CH, "card": "wc-t95-live"}} and (x["exam"], x["subject"]) == ("JEE", "Physics")
    assert (await c.get("/cards/wc-t95-retired")).json()["card_id"] == "wc-t95-live"
    assert (await c.get("/cards/wc-t95-gone")).status_code == 404
    assert (await c.get("/cards", params={"ids": ",".join(f"wc-{k:03d}" for k in range(21))})).status_code == 422
    assert (await c.get("/cards", params={"ids": "bad id!"})).status_code == 422


@pytest.mark.asyncio
async def test_v2_log_cap_is_the_legal_maximum_and_has_its_own_code(api):
    """root 22 Dec (resume bug): the v2 entry cap is (time limit + lives x 15 s) / 80 ms (L100: 2,550), over it -> log_too_long;
    a maximum-duration round (5 time-outs, every entry 80 ms) is accepted."""
    from features.match.rounds import max_entries
    c, db = api
    r = await c.post("/sessions", json={"chapter_id": CH, "level": 100, "rules_version": "2.0.0"}, headers=G1)
    assert r.status_code == 201, r.text
    s = r.json()
    B = s["config"]["time_limit_s"] * 1000  # phase 140: rules 3.0.0 = 300 s flat (2.0.0 L100 was 129 s -> 2,550 entries)
    cap = (B + 5 * 15_000) // 80
    assert max_entries(s["config"]) == cap == 4687
    db[SESSIONS].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=400)}})
    # Z = a legal entry that changes nothing once used; time-out k crosses at the entry whose 80 ms passes 129 s + (k - 1) x 15 s
    tos = [-(-(B + k * 15_000) // 80) - 1 for k in range(5)]
    log = lambda n: {"rules_version": s["config"]["rules_version"], "config": s["config"], "moves": "Z" * n, "ms": [80] * n, "tail_ms": 0, "timeouts": [t for t in tos if t < n]}  # noqa: E731
    over = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log(cap + 1)}, headers=G1)
    assert over.status_code == 422 and over.json()["error"]["code"] == "log_too_long", over.text
    at_cap = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log(cap)}, headers=G1)
    assert at_cap.json()["error"]["code"] != "log_too_long"  # past the 5th time-out (189 s) entries are illegal, but not "too long"
    n = tos[-1] + 1  # the entry whose 80 ms crosses the 5th limit (189 s) ends the round on lives
    ok = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log(n)}, headers=G1)
    assert ok.status_code == 200, ok.text
    v = ok.json()["result"]
    assert (v["over"], v["timeouts"], v["cleared"], v["lives_left"]) == ("lives", tos, False, 0) and n == 4500


def crossings(log, C):
    from features.match.engine.v2 import deck_content, finish_round, start_round, step
    c = deck_content(log["config"], C)
    r, _ = start_round(log["config"], C)
    out = []
    for i, (e, t) in enumerate(zip(log["moves"], log["ms"])):
        r, ev = step(r, e, t, c)
        out += [i for x in ev if x["t"] == "timeout"]
    r, ev = finish_round(r, log["tail_ms"])
    return out + [len(log["moves"]) for x in ev if x["t"] == "timeout"]


def test_v2_dropping_noop_swipes_keeps_the_result_when_their_ms_moves_to_the_next_entry():
    """A no-op swipe is a legal entry that only spends time. Dropped client-side with its ms added to the next entry (or to tail_ms),
    the server's verified round is identical - across random logs with time-outs."""
    import random
    from features.match import parity
    from features.match.engine.core import cap_for
    from features.match.engine.v2 import deck_content, make_round_config, replay_round, start_round, step
    C = parity.CONTENT["phy"]
    ids = sorted(x["set_id"] for x in C)
    same = 0
    for seed in range(1, 41):
        rnd = random.Random(seed)
        L = rnd.choice([10, 40, 80])
        cfg = make_round_config(seed, L, "jee-phy-11-laws-of-motion", ids[seed % 20: seed % 20 + cap_for(L)], seed)
        content = deck_content(cfg, C)
        r, _ = start_round(cfg, C)
        moves, ms, noop = [], [], []
        while not r["over"] and len(moves) < 300:
            e, t = rnd.choice("UDLRUDLRZH"), rnd.choice([80, 300, 1500, 4000])
            s0 = r["session"]
            r, _ = step(r, e, t, content)
            moves.append(e); ms.append(t); noop.append(e in "UDLR" and r["session"] is s0)
        full = {"rules_version": cfg["rules_version"], "config": cfg, "moves": "".join(moves), "ms": ms, "tail_ms": 120}
        full["timeouts"] = crossings(full, C)
        cm, cms, carry = [], [], 0
        for e, t, n in zip(moves, ms, noop):
            if n:
                carry += t
                continue
            cm.append(e); cms.append(t + carry); carry = 0
        short = dict(full, moves="".join(cm), ms=cms, tail_ms=120 + carry)
        short["timeouts"] = crossings(short, C)  # the client re-indexes its time-outs on the compacted log
        a, b = replay_round(full, C, keep_events=False)[0], replay_round(short, C, keep_events=False)[0]
        key = lambda x: (x["score"], x["stars"], x["over"], x["elapsedMs"], x["limitMs"], x["timeouts"], x["session"]["board"], x["session"]["lives"])  # noqa: E731
        assert key(a) == key(b), seed
        same += sum(noop) > 0
    assert same >= 20  # most logs really had no-ops
