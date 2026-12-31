import os  # P116: per-worker DB names
"""Phase 96a (Match W7): live duels, backend. Runs ONLY against <DB_NAME>_pytest_match96: every module's get_db is pointed there, and a guard
fails the run if any pytest player ever lands in the live DB's duel/session collections."""
import json
import asyncio
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.duels import duels as rf_duels, social as rf_social
from features.match import api_v1, identity, portal, rounds
from features.match.duels import api as D, bot
from features.match.router import router as match_router
from features.match.store import CHAPTERS, PACKS

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_match96"
MIN_MS = 80
CH = "jee-phy-11-laws-of-motion"
H = {k: {"X-Guest-Id": f"pytest-duel-{k}"} for k in "ABCDEF"}
UID = {k: f"g:pytest-duel-{k}" for k in "ABCDEF"}
_loops: dict = {}


def _db():
    loop = asyncio.get_event_loop()
    if id(loop) not in _loops:
        _loops[id(loop)] = AsyncIOMotorClient(MONGO_URL)[PYDB]
    return _loops[id(loop)]


@pytest.fixture(scope="module")
def pydb():
    assert PYDB.endswith("_pytest_match96") and PYDB != DB_NAME
    live, db = MongoClient(MONGO_URL)[DB_NAME], MongoClient(MONGO_URL)[PYDB]
    for c in db.list_collection_names():
        db[c].drop()
    row = live[CHAPTERS].find_one({"chapter_id": CH}, {"_id": 0})
    db[CHAPTERS].insert_one(row)
    db[PACKS].insert_one(live[PACKS].find_one({"content_hash": row["content_hash"]}, {"_id": 0}))
    db["rf_profiles"].insert_many([{"uid": UID[k], "pid": f"PYT{k}", "name": f"Tester {k}"} for k in "ABCDEF"])
    db["rf_friends"].insert_many([{"uid": UID[a], "fid": UID[b]} for a, b in ("AB", "BA", "AF", "FA", "AE", "EA")])
    db["rf_blocks"].insert_one({"uid": UID["A"], "bid": UID["E"]})
    yield db
    pids = [identity.mp_of(u) for u in UID.values()]
    for c in ("match_duels", "match_duel_inbox", "match_sessions"):
        assert live[c].count_documents({"$or": [{"seats.player_id": {"$in": pids}}, {"player_id": {"$in": pids}}]}) == 0, f"LIVE DB touched: {c}"
    MongoClient(MONGO_URL).drop_database(PYDB)


@pytest_asyncio.fixture
async def api(pydb, monkeypatch):
    for m in (api_v1, identity, portal, rounds, D, rf_social, rf_duels):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    monkeypatch.setattr(D, "_swept", [0.0])
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t/api/match/v1/duels") as c:
        yield c, pydb, app


def _backdate(db, did, start_s=300, ends_in_s=120):
    t = datetime.now(timezone.utc)
    db["match_duels"].update_one({"duel_id": did}, {"$set": {"start_at": t - timedelta(seconds=start_s), "ends_at": t + timedelta(seconds=ends_in_s)}})


def _log(view, db, seed, mistake=0.0):
    cfg = view["config"]
    sets = db[PACKS].find_one({"content_hash": cfg["content_hash"]}, {"_id": 0})["sets"]
    return bot.play(cfg, sets, seed, mistake, 900)["log"]


async def _pair(c, db, a="A", b="B", level=20):
    r = await c.post("/invite", json={"chapter_ids": [CH], "level": level}, headers=H[a])
    j = await c.post("/join", json={"code": r.json()["code"]}, headers=H[b])
    assert j.status_code == 200, j.text
    return j.json()["duel_id"]


@pytest.mark.asyncio
async def test_gate_and_auth(api, monkeypatch):
    c, db, _ = api
    assert (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 5})).status_code == 401
    monkeypatch.delenv("DEV_ROUTES")
    r = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 5}, headers=H["A"])
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_available"  # portal flag off, no DEV_ROUTES


@pytest.mark.asyncio
async def test_quick_match_pairs_within_10_levels_and_bot_joins_after_20s(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    a = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20}, headers=H["A"])
    assert a.status_code == 201 and a.json()["status"] == "waiting"
    cfar = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 31}, headers=H["C"])  # 11 away: no pair
    assert cfar.status_code == 201 and cfar.json()["duel_id"] != a.json()["duel_id"]
    b = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 30}, headers=H["B"])  # 10 away: pairs with A (oldest first)
    assert b.status_code == 200 and b.json()["duel_id"] == a.json()["duel_id"] and b.json()["status"] == "live" and b.json()["start_at"]
    did = cfar.json()["duel_id"]
    assert (await c.get(f"/{did}", headers=H["C"])).json()["status"] == "waiting"
    db["match_duels"].update_one({"duel_id": did}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=21)}})
    v = (await c.get(f"/{did}", headers=H["C"])).json()
    assert v["status"] == "live" and v["seats"][1]["bot"] and v["seats"][1]["label"] == "practice rival"
    assert "timeline" not in str(v) and "board" not in str(v["seats"][1])  # masked
    # the rival's log is the same round, verified by the v2 replay
    d = db["match_duels"].find_one({"duel_id": did})
    sets = db[PACKS].find_one({"content_hash": d["config"]["content_hash"]})["sets"]
    assert bot.bot_round(d["config"], sets, did)["result"] == d["seats"][1]["finish"]


@pytest.mark.asyncio
async def test_blocked_never_paired_and_invites_fail_politely(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    a = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 50}, headers=H["A"])
    e = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 50}, headers=H["E"])  # E is blocked by A
    assert e.status_code == 201 and e.json()["duel_id"] != a.json()["duel_id"]
    r = await c.post("/invite", json={"chapter_ids": [CH], "level": 5, "friend_pid": "PYTE"}, headers=H["A"])
    assert r.status_code == 409 and r.json()["error"]["message"] == "You can't invite this player right now."
    assert (await c.post("/invite", json={"chapter_ids": [CH], "level": 5, "friend_pid": "PYTC"}, headers=H["A"])).status_code == 409  # not a friend
    code = (await c.post("/invite", json={"chapter_ids": [CH], "level": 5}, headers=H["A"])).json()["code"]
    assert (await c.post("/join", json={"code": code}, headers=H["E"])).json()["error"]["code"] == "bad_code"


@pytest.mark.asyncio
async def test_invite_inbox_join_lower_level_and_same_config_over_50_duels(api):
    c, db, _ = api
    r = await c.post("/invite", json={"chapter_ids": [CH], "level": 40, "friend_pid": "PYTB"}, headers=H["A"])
    assert r.status_code == 201 and len(r.json()["code"]) == 6
    inbox = (await c.get("/inbox", headers=H["B"])).json()["invites"]
    assert inbox[0]["code"] == r.json()["code"] and inbox[0]["from_name"] == "Tester A"
    db["match_sessions"].insert_one({"player_id": identity.mp_of(UID["B"]), "chapter_key": CH, "status": "finished", "config": {"rules_version": "2.0.0", "level": 12},
                                     "verified": {"cleared": False}, "finished_at": datetime.now(timezone.utc)})
    j = (await c.post("/join", json={"code": r.json()["code"]}, headers=H["B"])).json()
    assert j["level"] == 12 and j["config"]["time_limit_s"] == 300  # the lower remembered level (phase 140: 3.0.0 = 300 s flat)
    assert (await c.get("/inbox", headers=H["B"])).json()["invites"] == []
    db["match_sessions"].delete_many({})
    hashes = set()
    for k in range(50):
        did = await _pair(c, db, level=1 + k * 2)
        va, vb = (await c.get(f"/{did}", headers=H["A"])).json(), (await c.get(f"/{did}", headers=H["B"])).json()
        assert va["config"] == vb["config"] and va["config_hash"] == vb["config_hash"] == D.config_hash(va["config"])
        hashes.add(va["config_hash"])
    assert len(hashes) == 50


@pytest.mark.asyncio
async def test_finish_winner_checkpoint_fallback_and_integrity(api):
    c, db, _ = api
    did = await _pair(c, db, level=15)
    _backdate(db, did)
    va = (await c.get(f"/{did}", headers=H["A"])).json()
    good = _log(va, db, "A1")
    assert (await c.post(f"/{did}/finish", json={"log": good}, headers=H["C"])).json()["error"]["code"] == "not_your_duel"
    assert (await c.post(f"/{did}/finish", json={"log": dict(good, config=dict(good["config"], level=99))}, headers=H["A"])).json()["error"]["code"] == "config_mismatch"
    fast = dict(good, ms=[80] * len(good["ms"]), tail_ms=10 ** 6)
    assert (await c.post(f"/{did}/finish", json={"log": fast}, headers=H["A"])).json()["error"]["code"] == "bad_timer"  # longer than the wall clock
    p = await c.post(f"/{did}/progress", json={"score": 99999, "tiles_left": 0, "lives": 5, "moves": 1, "elapsed_ms": 1}, headers=H["B"])
    assert p.json() == {"ok": True}  # display only
    assert (await c.post(f"/{did}/progress", json={"score": 1, "tiles_left": 0, "lives": 5, "moves": 1, "elapsed_ms": 1}, headers=H["B"])).status_code == 429
    bl = _log(va, db, "B1", 0.5)
    pre = dict(bl, moves=bl["moves"][:6], ms=bl["ms"][:6], timeouts=[t for t in bl["timeouts"] if t < 6])
    ck = await c.post(f"/{did}/checkpoint", json={"log": pre}, headers=H["B"])
    # P116 triage (flaky): a 50%-mistake bot on a randomly dealt board can lose its last life before move 6
    assert ck.status_code == 200 and ck.json()["checkpoint"]["entries"] == len(pre["moves"]) >= 1
    f = await c.post(f"/{did}/finish", json={"log": good}, headers=H["A"])
    assert f.status_code == 200 and f.json()["status"] == "live"  # B has not finished yet
    db["match_duels"].update_one({"duel_id": did}, {"$set": {"ends_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
    v = (await c.get(f"/{did}", headers=H["B"])).json()
    assert v["status"] == "settled" and v["result"]["seats"][1]["from"] == "checkpoint" and v["result"]["seats"][0]["from"] == "finish"
    assert v["result"]["winner_seat"] == (0 if bot.beats(f.json()["seats"][0]["finish"], ck.json()["checkpoint"]) else 1)
    assert (await c.post(f"/{did}/finish", json={"log": bl}, headers=H["B"])).json()["error"]["code"] == "too_late"
    assert "moves" not in str(v["seats"][0].get("progress")) or v["seats"][0]["you"] is False


@pytest.mark.asyncio
async def test_winner_rule_order_and_ties():
    base = {"score": 100, "stars": 2, "cleared": True, "elapsed_ms": 40000}
    assert bot.beats(base, dict(base, cleared=False, score=999)) is True       # cleared first
    assert bot.beats(base, dict(base, score=101)) is False                     # then score
    assert bot.beats(base, dict(base, stars=1)) is True                        # then stars
    assert bot.beats(base, dict(base, elapsed_ms=39000)) is False              # then lower elapsed
    assert bot.beats(base, dict(base)) is None                                 # tie


@pytest.mark.asyncio
async def test_forfeit_tie_settle_rematch_fresh_deck_and_h2h(api):
    c, db, _ = api
    did = await _pair(c, db, level=25)
    v = (await c.post(f"/{did}/forfeit", headers=H["B"])).json()
    assert v["status"] == "settled" and v["result"]["winner_seat"] == 0 and v["result"]["reason"] == "forfeit"
    did2 = await _pair(c, db, level=25)
    db["match_duels"].update_one({"duel_id": did2}, {"$set": {"ends_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
    t = (await c.get(f"/{did2}", headers=H["A"])).json()
    assert t["result"]["winner_seat"] is None and t["result"]["reason"] == "tie"  # nobody played: 0 v 0
    r = await c.post(f"/{did}/rematch", headers=H["A"])
    assert r.status_code == 201 and r.json()["kind"] == "rematch"
    assert (await c.get("/inbox", headers=H["B"])).json()["invites"][0]["rematch_of"] == did
    j = (await c.post("/join", json={"code": r.json()["code"]}, headers=H["B"])).json()
    old = db["match_duels"].find_one({"duel_id": did})["config"]
    assert j["config"]["seed"] != old["seed"] and j["duel_id"] != did
    assert (await c.post(f"/{did}/rematch", headers=H["A"])).json()["duel_id"] == j["duel_id"]  # idempotent
    h = (await c.get("/h2h", params={"pid": "PYTB"}, headers=H["A"])).json()
    assert h["wins"] >= 1 and h["ties"] >= 1


@pytest.mark.asyncio
async def test_per_duel_h2h_for_quick_code_and_invited_paths_and_rival_record(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    db["match_duel_inbox"].delete_many({})
    q = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20}, headers=H["A"])).json()["duel_id"]
    assert (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 22}, headers=H["B"])).json()["duel_id"] == q  # Quick Match pair
    assert (await c.get(f"/{q}/h2h", headers=H["A"])).json()["played"] == 0
    await c.post(f"/{q}/forfeit", headers=H["B"])
    ha = (await c.get(f"/{q}/h2h", headers=H["A"])).json()
    assert ha["wins"] == 1 and ha["vs_practice_rival"] is False and ha["opponent"] == {"name": "Tester B", "bot": False, "label": None}
    assert (await c.get(f"/{q}/h2h", headers=H["B"])).json()["losses"] == 1
    assert (await c.get(f"/{q}/h2h", headers=H["C"])).json()["error"]["code"] == "not_your_duel"
    code = (await c.post("/invite", json={"chapter_ids": [CH], "level": 20}, headers=H["A"])).json()["code"]  # code join
    cj = (await c.post("/join", json={"code": code}, headers=H["F"])).json()["duel_id"]
    await c.post(f"/{cj}/forfeit", headers=H["F"])
    assert (await c.get(f"/{cj}/h2h", headers=H["F"])).json() | {"opponent": None} == {"opponent": None, "vs_practice_rival": False, "wins": 0, "losses": 1, "ties": 0, "played": 1}
    assert (await c.get(f"/{cj}/h2h", headers=H["A"])).json()["wins"] == 1  # A v F only, not A v B
    inv = await c.post("/invite", json={"chapter_ids": [CH], "level": 20, "friend_pid": "PYTB"}, headers=H["A"])  # the invited side
    assert (await c.get(f"/{inv.json()['duel_id']}/h2h", headers=H["A"])).json()["error"]["code"] == "no_opponent"
    box = (await c.get("/inbox", headers=H["B"])).json()
    iv = (await c.post("/join", json={"code": box["invites"][0]["code"]}, headers=H["B"])).json()
    hb = (await c.get(f"/{iv['duel_id']}/h2h", headers=H["B"])).json()
    assert hb["losses"] == 1 and hb["opponent"]["name"] == "Tester A"
    for blob in (box, iv, hb, ha):  # no raw social uids anywhere
        assert "g:pytest" not in json.dumps(blob) and "uid" not in json.dumps(blob)
    r = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20, "rival": True}, headers=H["A"])).json()
    await c.post(f"/{r['duel_id']}/forfeit", headers=H["A"])
    hr = (await c.get(f"/{r['duel_id']}/h2h", headers=H["A"])).json()
    assert hr["vs_practice_rival"] is True and hr["opponent"]["label"] == "practice rival" and hr["losses"] == 1 and hr["played"] == 1
    assert (await c.get("/h2h", params={"pid": "PYTB"}, headers=H["A"])).json()["wins"] == 1  # the pid route still works, rival not counted


@pytest.mark.asyncio
async def test_rival_true_never_pairs_a_waiting_human(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    b = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20}, headers=H["B"])).json()
    r = await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20, "rival": True}, headers=H["A"])
    assert r.status_code == 201 and r.json()["duel_id"] != b["duel_id"] and r.json()["kind"] == "rival"
    assert r.json()["status"] == "live" and r.json()["seats"][1]["bot"] and r.json()["seats"][1]["label"] == "practice rival"
    assert (await c.get(f"/{b['duel_id']}", headers=H["B"])).json()["status"] == "waiting"  # the human is still waiting
    cq = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 20}, headers=H["C"])).json()
    assert cq["duel_id"] == b["duel_id"]  # a plain quick match pairs with the human, never with the rival duel
    d = db["match_duels"].find_one({"duel_id": r.json()["duel_id"]})
    sets = db[PACKS].find_one({"content_hash": d["config"]["content_hash"]})["sets"]
    assert bot.bot_round(d["config"], sets, d["duel_id"])["result"] == d["seats"][1]["finish"]  # same deterministic bot
    lone = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 90}, headers=H["D"])).json()
    assert lone["status"] == "waiting"  # without the flag: unchanged (waits for the 20 s rival)


@pytest.mark.asyncio
async def test_start_at_countdown_lead_and_wall_integrity(api):
    c, db, _ = api
    assert D.COUNTDOWN_LEAD_S == 3
    did = await _pair(c, db, level=10)
    v = (await c.get(f"/{did}", headers=H["A"])).json()
    st, nw, en = (datetime.fromisoformat(v[k]) for k in ("start_at", "server_now", "ends_at"))
    assert 2.0 < (st - nw).total_seconds() <= 3.0
    assert (en - st).total_seconds() == v["config"]["time_limit_s"] + v["config"]["lives"] * 15 + 10
    lg = _log(v, db, "A2")
    one = dict(lg, moves=lg["moves"][:1], ms=[MIN_MS], timeouts=[])
    assert (await c.post(f"/{did}/checkpoint", json={"log": one}, headers=H["A"])).json()["error"]["code"] == "bad_timer"  # before start_at
    assert (await c.post(f"/{did}/finish", json={"log": dict(one, tail_ms=0)}, headers=H["B"])).json()["error"]["code"] == "bad_timer"
    db["match_duels"].update_one({"duel_id": did}, {"$set": {"start_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
    ok = dict(lg, moves=lg["moves"][:2], ms=[900, 900], timeouts=[])  # 1.8 s <= 1 s since start + 2 s slack
    assert (await c.post(f"/{did}/checkpoint", json={"log": ok}, headers=H["A"])).status_code == 200
    bad = dict(lg, moves=lg["moves"][:4], ms=[900] * 4, timeouts=[])  # 3.6 s > 1 s + 2 s
    assert (await c.post(f"/{did}/checkpoint", json={"log": bad}, headers=H["B"])).json()["error"]["code"] == "bad_timer"
    r = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 10, "rival": True}, headers=H["C"])).json()
    assert r["seats"][1]["progress"] == {"score": 0, "tiles_left": None, "lives": r["config"]["lives"], "moves": 0, "elapsed_ms": 0}  # bot clock starts at start_at
    assert 2.0 < (datetime.fromisoformat(r["start_at"]) - datetime.fromisoformat(r["server_now"])).total_seconds() <= 3.0
    db["match_duels"].update_one({"duel_id": r["duel_id"]}, {"$set": {"start_at": datetime.now(timezone.utc) - timedelta(seconds=10)}})
    p = (await c.get(f"/{r['duel_id']}", headers=H["C"])).json()["seats"][1]["progress"]
    assert 0 < p["elapsed_ms"] <= 10000 and p["moves"] >= 1



@pytest.mark.asyncio
async def test_live_list_spectate_rule_and_cap(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    did = await _pair(c, db, level=10)
    lv = (await c.get("/live", headers=H["F"])).json()["duels"]  # F is A's friend
    assert [x["duel_id"] for x in lv] == [did]
    assert (await c.get("/live", headers=H["C"])).json()["duels"] == []
    assert (await c.get(f"/{did}/watch", headers=H["C"])).status_code == 404  # not a friend
    assert (await c.get(f"/{did}/watch", headers=H["E"])).status_code == 404  # blocked by A... and not B's friend
    w = await c.get(f"/{did}/watch", headers=H["F"])
    assert w.status_code == 200 and w.json()["you_seat"] is None and "config" not in w.json()
    import time
    D._watch[did] = {**{f"x{k}": time.time() for k in range(99)}, UID["F"]: time.time()}
    assert (await c.get(f"/{did}/watch", headers=H["F"])).status_code == 200  # at the cap, an existing watcher keeps watching
    D._watch[did] = {f"x{k}": time.time() for k in range(100)}
    assert (await c.get(f"/{did}/watch", headers=H["F"])).json()["error"]["code"] == "watch_full"
    D._watch.pop(did, None)


def test_websocket_auth_and_view(pydb, monkeypatch):
    from fastapi.testclient import TestClient
    for m in (api_v1, identity, portal, rounds, D, rf_social, rf_duels):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    with TestClient(app) as tc:
        code = tc.post("/api/match/v1/duels/invite", json={"chapter_ids": [CH], "level": 9}, headers=H["A"]).json()["code"]
        did = tc.post("/api/match/v1/duels/join", json={"code": code}, headers=H["B"]).json()["duel_id"]
        with tc.websocket_connect(f"/api/match/v1/duels/{did}/ws") as s:
            s.send_text("{}")
            with pytest.raises(Exception):
                s.receive_json()
        with tc.websocket_connect(f"/api/match/v1/duels/{did}/ws") as s:
            s.send_text('{"guest": "pytest-duel-C"}')  # not a player, not watching
            with pytest.raises(Exception):
                s.receive_json()
        with tc.websocket_connect(f"/api/match/v1/duels/{did}/ws") as s:
            s.send_text('{"guest": "pytest-duel-A"}')
            m = s.receive_json()
            assert m["t"] == "view" and m["duel"]["you_seat"] == 0 and m["duel"]["status"] == "live"
            s.send_text("p")
            assert s.receive_text() == "p"



def test_progress_2_per_s_pushes_at_once_to_other_seat_and_watcher(pydb, monkeypatch):
    import time as _t
    from fastapi.testclient import TestClient
    for m in (api_v1, identity, portal, rounds, D, rf_social, rf_duels):
        monkeypatch.setattr(m, "get_db", _db)
    monkeypatch.setenv("DEV_ROUTES", "1")
    app = FastAPI()
    app.include_router(match_router, prefix="/api")
    D.push_lat_ms.clear()
    with TestClient(app) as tc:
        u = "/api/match/v1/duels"
        code = tc.post(f"{u}/invite", json={"chapter_ids": [CH], "level": 9}, headers=H["A"]).json()["code"]
        did = tc.post(f"{u}/join", json={"code": code}, headers=H["B"]).json()["duel_id"]
        with tc.websocket_connect(f"{u}/{did}/ws") as sb, tc.websocket_connect(f"{u}/{did}/ws") as sf:
            sb.send_text('{"guest": "pytest-duel-B"}')
            sf.send_text('{"guest": "pytest-duel-F", "watch": true}')  # F is A's friend: may watch
            sb.receive_json(), sf.receive_json()
            snap = {"score": 40, "tiles_left": 9, "lives": 5, "moves": 3, "elapsed_ms": 4000}
            for n in range(3):
                r = tc.post(f"{u}/{did}/progress", json=dict(snap, score=40 + n), headers=H["A"])
                assert r.status_code == 200, r.text
                for s in (sb, sf):  # pushed on each accepted snapshot, to the other seat and the watcher
                    m = s.receive_json()
                    assert m["t"] == "view" and m["duel"]["seats"][0]["progress"]["score"] == 40 + n
                    assert "config" not in m["duel"] or m["duel"]["you_seat"] is not None
                assert tc.post(f"{u}/{did}/progress", json=snap, headers=H["A"]).status_code == 429  # a 3rd inside the same 1/2 s
                _t.sleep(0.52)
            assert tc.post(f"{u}/{did}/progress", json=snap, headers=H["B"]).status_code == 200  # per seat
    lat = sorted(D.push_lat_ms)
    print(f"PUSH-LAT n={len(lat)} p50={lat[len(lat)//2]:.1f}ms p95={lat[int(len(lat)*0.95)-1]:.1f}ms max={lat[-1]:.1f}ms")
    assert len(lat) >= 6 and lat[int(len(lat) * 0.95) - 1] < 200  # server-side receipt -> WS send


@pytest.mark.asyncio
async def test_quick_match_pairs_on_the_clamped_level(api):
    c, db, _ = api
    db["match_duels"].delete_many({})
    db[CHAPTERS].update_one({"chapter_id": CH}, {"$set": {"_ceil_backup": db[CHAPTERS].find_one({"chapter_id": CH})["content_ceiling"], "content_ceiling": 70}})
    try:
        a = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 85}, headers=H["A"])).json()
        assert a["status"] == "waiting" and a["level"] == 70 and db["match_duels"].find_one({"duel_id": a["duel_id"]})["level"] == 70
        b = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 90}, headers=H["B"])).json()  # both clamp to 70: pair
        assert b["duel_id"] == a["duel_id"] and b["status"] == "live" and b["config"]["level"] == 70
        far = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 59}, headers=H["C"])).json()  # 59 v a waiting 70: 11 apart
        near = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 99}, headers=H["D"])).json()  # 99 -> 70
        assert far["status"] == "waiting" and near["duel_id"] != far["duel_id"] and near["level"] == 70
        assert (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 61}, headers=H["F"])).json()["duel_id"] in (far["duel_id"], near["duel_id"])
    finally:
        row = db[CHAPTERS].find_one({"chapter_id": CH})
        db[CHAPTERS].update_one({"chapter_id": CH}, {"$set": {"content_ceiling": row["_ceil_backup"]}, "$unset": {"_ceil_backup": ""}})


@pytest.mark.asyncio
async def test_bot_progress_runs_to_its_finish_then_shows_finished_and_settles_on_the_human(api):
    """iteration_123 question: the bot's progress stops exactly at its own finish (cleared / out of lives / time), never before;
    from then on the masked view says finished:true (the UI shows "Rival finished") while the human plays on; settlement waits for the human or ends_at."""
    c, db, _ = api
    db["match_duels"].delete_many({})
    r = (await c.post("/quick-match", json={"chapter_ids": [CH], "level": 1, "rival": True}, headers=H["A"])).json()
    d = db["match_duels"].find_one({"duel_id": r["duel_id"]})
    b, tl = d["seats"][1]["finish"], d["seats"][1]["timeline"]
    assert b["cleared"] or b["lives_left"] == 0 or b["elapsed_ms"] >= d["config"]["time_limit_s"] * 1000  # the bot's round really ended
    assert tl[-1][0] == b["elapsed_ms"]  # the timeline runs right up to the bot's own finish
    assert all(tl[k][0] < tl[k + 1][0] for k in range(len(tl) - 1))  # strictly advancing on the server timeline
    seen = []
    for frac in (0.25, 0.5, 0.75, 0.999):  # mid-round: still playing, progress moving, not finished
        db["match_duels"].update_one({"duel_id": r["duel_id"]}, {"$set": {"start_at": datetime.now(timezone.utc) - timedelta(milliseconds=b["elapsed_ms"] * frac)}})
        s = (await c.get(f"/{r['duel_id']}", headers=H["A"])).json()["seats"][1]
        assert s["finished"] is False
        seen.append(s["progress"]["elapsed_ms"])
    assert seen == sorted(seen) and seen[-1] > seen[0]
    db["match_duels"].update_one({"duel_id": r["duel_id"]}, {"$set": {"start_at": datetime.now(timezone.utc) - timedelta(milliseconds=b["elapsed_ms"] + 2000)}})
    v = (await c.get(f"/{r['duel_id']}", headers=H["A"])).json()
    assert v["status"] == "live" and v["seats"][1]["finished"] is True and v["seats"][0]["finished"] is False  # "Rival finished"; the human plays on
    assert v["seats"][1]["progress"]["elapsed_ms"] == b["elapsed_ms"] and "result" not in v["seats"][1]  # masked: no result before settling
    db["match_duels"].update_one({"duel_id": r["duel_id"]}, {"$set": {"ends_at": datetime.now(timezone.utc) - timedelta(seconds=1)}})
    s = (await c.get(f"/{r['duel_id']}", headers=H["A"])).json()
    assert s["status"] == "settled" and s["result"]["winner_seat"] == 1 and s["result"]["seats"][1]["from"] == "finish"
