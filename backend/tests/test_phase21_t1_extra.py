"""T1 extra checks for Phase 21 boards (throwaway "t21…" guests; QA clock always switched off)."""
import time
import uuid

import pytest

from features.trophy.trophy import week_of, week_ends_in
from tests.test_phase20 import B, M, S, coins
from tests.test_phase21 import guest, befriend, week_xp, clock, league


@pytest.fixture
def monday():
    clock("off")
    week = week_of(time.time())
    yield week
    clock("off")


# League: shape, ends_in, empty circle
def test_league_shape_and_ends_in():
    clock("off")
    h, u = guest()
    d = league(h)
    assert d["week"] == week_of(time.time()) and d["friends"] == 0 and list(d["prizes"]) == [150, 100, 50]
    assert abs(d["ends_in"] - week_ends_in(time.time())) < 30 and 0 < d["ends_in"] <= 7 * 86400
    assert len(d["items"]) == 1 and d["items"][0]["you"] is True and d["last"]["can_claim"] is False
    r = S.post(f"{B}/rf/league/friends/claim", headers=h)
    assert r.status_code == 409 and r.json()["detail"] == "No prize this time. Finish in the top 3 of a league with at least 3 active players."


# League: 2nd/3rd prizes and 4th with 4 scorers
def test_league_second_third_fourth(monday):
    ps = [guest() for _ in range(4)]
    for _, u in ps[1:]:
        befriend(ps[0][1], u)
    for a in ps[1:]:
        for b in ps[1:]:
            if a != b:
                befriend(a[1], b[1])
    for (h, u), xp in zip(ps, (900, 700, 400, 100)):
        week_xp(u, monday, xp)
    clock("monday")  # the week ends after the friendships were made
    got = []
    for (h, u), want in zip(ps, (150, 100, 50, 0)):
        lg = league(h)
        assert lg["last"]["prize"] == want, (lg["last"], want)
        b = coins(u)
        r = S.post(f"{B}/rf/league/friends/claim", headers=h)
        got.append(r.status_code)
        assert coins(u) - b == want
    assert got == [200, 200, 200, 409]


# XP board: unknown exam, NEET board, auth-less 401/ok, rank contiguity
def test_board_validation_and_neet():
    h, _ = guest(xp=321, exam="NEET")
    assert S.get(f"{B}/rf/trophy/board?exam=XYZ", headers=h).status_code == 422
    d = S.get(f"{B}/rf/trophy/board?exam=NEET", headers=h).json()
    assert d["exam"] == "NEET" and d["test_board"] is True
    xs = [x["xp"] for x in d["items"]]
    assert xs == sorted(xs, reverse=True)
    assert [x["rank"] for x in d["items"]] == list(range(1, len(d["items"]) + 1)), "ranks not contiguous"


def test_board_real_viewer_never_sees_test_players():
    real = S.get(f"{B}/rf/trophy/board?exam=JEE", headers={"X-Guest-Id": "zz" + uuid.uuid4().hex[:10]}).json()
    test_pids = {p.get("pid") for p in M.rf_profiles.find({"test_player": True, "pid": {"$exists": True}}, {"pid": 1})}
    assert not any(x["pid"] in test_pids for x in real["items"])


# Gang war: you row shape, no uid
def test_gangwar_shape():
    h, _ = guest()
    d = S.get(f"{B}/rf/league/gangwar", headers=h).json()
    assert d["size"] == 100 and d["you"] is None and len(d["items"]) <= 100
    for x in d["items"]:
        assert {"rank", "pid", "name", "score", "wins", "matches", "you"} <= set(x) and "uid" not in x


# Champions: response shape
def test_champions_shape():
    h, _ = guest()
    d = S.get(f"{B}/rf/cups/champions", headers=h).json()
    assert {"day", "tonight", "items", "until_ts", "time_label"} <= set(d)
    for x in d["items"]:
        assert set(x["squad"]) == {"id", "level", "title"} and "uid" not in x
