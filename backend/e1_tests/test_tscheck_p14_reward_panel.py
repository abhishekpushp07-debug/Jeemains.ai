import httpx
from p14_helpers import play, profile, guest


def test_12_correct_3_wrong_reward():
    h = guest()
    with httpx.Client(timeout=30) as c:
        _, d = play(c, h, "c" * 12 + "w" * 3)
        r = d["reward"]
        # 12/15 = 80% with >=10 answered -> +25 bonus applies: 120 + 25
        assert r["xp"] == 145 and r["coins"] == 24 and r["streak"] == 1, r
        assert r["level_after"] == 2 and r["level_up"] is True and r["next_level_xp"] == 400
        assert [b["title"] for b in r["new_badges"]] == ["First Sprint"]
        p = profile(c, h)
        assert p["coins"] == 24 and p["xp"] == 145


def test_bonus_and_perfect():
    with httpx.Client(timeout=30) as c:
        _, d = play(c, guest(), "c" * 8 + "w" * 2)
        assert d["reward"]["xp"] == 105 and d["reward"]["coins"] == 16  # 80+25
        _, d = play(c, guest(), "c" * 7 + "w" * 3)
        assert d["reward"]["xp"] == 70  # 70% no bonus
        _, d = play(c, guest(), "c" * 30)
        assert d["reward"]["xp"] == 300 + 25 + 50 and d["reward"]["coins"] == 60 + 30, d["reward"]
