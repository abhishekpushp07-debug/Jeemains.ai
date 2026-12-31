import os  # P116: per-worker DB names
"""Phase 97a (Match W8): rewards and the economy, backend. Runs ONLY against <DB_NAME>_pytest_match97 (every module's get_db is pointed
there; the fixture refuses any other name and fails the run if a pytest uid ever lands in the live DB's awards/profiles/boards)."""
import asyncio
import json
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from bson import ObjectId
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.duels import duels as rf_duels, social as rf_social
from features.match import api_v1, identity, portal, rewards as R, rounds
from features.match.duels import api as D, bot
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS
from features.rewards.service import IST

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match97"
CH = "jee-phy-11-laws-of-motion"
H = {k: {"X-Guest-Id": f"pytest-rw-{k}"} for k in "ABCDEF"}
UID = {k: f"g:pytest-rw-{k}" for k in "ABCDEF"}
ACC = ObjectId()
_loops: dict = {}


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


def V(cleared=True, stars=3, ms=40000, moves=12):
    return {"cleared": cleared, "stars": stars if cleared else 0, "score": 100, "elapsed_ms": ms, "moves": moves}


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match97") and PYDB != DB_NAME
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db["rf_awards"].create_index([("uid", 1), ("ref", 1)], unique=True, name="pay_once")
    db["rf_profiles"].insert_many([{"uid": UID[k], "pid": f"PYR{k}", "name": f"Tester {k}"} for k in "ABCDEF"])
    db["accounts"].insert_one({"_id": ACC, "rewards_hold_until": datetime.now(timezone.utc) + timedelta(hours=5)})
    yield db
    uids = list(UID.values()) + [f"a:{ACC}"]
    for c in ("rf_awards", "rf_profiles", "match_payouts", "match_reward_days", "match_week_stats"):
        assert live[c].count_documents({"uid": {"$in": uids}}) == 0, f"LIVE DB touched: {c}"
    MongoClient(MONGO_URL).drop_database(PYDB)


@pytest_asyncio.fixture
async def env(pydb, monkeypatch):
    for m in (api_v1, identity, portal, rounds, D, rf_social, rf_duels):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    monkeypatch.setattr(D, "_swept", [0.0])
    for c in ("rf_awards", "match_payouts", "match_reward_days", "match_reward_runs", "match_week_stats", "match_exam_xp", "match_duels", "match_sessions"):
        pydb[c].delete_many({})
    pydb["rf_profiles"].update_many({}, {"$unset": {"xp": "", "coins": "", "diamonds": ""}})
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1") as c:
        yield c, pydb, _db()


def prof(db, k):
    return db["rf_profiles"].find_one({"uid": UID[k] if len(k) == 1 else k}) or {}


@pytest.mark.asyncio
async def test_every_payout_row(env):
    _, db, m = env
    P = R.PAY
    a = await R.award_match(m, UID["A"], "match:solo:s1", "solo", "JEE", V(cleared=False))
    assert (a["xp"], a["coins"], a["zero_reason"]) == (P["solo"]["attempt"], 0, None)
    a = await R.award_match(m, UID["A"], "match:solo:s2", "solo", "JEE", V(stars=3), level_key="k:L1")
    assert (a["xp"], a["coins"]) == (P["solo"]["attempt"] + P["solo"]["clear"] + 3 * P["solo"]["per_star"], 3 * P["solo"]["coins_per_star"])
    for won, k in ((True, "B"), (False, "C")):
        a = await R.award_match(m, UID[k], "match:duel:d1", "duel", "JEE", V(), won=won, opponent="op")
        assert (a["xp"], a["coins"]) == ((P["duel"]["played"] + P["duel"]["win"], P["duel"]["win_coins"]) if won else (P["duel"]["played"], 0))
        a = await R.award_match(m, UID[k], "match:duel:r1", "rival", "JEE", V(), won=won)
        assert (a["xp"], a["coins"]) == ((P["rival"]["played"] + P["rival"]["win"], P["rival"]["win_coins"]) if won else (P["rival"]["played"], 0))
    tie = await R.award_match(m, UID["D"], "match:duel:t1", "duel", "JEE", V(), won=False, opponent="op")
    assert tie["xp"] == P["duel"]["played"] and tie["coins"] == 0
    assert prof(db, "A")["xp"] == P["solo"]["attempt"] * 2 + P["solo"]["clear"] + 3 * P["solo"]["per_star"] and prof(db, "A")["coins"] == 3 * P["solo"]["coins_per_star"]
    assert db["match_payouts"].count_documents({}) == 7 and db["match_week_stats"].count_documents({"uid": UID["A"]}) == 1


@pytest.mark.asyncio
async def test_every_zero_reason(env, monkeypatch):
    _, db, m = env
    z = lambda r: (r["xp"], r["coins"], r["zero_reason"])  # noqa: E731
    assert z(await R.award_match(m, UID["A"], "match:solo:z1", "solo", "JEE", V(ms=19999))) == (0, 0, "too short")
    assert z(await R.award_match(m, UID["A"], "match:solo:z2", "solo", "JEE", V(moves=5))) == (0, 0, "too short")
    assert z(await R.award_match(m, UID["A"], "match:duel:z3", "duel", "JEE", None, won=True, opponent="x")) == (0, 0, "not verified")
    assert z(await R.award_match(m, UID["A"], "match:duel:z4", "duel", "JEE", V(), won=False, opponent="x", forfeit=True)) == (0, 0, "forfeit")
    assert z(await R.award_match(m, f"a:{ACC}", "match:solo:z5", "solo", "JEE", V())) == (0, 0, "reward hold")
    for n in range(5):
        assert (await R.award_match(m, UID["B"], f"match:duel:sr{n}", "duel", "JEE", V(), won=False, opponent="rivalX"))["xp"] > 0
    assert z(await R.award_match(m, UID["B"], "match:duel:sr5", "duel", "JEE", V(), won=True, opponent="rivalX")) == (0, 0, "same rival limit")
    assert (await R.award_match(m, UID["B"], "match:duel:sr6", "duel", "JEE", V(), won=False, opponent="rivalY"))["xp"] > 0  # another human still pays
    for n in range(10):
        assert (await R.award_match(m, UID["C"], f"match:duel:pr{n}", "rival", "JEE", V(), won=False))["xp"] > 0
    assert z(await R.award_match(m, UID["C"], "match:duel:pr10", "rival", "JEE", V(), won=True)) == (0, 0, "practice limit")
    for n in range(2):
        assert (await R.award_match(m, UID["D"], f"match:solo:rc{n}", "solo", "JEE", V(), level_key="ch:L7"))["xp"] > 0
    assert z(await R.award_match(m, UID["D"], "match:solo:rc2", "solo", "JEE", V(), level_key="ch:L7")) == (0, 0, "repeat clear limit")
    assert (await R.award_match(m, UID["D"], "match:solo:rc3", "solo", "JEE", V(), level_key="ch:L8"))["xp"] > 0
    day = R.ist_day()
    db[R.DAYS].update_one({"_id": f"{UID['E']}:{day}"}, {"$set": {"xp": R.CAPS["xp_day"] - 10, "coins": R.CAPS["coins_day"] - 1, "v": 1}}, upsert=True)
    r = await R.award_match(m, UID["E"], "match:duel:cap", "duel", "JEE", V(), won=True, opponent="q")
    assert (r["xp"], r["coins"], r["reason"], r["capped"], r["zero_reason"]) == (10, 1, "daily cap", True, None)
    assert z(await R.award_match(m, UID["E"], "match:duel:cap2", "duel", "JEE", V(), won=True, opponent="q2")) == (0, 0, "daily cap")
    monkeypatch.delenv("DEV_ROUTES")
    assert z(await R.award_match(m, UID["F"], "match:solo:off", "solo", "JEE", V())) == (0, 0, "rewards off")  # portal flag off, not dev
    assert db["rf_awards"].count_documents({"ref": "match:solo:off"}) == 0
    assert set(R.REASONS) >= {p["reason"] for p in db["match_payouts"].find() if p["reason"]}


@pytest.mark.asyncio
async def test_phoenix_diamonds_run_resets_and_forfeit(env):
    _, db, m = env
    got = []
    for n in range(20):
        got.append((await R.award_match(m, UID["A"], f"match:solo:ph{n}", "solo", "JEE", V(), level_key=f"lk{n}"))["diamonds"])
    assert {n + 1: g for n, g in enumerate(got) if g} == {3: {"red": 1}, 5: {"blue": 1}, 10: {"emerald": 1}, 15: {"gold": 1}, 20: {"kohinoor": 1}}
    assert prof(db, "A")["diamonds"] == {"red": 1, "blue": 1, "emerald": 1, "gold": 1, "kohinoor": 1}
    for n in range(2):
        await R.award_match(m, UID["B"], f"match:solo:pf{n}", "solo", "JEE", V(), level_key=f"b{n}")
    assert (await R.award_match(m, UID["B"], "match:solo:pfail", "solo", "JEE", V(cleared=False)))["run"] == 0  # a failed round resets
    for n in range(2):
        await R.award_match(m, UID["B"], f"match:solo:pg{n}", "solo", "JEE", V(), level_key=f"c{n}")
    f = await R.award_match(m, UID["B"], "match:duel:pff", "duel", "JEE", V(), won=False, opponent="o", forfeit=True)
    assert f["diamonds"] == {} and f["run"] == 0
    r3 = await R.award_match(m, UID["B"], "match:solo:after", "solo", "JEE", V(), level_key="d")
    assert r3["run"] == 1 and r3["diamonds"] == {} and "diamonds" not in prof(db, "B")


@pytest.mark.asyncio
async def test_twenty_concurrent_settles_on_ten_duels_pay_once(env):
    c, db, m = env
    t = datetime.now(timezone.utc)
    ids = []
    for g in range(10):
        did = f"md_conc{g:02d}"
        seat = lambda k, i: {"seat": i, "player_id": identity.mp_of(UID[k]), "uid": UID[k], "name": k, "bot": False, "level": 5, "joined_at": t,  # noqa: E731
                             "progress": None, "progress_ts": 0.0, "checkpoint": None, "checkpoint_ts": 0.0, "forfeit": False,
                             "finish": {"score": 100 + i, "stars": 2, "cleared": True, "elapsed_ms": 40000, "lives_left": 3, "moves": 14}}
        db["match_duels"].insert_one({"duel_id": did, "kind": "invite", "status": "live", "scope_key": CH, "chapter_ids": [CH], "level": 5, "created_at": t,
                                      "start_at": t - timedelta(seconds=90), "ends_at": t + timedelta(seconds=60), "config": {"lives": 5, "time_limit_s": 34},
                                      "seats": [seat("A", 0), seat("B", 1)]})
        ids.append(did)
    rs = await asyncio.gather(*[c.get(f"/duels/{did}", headers=H["A" if k % 2 else "B"]) for did in ids for k in range(20)])
    assert all(r.status_code == 200 for r in rs)
    for did in ids:
        assert db["rf_awards"].count_documents({"ref": f"match:duel:{did}"}) == 2  # one per human seat, never more
    win_xp, lose_xp = R.PAY["duel"]["played"] + R.PAY["duel"]["win"], R.PAY["duel"]["played"]
    assert prof(db, "B")["xp"] == min(5 * win_xp, R.CAPS["xp_day"]) and prof(db, "A")["xp"] == min(5 * lose_xp, R.CAPS["xp_day"])  # 5 v the same human, then the limit
    assert db["match_payouts"].count_documents({}) == 20
    v = (await c.get(f"/duels/{ids[0]}", headers=H["B"])).json()
    assert set(v["result"]["reward"]) >= {"xp", "coins", "zero_reason"} and "rewards" not in v["result"]  # only the caller's own reward is shown
    assert db["match_payouts"].count_documents({"zero_reason": "same rival limit"}) == 10  # 5 a side beyond the limit


@pytest.mark.asyncio
async def test_farm_script_of_100_games_gains_nothing_beyond_the_caps(env):
    _, db, m = env
    paid = 0
    for n in range(100):
        k = n % 4
        if k == 0:
            r = await R.award_match(m, UID["F"], f"match:solo:farm{n}", "solo", "JEE", V(ms=15000, moves=4))  # too short
        elif k == 1:
            r = await R.award_match(m, UID["F"], f"match:duel:farmr{n}", "rival", "JEE", V(), won=True)  # practice rival
        elif k == 2:
            r = await R.award_match(m, UID["F"], f"match:duel:farms{n}", "duel", "JEE", V(), won=True, opponent="same-human")
        else:
            r = await R.award_match(m, UID["F"], f"match:solo:farmc{n}", "solo", "JEE", V(), level_key="one-level")
        paid += r["xp"]
    P = R.PAY
    assert R.CAPS["xp_day"] == 3600 and R.CAPS["coins_day"] == 850  # CTO (d): 60 min x the calibrated median rates
    allowed = 10 * (P["rival"]["played"] + P["rival"]["win"]) + 5 * (P["duel"]["played"] + P["duel"]["win"]) + 2 * (P["solo"]["attempt"] + P["solo"]["clear"] + 3 * P["solo"]["per_star"])
    assert paid == prof(db, "F")["xp"] == min(allowed, R.CAPS["xp_day"])
    d = db[R.DAYS].find_one({"_id": f"{UID['F']}:{R.ist_day()}"})
    assert d["xp"] <= R.CAPS["xp_day"] and d["coins"] <= R.CAPS["coins_day"] and d["games"] <= 100


@pytest.mark.asyncio
async def test_ist_day_rollover(env):
    _, db, m = env
    late = datetime(2026, 12, 22, 23, 59, 30, tzinfo=IST).timestamp()
    early = datetime(2026, 12, 23, 0, 0, 30, tzinfo=IST).timestamp()
    for n in range(2):
        await R.award_match(m, UID["C"], f"match:solo:ist{n}", "solo", "JEE", V(), level_key="L9", now=late)
    assert (await R.award_match(m, UID["C"], "match:solo:ist2", "solo", "JEE", V(), level_key="L9", now=late))["zero_reason"] == "repeat clear limit"
    assert (await R.award_match(m, UID["C"], "match:solo:ist3", "solo", "JEE", V(), level_key="L9", now=early))["xp"] > 0  # a new IST day
    assert db[R.DAYS].count_documents({"uid": UID["C"]}) == 2
    assert {d["day"] for d in db[R.DAYS].find({"uid": UID["C"]})} == {"2026-12-22", "2026-12-23"}


@pytest.mark.asyncio
async def test_match_payout_leaves_rf_exam_stats_week_stats_and_streak_byte_identical(env):
    _, db, m = env
    db["rf_profiles"].update_one({"uid": UID["D"]}, {"$set": {"exam_stats": {"JEE": {"xp": 777, "wins": 3}}, "streak": 4, "last_day": "2026-12-20", "best_streak": 9,
                                                              "badges": ["first_win"], "sessions": 12, "wins": 3, "paid_refs": ["x1", "x2"], "freezes": 1, "xp": 900, "coins": 40}})
    db["rf_week_stats"].insert_one({"_id": f"{UID['D']}:2026-W52", "uid": UID["D"], "week": "2026-W52", "xp": 55, "wins": 1})
    db["rf_day_stats"].insert_one({"_id": f"{UID['D']}:2026-12-22", "sprints": 2})
    keep = lambda p: json.dumps({k: v for k, v in p.items() if k not in ("xp", "coins", "diamonds", "_id")}, sort_keys=True, default=str)  # noqa: E731
    before = (keep(prof(db, "D")), json.dumps(list(db["rf_week_stats"].find()), sort_keys=True, default=str), json.dumps(list(db["rf_day_stats"].find()), sort_keys=True, default=str))
    for n in range(3):
        await R.award_match(m, UID["D"], f"match:solo:rf{n}", "solo", "JEE", V(), level_key=f"x{n}")
    await R.award_match(m, UID["D"], "match:duel:rf", "duel", "JEE", V(), won=True, opponent="z")
    after = (keep(prof(db, "D")), json.dumps(list(db["rf_week_stats"].find()), sort_keys=True, default=str), json.dumps(list(db["rf_day_stats"].find()), sort_keys=True, default=str))
    assert before == after
    p = prof(db, "D")
    assert p["xp"] > 900 and p["coins"] > 40 and p["diamonds"] == {"red": 1}
    assert db["match_exam_xp"].find_one({"_id": f"{UID['D']}:JEE@3"})["xp"] == p["xp"] - 900  # phase 140: the 3.0.0 period's row


@pytest.mark.asyncio
async def test_solo_v2_finish_pays_once_and_shows_the_reward(env):
    c, db, m = env
    s = (await c.post("/sessions", json={"chapter_id": CH, "level": 30, "rules_version": "2.0.0"}, headers=H["E"])).json()
    sets = db[PACKS].find_one({"content_hash": s["config"]["content_hash"]}, {"_id": 0})["sets"]
    log = bot.play(s["config"], sets, "solo-pay", 0.0, 900)["log"]
    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=400)}})
    bad = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": dict(log, moves=log["moves"][:-1] + ("U" if log["moves"][-1] != "U" else "D"))}, headers=H["E"])
    if bad.status_code == 422:
        assert bad.json()["reward"]["zero_reason"] == "not verified"
    r = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["E"])
    if r.status_code == 409:  # the tampered log happened to replay legally and finished the round: still paid exactly once
        r = None
    else:
        assert r.status_code == 200, r.text
        rw = r.json()["reward"]
        v = r.json()["result"]
        assert rw["xp"] == (R.amounts("solo", v, None)[0] if not R.short(v) else 0)
    again = await c.post(f"/sessions/{s['session_id']}/finish", json={"log": log}, headers=H["E"])
    assert again.status_code == 409
    assert db["rf_awards"].count_documents({"ref": f"match:solo:{s['session_id']}"}) == 1
