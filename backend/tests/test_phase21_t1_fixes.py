"""T1 retest of the iteration_35 fixes (Phase 21): frozen league, Gang War forfeits/test isolation, contiguous ranks,
account-name fallback. Throwaway t21… guests / is_test accounts only; QA clock always switched off; own docs removed by id."""
import sys
import time
import uuid

import pytest

sys.path.insert(0, "/app/backend/e1_tests")
from acc_helpers import c as client, make  # noqa: E402

from tests.test_phase20 import B, M, S  # noqa: E402
from tests.test_phase21 import guest, befriend, week_xp, clock, league  # noqa: E402
from features.trophy.trophy import week_of  # noqa: E402


@pytest.fixture
def monday():
    clock("off")
    yield week_of(time.time())
    clock("off")


def unfriend(a, b):
    """What the app's remove/block does (social.unfriend): the ended rows are kept in rf_friends_ended."""
    q = {"$or": [{"uid": a, "fid": b}, {"uid": b, "fid": a}]}
    rows = list(M.rf_friends.find(q, {"_id": 0}))
    if rows:
        M.rf_friends_ended.insert_many([{**r, "ended_ts": time.time()} for r in rows])
    M.rf_friends.delete_many(q)


# Fix 2: block the winner AFTER the result was frozen -> rank/prize unchanged
def test_block_winner_after_freeze(monday):
    (h1, u1), (h2, u2), (h3, u3) = guest(), guest(), guest()
    befriend(u1, u2); befriend(u1, u3)
    for u, xp in ((u1, 300), (u2, 900), (u3, 100)):
        week_xp(u, monday, xp)
    clock("monday")
    first = league(h1)["last"]
    assert first["rank"] == 2 and first["prize"] == 100
    M.rf_blocks.update_one({"uid": u1, "bid": u2}, {"$set": {"ts": time.time()}}, upsert=True)
    unfriend(u1, u2)
    again = league(h1)["last"]
    assert again["rank"] == 2 and again["prize"] == 100, again


# Fix 2: unfriend the winner after the week ended but BEFORE the first read of last week
def test_unfriend_winner_before_first_read(monday):
    (h1, u1), (h2, u2), (h3, u3), (h4, u4) = guest(), guest(), guest(), guest()
    for x in (u2, u3, u4):
        befriend(u1, x)
    for u, xp in ((u1, 300), (u2, 900), (u3, 200), (u4, 100)):
        week_xp(u, monday, xp)
    clock("monday")
    unfriend(u1, u2)  # week is over, u1 has not opened the league yet
    last = league(h1)["last"]
    assert last["rank"] == 2 and last["prize"] == 100, f"moved up after unfriending the winner: {last}"


# Fix 2: re-adding / adding a friend after the week ended does not count
def test_friend_added_after_week_not_counted(monday):
    (h1, u1), (h2, u2) = guest(), guest()
    befriend(u1, u2)
    week_xp(u1, monday, 500); week_xp(u2, monday, 400)
    clock("monday")
    late = guest()
    befriend(u1, late[1])
    week_xp(late[1], monday, 50)
    last = league(h1)["last"]
    assert last["prize"] == 0 and last["can_claim"] is False and len(last["items"]) == 2, last
    r = S.post(f"{B}/rf/league/friends/claim", headers=h1)
    assert r.status_code == 409


# Fix 3 + 4: forfeiting winner gets no win; test players never on the real board; contiguous ranks with a block
def test_gangwar_forfeit_isolation_and_contiguous():
    (ha, ua), (hf, uf), (hb, ub), (hv, uv) = guest(), guest(), guest(), guest()
    did = "t21t1war" + uuid.uuid4().hex[:8]
    M.rf_duels.insert_one({"id": did, "team_mode": True, "status": "finished", "winner": "team:A", "is_test": True,
                           "players": [{"uid": ua, "team": "A", "score": 9_000_000}, {"uid": uf, "team": "A", "score": 8_000_000, "forfeit": True},
                                       {"uid": ub, "team": "B", "score": 7_000_000}]})
    try:
        time.sleep(21)  # board cache is 20 s
        pid = lambda u: M.rf_profiles.find_one({"uid": u})["pid"]  # noqa: E731
        w = S.get(f"{B}/rf/league/gangwar", headers=hv).json()
        by = {x["pid"]: x for x in w["items"]}
        assert by[pid(ua)]["wins"] == 1 and by[pid(uf)]["wins"] == 0 and by[pid(ub)]["wins"] == 0
        assert [x["rank"] for x in w["items"]] == list(range(1, len(w["items"]) + 1))
        mine = S.get(f"{B}/rf/league/gangwar", headers=hf).json()["you"]
        assert mine["wins"] == 0 and mine["matches"] == 1
        M.rf_blocks.update_one({"uid": uv, "bid": ua}, {"$set": {"ts": time.time()}}, upsert=True)
        w2 = S.get(f"{B}/rf/league/gangwar", headers=hv).json()
        assert pid(ua) not in {x["pid"] for x in w2["items"]}
        assert [x["rank"] for x in w2["items"]] == list(range(1, len(w2["items"]) + 1)), "gang war ranks have gaps"
        real = S.get(f"{B}/rf/league/gangwar", headers={"X-Guest-Id": "zz" + uuid.uuid4().hex[:10]}).json()
        test_pids = {p.get("pid") for p in M.rf_profiles.find({"test_player": True, "pid": {"$exists": True}}, {"pid": 1})}
        assert not any(x["pid"] in test_pids for x in real["items"]), "test players on real gang war board"
        assert not any(x["name"].startswith("Test ") for x in real["items"])
    finally:
        M.rf_duels.delete_one({"id": did, "is_test": True})
        M.rf_blocks.delete_one({"uid": uv, "bid": ua})


# Fix 4: XP board ranks contiguous after a block (test board)
def test_xp_board_contiguous_after_block():
    (h1, u1), (h2, u2) = guest(xp=88_888_888), guest(xp=88_888_887)
    try:
        M.rf_blocks.update_one({"uid": u2, "bid": u1}, {"$set": {"ts": time.time()}}, upsert=True)
        time.sleep(16)  # board cache is 15 s
        d = S.get(f"{B}/rf/trophy/board?exam=JEE", headers=h2).json()
        assert d["items"][0]["you"] is True and d["items"][0]["rank"] == 1, d["items"][:2]
        assert [x["rank"] for x in d["items"]] == list(range(1, len(d["items"]) + 1))
        assert d["you"]["rank"] == 1
    finally:
        M.rf_blocks.delete_one({"uid": u2, "bid": u1})
        for u in (u1, u2):
            M.rf_profiles.update_one({"uid": u}, {"$set": {"exam_stats.JEE.xp": 0, "xp": 0}})


# Fix 5: account without a game-profile name shows its account name
def test_account_name_fallback():
    cl = client()
    _, d = make(cl, pin="5172", name="TEST NoProf Rohan")
    acc = M.accounts.find_one({"phone": _, "deleted_at": None})
    au = f"a:{acc['_id']}"
    hv, uv = guest()
    befriend(uv, au)
    M.rf_profiles.update_one({"uid": au}, {"$set": {"test_player": True}, "$unset": {"name": 1}}, upsert=True)  # profile with no name
    week_xp(au, week_of(time.time()), 10)
    names = [x["name"] for x in league(hv)["items"]]
    assert "TEST NoProf Rohan" in names, names
    own = S.get(f"{B}/rf/league/friends", headers={"Authorization": f"Bearer {d['token']}"}).json()
    assert [x["name"] for x in own["items"] if x["you"]] == ["TEST NoProf Rohan"]
