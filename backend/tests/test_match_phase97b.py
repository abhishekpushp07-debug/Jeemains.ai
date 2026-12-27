import os  # P116: per-worker DB names
"""Phase 97b (Match W8): rooms + Gang War, backend. Runs ONLY against <DB_NAME>_pytest_match97b (fixture-guarded like 96/97)."""
import asyncio
import json
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.duels import duels as rf_duels, social as rf_social
from features.match import api_v1, identity, portal, rewards as R, rounds
from features.match.duels import api as D, rooms as RM
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match97b"
CH = "jee-phy-11-laws-of-motion"
K = "ABCDEFG"
H = {k: {"X-Guest-Id": f"pytest-rm-{k}"} for k in K}
UID = {k: f"g:pytest-rm-{k}" for k in K}
_loops: dict = {}


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match97b") and PYDB != DB_NAME
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db["rf_awards"].create_index([("uid", 1), ("ref", 1)], unique=True, name="pay_once")
    db["rf_profiles"].insert_many([{"uid": UID[k], "pid": f"PYM{k}", "name": f"Tester {k}"} for k in K])
    db["rf_friends"].insert_many([{"uid": UID[a], "fid": UID[b]} for x in "BCDEF" for a, b in (("A", x), (x, "A"))])
    db["rf_blocks"].insert_one({"uid": UID["C"], "bid": UID["F"]})
    db["rf_gangs"].insert_many([{"id": "GPYT1", "kind": "gang", "name": "Py One", "closed": False, "wins": 2, "losses": 1, "ties": 0, "members": [{"uid": UID[k]} for k in "ABC"]},
                                {"id": "GPYT2", "kind": "gang", "name": "Py Two", "closed": False, "wins": 0, "losses": 0, "ties": 3, "members": [{"uid": UID[k]} for k in "DEFG"]}])
    yield db
    for c in ("rf_awards", "rf_profiles", "match_payouts"):
        assert live[c].count_documents({"uid": {"$in": list(UID.values())}}) == 0, f"LIVE DB touched: {c}"
    assert live["match_rooms"].count_documents({"seats.uid": {"$in": list(UID.values())}}) == 0
    MongoClient(MONGO_URL).drop_database(PYDB)


def _app(monkeypatch):
    for m in (api_v1, identity, portal, rounds, D, RM, rf_social, rf_duels):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    return app


@pytest_asyncio.fixture
async def env(pydb, monkeypatch):
    for c in ("rf_awards", "match_payouts", "match_reward_days", "match_rooms", "match_gang_record", "match_duel_inbox"):
        pydb[c].delete_many({})
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=_app(monkeypatch)), base_url="http://t/api/match/v1") as c:
        yield c, pydb


def F(score, cleared=True, stars=2, ms=40000):
    return {"score": score, "stars": stars if cleared else 0, "cleared": cleared, "elapsed_ms": ms, "lives_left": 3, "moves": 14}


def seat(k, finish=None, side=None, is_bot=False, forfeit=False):
    t = datetime.now(timezone.utc)
    return {"player_id": None if is_bot else identity.mp_of(UID[k]), "uid": None if is_bot else UID[k], "name": k, "bot": is_bot, "level": 5, "joined_at": t, "side": side,
            "progress": None, "progress_ts": 0.0, "checkpoint": None, "checkpoint_ts": 0.0, "finish": finish, "forfeit": forfeit, "timeline": [[1, 0, 0, 5, 0]] if is_bot else None}


def live_doc(rid, kind, seats, gangs=None):
    t = datetime.now(timezone.utc)
    return {"room_id": rid, "kind": kind, "status": "live", "scope_key": CH, "chapter_ids": [CH], "level": 5, "code": "PYCODE", "created_at": t, "invited": [],
            "start_at": t - timedelta(seconds=90), "ends_at": t + timedelta(seconds=60), "config": {"lives": 5, "time_limit_s": 34}, "seats": seats, "gangs": gangs}


@pytest.mark.asyncio
async def test_room_of_five_with_rivals_blocks_and_identical_config(env):
    c, db = env
    r = (await c.post("/rooms", json={"chapter_ids": [CH], "level": 9}, headers=H["A"])).json()
    rid = r["room_id"]
    for k in "BC":
        assert (await c.post(f"/rooms/{rid}/invite", json={"friend_pid": f"PYM{k}"}, headers=H["A"])).status_code == 201
    box = (await c.get("/duels/inbox", headers=H["B"])).json()
    code = next(x for x in box["invites"] if x.get("room_id") == rid)["code"]
    for k in "BC":
        assert (await c.post("/rooms/join", json={"code": code}, headers=H[k])).status_code == 200
    blocked = await c.post(f"/rooms/{rid}/invite", json={"friend_pid": "PYMF"}, headers=H["A"])  # F is A's friend, but seated C blocked F
    assert blocked.status_code == 409 and blocked.json()["error"]["message"] == "Can't invite this player"
    assert (await c.post(f"/rooms/{rid}/invite", json={"friend_pid": "PYMG"}, headers=H["A"])).json()["error"]["code"] == "cannot_invite"  # not a friend
    assert (await c.post("/rooms/join", json={"code": code}, headers=H["F"])).status_code == 404  # code join blocked: seated C blocked F
    iv = (await c.get(f"/rooms/{rid}", headers=H["A"])).json()["invites"]
    assert iv == [{"name": "Tester B", "status": "joined"}, {"name": "Tester C", "status": "joined"}] and "g:" not in json.dumps(iv)
    assert (await c.post(f"/rooms/{rid}/rivals", json={"seats": 3}, headers=H["A"])).status_code == 409
    assert (await c.post(f"/rooms/{rid}/start", headers=H["B"])).json()["error"]["code"] == "not_host"
    v = (await c.post(f"/rooms/{rid}/rivals", json={"seats": 2}, headers=H["A"])).json()
    assert len(v["seats"]) == 5 and [s["bot"] for s in v["seats"]] == [False, False, False, True, True]
    st = await c.post(f"/rooms/{rid}/start", headers=H["A"])
    assert st.status_code == 200 and st.json()["status"] == "live"
    views = [(await c.get(f"/rooms/{rid}", headers=H[k])).json() for k in "ABC"]
    assert len({x["config_hash"] for x in views}) == 1 and views[0]["config"] == views[2]["config"] and views[0]["config_hash"] == D.config_hash(views[0]["config"])
    d = db["match_rooms"].find_one({"room_id": rid})
    assert d["seats"][3]["timeline"] != d["seats"][4]["timeline"] or d["seats"][3]["finish"] != d["seats"][4]["finish"]  # distinct rivals
    assert 2 < (datetime.fromisoformat(views[0]["start_at"]) - datetime.fromisoformat(views[0]["server_now"])).total_seconds() <= 3.0


def test_places_rank_rule_and_ties():
    fin = [F(100), F(100), F(90), F(120, cleared=False), F(100, ms=30000)]
    assert RM.places(fin, [False] * 5) == [2, 2, 4, 5, 1]
    assert RM.places([F(50), F(50)], [False, True]) == [1, 2]
    s = [{"side": x} for x in "AAABBBB"]
    w = RM.sides([F(100), F(80), F(60, cleared=False), F(90), F(90, cleared=False), F(70, cleared=False), F(70, cleared=False)], s)
    assert w["sides"]["A"]["mean"] == w["sides"]["B"]["mean"] == 80 and w["winner_side"] == "A" and w["reason"] == "members cleared"
    t = RM.sides([F(80), F(80, cleared=False), F(90), F(70, cleared=False)], [{"side": x} for x in "AABB"])
    assert t["winner_side"] is None and t["reason"] == "tie"


@pytest.mark.asyncio
async def test_room_pays_once_under_20x_concurrent_settle_and_needs_two_humans(env):
    c, db = env
    db["match_rooms"].insert_one(live_doc("mr_conc", "room", [seat("A", F(100)), seat("B", F(100)), seat("C", F(80)), seat("D", forfeit=True), seat("x", F(1), is_bot=True)]))
    rs = await asyncio.gather(*[c.get("/rooms/mr_conc", headers=H["ABC"[n % 3]]) for n in range(20)])
    assert all(r.status_code == 200 for r in rs)
    assert db["rf_awards"].count_documents({"ref": "match:room:mr_conc"}) == 4  # one per human seat, never more
    P = R.PAY["room"]
    got = {p["uid"]: p for p in db["match_payouts"].find({"ref": "match:room:mr_conc"})}
    assert got[UID["A"]]["xp"] == got[UID["B"]]["xp"] == P["played"] + P["first"] and got[UID["A"]]["coins"] == P["first_coins"]  # tied 1st
    assert got[UID["C"]]["xp"] == P["played"] and got[UID["D"]]["zero_reason"] == "forfeit"  # no 2nd place: A and B share 1st
    assert (await c.get("/rooms/mr_conc", headers=H["C"])).json()["result"]["places"] == [1, 1, 3, 5, 4]
    db["match_rooms"].insert_one(live_doc("mr_lone", "room", [seat("A", F(100)), seat("B", forfeit=True), seat("y", F(1), is_bot=True)]))
    v = (await c.get("/rooms/mr_lone", headers=H["A"])).json()
    assert v["result"]["reward"]["zero_reason"] == "too few players" and v["result"]["reward"]["xp"] == 0


@pytest.mark.asyncio
async def test_gang_war_three_v_four_mean_tie_rule_and_rf_gang_record_unchanged(env):
    c, db = env
    rf_before = json.dumps(list(db["rf_gangs"].find({}, {"_id": 0})), sort_keys=True, default=str)
    w = (await c.post("/gangwars", json={"chapter_ids": [CH], "level": 9, "gang_id": "GPYT2", "my_gang_id": "GPYT1"}, headers=H["A"])).json()
    wid = w["room_id"]
    for k in "BCDEFG":
        assert (await c.post(f"/gangwars/{wid}/join", headers=H[k])).status_code == 200
    v = (await c.post(f"/gangwars/{wid}/start", headers=H["A"])).json()
    assert [s["side"] for s in v["seats"]] == list("AAABBBB")
    scores = {"A": F(100), "B": F(80), "C": F(60, cleared=False), "D": F(90), "E": F(90, cleared=False), "F": F(70, cleared=False)}  # G never finishes: checkpoint 70
    for i, k in enumerate("ABCDEF"):
        db["match_rooms"].update_one({"room_id": wid}, {"$set": {f"seats.{i}.finish": scores[k]}})
    db["match_rooms"].update_one({"room_id": wid}, {"$set": {"seats.6.checkpoint": F(70, cleared=False), "ends_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
    res = (await c.get(f"/gangwars/{wid}", headers=H["G"])).json()["result"]
    assert res["sides"]["A"]["mean"] == res["sides"]["B"]["mean"] == 80 and res["winner_side"] == "A" and res["reason"] == "members cleared"
    assert res["seats"][6]["from"] == "checkpoint"
    assert (await c.get("/gangwars/record/GPYT1")).json() == {"gang_id": "GPYT1", "w": 1, "l": 0, "t": 0}
    assert (await c.get("/gangwars/record/GPYT2")).json() == {"gang_id": "GPYT2", "w": 0, "l": 1, "t": 0}
    P = R.PAY["gangwar"]
    pay = {p["uid"]: p for p in db["match_payouts"].find({"ref": f"match:gangwar:{wid}"})}
    assert len(pay) == 7 and pay[UID["A"]]["xp"] == P["played"] + P["win"] and pay[UID["D"]]["xp"] == P["played"] and pay[UID["G"]]["xp"] == P["played"]
    db["match_rooms"].insert_one(live_doc("mg_tie", "gangwar", [seat("A", F(80), "A"), seat("B", F(80, cleared=False), "A"), seat("D", F(90), "B"), seat("E", F(70, cleared=False), "B")],
                                          {"A": {"id": "GPYT1", "name": "Py One"}, "B": {"id": "GPYT2", "name": "Py Two"}}))
    assert (await c.get("/gangwars/mg_tie", headers=H["A"])).json()["result"]["winner_side"] is None
    assert (await c.get("/gangwars/record/GPYT1")).json()["t"] == 1
    assert json.dumps(list(db["rf_gangs"].find({}, {"_id": 0})), sort_keys=True, default=str) == rf_before  # the RF gang record is byte-identical


def test_ws_fan_out_to_five_seats(pydb, monkeypatch):
    from fastapi.testclient import TestClient
    for c_ in ("match_rooms", "match_duel_inbox"):
        pydb[c_].delete_many({})
    with TestClient(_app(monkeypatch)) as tc:
        u = "/api/match/v1/rooms"
        rid = tc.post(u, json={"chapter_ids": [CH], "level": 9}, headers=H["A"]).json()["room_id"]
        for k in "BCDE":
            assert tc.post(f"{u}/{rid}/invite", json={"friend_pid": f"PYM{k}"}, headers=H["A"]).status_code == 201
        code = pydb["match_rooms"].find_one({"room_id": rid})["code"]
        for k in "BCDE":
            assert tc.post(f"{u}/join", json={"code": code}, headers=H[k]).status_code == 200
        assert tc.post(f"{u}/{rid}/start", headers=H["A"]).status_code == 200
        socks = [tc.websocket_connect(f"{u}/{rid}/ws") for _ in "ABCDE"]
        ss = [s.__enter__() for s in socks]
        try:
            for s, k in zip(ss, "ABCDE"):
                s.send_text(json.dumps({"guest": f"pytest-rm-{k}"}))
                assert s.receive_json()["t"] == "view"
            snap = {"score": 42, "tiles_left": 9, "lives": 5, "moves": 3, "elapsed_ms": 4000}
            assert tc.post(f"{u}/{rid}/progress", json=snap, headers=H["C"]).status_code == 200
            for n, s in enumerate(ss):  # every seat, the sender included, gets the masked view with C's strip
                m = s.receive_json()
                assert m["t"] == "view" and m["room"]["seats"][2]["progress"]["score"] == 42 and m["room"]["you_seat"] == n
            assert tc.post(f"{u}/{rid}/progress", json=snap, headers=H["C"]).status_code == 429
        finally:
            for s in socks:
                s.__exit__(None, None, None)


@pytest.mark.asyncio
async def test_room_code_join_by_a_non_invitee_invites_list_and_decline(env):
    c, db = env
    r = (await c.post("/rooms", json={"chapter_ids": [CH], "level": 9}, headers=H["A"])).json()
    rid = r["room_id"]
    for k in "BD":
        await c.post(f"/rooms/{rid}/invite", json={"friend_pid": f"PYM{k}"}, headers=H["A"])
    assert (await c.post(f"/rooms/{rid}/decline", headers=H["B"])).status_code == 200
    v = (await c.post("/rooms/join", json={"code": r["code"]}, headers=H["G"])).json()  # G: not invited, not a friend, holds the code
    assert [s["name"] for s in v["seats"]] == ["Tester A", "Tester G"]
    assert v["invites"] == [{"name": "Tester B", "status": "declined"}, {"name": "Tester D", "status": "pending"}] and "uid" not in json.dumps(v["invites"])
    db["rf_blocks"].insert_one({"uid": UID["E"], "bid": UID["G"]})  # E blocked a seated player (G): E's code join fails
    assert (await c.post("/rooms/join", json={"code": r["code"]}, headers=H["E"])).status_code == 404
    db["rf_blocks"].delete_one({"uid": UID["E"], "bid": UID["G"]})


@pytest.mark.asyncio
async def test_gangwar_my_gangs_validation_inbox_and_open_wars(env):
    c, db = env
    assert (await c.get("/gangwars/my-gangs", headers=H["A"])).json() == {"gangs": [{"id": "GPYT1", "name": "Py One", "members": 3}]}
    bad = await c.post("/gangwars", json={"chapter_ids": [CH], "level": 9, "gang_id": "GPYT2", "my_gang_id": "GPYT2"}, headers=H["A"])
    assert bad.status_code == 403 and bad.json()["error"]["code"] == "not_in_gang"
    db["rf_blocks"].insert_one({"uid": UID["E"], "bid": UID["A"]})
    w = (await c.post("/gangwars", json={"chapter_ids": [CH], "level": 9, "gang_id": "GPYT2", "my_gang_id": "GPYT1"}, headers=H["A"])).json()
    got = {x["player_id"] for x in db["match_duel_inbox"].find({"kind": "gangwar", "room_id": w["room_id"]})}
    assert got == {identity.mp_of(UID[k]) for k in "BCDFG"}  # both gangs, not the creator, not E (blocked pair)
    box = (await c.get("/duels/inbox", headers=H["D"])).json()["invites"]
    assert any(x.get("room_id") == w["room_id"] and x.get("kind") == "gangwar" for x in box)
    o = (await c.get("/gangwars/open", params={"gang_id": "GPYT2"}, headers=H["D"])).json()
    assert [x["room_id"] for x in o["wars"]] == [w["room_id"]] and o["wars"][0]["status"] == "open" and o["wars"][0]["your_side"] == "B" and o["server_now"]
    assert (await c.get("/gangwars/open", params={"gang_id": "GPYT2"}, headers=H["A"])).json()["error"]["code"] == "not_in_gang"
    db["rf_blocks"].delete_one({"uid": UID["E"], "bid": UID["A"]})
