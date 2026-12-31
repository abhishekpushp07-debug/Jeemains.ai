"""JRN-9703/9705/9706: duel rows, same-rival + practice limits, daily caps, diamonds."""
import pytest
from p97_helpers import *


@pytest.fixture(autouse=True, scope="module")
def _clean():
    yield
    cleanup()


def test_duel_rows_and_same_rival_limit():
    a, b = guest("ca"), guest("cb")
    rws = []
    for _ in range(12):  # a bot-made round under 6 moves is "too short" and does not count
        r = human_duel(a, b)[0]
        if r.get("zero_reason") == "too short":
            continue
        rws.append(r)
        if len(rws) == 6:
            break
    assert rws[0]["xp"] == 160 + 475 and rws[0]["coins"] == 120, rws[0]
    assert all(r["xp"] == 635 for r in rws[:5]), [r["xp"] for r in rws]
    assert rws[5]["zero_reason"] == "same rival limit" and rws[5]["xp"] == 0 and rws[5]["coins"] == 0, rws[5]


def test_rival_rows_and_practice_limit():
    a = guest("cr")
    counted, nxt = [], None
    for _ in range(16):  # a bot-made round can be "too short" (< 6 moves); those do not count toward the limit
        r = rival_duel(a)["result"]["reward"]
        if r["zero_reason"] == "too short":
            continue
        if len(counted) < 10:
            counted.append(r)
        else:
            nxt = r
            break
    assert len(counted) == 10
    for r in counted:
        assert (r["xp"], r["coins"]) == ((240, 24) if r["won"] else (80, 0)), r
    assert nxt and nxt["zero_reason"] == "practice limit" and nxt["xp"] == 0, nxt


def test_daily_xp_and_coin_caps():
    a = guest("cx")
    rws = []
    for i in range(16):  # until the coin cap is hit as well (bot rounds under 6 moves are "too short" and pay 0)
        rws.append(human_duel(a, guest(f"co{i}"))[0])
        if sum(r["coins"] for r in rws) >= 850 and rws[-1]["zero_reason"] == "daily cap":
            break
    xp = sum(r["xp"] for r in rws)
    coins = sum(r["coins"] for r in rws)
    assert xp == 3600, [r["xp"] for r in rws]
    assert coins == 850, [r["coins"] for r in rws]
    capped = [r for r in rws if r["capped"]]
    assert capped and capped[0]["zero_reason"] in (None, "daily cap") and rws[-1]["zero_reason"] == "daily cap" and rws[-1]["capped"]


def _fail(h):
    """a verified, non-cleared solo round of >= 20 s (retry: a truncated bot log can trip the timer check)"""
    for _ in range(6):
        r = _fail_once(h)
        if "result" in r:
            break
    assert r["result"]["cleared"] is False and r["reward"]["xp"] == 40, r["reward"]
    return r["reward"]


def _fail_once(h):
    with c() as x:
        s = x.post(M + "/sessions", json={"chapter_id": CH, "level": 60, "rules_version": "2.0.0"}, headers=h).json()
        MADE["sessions"].append(s["session_id"])
        log, _ = botlog(s["config"], "f", 0.0)
        # P140 tv7 (less ice): 12 perfect moves can clear the board now; 7 moves (>= the 6-move minimum) x 3 s stays unfinished
        log = dict(log, moves=log["moves"][:7], ms=[3000] * 7)
        db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=120)}})
        return x.post(f"{M}/sessions/{s['session_id']}/finish", json={"log": log}, headers=h).json()


def test_diamonds_red_at_3_blue_at_5_reset_on_fail_none_on_forfeit():
    a = guest("cd")
    gems, lv = [], 20
    while len(gems) < 5 and lv < 40:  # counted clears only (a < 6-move bot round is "too short" and leaves the run alone)
        s, b, _, _ = solo(a, lv, 0.0)
        lv += 1
        assert s == 200, (s, b)
        if b["reward"]["zero_reason"] or not b["result"]["cleared"]:
            continue
        gems.append(b["reward"]["diamonds"])
    assert gems[2] == {"red": 1} and gems[4] == {"blue": 1} and gems[0] == gems[1] == gems[3] == {}, gems
    f = _fail(a)
    assert f["run"] == 0
    s, b, _, _ = solo(a, 41, 0.0)
    assert s == 200, (s, b)
    assert b["reward"]["run"] <= 1
    g = rival_duel(a, forfeit=True)
    rw = g["result"]["reward"]
    assert rw["diamonds"] == {} and rw["zero_reason"] == "forfeit" and rw["run"] == 0, rw
