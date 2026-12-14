import asyncio, httpx
from rf_helpers import API, guest, sprint
from p14_helpers import play, profile


def test_parallel_completions_pay_once():
    h = guest()
    with httpx.Client(timeout=30) as c:
        s = sprint(c, h)
    body = {"results": [{"card_id": x["id"], "outcome": "correct", "choice": x["answer"], "ms": 500} for x in s["cards"][:6]]}

    async def five():
        async with httpx.AsyncClient(timeout=30) as cl:
            return await asyncio.gather(*[cl.post(f"{API}/rf/sessions/{s['id']}/complete", headers=h, json=body) for _ in range(5)])
    rs = asyncio.run(five())
    assert all(r.status_code == 200 for r in rs)
    with httpx.Client(timeout=30) as c:
        p = profile(c, h)
    assert p["coins"] == 12 and p["xp"] == 60, p


def test_all_skip_pays_nothing():
    h = guest()
    with httpx.Client(timeout=30) as c:
        play(c, h, "c" * 4)
        before = profile(c, h)
        _, d = play(c, h, "")
        r = d["reward"]
        assert r["xp"] == 0 and r["coins"] == 0 and r["diamonds"] == {}
        assert r["note"] == "Answer at least one card to earn XP, coins and keep your streak alive."
        after = profile(c, h)
        assert (after["coins"], after["xp"], after["streak"]) == (before["coins"], before["xp"], before["streak"])
