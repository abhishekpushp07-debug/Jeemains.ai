import concurrent.futures as cf
import time
import pytest
from features.trophy.trophy import week_of
from p21_helpers import B, C, M, befriend, clock, coins, guest, week_xp


@pytest.fixture
def week():
    clock("off")
    yield week_of(time.time())
    clock("off")


def test_live_league_shape():
    h, u = guest()
    d = C.get(f"{B}/rf/league/friends", headers=h).json()
    assert d["friends"] == 0 and d["prizes"] == [150, 100, 50] and len(d["items"]) == 1 and d["items"][0]["you"]


def test_podium_pays_once_and_frozen(week):
    (h1, u1), (h2, u2), (h3, u3), (h4, u4) = guest(), guest(), guest(), guest()
    for u in (u2, u3, u4):
        befriend(u1, u)
    befriend(u2, u3)
    for u, xp in ((u1, 900), (u2, 700), (u3, 400), (u4, 100)):
        week_xp(u, week, xp)
    clock("monday")
    l1 = C.get(f"{B}/rf/league/friends", headers=h1).json()["last"]
    assert l1["rank"] == 1 and l1["prize"] == 150 and l1["can_claim"]
    b = coins(u1)
    with cf.ThreadPoolExecutor(5) as ex:
        codes = sorted(ex.map(lambda _: C.post(f"{B}/rf/league/friends/claim", headers=h1).status_code, range(5)))
    assert codes == [200, 409, 409, 409, 409] and coins(u1) - b == 150
    again = C.post(f"{B}/rf/league/friends/claim", headers=h1)
    assert again.status_code == 409 and again.json()["detail"] == "You already collected this prize."
    # 4th place in u1's league; u4's own circle is u4+u1 (2 players) -> no prize
    r4 = C.post(f"{B}/rf/league/friends/claim", headers=h4)
    assert r4.status_code == 409 and r4.json()["detail"].startswith("No prize this time")
    # u2 frozen at 2nd even after unfriending the winner
    assert C.get(f"{B}/rf/league/friends", headers=h2).json()["last"]["prize"] == 100
    M.rf_friends.delete_many({"$or": [{"uid": u1, "fid": u2}, {"uid": u2, "fid": u1}]})
    l2 = C.get(f"{B}/rf/league/friends", headers=h2).json()["last"]
    assert l2["rank"] == 2 and l2["prize"] == 100
