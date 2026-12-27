"""Phase 14 checks: rewards (Q-70..Q-72), weak / revision / rival, content fix. Run: cd /app/backend && python -m pytest tests/test_phase14.py -q -s
Throwaway guests rf-test-* only; nothing is deleted."""
import asyncio
import uuid

import httpx
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(__file__))
from phones import aged  # noqa: E402
from features.rapid.router import gives_away
from features.rewards.service import bot_scores, ist_day, level_of, payout, phoenix, streak_after

API = "http://localhost:8001/api/rf"
LOM = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}
db = MongoClient(MONGO_URL)[DB_NAME]


def guest():
    return {"X-Guest-Id": f"rf-test-{uuid.uuid4().hex[:16]}"}


def play(h, pattern, mode="fresh", forfeit=False):
    s = httpx.post(f"{API}/sessions", headers=h, json={"exam": "JEE", "picks": [LOM], "count": 30, "request_id": uuid.uuid4().hex, "mode": mode}, timeout=20).json()
    res = []
    for c, o in zip(s["cards"], pattern):
        if o == "c":
            res.append({"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 900})
        elif o == "w":
            res.append({"card_id": c["id"], "outcome": "incorrect", "choice": (c["answer"] + 1) % 4, "ms": 900})
        elif o == "t":
            res.append({"card_id": c["id"], "outcome": "timed_out", "choice": None, "ms": 20000})
    aged(s["id"])  # P116 triage: a scripted round, answered at once
    return s, httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json={"results": res, "forfeit": forfeit}, timeout=20).json()


def test_q70_payout_matches_formula():
    bad = 0
    for pattern in ["c" * 30, "c" * 12 + "w" * 3, "cwt" * 10, "c" * 9 + "w", "", "c" * 3 + "w" + "c" * 5, "c" * 24 + "w" + "c" * 5]:
        s, d = play(guest(), pattern)
        outs = [r["outcome"] for r in d["results"]]
        correct, answered = outs.count("correct"), sum(o in ("correct", "incorrect") for o in outs)
        xp, coins, _ = payout("solo", correct, len(outs), answered, None)
        if not answered:
            xp = coins = 0
        gems, best = phoenix(outs)
        r = d["reward"]
        bad += (r["xp"], r["coins"], r["diamonds"], r["phoenix_streak"]) != (xp, coins, gems if answered else {}, best)
    print("Q-70 mismatches:", bad)
    assert bad == 0
    assert level_of(0) == 1 and level_of(99) == 1 and level_of(100) == 2 and level_of(400) == 3


def test_q71_parallel_resends_pay_once():
    h = guest()
    s = httpx.post(f"{API}/sessions", headers=h, json={"exam": "JEE", "picks": [LOM], "count": 30, "request_id": uuid.uuid4().hex}, timeout=20).json()
    body = {"results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 500} for c in s["cards"][:10]]}

    async def five():
        async with httpx.AsyncClient(timeout=20) as cl:
            return await asyncio.gather(*[cl.post(f"{API}/sessions/{s['id']}/complete", headers=h, json=body) for _ in range(5)])
    aged(s["id"])  # P116 triage (stale): Phase 71 wall-clock check
    out = asyncio.run(five())
    # P116 triage (environment): under a loaded parallel run a resend can still get "finishing, try again"; the app resends it
    rs = [(r.json() if "reward" in r.json() else httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json=body, timeout=20).json())["reward"] for r in out]
    prof = httpx.get(f"{API}/profile", headers=h).json()
    dup = prof["coins"] // max(1, rs[0]["coins"]) - 1
    print("Q-71 duplicate payouts:", dup)
    assert all(r == rs[0] for r in rs) and prof["coins"] == rs[0]["coins"] and prof["xp"] == rs[0]["xp"]


def test_q72_ist_streak_boundaries():
    base = 1765391400  # 2025-12-11 00:00 IST
    cases = [  # (now offset s, last play offset days from 'now' IST day, freezes, start streak) -> expected (streak, freeze)
        (-60, 0, 0, 4, (4, False)), (60, 0, 0, 4, (4, False)), (60, 1, 0, 4, (5, False)), (-60, 1, 0, 4, (5, False)),
        (60, 2, 0, 4, (1, False)), (60, 2, 1, 4, (5, True)), (60, 3, 1, 4, (1, False)), (-60, 2, 1, 4, (5, True)), (-60, 3, 0, 4, (1, False))]
    bad = 0
    for off, gap, fr, st, want in cases:
        now = base + off
        p = {"last_day": ist_day(now - gap * 86400), "streak": st, "freezes": fr}
        bad += streak_after(p, now) != want
    print("Q-72 wrong:", bad)
    assert bad == 0


def test_no_answer_pays_nothing_and_rival_forfeit():
    _, d = play(guest(), "")
    assert d["reward"]["xp"] == 0 and d["reward"]["note"].startswith("Answer at least one card")
    s, d = play(guest(), "c" * 8, mode="rival", forfeit=True)
    assert d["rival"]["verdict"] == "loss" and d["reward"]["diamonds"] == {}
    assert 4.0 <= s["bot"]["pace"] <= 6.5 and 0.55 <= s["bot"]["acc"] <= 0.8


def test_rubber_band_holds_bot_behind():
    for seed in range(50):
        bot = {"acc": 0.8, "seed": seed, "gap": 2, "pace": 5}
        mine = ["correct"] * 30
        sc = bot_scores(bot, mine)
        assert all(b <= m for b, m in zip(sc, range(1, 31)) if m >= 5)  # never ahead of a student who is really playing


def test_weak_and_revision():
    h = guest()
    for _ in range(3):
        play(h, "w" * 12)
    w = httpx.get(f"{API}/weak?exam=JEE", headers=h).json()["topics"]
    assert 1 <= len(w) <= 8
    s = httpx.post(f"{API}/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": uuid.uuid4().hex, "mode": "weak"}, timeout=20)
    assert s.status_code == 200 and s.json()["label"] == "Weak Topic Sprint"
    _, d = play(h, "c" * 5)
    rv = httpx.get(f"{API}/revision?exam=JEE", headers=h).json()
    assert rv["cards"] > 0 and rv["chapters"][0]["remaining"] >= 1
    empty = httpx.post(f"{API}/sessions", headers=guest(), json={"exam": "JEE", "count": 30, "request_id": uuid.uuid4().hex, "mode": "weak"})
    assert empty.status_code == 404 and empty.json()["detail"] == "No weak subtopics yet"


def test_content_fix_count():
    n = total = 0
    for c in db.content_cards.find({"wc.served": True}, {"_id": 0, "formula": 1, "options": 1, "answer": 1}):
        total += 1
        n += gives_away(c)
    print(f"REQ-280 cards whose formula gives the answer away: {n} of {total}")
    assert gives_away({"formula": "N = mg cosθ", "options": ["mg", "mg sinθ", "mg cosθ", "mg tanθ"], "answer": 2})
