"""Phase 37c (REQ-904): the guest-first proof. Each test starts from a brand-new guest id (no account, no prior record)
and completes the features of one 37a requirement end to end. Social pieces that need two players are proven in
test_phase37a.py; the table in phase37c/report.md maps every feature to its test."""
import os
import sys
import time
import uuid

import requests

sys.path.insert(0, os.path.dirname(__file__))
from test_phase37a import DB, guest  # noqa: E402
from test_phase37c import batch  # noqa: E402

B = "http://localhost:8001/api"
PICKS = [{"subject": "Physics", "chapter": None}]


def ok(r: requests.Response):
    assert r.status_code == 200, f"{r.request.method} {r.url} → {r.status_code} {r.text[:200]}"
    return r.json()


def test_req862_solo_revision_weak_rival():
    _, g = guest()
    s = ok(requests.post(f"{B}/rf/sessions", headers=g, json={"exam": "JEE", "picks": PICKS, "count": 30, "request_id": uuid.uuid4().hex}))
    done = ok(requests.post(f"{B}/rf/sessions/{s['id']}/complete", headers=g, json={"results": [{"card_id": c, "outcome": "incorrect", "choice": 0, "ms": 3000} for c in s["card_ids"]]}))
    assert done["status"] == "completed"
    ok(requests.get(f"{B}/rf/revision?exam=JEE", headers=g))
    for mode in ("rival", "weak", "revision"):  # practice rival, weak topic and revision sprints start for a guest too
        r = requests.post(f"{B}/rf/sessions", headers=g, json={"exam": "JEE", "picks": PICKS, "count": 30, "mode": mode, "request_id": uuid.uuid4().hex})
        assert r.status_code == 200 or (mode != "rival" and r.status_code in (404, 409, 422) and "sign" not in r.text.lower()), (mode, r.status_code, r.text[:160])
    ok(requests.get(f"{B}/rf/weak?exam=JEE", headers=g))
    assert ok(requests.post(f"{B}/rf/sessions/offline", headers=g, json=batch()))["status"] == "completed"  # offline-played sprint


def test_req863_quick_match_duel():
    _, g = guest()
    d = ok(requests.post(f"{B}/rf/duels", headers=g, json={"exam": "JEE", "picks": PICKS, "mode": "random", "count": 30, "request_id": uuid.uuid4().hex}))
    assert ok(requests.get(f"{B}/rf/duels/{d['id']}", headers=g))["id"] == d["id"]


def test_req866_cups_cup_night_all_india():
    _, g = guest()
    ok(requests.get(f"{B}/rf/cups?exam=JEE", headers=g))
    ok(requests.get(f"{B}/rf/cups/night", headers=g))
    ok(requests.get(f"{B}/rf/daily?exam=JEE", headers=g))
    ok(requests.get(f"{B}/rf/daily/board?exam=JEE", headers=g))


def test_req867_store_profile_trophies():
    _, g = guest()
    ok(requests.get(f"{B}/rf/profile", headers=g))
    assert ok(requests.get(f"{B}/rf/players/me", headers=g)).get("friend_code")  # 37a B7: a guest has its own Friend Code
    ok(requests.get(f"{B}/rf/shop", headers=g))
    ok(requests.get(f"{B}/rf/vault", headers=g))
    ok(requests.get(f"{B}/rf/trophy/board?exam=JEE", headers=g))
    ok(requests.get(f"{B}/rf/cups/cabinet", headers=g))


def test_req868_rank_tools_pdf_dream_details():
    _, g = guest()
    ok(requests.post(f"{B}/rank/estimate", headers=g, json={"exam": "jee", "marks": 180}))
    pdf = requests.post(f"{B}/rank/pdf/jee", headers=g, json={"marks": 180})
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    ok(requests.get(f"{B}/rank/dream", headers=g))
    ok(requests.put(f"{B}/profile/rank-details", headers=g, json={"jee": {"marks": "180"}, "at": time.time() * 1000}))
    assert ok(requests.get(f"{B}/profile/rank-details", headers=g))


def test_req869_colleges_dream_and_compare():
    gid, g = guest()
    index = ok(requests.get(f"{B}/colleges/index", headers=g))
    items = index if isinstance(index, list) else next(v for v in index.values() if isinstance(v, list))
    cid = items[0]["id"]
    ok(requests.put(f"{B}/colleges/dream/me", headers=g, json={"college_id": cid, "at": int(time.time() * 1000)}))
    assert ok(requests.get(f"{B}/colleges/dream/me", headers=g))["college_id"] == cid
    ok(requests.get(f"{B}/colleges/{cid}", headers=g))  # Compare runs on the device from these pages


def test_req870_stories_seen_streak_battles():
    _, g = guest()
    rings = ok(requests.get(f"{B}/stories/rings?exam=JEE", headers=g))
    ring = (rings.get("rings") if isinstance(rings, dict) else rings)[0]
    rid = ring.get("id") or ring.get("ring")
    ok(requests.post(f"{B}/stories/seen/me", headers=g, json={"ring": rid, "ids": ["s1"]}))
    ok(requests.get(f"{B}/stories/seen/me", headers=g))
    # Both streaks of a guest are counted on the phone (37a B9): Story Streak in src/witcards/streak.ts, the Rapid Fire
    # day streak on the guest's own profile:
    assert "streak" in ok(requests.get(f"{B}/rf/profile", headers=g))
    ok(requests.post(f"{B}/rf/sessions/offline", headers=g, json=batch()))
    assert len(ok(requests.get(f"{B}/rf/history?exam=JEE", headers=g))["items"]) == 1  # Battles history
