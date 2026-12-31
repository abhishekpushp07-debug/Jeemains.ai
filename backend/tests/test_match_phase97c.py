import os  # P116: per-worker DB names
"""Phase 97c (Match W8): Match cups, Cup Night, Friends League, All India. Runs ONLY against <DB_NAME>_pytest_match97c (fixture-guarded)."""
import asyncio
import json
import time
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.cups import clock as rf_clock
from features.daily import clock as dclock
from features.duels import duels as rf_duels, social as rf_social
from features.match import api_v1, boards as B, identity, portal, rounds
from features.match.duels import api as D, cups as MC
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS
from features.rewards.service import IST
from features.trophy.trophy import week_of

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match97c"
CH = "jee-phy-11-laws-of-motion"
K = "ABCDE"
H = {k: {"X-Guest-Id": f"pytest-cup-{k}"} for k in K}
UID = {k: f"g:pytest-cup-{k}" for k in K}
_loops: dict = {}
RF_COLS = ("rf_cup_nights", "rf_night_seats", "rf_cups", "rf_week_stats", "rf_claims")


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match97c") and PYDB != DB_NAME
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db["rf_awards"].create_index([("uid", 1), ("ref", 1)], unique=True, name="pay_once")
    db["rf_profiles"].insert_many([{"uid": UID[k], "pid": f"PYC{k}", "name": f"Tester {k}", "exam_stats": {"JEE": {"xp": 5}}} for k in K])
    db["rf_friends"].insert_many([{"uid": UID[a], "fid": UID[b]} for x in "BCD" for a, b in (("A", x), (x, "A"))])
    db["rf_cup_nights"].insert_one({"_id": "rf-night-keep", "status": "drawn"})
    db["rf_week_stats"].insert_one({"_id": "rf-ws-keep", "xp": 9})
    yield db
    assert live["rf_awards"].count_documents({"uid": {"$in": list(UID.values())}}) == 0 and live["match_cups"].count_documents({"players.uid": {"$in": list(UID.values())}}) == 0
    MongoClient(MONGO_URL).drop_database(PYDB)


def _app(monkeypatch):
    for m in (api_v1, identity, portal, rounds, D, MC, B, rf_social, rf_duels, rf_clock, dclock):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    monkeypatch.setenv("MATCH_CUP_LOOP", "0")
    rf_clock.forget()
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    return app


def snap(db):
    return json.dumps({c: list(db[c].find()) for c in RF_COLS} | {"exam_stats": [p.get("exam_stats") for p in db["rf_profiles"].find().sort("uid", 1)]}, sort_keys=True, default=str)


@pytest_asyncio.fixture
async def env(pydb, monkeypatch):
    for c in ("rf_awards", "match_payouts", "match_cups", "match_duels", "match_cup_nights", "match_night_seats", "match_week_stats", "match_exam_xp",
              "match_league_circle", "match_league_final", "rf_notices", "rf_qa"):
        pydb[c].delete_many({})
    pydb["rf_profiles"].update_many({}, {"$unset": {"coins": "", "xp": "", "diamonds": ""}})
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=_app(monkeypatch)), base_url="http://t/api/match/v1") as c:
        yield c, pydb


async def win(c, db, did, k):
    """the human seat of duel `did` finishes with a winning verified result; the clock is moved so the rival has finished too"""
    d = db["match_duels"].find_one({"duel_id": did})
    i = next(n for n, s in enumerate(d["seats"]) if s["uid"] == UID[k])
    db["match_duels"].update_one({"duel_id": did}, {"$set": {f"seats.{i}.finish": {"score": 10 ** 6, "stars": 3, "cleared": True, "elapsed_ms": 30000, "lives_left": 5, "moves": 20},
                                                             "start_at": datetime.now(timezone.utc) - timedelta(seconds=600), "ends_at": datetime.now(timezone.utc) + timedelta(seconds=30)}})
    other = 1 - i
    if not d["seats"][other]["bot"]:
        db["match_duels"].update_one({"duel_id": did}, {"$set": {f"seats.{other}.finish": {"score": 1, "stars": 0, "cleared": False, "elapsed_ms": 40000, "lives_left": 0, "moves": 9}}})
    return (await c.get(f"/duels/{did}", headers=H[k])).json()


async def play_to_end(c, db, cid, k="A", concurrent=False):
    for _ in range(6):
        v = (await c.get(f"/cups/{cid}", headers=H[k])).json()
        if v["status"] == "finished":
            return v
        if v["my_duel"] and db["match_duels"].find_one({"duel_id": v["my_duel"]})["status"] != "settled":
            await win(c, db, v["my_duel"], k)
        db["match_cups"].update_one({"cup_id": cid, "next_round_ts": {"$ne": None}}, {"$set": {"next_round_ts": time.time() - 1}})
        if concurrent:
            await asyncio.gather(*[c.get(f"/cups/{cid}", headers=H[k]) for _ in range(20)])
    return (await c.get(f"/cups/{cid}", headers=H[k])).json()


@pytest.mark.asyncio
async def test_cup_of_four_one_human_to_champion_paid_once_under_concurrency(env):
    c, db = env
    before = snap(db)
    v = (await c.post("/cups", json={"chapter_ids": [CH], "level": 9, "size": 4}, headers=H["A"])).json()
    assert v["status"] == "lobby" and 39 <= v["lobby_ends_ts"] - time.time() <= 40
    db["match_cups"].update_one({"cup_id": v["cup_id"]}, {"$set": {"lobby_ends_ts": time.time() - 1}})
    v = (await c.get(f"/cups/{v['cup_id']}", headers=H["A"])).json()
    assert v["status"] == "live" and len(v["players"]) == 4 and sum(p["bot"] for p in v["players"]) == 3 and v["rounds"][0]["name"] == "Semi-finals"
    assert db["match_duels"].find_one({"duel_id": v["my_duel"]})["cup_id"] == v["cup_id"]
    f = await play_to_end(c, db, v["cup_id"], concurrent=True)
    assert f["status"] == "finished" and f["players"][f["champion"]]["you"] and f["rounds"][-1]["name"] == "Final"
    assert db["rf_awards"].count_documents({"ref": f"match:cup:{v['cup_id']}"}) == 1 and db["match_payouts"].count_documents({"ref": f"match:cup:{v['cup_id']}"}) == 1
    p = db["rf_profiles"].find_one({"uid": UID["A"]})
    assert p["coins"] == 30 and p["diamonds"] == {"red": 1}  # RF formula: 30 + 40 x (1 - 1) coins; rivals-only cup -> one red diamond
    assert db["match_payouts"].count_documents({"kind": "duel"}) == 0  # cup duels pay nothing themselves
    db["match_cups"].update_one({"cup_id": v["cup_id"]}, {"$set": {"payout": "pending"}})  # resume path: paying again pays nobody twice
    await c.get(f"/cups/{v['cup_id']}", headers=H["A"])
    assert db["rf_profiles"].find_one({"uid": UID["A"]})["coins"] == 30 and db["match_cups"].find_one({"cup_id": v["cup_id"]}).get("payout") is None
    assert snap(db) == before


@pytest.mark.asyncio
async def test_leaving_mid_cup_advances_the_opponent(env):
    c, db = env
    v = (await c.post("/cups", json={"chapter_ids": [CH], "level": 9, "size": 4}, headers=H["A"])).json()
    assert (await c.post(f"/cups/{v['cup_id']}/join", headers=H["B"])).status_code == 200
    db["match_cups"].update_one({"cup_id": v["cup_id"]}, {"$set": {"lobby_ends_ts": time.time() - 1}})
    v = (await c.get(f"/cups/{v['cup_id']}", headers=H["A"])).json()
    m = v["rounds"][0]["matches"][0]
    assert {m["a"], m["b"]} == {0, 1} and m["duel_id"]  # A v B: a human duel
    out = (await c.post(f"/cups/{v['cup_id']}/leave", headers=H["A"])).json()
    assert out["rounds"][0]["matches"][0]["winner"] == 1 and out["players"][0]["forfeit"]
    d = db["match_duels"].find_one({"duel_id": m["duel_id"]})
    assert d["status"] == "settled" and d["result"]["winner_seat"] == 1


def test_tie_rule():
    c = {"players": [{"pid": "a", "bot": False, "forfeit": True}, {"pid": "b", "bot": False, "forfeit": False}, {"pid": "r", "bot": True, "forfeit": False}]}
    tie = {"result": {"winner_seat": None}, "seats": []}
    assert MC.decide(tie, c, {"a": 0, "b": 1}) == 1  # the one who did not leave
    assert MC.decide(tie, c, {"a": 2, "b": 1}) == 1  # the real player over the practice rival


@pytest.mark.asyncio
async def test_eight_cup_bracket(env):
    c, db = env
    v = (await c.post("/cups", json={"chapter_ids": [CH], "level": 9, "size": 8}, headers=H["C"])).json()
    db["match_cups"].update_one({"cup_id": v["cup_id"]}, {"$set": {"lobby_ends_ts": time.time() - 1}})
    f = await play_to_end(c, db, v["cup_id"], "C")
    assert f["status"] == "finished" and [r["name"] for r in f["rounds"]] == ["Quarter-finals", "Semi-finals", "Final"] and [len(r["matches"]) for r in f["rounds"]] == [4, 2, 1]
    assert f["players"][f["champion"]]["you"] and db["rf_profiles"].find_one({"uid": UID["C"]})["coins"] == 30


@pytest.mark.asyncio
async def test_cup_night_timeline_on_the_qa_clock(env):
    c, db = env
    before = snap(db)
    today = datetime.now(IST)
    at = lambda h, m, s=0: today.replace(hour=h, minute=m, second=s, microsecond=0).timestamp()  # noqa: E731

    async def shift(ts):
        db["rf_qa"].update_one({"_id": "cup_clock"}, {"$set": {"on": True, "offset": ts - time.time(), "epoch": 7}}, upsert=True)
        rf_clock.forget()

    await shift(at(20, 20))
    assert (await c.post("/cups/night/join", json={"exam": "JEE"}, headers=H["A"])).json()["error"]["code"] == "doors_closed"
    await shift(at(20, 31))
    assert (await c.post("/cups/night/join", json={"exam": "JEE"}, headers=H["A"])).status_code == 200
    assert (await c.post("/cups/night/join", json={"exam": "JEE"}, headers=H["A"])).json()["error"]["code"] == "already_seated"
    assert (await c.post("/cups/night/join", json={"exam": "NEET"}, headers=H["B"])).json()["error"]["code"] == "not_available"  # NEET flag off
    t = await MC.tonight(time.time())
    nid = MC.night_id(t, "JEE")
    db["match_night_seats"].insert_many([{"_id": f"{nid}:g:qa-n{n}", "night_id": nid, "uid": f"g:pytest-n{n}", "pid": identity.mp_of(f"g:pytest-n{n}"), "name": f"N{n}", "ts": time.time() + n}
                                         for n in range(17)])
    await shift(at(20, 56))
    await MC.night_tick()
    assert db["rf_notices"].count_documents({"kind": "match_cup_night"}) == 18
    r = (await c.get("/cups/night/reminder", headers=H["A"])).json()["notice"]
    assert r["time_label"] == "9:00 pm" and r["exam"] == "JEE"
    await shift(at(21, 0, 2))
    await MC.night_tick()
    cups = list(db["match_cups"].find({"night_id": nid}))
    assert sorted(len(x["players"]) for x in cups) == [4, 16] and all(sum(not p["bot"] for p in x["players"]) <= 16 for x in cups)
    starts = [d["start_at"].replace(tzinfo=timezone.utc).timestamp() for d in db["match_duels"].find({"cup_id": {"$in": [x["cup_id"] for x in cups]}})]
    real_start = (await MC.tonight(time.time()))["start"]
    assert starts and all(0 <= s - real_start <= 30 for s in starts)  # round 1 within 30 s of 21:00
    assert db["match_cup_nights"].count_documents({"exam": "NEET"}) == 0
    rf_t = await rf_clock.tonight(time.time())
    assert rf_t["time_label"] == "8:00 pm"  # RF's night keeps its own 20:00
    assert snap(db) == before  # rf_cup_nights / rf_night_seats untouched


@pytest.mark.asyncio
async def test_league_ranking_freeze_claim_once_and_empty_state(env):
    c, db = env
    now = time.time()
    wk, last = week_of(now), week_of(now - 7 * 86400)
    for k, xp, w in (("A", 500, 2), ("B", 500, 3), ("C", 900, 1), ("D", 0, 0)):
        db["match_week_stats"].insert_one({"_id": f"{UID[k]}:{last}", "uid": UID[k], "week": last, "xp": xp, "wins": w})
    db["match_league_circle"].insert_one({"_id": f"{UID['A']}:{last}", "uids": sorted(UID[k] for k in "ABCD"), "uid": UID["A"], "week": last})
    v = (await c.get("/boards/league", headers=H["A"])).json()
    rows = v["last_week"]["rows"]
    assert [r["name"] for r in rows] == ["Tester C", "Tester B", "Tester A", "Tester D"] and [r["prize"] for r in rows] == [150, 100, 50, 0]  # XP, then wins
    assert v["prize"] == 50 and not v["claimed"]
    ok = await c.post("/boards/league/claim", headers=H["A"])
    assert ok.status_code == 200 and ok.json()["coins"] == 50
    again = await c.post("/boards/league/claim", headers=H["A"])
    assert again.status_code == 409 and again.json()["error"]["code"] == "already_claimed"
    assert db["rf_profiles"].find_one({"uid": UID["A"]})["coins"] == 50
    db["rf_friends"].insert_one({"uid": UID["A"], "fid": UID["E"]})  # a new friend mid-week: this week's circle is already frozen
    first = (await c.get("/boards/league", headers=H["A"])).json()["this_week"]
    assert len(first["rows"]) == 4  # frozen at the first read this week (before E): A + B, C, D
    frozen = db["match_league_circle"].find_one({"_id": f"{UID['A']}:{wk}"})["uids"]
    db["rf_friends"].delete_one({"uid": UID["A"], "fid": UID["E"]})
    assert (await c.get("/boards/league", headers=H["A"])).json()["this_week"]["rows"].__len__() == len(frozen)
    assert first["empty"] is True and first["active"] == 0  # nobody played this week yet
    db["rf_friends"].delete_many({"uid": UID["A"], "fid": UID["E"]})


@pytest.mark.asyncio
async def test_all_india_top_100_own_rank_and_qa_excluded(env):  # phase 140: rows of the 3.0.0 period ("@3" + period)
    c, db = env
    B._cache.clear()
    db["match_exam_xp"].insert_many([{"_id": f"g:pytest-ai{n}:JEE@3", "uid": f"g:pytest-ai{n}", "exam": "JEE", "xp": 1000 + n, "wins": 1, "test_player": False, "period": "3.0.0"} for n in range(105)])
    db["match_exam_xp"].insert_many([{"_id": f"g:qa-ai{n}:JEE@3", "uid": f"g:qa-ai{n}", "exam": "JEE", "xp": 10 ** 6, "wins": 1, "test_player": True, "period": "3.0.0"} for n in range(3)])
    db["match_exam_xp"].insert_one({"_id": f"{UID['E']}:JEE@3", "uid": UID["E"], "exam": "JEE", "xp": 50, "wins": 0, "test_player": False, "period": "3.0.0"})
    v = (await c.get("/boards/all-india", params={"exam": "JEE"}, headers=H["E"])).json()
    assert len(v["top"]) == 100 and v["top"][0]["xp"] == 1104 and all(r["xp"] < 10 ** 6 for r in v["top"])
    assert v["me"] == {"rank": 106, "xp": 50, "wins": 0}
    db["match_exam_xp"].update_one({"_id": f"{UID['E']}:JEE@3"}, {"$set": {"xp": 99999}})
    assert (await c.get("/boards/all-india", params={"exam": "JEE"}, headers=H["E"])).json()["top"][0]["xp"] == 1104  # cached 20 s


@pytest.mark.asyncio
async def test_tscheck_guests_are_test_players_on_match_boards_only(env):
    c, db = env
    from features.daily.daily import is_test
    db["rf_profiles"].insert_one({"uid": "g:pytest-named", "name": "TSCheck Bot 7"})
    assert await B.is_test_player("g:tscheck-p97x") and await B.is_test_player("g:pytest-named")
    assert not await B.is_test_player(UID["B"]) and not await is_test("g:tscheck-p97x")  # RF's own rule unchanged
    db["match_exam_xp"].insert_many([{"_id": f"{u}:JEE@3", "uid": u, "exam": "JEE", "xp": 10 ** 7, "wins": 0, "test_player": False, "period": "3.0.0"} for u in ("g:tscheck-p97x", "g:pytest-named")]
                                    + [{"_id": "g:pytest-real1:JEE@3", "uid": "g:pytest-real1", "exam": "JEE", "xp": 7, "wins": 0, "test_player": False, "period": "3.0.0"}])
    db["match_week_stats"].insert_one({"_id": "g:tscheck-p97x:w", "uid": "g:tscheck-p97x", "week": "w", "xp": 5, "test_player": False, "period": "3.0.0"})
    assert await B.backfill_test_players(_db()) == {"match_exam_xp": 2, "match_week_stats": 1}
    assert db["match_exam_xp"].count_documents({"uid": "g:pytest-real1", "test_player": False, "period": "3.0.0"}) == 1  # real rows untouched
    B._cache.clear()
    real = (await c.get("/boards/all-india", params={"exam": "JEE"}, headers=H["B"])).json()["top"]
    assert all(r["xp"] < 10 ** 7 for r in real)
    tst = (await c.get("/boards/all-india", params={"exam": "JEE"}, headers={"X-Guest-Id": "tscheck-p97x"})).json()
    assert tst["top"][0]["xp"] == 10 ** 7 and tst["me"]["rank"] in (1, 2)


@pytest.mark.asyncio
async def test_cup_night_content_rotates_subject_and_never_repeats_within_7_nights(env):
    c, db = env
    live = MongoClient(MONGO_URL)[DB_NAME]
    db[CHAPTERS].delete_many({"chapter_id": {"$ne": CH}})
    db[CHAPTERS].insert_many([r for r in live[CHAPTERS].find({"exam": "JEE", "chapter_id": {"$ne": CH}}, {"_id": 0})])
    days = [(datetime(2026, 12, 1) + timedelta(days=n)).strftime("%Y-%m-%d") for n in range(40)]
    nights = [await MC.night_content(d) for d in days]
    subj = [n["subject"] for n in nights]
    assert all(subj[i + 1] == {"Physics": "Chemistry", "Chemistry": "Mathematics", "Mathematics": "Physics"}[subj[i]] for i in range(39))
    full = {r["chapter_id"] for r in db[CHAPTERS].find({"set_count": {"$gt": 0}, "content_ceiling": {"$gte": 20}})}
    for i, n in enumerate(nights):
        assert len(n["chapter_ids"]) == 3 and len(set(n["chapter_ids"])) == 3 and set(n["chapter_ids"]) <= full and n["level"] == 20
        assert all(set(n["chapter_ids"]) != set(m["chapter_ids"]) for m in nights[i + 1:i + 7])  # never the same set within 7 nights
        assert n["label"] == f"Tonight: {n['subject']} · " + ", ".join(n["chapters"])
    assert await MC.night_content(days[5]) == nights[5]  # deterministic from the date
    v = (await c.get("/cups/night", params={"exam": "JEE"}, headers=H["A"])).json()
    assert v["content"]["label"].startswith("Tonight: ") and len(v["content"]["chapters"]) == 3


@pytest.mark.asyncio
async def test_open_cups_join_code_and_server_now(env):
    c, db = env
    o = (await c.post("/cups", json={"chapter_ids": [CH], "level": 9, "size": 8}, headers=H["A"])).json()
    p = (await c.post("/cups", json={"chapter_ids": [CH], "level": 9, "size": 4, "kind": "private"}, headers=H["B"])).json()
    assert abs(o["server_now"] - time.time()) < 5
    lst = (await c.get("/cups/open", headers=H["C"])).json()
    assert [x["cup_id"] for x in lst["cups"]] == [o["cup_id"]] and lst["cups"][0]["players"] == 1 and lst["server_now"]
    assert (await c.get("/cups/open", params={"size": 4}, headers=H["C"])).json()["cups"] == []
    j = await c.post("/cups/join-code", json={"code": p["code"]}, headers=H["C"])
    assert j.status_code == 200 and [x["name"] for x in j.json()["players"]] == ["Tester B", "Tester C"]
    assert (await c.post("/cups/join-code", json={"code": "ZZZZZZ"}, headers=H["D"])).status_code == 404
    n = (await c.get("/cups/night", params={"exam": "JEE"}, headers=H["A"])).json()
    assert abs(n["server_now"] - time.time()) < 5
