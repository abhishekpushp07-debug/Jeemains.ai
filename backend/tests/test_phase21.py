"""Phase 21 boards through the running API (Q-130 league, Q-131 boards, Q-132 privacy). Throwaway "t21…" guests only;
the daily QA clock is moved for the week turn and always switched back off."""
import concurrent.futures as cf
import subprocess
import sys
import time
import uuid

import pytest

from features.trophy.trophy import week_of
from tests.test_phase20 import B, M, S, coins

DAY = 86400


def guest(xp=0, wins=0, exam="JEE", name=None):
    g = "t21" + uuid.uuid4().hex[:12]
    h = {"X-Guest-Id": g}
    S.get(f"{B}/rf/shop", headers=h)
    M.rf_profiles.update_one({"uid": "g:" + g}, {"$set": {"name": name or "T21 " + g[-4:], "xp": xp, "wins": wins, "coins": 0, "test_player": True,
                                                         f"exam_stats.{exam}": {"xp": xp, "wins": wins}}}, upsert=True)
    return h, "g:" + g


def befriend(a, b, ts=None):
    for x, y in ((a, b), (b, a)):
        M.rf_friends.update_one({"uid": x, "fid": y}, {"$set": {"ts": ts or time.time()}}, upsert=True)


def week_xp(uid, week, xp, wins=0):
    M.rf_week_stats.update_one({"_id": f"{uid}:{week}"}, {"$set": {"uid": uid, "week": week, "xp": xp, "wins": wins}}, upsert=True)


def clock(arg):
    subprocess.run([sys.executable, "-m", "features.daily.qa_clock", arg], cwd="/app/backend", check=True, capture_output=True)
    time.sleep(1.2)  # the server re-reads the clock within 1 s


def league(h):
    return S.get(f"{B}/rf/league/friends", headers=h).json()


@pytest.fixture
def monday():
    """The real current week; each test fills it, then calls clock("monday") to stand at next Monday 00:00 IST."""
    clock("off")
    yield week_of(time.time())
    clock("off")


def test_week_boundaries():
    from datetime import datetime
    from features.daily.clock import IST
    sun = datetime(2026, 12, 13, 23, 59, 59, tzinfo=IST).timestamp()
    assert week_of(sun) == "2026-W50" and week_of(sun + 1) == "2026-W51"  # Sun 23:59:59 → Mon 00:00 IST


def test_podium_three_player_circle_paid_once(monday):
    (h1, u1), (h2, u2), (h3, u3), (h4, u4) = guest(), guest(), guest(), guest()
    for u in (u2, u3, u4):
        befriend(u1, u)
    for u, xp in ((u1, 900), (u2, 700), (u3, 400), (u4, 100)):
        week_xp(u, monday, xp)
    clock("monday")
    l1 = league(h1)
    assert l1["last"]["week"] == monday and l1["last"]["rank"] == 1 and l1["last"]["prize"] == 150 and l1["last"]["can_claim"]
    assert all(x["xp"] == 0 for x in l1["items"])  # the new week starts at 0
    b = coins(u1)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = sorted(ex.map(lambda _: S.post(f"{B}/rf/league/friends/claim", headers=h1).status_code, range(5)))
    assert codes == [200, 409, 409, 409, 409] and coins(u1) - b == 150
    again = S.post(f"{B}/rf/league/friends/claim", headers=h1)
    assert again.status_code == 409 and again.json()["detail"] == "You already collected this prize."
    assert league(h1)["last"]["claimed"] is True
    # u4 sees only u1 in their circle (2 players scoring): no prize
    r = S.post(f"{B}/rf/league/friends/claim", headers=h4)
    assert r.status_code == 409 and r.json()["detail"].startswith("No prize this time.")


def test_two_player_circle_no_prize(monday):
    (h1, u1), (h2, u2) = guest(), guest()
    befriend(u1, u2)
    week_xp(u1, monday, 500)
    week_xp(u2, monday, 300)
    clock("monday")
    assert league(h1)["last"]["prize"] == 0
    assert S.post(f"{B}/rf/league/friends/claim", headers=h1).status_code == 409


def test_ten_player_circle_ranks_and_fourth_gets_nothing(monday):
    me = guest()
    others = [guest() for _ in range(9)]
    for _, u in others:
        befriend(me[1], u)
    xp = [1000, 800, 800, 600, 500, 400, 300, 200, 100, 50]
    everyone = [me, *others]
    for (h, u), x in zip(everyone, xp):
        week_xp(u, monday, x, wins=1 if x == 800 and u == others[1][1] else 0)
    clock("monday")
    rows = league(me[0])["last"]["items"]
    assert [r["rank"] for r in rows] == [1, 2, 3] and rows[1]["xp"] == 800
    # ties on XP break by wins: others[1] (1 win) is 2nd
    assert rows[1]["pid"] == league(others[1][0])["last"]["items"][1]["pid"]
    fourth = everyone[3]
    assert league(fourth[0])["last"]["rank"] in (4, None) or league(fourth[0])["last"]["prize"] == 0


def test_xp_board_matches_reference_sort_and_isolated():
    mine = [guest(xp=x, wins=w) for x, w in ((5000, 3), (4000, 9), (4000, 1), (10, 0))]
    b = S.get(f"{B}/rf/trophy/board?exam=JEE", headers=mine[0][0]).json()
    assert b["test_board"] is True
    ref = sorted(M.rf_profiles.find({"exam_stats.JEE.xp": {"$gt": 0}, "test_player": True}, {"uid": 1, "exam_stats": 1}),
                 key=lambda p: (-p["exam_stats"]["JEE"]["xp"], p["uid"]))[:100]
    assert [x["xp"] for x in b["items"]] == [p["exam_stats"]["JEE"]["xp"] for p in ref]
    real = S.get(f"{B}/rf/trophy/board?exam=JEE", headers={"X-Guest-Id": "zz" + uuid.uuid4().hex[:10]}).json()
    assert real["test_board"] is False and not any(x["name"].startswith("T21 ") for x in real["items"])
    low = S.get(f"{B}/rf/trophy/board?exam=JEE", headers=mine[3][0]).json()["you"]
    assert low and low["rank"] == 1 + M.rf_profiles.count_documents({"test_player": True, "exam_stats.JEE.xp": {"$gt": 10}}) + \
        M.rf_profiles.count_documents({"test_player": True, "exam_stats.JEE.xp": 10, "uid": {"$lt": mine[3][1]}})


def test_gang_war_board_excludes_bots_and_sorts():
    w = S.get(f"{B}/rf/league/gangwar", headers=guest()[0]).json()
    bots = {p["players"]["uid"] for p in M.rf_duels.aggregate([{"$match": {"team_mode": True}}, {"$unwind": "$players"}, {"$match": {"players.bot": True}}])}
    pids_bots = {p.get("pid") for p in M.rf_profiles.find({"uid": {"$in": list(bots)}}, {"pid": 1})}
    assert not any(x["pid"] in pids_bots for x in w["items"])
    keys = [(-x["score"], -x["wins"]) for x in w["items"]]
    assert keys == sorted(keys)


def test_privacy_blocked_hidden_and_no_codes():
    (h1, u1), (h2, u2), (h3, u3) = guest(xp=99999), guest(), guest()
    befriend(u1, u2)
    befriend(u1, u3)
    M.rf_blocks.update_one({"uid": u2, "bid": u3}, {"$set": {"ts": time.time()}}, upsert=True)  # u2 blocked u3
    names = lambda d: [x["name"] for x in d.get("items", []) + d.get("all_time", [])]  # noqa: E731
    p3 = M.rf_profiles.find_one({"uid": u3})["name"]
    assert p3 not in names(league(h2))
    M.rf_blocks.update_one({"uid": u1, "bid": u2}, {"$set": {"ts": time.time()}}, upsert=True)  # u1 blocked u2 → u2's board hides u1
    top = S.get(f"{B}/rf/trophy/board?exam=JEE", headers=h2).json()
    assert M.rf_profiles.find_one({"uid": u1})["name"] not in [x["name"] for x in top["items"]]
    for path in ("trophy/board", "league/friends", "league/gangwar", "cups/champions"):
        body = S.get(f"{B}/rf/{path}", headers=h1).text
        assert '"phone"' not in body and "friend_code" not in body and '"code"' not in body and '"uid"' not in body


def test_champions_wall_last_night_blocked_hidden():
    import json as _j, subprocess as _sp

    def tonight(at):  # in its own process: no event loop or database client shared with other tests
        out = _sp.run(["python3", "-c", f"import asyncio, json; from features.cups.clock import tonight; print(json.dumps(asyncio.run(tonight({at}))))"],
                      cwd="/app/backend", capture_output=True, text=True, check=True).stdout
        return _j.loads(out.strip().splitlines()[-1])
    # Stand the QA cup clock at 11:00 am IST (doors shut) so the test never depends on the hour it runs; restored after.
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    now = time.time()
    ist = _dt.fromtimestamp(now, _tz(_td(hours=5, minutes=30)))
    offset = ist.replace(hour=11, minute=0, second=0, microsecond=0).timestamp() - now
    saved = M.rf_qa.find_one({"_id": "cup_clock"})
    M.rf_qa.replace_one({"_id": "cup_clock"}, {"_id": "cup_clock", "on": True, "offset": offset, "epoch": 0}, upsert=True)
    time.sleep(1.2)  # the server caches the QA clock for a second
    try:
        _champions_wall_case(tonight, now)
    finally:
        if saved: M.rf_qa.replace_one({"_id": "cup_clock"}, saved)
        else: M.rf_qa.delete_one({"_id": "cup_clock"})
        time.sleep(1.2)


def _champions_wall_case(tonight, now):
    base = tonight(now - DAY)["base"]  # 11 am: the wall shows last night's cup
    (hc, uc), (hv, uv), (hb, ub) = guest(name="T21 Champ"), guest(), guest()
    cid = "t21cup" + uuid.uuid4().hex[:8]
    M.rf_cups.insert_one({"id": cid, "night": base, "night_no": 1, "status": "finished", "size": 8, "champion": uc, "is_test": True,
                          "players": [{"uid": uc, "bot": False}, {"uid": uv, "bot": False}, {"uid": "bot:x", "bot": True}]})
    try:
        w = S.get(f"{B}/rf/cups/champions", headers=hv).json()
        assert any(x["cup_id"] == cid and x["name"] == "T21 Champ" and x["squad"]["level"] >= 1 for x in w["items"])
        M.rf_blocks.update_one({"uid": ub, "bid": uc}, {"$set": {"ts": time.time()}}, upsert=True)
        assert not any(x["cup_id"] == cid for x in S.get(f"{B}/rf/cups/champions", headers=hb).json()["items"])
        real = S.get(f"{B}/rf/cups/champions", headers={"X-Guest-Id": "zz" + uuid.uuid4().hex[:10]}).json()
        assert not any(x["cup_id"] == cid for x in real["items"])  # a test champion never shows on a real phone
    finally:
        M.rf_cups.delete_one({"id": cid, "is_test": True})  # only the throwaway cup this test made


def test_podium_frozen_and_late_friends_do_not_count(monday):
    (h1, u1), (h2, u2), (h3, u3) = guest(), guest(), guest()
    befriend(u1, u2)
    befriend(u1, u3)
    for u, xp in ((u1, 300), (u2, 900), (u3, 100)):
        week_xp(u, monday, xp)
    (g1, v1), (g2, v2) = guest(), guest()
    befriend(v1, v2)
    week_xp(v1, monday, 500)
    week_xp(v2, monday, 400)
    clock("monday")
    assert league(h1)["last"]["rank"] == 2 and league(h1)["last"]["prize"] == 100  # frozen now
    M.rf_friends.delete_many({"$or": [{"uid": u1, "fid": u2}, {"uid": u2, "fid": u1}]})  # unfriend the winner after the week ended
    assert league(h1)["last"]["rank"] == 2 and league(h1)["last"]["prize"] == 100
    late = guest()
    befriend(v1, late[1])  # a friend added after the week ended never turns a 2-player league into a paying one
    week_xp(late[1], monday, 50)
    assert league(g1)["last"]["prize"] == 0


def test_unfriend_or_block_before_first_read_does_not_move_you_up(monday):
    """Removing or blocking last week's winner after the week ended, before you ever opened the league, changes nothing."""
    import sys as _s
    _s.path.insert(0, "/app/backend/e1_tests")
    from acc_helpers import H, c as client, make
    cl = client()
    hs, us = [], []
    for _ in range(3):
        ph, d = make(cl, pin="5172")
        hs.append(H(d["token"]))
        us.append(f"a:{M.accounts.find_one({'phone': ph, 'deleted_at': None})['_id']}")
        S.get(f"{B}/rf/shop", headers=hs[-1])
    for a in us:
        for b in us:
            if a < b:
                befriend(a, b)
    for u, xp in zip(us, (900, 500, 300)):
        week_xp(u, monday, xp)
    clock("monday")
    pid0 = S.get(f"{B}/rf/players/me", headers=hs[0]).json()["pid"]
    assert S.post(f"{B}/rf/friends/{pid0}/remove", headers=hs[1]).status_code == 200  # 2nd unfriends the winner
    assert S.post(f"{B}/rf/blocks", headers=hs[2], json={"pid": pid0}).status_code == 200  # 3rd blocks the winner
    l1, l2 = league(hs[1]), league(hs[2])
    assert (l1["last"]["rank"], l1["last"]["prize"]) == (2, 100) and (l2["last"]["rank"], l2["last"]["prize"]) == (3, 50)
    assert league(hs[0])["last"]["prize"] == 150  # the winner keeps a 3-player league
