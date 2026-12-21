"""Iteration 20: rival score consistency (rival_seen / elapsed_ms on complete). Throwaway guests rf-test-*."""
import os
import time
import uuid

import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rf"
LOM = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}
from features.rapid.router import MIN_MS  # noqa: E402


def guest():
    return {"X-Guest-Id": f"rf-test-{uuid.uuid4().hex[:16]}"}


def new(h, **kw):
    body = {"exam": "JEE", "picks": [LOM], "count": 30, "request_id": uuid.uuid4().hex, "mode": "rival"} | kw
    r = requests.post(f"{BASE}/sessions", headers=h, json=body, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def complete(h, s, **body):
    r = requests.post(f"{BASE}/sessions/{s['id']}/complete", headers=h, json={"results": []} | body, timeout=30)
    assert r.status_code == 200, r.text
    return r.json()


def hits(bot, total, seconds):
    n = total if seconds is None else max(0, min(total, int(seconds / bot["pace"])))
    s, k = bot["seed"] & 0xFFFFFFFF, 0
    for _ in range(n):
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        k += s / 4294967296 < bot["acc"]
    return k


def right(cards):
    return [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 900} for c in cards]


# rival_seen=50 right after creation is capped by what the rival could hit (~0 at 2 s)
def test_rival_seen_capped_by_wall_clock():
    h = guest()
    s = new(h)
    time.sleep(2)
    d = complete(h, s, forfeit=True, rival_seen=50, elapsed_ms=600000)
    assert d["rival"]["score"] == hits(s["bot"], 30, 2.5) == 0 or d["rival"]["score"] <= hits(s["bot"], 30, 3)
    assert d["rival"]["score"] <= 1
    assert d["rival"]["verdict"] == "loss" and d["rival"]["forfeit"] is True


# forfeit after idling: result keeps the bar's value when it is achievable
def test_forfeit_keeps_bar_value():
    h = guest()
    s = new(h)
    time.sleep(13)
    seen = hits(s["bot"], 30, 12)
    d = complete(h, s, forfeit=True, rival_seen=seen, elapsed_ms=12000)
    assert d["rival"]["score"] == seen


# full match finish: rival >= bar, verdict consistent with scores
def test_full_match_not_lower_than_bar():
    h = guest()
    s = new(h)
    wait = 30 * MIN_MS / 1000 + 1  # Phase 71 (REQ-7104) wall rule: 30 answers need >= 30 x MIN_MS of server wall time
    time.sleep(wait)
    seen = hits(s["bot"], 30, wait - 1)
    d = complete(h, s, results=right(s["cards"]), rival_seen=seen, elapsed_ms=int((wait - 1) * 1000))
    me, bot = d["summary"]["correct"], d["rival"]["score"]
    assert me == 30 and bot >= seen
    assert d["rival"]["verdict"] == ("win" if me > bot else "tie" if me == bot else "loss")


# finish with few correct: the rival plays out all cards (n=total) -> its full hits
def test_finish_low_score_rival_plays_out():
    h = guest()
    s = new(h)
    d = complete(h, s, results=right(s["cards"][:2]), rival_seen=0, elapsed_ms=1000)
    assert d["rival"]["score"] == hits(s["bot"], 30, None)
    assert d["rival"]["verdict"] in ("loss", "tie", "win")


# older client without rival_seen: per-card result (bot_scores over cards reached)
def test_old_client_per_card():
    h = guest()
    s = new(h)
    d = complete(h, s, results=right(s["cards"][:3]))
    assert d["rival"]["score"] == hits(s["bot"], 30, 3 * s["bot"]["pace"] + 0.01)  # first 3 cards, under 5 correct no band


# rival_seen out of bounds -> 422
def test_rival_seen_validation():
    h = guest()
    s = new(h)
    r = requests.post(f"{BASE}/sessions/{s['id']}/complete", headers=h, json={"results": [], "rival_seen": 101}, timeout=30)
    assert r.status_code == 422
    r = requests.post(f"{BASE}/sessions/{s['id']}/complete", headers=h, json={"results": [], "elapsed_ms": -1}, timeout=30)
    assert r.status_code == 422


# revision session history row has mode revision (Battles label source)
def test_history_revision_mode():
    h = guest()
    f = new(h, mode="fresh")
    time.sleep(len(f["cards"]) * MIN_MS / 1000 + 1)  # Phase 71 (REQ-7104) wall rule: otherwise every answer is voided -> no revision
    complete(h, f, results=[{"card_id": c["id"], "outcome": "incorrect", "choice": (c["answer"] + 1) % 4, "ms": 900} for c in f["cards"]])
    ids = requests.get(f"{BASE}/revision?exam=JEE", headers=h, timeout=20).json()["chapters"][0]["card_ids"]
    rs = new(h, mode="revision", picks=None, card_ids=ids)
    time.sleep(MIN_MS / 1000 + 1)
    complete(h, rs, results=right(rs["cards"][:1]))
    items = requests.get(f"{BASE}/history?exam=JEE", headers=h, timeout=20).json()["items"]
    assert items[0]["mode"] == "revision" and items[0]["label"] == "Weak chapter revision"
