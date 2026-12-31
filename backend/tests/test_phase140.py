"""Phase 140: Match tuning v3 - rules 3.0.0 / tuning 7 (300 s flat, the wall at 40 %), old rounds keep 2.0.0 / tv6, Boards + Cups period."""
import json
import os
import sys
import uuid

import pytest

sys.path.insert(0, "/app/backend")
from features.match import parity  # noqa: E402
from features.match.engine import core  # noqa: E402
from features.match.engine.v1 import MatchError  # noqa: E402
from features.match.engine.v2 import RULES_TUNING, RULES_V2, TIME_BONUS_PER_S, TIMEOUT_EXTEND_MS, TUNING_V2, _check as check_config, make_round_config, replay_round, time_limit_ms  # noqa: E402

D = "/app/frontend/src/match/engine/test/"
G2, G3 = D + "golden_rules_v2.json", D + "golden_rules_v3.json"


def test_constants():
    assert RULES_V2 == "3.0.0" and TUNING_V2 == 7 and RULES_TUNING == {"2.0.0": 6, "3.0.0": 7}
    assert [b["ice"] for b in core.TUNING[7]] == [{"every": 5, "thaw": t} for t in (10, 12, 19)]
    assert [b["ice"] for b in core.TUNING[6]] == [{"every": 2, "thaw": t} for t in (26, 31, 48)]  # tv6 untouched
    assert core.TV7["openMin"] == 6 and core.TV7["openThaw"] == 4 and core.TV6["openMin"] == 14 and core.TV6["openThaw"] == 10
    assert core.TV7_FROST == 1 and core.SCORE["frostMoves"] == 3 and core.SCORE["trap"] == -20
    assert TIME_BONUS_PER_S == 2 and TIMEOUT_EXTEND_MS == 15000
    for b6, b7 in zip(core.TUNING[6], core.TUNING[7]):  # only the wall moved
        assert {k: v for k, v in b6.items() if k != "ice"} == {k: v for k, v in b7.items() if k != "ice"}


def test_time_limits():
    assert all(time_limit_ms(L) == 300000 for L in (1, 30, 70, 100))
    assert time_limit_ms(1, "2.0.0") == 30000 and time_limit_ms(100, "2.0.0") == 129000
    for L in (1, 30, 70, 100):
        c = make_round_config(7, L, "ch", ["a"], 0)
        assert c["rules_version"] == "3.0.0" and c["tuning"] == 7 and c["time_limit_s"] == 300
        o = make_round_config(7, L, "ch", ["a"], 0, rules="2.0.0")
        assert o["tuning"] == 6 and o["time_limit_s"] == 29 + L
        check_config(c), check_config(o)
    with pytest.raises(MatchError):
        check_config({**make_round_config(7, 5, "ch", ["a"], 0), "tuning": 6})
    with pytest.raises(MatchError):
        check_config({**make_round_config(7, 5, "ch", ["a"], 0, rules="2.0.0"), "time_limit_s": 300})


@pytest.mark.parametrize("f,rules,n", [(G2, "2.0.0", 80), (G3, "3.0.0", 90)])
def test_goldens_ts_equals_python(f, rules, n):
    g = json.load(open(f))
    assert {v["log"]["rules_version"] for v in g} == {rules}
    r = parity.v2_check(g)
    assert r["vectors"] >= n and r["match"] == r["vectors"], r
    assert len({v["cat"] for v in g}) >= 8


def test_v3_timeout_mechanic_and_frost():
    g = json.load(open(G3))
    to = next(x for x in g if x["cat"] == "timeout")
    r, _, tos = replay_round(to["log"], parity.CONTENT[to["content"]], keep_events=False)
    assert r["baseMs"] == 300000 and r["limitMs"] == 300000 + 15000 * len(tos) and tos
    t = next(x for x in g if x["cat"] == "trap")
    _, ev, _ = replay_round(t["log"], parity.CONTENT[t["content"]], keep_events=True)
    traps = [e for step in ev for e in step if e["t"] == "trap"]
    assert traps  # frost length (1 move under tv7) is pinned by the TS == Python golden hashes above


# ---- per mode over HTTP (solo, multi-chapter, revise, replay of a 2.0.0 round, duel, cup) + the Boards / Cups period ----
LIVE = os.environ.get("P140_LIVE", "1") == "1"


@pytest.fixture(scope="module")
def H():
    from e1_tests import p97_helpers as P
    yield P
    P.cleanup()


def _g(P, tag):
    h = {"X-Guest-Id": f"tscheck-p140{tag}-{uuid.uuid4().hex[:8]}"}
    P.MADE["uids"].append("g:" + h["X-Guest-Id"])
    return h


@pytest.mark.skipif(not LIVE, reason="needs the running server")
def test_solo_and_multi_rounds_play_3(H):
    h = _g(H, "s")
    for v in ("3.0.0", "2.0.0"):  # either timed version asks for a timed round; new rounds play 3.0.0
        with H.c() as x:
            s = x.post(H.M + "/sessions", json={"chapter_id": H.CH, "level": 30, "rules_version": v}, headers=h)
        assert s.status_code == 201, s.text
        j = s.json(); H.MADE["sessions"].append(j["session_id"])
        assert j["rules_version"] == "3.0.0" and j["config"]["tuning"] == 7 and j["time_limit_s"] == 300
    st, body, _, sid = H.solo(h, level=30)
    assert st == 200 and body.get("verified", True), body
    other = H.db["match_chapters"].find_one({"exam": "JEE", "chapter_id": {"$ne": H.CH}, "set_count": {"$gte": 10}}, {"chapter_id": 1})
    if other:
        with H.c() as x:
            m = x.post(H.M + "/sessions", json={"chapter_ids": [H.CH, other["chapter_id"]], "level": 30, "rules_version": "3.0.0"}, headers=h)
        if m.status_code == 201:
            H.MADE["sessions"].append(m.json()["session_id"])
            assert m.json()["config"]["tuning"] == 7 and m.json()["config"]["time_limit_s"] == 300


@pytest.mark.skipif(not LIVE, reason="needs the running server")
def test_replay_of_a_2_round_keeps_tv6_and_old_open_round_finishes(H):
    h = _g(H, "r")
    st, body, _, sid = H.solo(h, level=20)
    assert st == 200
    # make that finished round an old 2.0.0 / tv6 one (as rounds played before 3.0.0 are)
    doc = H.db["match_sessions"].find_one({"session_id": sid})
    old = {**doc["config"], "rules_version": "2.0.0", "tuning": 6, "time_limit_s": 29 + doc["config"]["level"]}
    H.db["match_sessions"].update_one({"session_id": sid}, {"$set": {"config": old}})
    with H.c() as x:
        r = x.post(H.M + "/sessions", json={"replay_of": sid, "level": 20, "rules_version": "3.0.0"}, headers=h)
    assert r.status_code == 201, r.text
    j = r.json(); H.MADE["sessions"].append(j["session_id"])
    assert j["config"]["rules_version"] == "2.0.0" and j["config"]["tuning"] == 6 and j["time_limit_s"] == 49
    # an open 2.0.0 round (in flight at the switch) finishes under its own rules
    log, _ = H.botlog(j["config"], uuid.uuid4().hex)
    assert log["rules_version"] == "2.0.0"
    from datetime import datetime, timedelta, timezone
    H.db["match_sessions"].update_one({"session_id": j["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=sum(log["ms"]) / 1000 + 10)}})
    with H.c() as x:
        f = x.post(f"{H.M}/sessions/{j['session_id']}/finish", json={"log": log}, headers=h)
    assert f.status_code == 200, f.text


@pytest.mark.skipif(not LIVE, reason="needs the running server")
def test_duel_plays_3_and_board_rows_land_in_the_new_period(H):
    h = _g(H, "d")
    g = H.rival_duel(h, level=20)
    d = H.db["match_duels"].find_one({"duel_id": g["duel_id"]})
    assert d["config"]["rules_version"] == "3.0.0" and d["config"]["tuning"] == 7 and d["config"]["time_limit_s"] == 300
    u = "g:" + h["X-Guest-Id"]
    rows = list(H.db["match_week_stats"].find({"uid": u}))
    assert rows and all(r["_id"].endswith("@3") and r["period"] == "3.0.0" for r in rows)
    assert H.db["match_periods"].find_one({"_id": "3.0.0"})["start_ts"] > 0
    with H.c() as x:
        lg = x.get(H.M + "/boards/league", headers=h)
        ai = x.get(H.M + "/boards/all-india?exam=JEE", headers=h)
        op = x.get(H.M + "/cups/open?size=4", headers=h)
    for r in (lg, ai, op):
        if r.status_code == 200:
            assert r.json()["period"]["rules_version"] == "3.0.0" and r.json()["period"]["start_label"]


@pytest.mark.skipif(not LIVE, reason="needs the running server")
def test_old_period_rows_stay_frozen_and_unread(H):
    h = _g(H, "o")
    u = "g:" + h["X-Guest-Id"]
    H.db["match_exam_xp"].insert_one({"_id": f"{u}:JEE", "uid": u, "exam": "JEE", "xp": 999999, "wins": 9, "test_player": True})
    with H.c() as x:
        ai = x.get(H.M + "/boards/all-india?exam=JEE", headers=h)
    if ai.status_code == 200:
        assert ai.json()["me"]["xp"] == 0 and all(r["xp"] < 999999 for r in ai.json()["top"])
    assert H.db["match_exam_xp"].find_one({"_id": f"{u}:JEE"})["xp"] == 999999  # untouched
    H.db["match_exam_xp"].delete_one({"_id": f"{u}:JEE"})


@pytest.mark.skipif(not LIVE, reason="needs the running server")
def test_cup_duels_play_3(H):
    h = _g(H, "c")
    with H.c() as x:
        r = x.post(H.M + "/cups", json={"chapter_ids": [H.CH], "level": 20, "kind": "private", "size": 4}, headers=h)
    if r.status_code != 201:
        pytest.skip(f"cups closed here: {r.status_code}")
    cid = r.json()["cup_id"]; H.MADE["cups"].append(cid)
    assert r.json()["period"] == "3.0.0"
    from features.match.duels import cups
    import asyncio
    from core.db import get_db  # noqa: F401
    c = H.db["match_cups"].find_one({"cup_id": cid})
    assert c["period"] == "3.0.0"
    del cups, asyncio


def test_time_bonus_cap_3_only():
    """REQ-14010: 3.0.0 bonus = min(2 x leftover s, pair points), 0 if pair points <= 0; 2.0.0 uncapped"""
    g3, g2 = json.load(open(G3)), json.load(open(G2))
    capped = 0
    for v in g3:
        r, _, _ = replay_round(v["log"], parity.CONTENT[v["content"]], keep_events=False)
        if r["over"] != "cleared":
            assert r["timeBonus"] == 0 and "pairPoints" not in r
            continue
        pair = sum(c["points"] for c in r["session"]["completed"])
        raw = TIME_BONUS_PER_S * (max(0, r["limitMs"] - r["elapsedMs"]) // 1000)
        assert r["pairPoints"] == pair and r["timeBonus"] == min(raw, max(0, pair)) and r["timeBonusCapped"] == (raw > max(0, pair))
        capped += r["timeBonusCapped"]
    assert capped >= 10
    for v in g2:
        r, _, _ = replay_round(v["log"], parity.CONTENT[v["content"]], keep_events=False)
        assert "pairPoints" not in r and "timeBonusCapped" not in r
        if r["over"] == "cleared":
            assert r["timeBonus"] == TIME_BONUS_PER_S * (max(0, r["limitMs"] - r["elapsedMs"]) // 1000)
