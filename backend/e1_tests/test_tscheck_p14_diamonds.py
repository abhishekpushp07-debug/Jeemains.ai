import httpx
from p14_helpers import play, profile, guest


def test_diamond_milestones():
    h = guest()
    with httpx.Client(timeout=30) as c:
        _, d = play(c, h, "ccccc" + "w" + "ccc")
        r = d["reward"]
        assert r["diamonds"] == {"red": 2, "blue": 1} and r["phoenix_streak"] == 5, r
        assert profile(c, h)["diamonds"]["red"] == 2


def test_no_diamonds_without_three():
    with httpx.Client(timeout=30) as c:
        _, d = play(c, guest(), "ccwccwcc")
        assert d["reward"]["diamonds"] == {} and d["reward"]["xp"] > 0


def test_weak_round_no_diamonds():
    h = guest()
    with httpx.Client(timeout=30) as c:
        for _ in range(2):
            play(c, h, "w" * 12)
        _, d = play(c, h, "c" * 6, mode="weak")
        assert d["reward"]["diamonds"] == {}, d["reward"]
