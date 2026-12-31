import os  # P116: per-worker DB names
"""Phase 98a (Match W9): learning depth - outcomes from the server replay, Leitner revision, Revise decks, tile reports + auto-pause, owner CLI.
Runs ONLY against <DB_NAME>_pytest_match98 (every module's get_db is pointed there; the fixture refuses any other name and fails the run if a
pytest player ever lands in the live DB's learning collections)."""
import asyncio
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.daily import clock as dclock
from features.duels import duels as rf_duels, social as rf_social
from features.match import api_v1, identity, learning as LR, parity, portal, reports as RP, rounds
from features.match.duels import api as D, bot
from features.match.engine.core import cap_for, summary
from features.match.engine.v2 import deck_content, finish_round, replay_round, start_round, step
from features.match.router import router as match_router
from features.match.store import CHAPTERS, IMPORTS, PACKS, SETS

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match98"
CH = "jee-phy-11-laws-of-motion"
FX = "pytest-lr-fixture"
GOLD = "/app/frontend/src/match/engine/test/golden_rules_v2.json"
GOLD_SHA = "cf7a8d3c8522681dd7c7ef86abc81fb1ad941866dfdb6c24b365675a831d00ad"
K = "ABCDEFG"
H = {k: {"X-Guest-Id": f"pytest-lr-{k}"} for k in K}
UID = {k: f"g:pytest-lr-{k}" for k in K}
PID = {k: identity.mp_of(UID[k]) for k in K}
LEARN = (LR.SRS, LR.FACTS, LR.REFS, LR.REPORTS, LR.PAUSED, LR.AUDIT)
_loops: dict = {}


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match98") and PYDB != DB_NAME
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db[SETS].insert_many(list(live[SETS].find({"chapter_id": CH}, {"_id": 0})))
    fx = [dict(x, chapter_id=FX, status="published") for x in parity.CONTENT["fixture"]]  # the parity fixture: dense look-alikes, so traps happen
    db[CHAPTERS].insert_one({"chapter_id": FX, "exam": "JEE", "subject": "Physics", "title": "pytest fixture", "set_count": len(fx), "content_ceiling": 100, "content_hash": "sha256:pytest-fx"})
    db[PACKS].insert_one({"content_hash": "sha256:pytest-fx", "chapter_id": FX, "sets": fx})
    db[SETS].insert_many([dict(x) for x in fx])
    db["rf_awards"].create_index([("uid", 1), ("ref", 1)], unique=True, name="pay_once")
    db["rf_profiles"].insert_many([{"uid": UID[k], "pid": f"PYL{k}", "name": f"Tester {k}"} for k in K])
    yield db
    for c in LEARN:
        assert live[c].count_documents({"player_id": {"$in": list(PID.values())}}) == 0, f"LIVE DB touched: {c}"
    MongoClient(MONGO_URL).drop_database(PYDB)


DAY = ["2026-12-22"]


@pytest_asyncio.fixture
async def env(pydb, monkeypatch):
    for m in (api_v1, identity, portal, rounds, D, LR, rf_social, rf_duels, dclock):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    monkeypatch.setattr(D, "_swept", [0.0])
    DAY[0] = "2026-12-22"

    async def today():
        return DAY[0]
    monkeypatch.setattr(LR, "today", today)
    for c in LEARN + ("rf_awards", "match_payouts", "match_reward_days", "match_reward_runs", "match_week_stats", "match_exam_xp", "match_duels", "match_sessions", "match_v2_seen"):
        pydb[c].delete_many({})
    await LR.ensure_indexes(_db())
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1") as c:
        yield c, pydb


def pack(db, ch=CH):
    return db[PACKS].find_one({"content_hash": db[CHAPTERS].find_one({"chapter_id": ch})["content_hash"]}, {"_id": 0})["sets"]


# ---------------------------------------------------------------------------------------------------------------- Q-9801
def independent(log, content):
    """a second derivation: the EFFECTIVE path of sessions (a successful undo pops the last one), merged = every fact ever absorbed on
    that path or inside a completed set; traps from the replay's trap events; unfinished from the engine's own summary()"""
    cfg = log["config"]
    c = deck_content(cfg, content)
    r, _ = start_round(cfg, content)
    path = [r["session"]]
    for i, ch in enumerate(log["moves"]):
        r, ev = step(r, ch, log["ms"][i], c)
        if any(e["t"] == "undo" and e.get("ok") for e in ev):
            path.pop()
        elif r["session"] is not path[-1]:
            path.append(r["session"])
    r, _ = finish_round(r, log["tail_ms"])
    s = r["session"]
    m = set()
    for st in path + [s]:
        for t in st["board"]:
            if t and t["kind"] == "anchor":
                m |= {(t["set"], f) for f in (t.get("absorbed") or [])}
        for x in st["completed"]:
            m |= {(x["set"], f) for f in st["facts"].get(x["set"], [])}
    _, allev, _ = replay_round(log, content)
    traps = [e for evs in allev for e in evs if e["t"] == "trap"]
    unf = {u["set"] for u in summary(s, c)["unfinished"]}
    sets = {sid: "trapped" if any(t["set"] == sid for t in traps) else "unfinished" if sid in unf else "clean" for sid in set(s["started"])}
    facts = sorted((sid, f, (sid, f) in m, sum(1 for t in traps if t["set"] == sid and t["factId"] == f), sorted(t["trapSet"] for t in traps if t["set"] == sid and t["factId"] == f))
                   for sid in set(s["started"]) for f in s["facts"].get(sid, []))
    return sets, facts


def test_outcomes_equal_an_independent_recomputation_over_30_rounds_and_goldens_unchanged():
    g = json.load(open(GOLD))
    assert hashlib.sha256(open(GOLD, "rb").read()).hexdigest() == GOLD_SHA  # the engine's goldens are untouched
    r = parity.v2_check(g)
    assert r["match"] == r["vectors"] >= 80
    rounds_ = [(v["log"], parity.CONTENT[v["content"]]) for cat in ("trap", "undo_ok", "fail_lives", "timeout") for v in [x for x in g if x["cat"] == cat][:5]][:18]
    rng = random.Random(98)
    from features.match.engine.v2 import make_round_config
    from features.match.rounds import rotate
    while len(rounds_) < 30:
        key = rng.choice(sorted(parity.CONTENT))
        C = parity.CONTENT[key]
        L = rng.choice((32, 45, 60, 80))
        cfg = make_round_config(rng.getrandbits(32), L, key, rotate(sorted(x["set_id"] for x in C), cap_for(L), {}, "p", key, L, len(rounds_)), 0)
        rounds_.append((bot.play(cfg, C, f"lr{len(rounds_)}", 0.35, 900)["log"], C))
    seen = {"trapped": 0, "unfinished": 0, "clean": 0, "undo": 0}
    for log, C in rounds_:
        replay_round(log, C, keep_events=False)  # every one is a verified log
        o = LR.outcomes(log, C)
        s2, f2 = independent(log, C)
        assert o["sets"] == s2
        assert sorted((f["set_id"], f["fact_id"], f["merged"], f["trapped"], sorted(f["trap_sets"])) for f in o["facts"]) == f2
        assert not any(f["unfinished"] for f in o["facts"] if o["sets"][f["set_id"]] == "clean") and not any(f["unfinished"] and f["merged"] for f in o["facts"])
        for v in o["sets"].values():
            seen[v] += 1
        seen["undo"] += "Z" in log["moves"]
    assert len(rounds_) == 30 and all(seen.values()), seen  # traps, unfinished, clean sets and undos are all covered


# ---------------------------------------------------------------------------------------------------------------- Q-9802
def test_leitner_60_day_sim_over_200_sets_matches_the_rule():
    """an independent model of the CTO rule, checked against learning.leitner for 200 sets over 60 IST days"""
    rng = random.Random(9802)
    iv = {1: 1, 2: 3, 3: 7, 4: 16, 5: 35}
    d0 = datetime(2026, 12, 22)
    state = {i: None for i in range(200)}   # learning.leitner's rows
    model = {i: None for i in range(200)}   # (box, due_date) | "grad" | None
    for i in range(151, 200, 2):  # 62 days of boxes do not fit in 60: a quarter of the sets start in boxes 4-5 so graduation is exercised
        b = 4 + i % 4 // 2
        model[i] = (b, d0 + timedelta(days=i % 5))
        state[i] = {"box": b, "due_day": model[i][1].strftime("%Y-%m-%d"), "status": "queued"}
    counts = {"entered": 0, "promoted": 0, "early": 0, "graduated": 0, "reset": 0, "never": 0}
    for day in range(60):
        today = d0 + timedelta(days=day)
        ts = today.strftime("%Y-%m-%d")
        for i in range(200):
            if rng.random() > 0.45:
                continue  # not played today
            res = rng.choices(["clean", "trapped", "unfinished"], weights=[6 if i % 4 else 10, 2, 1] if i % 10 else [1, 0, 0])[0]
            m = model[i]
            if res != "clean":
                counts["reset" if m else "entered"] += 1
                model[i] = (1, today + timedelta(days=1))
            elif m is None:
                counts["never"] += 1
            elif m != "grad" and m[1] <= today:
                if m[0] == 5:
                    model[i] = "grad"
                    counts["graduated"] += 1
                else:
                    model[i] = (m[0] + 1, today + timedelta(days=iv[m[0] + 1]))
                    counts["promoted"] += 1
            elif m != "grad":
                counts["early"] += 1
            got = LR.leitner(state[i], res, ts)
            if got is not None:
                state[i] = got
            m = model[i]
            want = None if m is None else {"box": None, "due_day": None, "status": "graduated"} if m == "grad" else {"box": m[0], "due_day": m[1].strftime("%Y-%m-%d"), "status": "queued"}
            assert state[i] == want, (day, i, res, state[i], want)
    assert all(counts.values()), counts
    assert all(state[i] is None for i in range(0, 200, 10))  # sets that never failed never enter the queue


# ---------------------------------------------------------------------------------------------------------------- REQ-9801..9803 through the routes
async def solo(c, db, k, level=60, revise=False, seed="s", mistake=0.6, ch=CH, mean=2600):
    body = {"chapter_id": ch, "level": level, "rules_version": "2.0.0", **({"revise": True} if revise else {})}
    s = (await c.post("/sessions", json=body, headers=H[k])).json()
    if "session_id" not in s:
        return s, None
    log = bot.play(s["config"], pack(db, ch), seed, mistake, mean)["log"]
    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=900)}})
    return s, log


@pytest.mark.asyncio
async def test_verified_solo_finish_stores_replay_outcomes_box1_tomorrow_and_is_idempotent(env):
    c, db = env
    for n in range(60):
        s, log = await solo(c, db, "A", level=(40, 95)[n % 2], seed=f"a{n}", ch=FX, mean=9000, mistake=0.8)  # phase 140: a slow, sloppy player runs out of the 300 s clock (unfinished sets)
        o = LR.outcomes(log, pack(db, FX))
        if n == 59 or (any(v == "trapped" for v in o["sets"].values()) and any(v == "unfinished" for v in o["sets"].values())):
            break
        db["match_sessions"].delete_many({"session_id": s["session_id"]})
    bad = dict(log, ms=[79] + log["ms"][1:])  # an unverified log writes nothing (REQ-9802)
    r = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": bad}, headers=H["A"])
    assert r.status_code == 422 and all(db[x].count_documents({}) == 0 for x in (LR.SRS, LR.FACTS, LR.REFS))
    r = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["A"])
    assert r.status_code == 200, r.text
    ref = db[LR.REFS].find_one({"_id": f"solo:{s['session_id']}"})
    assert ref["sets"] == o["sets"] and ref["facts"] == o["facts"] and ref["player_id"] == PID["A"]
    srs = {x["set_id"]: x for x in db[LR.SRS].find({"player_id": PID["A"]})}
    failed = {k for k, v in o["sets"].items() if v != "clean"}
    assert {"trapped", "unfinished"} <= set(o["sets"].values()), o["sets"]  # JRN-9801: a trapped set and an unfinished set in one verified round
    assert set(srs) == failed and failed
    assert all(x["box"] == 1 and x["due_day"] == "2026-12-23" and x["status"] == "queued" and x["last_result"] == o["sets"][x["set_id"]] and len(x["history"]) == 1
               and x["anchor"] for x in srs.values())
    for f in o["facts"]:
        row = db[LR.FACTS].find_one({"player_id": PID["A"], "set_id": f["set_id"], "fact_id": f["fact_id"]})
        assert (row["seen"], row["merged"], row["trapped"], row["unfinished"]) == (1, int(f["merged"]), f["trapped"], int(f["unfinished"]))
    before = json.dumps([list(db[x].find({}, {"_id": 0, "last_at": 0, "updated_at": 0})) for x in (LR.SRS, LR.FACTS)], default=str, sort_keys=True)
    assert await LR.record({"player_id": PID["A"]}, f"solo:{s['session_id']}", log, pack(db, FX)) is None  # the same ref never counts twice
    again = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["A"])  # P113 (REQ-11310): the same log again
    assert again.status_code == 200 and again.json()["duplicate"] is True  # -> the first answer, nothing booked twice
    assert json.dumps([list(db[x].find({}, {"_id": 0, "last_at": 0, "updated_at": 0})) for x in (LR.SRS, LR.FACTS)], default=str, sort_keys=True) == before
    # JRN-9803: the next IST day the sets are due
    d = (await c.get("/learning/due", params={"chapter_ids": FX}, headers=H["A"])).json()
    assert d["due_count"] == 0 and d["next_due_day"] == "2026-12-23"
    DAY[0] = "2026-12-23"
    d = (await c.get("/learning/due", params={"chapter_ids": FX}, headers=H["A"])).json()
    assert d["due_count"] == len(failed) and {x["set_id"] for x in d["due_sets"]} == failed and d["next_due_day"] is None
    assert set(d["due_sets"][0]) == {"set_id", "anchor", "box", "due_day"} and d["today"] == "2026-12-23"


@pytest.mark.asyncio
async def test_duel_seat_finish_records_outcomes_once(env):
    c, db = env
    v = (await c.post("/duels/quick-match", json={"chapter_ids": [CH], "level": 40, "rival": True}, headers=H["B"])).json()
    d = db["match_duels"].find_one({"duel_id": v["duel_id"]})
    db["match_duels"].update_one({"duel_id": d["duel_id"]}, {"$set": {"start_at": datetime.now(timezone.utc) - timedelta(seconds=600),
                                                                       "ends_at": datetime.now(timezone.utc) + timedelta(seconds=60)}})
    log = bot.play(d["config"], pack(db), "duel-lr", 0.35, 900)["log"]
    r = await c.post(f"/duels/{d['duel_id']}/finish", json={"log": log}, headers=H["B"])
    assert r.status_code == 200, r.text
    ref = db[LR.REFS].find_one({"_id": f"duel:{d['duel_id']}:{PID['B']}"})
    assert ref and ref["sets"] == LR.outcomes(log, pack(db))["sets"]
    assert (await c.post(f"/duels/{d['duel_id']}/finish", json={"log": log}, headers=H["B"])).status_code == 409
    assert db[LR.REFS].count_documents({}) == 1


# ---------------------------------------------------------------------------------------------------------------- REQ-9806..9808: Revise
def queue(db, k, rows):
    db[LR.SRS].insert_many([{"player_id": PID[k], "set_id": sid, "chapter_id": CH, "anchor": "a", "box": 1, "due_day": due, "status": "queued", "history": []}
                            for sid, due in rows])


@pytest.mark.asyncio
async def test_revise_deals_due_sets_first_oldest_first_topped_up_and_pins_revise(env):
    c, db = env
    ids = sorted(x["set_id"] for x in pack(db))
    r = await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=H["C"])
    assert r.status_code == 409 and r.json()["error"]["code"] == "nothing_due"  # JRN-9807: nothing to revise
    queue(db, "C", [(ids[5], "2026-12-20"), (ids[9], "2026-12-22"), (ids[2], "2026-12-30")])  # two due, one not yet
    s = (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=H["C"])).json()
    assert s["revise"] is True and s["config"]["revise"] is True and s["revise_set_ids"] == sorted([ids[5], ids[9]])
    assert {ids[5], ids[9]} <= set(s["deck_set_ids"]) and ids[2] not in s["revise_set_ids"] and len(s["deck_set_ids"]) == cap_for(40)
    assert db["match_sessions"].find_one({"session_id": s["session_id"]})["revise"] is True
    log = bot.play(s["config"], pack(db), "rev", 0.0, 900)["log"]
    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=900)}})
    assert (await c.post(f"/sessions/{s['session_id']}/finish", json={"log": dict(log, config=dict(log["config"], revise=False))}, headers=H["C"])).status_code == 422  # pinned
    f = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["C"])
    assert f.status_code == 200 and "reward" in f.json()  # rules, verification and rewards as a normal round
    # more due than the deck holds: the oldest due fill it
    db[LR.SRS].delete_many({})
    queue(db, "C", [(ids[i], f"2026-12-{10 + i:02d}") for i in range(8)])
    s = (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=H["C"])).json()
    assert s["deck_set_ids"] == sorted(ids[:cap_for(40)]) == s["revise_set_ids"]
    normal = (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0"}, headers=H["C"])).json()
    assert "revise" not in normal["config"] and normal["revise"] is False
    assert (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "revise": True}, headers=H["C"])).status_code == 422  # 2.0.0 only


@pytest.mark.asyncio
async def test_paused_and_retired_sets_are_never_dealt_by_any_deck_builder(env):
    c, db = env
    ids = sorted(x["set_id"] for x in pack(db))
    paused = set(ids[::2])
    db[LR.PAUSED].insert_many([{"set_id": i, "status": "paused", "chapter_id": CH} for i in paused])
    queue(db, "D", [(ids[0], "2026-12-20"), (ids[1], "2026-12-20"), (ids[3], "2026-12-21")])
    db[SETS].update_one({"set_id": ids[3]}, {"$set": {"status": "retired"}})
    d = (await c.get("/learning/due", params={"chapter_ids": CH}, headers=H["D"])).json()
    assert [x["set_id"] for x in d["due_sets"]] == [ids[1]]  # ids[0] paused, ids[3] retired
    s = (await c.post("/sessions", json={"chapter_id": CH, "level": 40, "rules_version": "2.0.0", "revise": True}, headers=H["D"])).json()
    assert s["revise_set_ids"] == [ids[1]] and not set(s["deck_set_ids"]) & paused
    for n in range(15):  # solo rotation over many rounds
        s = (await c.post("/sessions", json={"chapter_id": CH, "level": 1 + n * 7, "rules_version": "2.0.0"}, headers=H["D"])).json()
        assert not set(s["deck_set_ids"]) & paused
    for n in range(40):  # duels, rooms, cups and Cup Night all deal through D.make_round
        rd = await D.make_round(f"md_test{n}", [CH], 1 + (n * 13) % 100)
        assert rd["config"]["deck_set_ids"] and not set(rd["config"]["deck_set_ids"]) & paused
    v = (await c.post("/duels/quick-match", json={"chapter_ids": [CH], "level": 50, "rival": True}, headers=H["D"])).json()
    assert not set(db["match_duels"].find_one({"duel_id": v["duel_id"]})["config"]["deck_set_ids"]) & paused
    import ast
    import pathlib
    calls = []  # every RoundConfig maker call site is one of the two filtered builders
    for f in pathlib.Path("/app/backend/features/match").rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                if any(isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "make_round_config" for n in ast.walk(node)):
                    calls.append(f"{f.name}:{node.name}")
    assert sorted(set(calls) - {"bot.py:_one", "economy.py:_sim"}) == ["api.py:make_round", "rounds.py:start"], calls  # bot._one / economy._sim: offline tuning sims
    db[SETS].update_one({"set_id": ids[3]}, {"$set": {"status": "published"}})


# ---------------------------------------------------------------------------------------------------------------- REQ-9814..9817 / Q-9805
def tiles(db, n):
    out = []
    for x in sorted(pack(db), key=lambda x: x["set_id"]):
        out += [(x["set_id"], f["fact_id"]) for f in x["fact_pool"]]
    return out[:n]


@pytest.mark.asyncio
async def test_reports_dedupe_daily_limit_and_three_real_reporters_pause(env):
    c, db = env
    t = tiles(db, 22)
    r = await c.post("/learning/report", json={"set_id": t[0][0], "fact_id": t[0][1], "reason": "typo_symbol", "note": "bar lost"}, headers=H["A"])
    assert r.status_code == 201 and r.json()["message"] == "Thanks — we'll check this tile." and r.json()["report_id"].startswith("mrp_")
    r = await c.post("/learning/report", json={"set_id": t[0][0], "tile_id": t[0][1], "reason": "other"}, headers=H["A"])
    assert r.status_code == 409 and r.json()["error"] == {"code": "already_reported", "message": "You already reported this tile"}
    for sid, fid in t[1:20]:
        assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "unclear"}, headers=H["A"])).status_code == 201
    r = await c.post("/learning/report", json={"set_id": t[20][0], "fact_id": t[20][1], "reason": "unclear"}, headers=H["A"])
    assert r.status_code == 429 and r.json()["error"] == {"code": "report_limit", "message": "Report limit reached for today"}
    DAY[0] = "2026-12-23"
    assert (await c.post("/learning/report", json={"set_id": t[20][0], "fact_id": t[20][1], "reason": "unclear"}, headers=H["A"])).status_code == 201
    assert (await c.post("/learning/report", json={"set_id": t[0][0], "anchor": True, "reason": "wrong_fact"}, headers=H["A"])).status_code == 201
    assert (await c.post("/learning/report", json={"set_id": t[0][0], "fact_id": "nope", "reason": "unclear"}, headers=H["A"])).status_code == 404
    assert (await c.post("/learning/report", json={"set_id": t[0][0], "reason": "unclear"}, headers=H["A"])).status_code == 422
    assert (await c.post("/learning/report", json={"set_id": t[0][0], "fact_id": t[0][1], "reason": "spam"}, headers=H["B"])).status_code == 422
    assert (await c.post("/learning/report", json={"set_id": t[0][0], "fact_id": t[0][1], "reason": "unclear", "note": "x" * 201}, headers=H["B"])).status_code == 422
    row = db[LR.REPORTS].find_one({"player_id": PID["A"], "tile_key": f"{t[0][0]}:{t[0][1]}"})
    assert row["reason"] == "typo_symbol" and row["note"] == "bar lost" and row["test_player"] is False and row["at"] and row["day"] == "2026-12-22"
    # JRN-9814: test players and a repeat reporter never pause; the 3rd distinct real player does
    sid, fid = t[0]
    for g in ("tscheck-p98a", "qa-lr-0001", "t21-lr-0001"):
        db["rf_profiles"].insert_one({"uid": f"g:{g}", "name": "QA"})
        assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "wrong_fact"}, headers={"X-Guest-Id": g})).status_code == 201
    db["rf_profiles"].insert_one({"uid": "g:pytest-lr-named", "name": "tscheck named"})
    assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "wrong_fact"}, headers={"X-Guest-Id": "pytest-lr-named"})).status_code == 201
    assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "wrong_fact"}, headers=H["A"])).status_code == 409  # repeat
    assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "wrong_fact"}, headers=H["B"])).status_code == 201
    assert db[LR.REPORTS].count_documents({"tile_key": f"{sid}:{fid}", "test_player": True}) == 4
    assert db[LR.PAUSED].count_documents({}) == 0  # A + B real, four test players: not paused
    assert (await c.post("/learning/report", json={"set_id": sid, "fact_id": fid, "reason": "unclear"}, headers=H["E"])).status_code == 201  # 3rd real player
    p = db[LR.PAUSED].find_one({"set_id": sid})
    assert p and p["status"] == "paused" and p["reporters"] == 3 and p["tile_key"] == f"{sid}:{fid}"
    assert sid in await LR.paused_ids()
    for n in range(10):
        rd = await D.make_round(f"md_p{n}", [CH], 1 + n * 9)
        assert sid not in rd["config"]["deck_set_ids"]


# ---------------------------------------------------------------------------------------------------------------- REQ-9818/9819: CLI
@pytest.mark.asyncio
async def test_cli_keep_returns_the_set_and_retire_goes_through_the_importer(env, monkeypatch, capsys):
    c, db = env
    monkeypatch.setattr(RP, "sync_db", lambda *a: db)
    ids = sorted(x["set_id"] for x in pack(db))
    keep, ret = ids[1], ids[4]
    db[LR.PAUSED].insert_many([{"set_id": keep, "status": "paused", "chapter_id": CH, "tile_key": f"{keep}:anchor"},
                               {"set_id": ret, "status": "paused", "chapter_id": CH, "tile_key": f"{ret}:anchor"}])
    db[LR.REPORTS].insert_many([{"report_id": f"r{i}", "player_id": f"p{i}", "test_player": False, "set_id": s, "tile_key": f"{s}:anchor", "tile": "anchor",
                                 "reason": "unclear", "day": "2026-12-22", "at": datetime.now(timezone.utc), "resolved": None} for i, s in enumerate([keep] * 3 + [ret] * 3)])
    others = {n: db[n].count_documents({}) for n in db.list_collection_names() if not n.startswith("match_")}
    assert RP.main(["list"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert {x["set_id"]: (x["paused"], x["open_reports"], x["real_reporters"]) for x in listed} == {keep: (True, 3, 3), ret: (True, 3, 3)}
    assert RP.main(["show", keep]) == 0 and len(json.loads(capsys.readouterr().out)["reports"]) == 3
    with pytest.raises(SystemExit):
        RP.main(["resolve", keep, "keep"])  # --by is required
    capsys.readouterr()
    assert RP.main(["resolve", keep, "keep", "--by", "owner: tile is right"]) == 0
    assert db[LR.PAUSED].find_one({"set_id": keep})["status"] == "kept" and keep not in await LR.paused_ids()
    assert db[LR.REPORTS].count_documents({"set_id": keep, "resolved": None}) == 0
    old = db[CHAPTERS].find_one({"chapter_id": CH})["content_hash"]
    out = RP.resolve(db, ret, "retire", "owner: wrong formula")
    assert db[SETS].find_one({"set_id": ret})["status"] == "retired" and "owner: wrong formula" in db[SETS].find_one({"set_id": ret})["retire_reason"]
    ch = db[CHAPTERS].find_one({"chapter_id": CH})
    assert ch["content_hash"] != old == db[PACKS].find_one({"content_hash": old})["content_hash"] and out["content_hash"] == ch["content_hash"]  # old pack kept for replays
    assert ret not in {x["set_id"] for x in db[PACKS].find_one({"content_hash": ch["content_hash"]})["sets"]}
    assert db[IMPORTS].find_one({"kind": "retire", "retired": [ret]})
    assert [a["action"] for a in db[LR.AUDIT].find({}, {"_id": 0}).sort("at", 1)] == ["keep", "retire"] and db[LR.AUDIT].find_one({"set_id": ret})["by"] == "owner: wrong formula"
    assert {n: db[n].count_documents({}) for n in db.list_collection_names() if not n.startswith("match_")} == others  # the source Wit Card is untouched
    for n in range(10):
        rd = await D.make_round(f"md_r{n}", [CH], 1 + n * 9)
        assert ret not in rd["config"]["deck_set_ids"]
    # restore the chapter for later tests
    db[SETS].update_one({"set_id": ret}, {"$set": {"status": "published"}})
    db[CHAPTERS].update_one({"chapter_id": CH}, {"$set": {"content_hash": old}})


@pytest.mark.asyncio
async def test_learning_routes_follow_the_portal_gate(env, monkeypatch):
    c, db = env
    monkeypatch.delenv("DEV_ROUTES")
    db["match_portal"].delete_many({})
    assert (await c.get("/learning/due", params={"chapter_ids": CH}, headers=H["A"])).status_code == 404
    t = tiles(db, 1)[0]
    assert (await c.post("/learning/report", json={"set_id": t[0], "fact_id": t[1], "reason": "unclear"}, headers=H["A"])).status_code == 404
    assert (await c.get("/learning/due", params={"chapter_ids": CH})).status_code == 401
