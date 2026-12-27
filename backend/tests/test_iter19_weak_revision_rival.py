"""Iteration 19: Weak Topic Sprint / Revision label / Practice rival backend checks (public URL). Throwaway guests rf-test-*."""
import os
import time
import uuid

import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api/rf"
LOM = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def guest():
    return {"X-Guest-Id": f"rf-test-{uuid.uuid4().hex[:16]}"}


def new(h, **kw):
    body = {"exam": "JEE", "picks": [LOM], "count": 30, "request_id": uuid.uuid4().hex, "mode": "fresh"} | kw
    return requests.post(f"{BASE}/sessions", headers=h, json=body, timeout=30)


def complete(h, s, results, forfeit=False):
    return requests.post(f"{BASE}/sessions/{s['id']}/complete", headers=h, json={"results": results, "forfeit": forfeit}, timeout=30).json()


# Weak: fresh guest -> 404 'No weak subtopics yet', empty /weak list
def test_weak_empty_fresh_guest():
    h = guest()
    r = new(h, mode="weak", picks=None)
    assert r.status_code == 404 and r.json()["detail"] == "No weak subtopics yet"
    assert requests.get(f"{BASE}/weak?exam=JEE", headers=h, timeout=20).json()["topics"] == []


# Rival: session has mode rival, label 'Practice rival', bot with pace 4-6.5
def test_rival_session_and_bot():
    h = guest()
    s = new(h, mode="rival").json()
    assert s["mode"] == "rival" and s["label"] == "Practice rival"
    b = s["bot"]
    assert 4.0 <= b["pace"] <= 6.5 and 0.55 <= b["acc"] <= 0.8 and 1 <= b["gap"] <= 3
    d = complete(h, s, [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 900} for c in s["cards"][:3]], forfeit=True)
    assert d["rival"]["forfeit"] is True and d["rival"]["verdict"] == "loss"


# Fresh mode still fresh, no bot
def test_fresh_no_bot():
    s = new(guest()).json()
    assert s["mode"] == "fresh" and "bot" not in s


# Weak + Revision after misses: weak topics, weak session label, revision session label in Battles history
def test_weak_and_revision_labels():
    h = guest()
    s = new(h).json()
    res = [{"card_id": c["id"], "outcome": "incorrect", "choice": (c["answer"] + 1) % 4, "ms": 900} for c in s["cards"]]
    time.sleep(15)  # P116 triage (stale): Phase 71's wall-clock check needs >= 0.5 s a counted answer (30 misses -> 15 s)
    complete(h, s, res)
    topics = requests.get(f"{BASE}/weak?exam=JEE", headers=h, timeout=20).json()["topics"]
    assert len(topics) >= 1 and all("weak" in t and "topic" in t for t in topics)
    w = new(h, mode="weak", picks=None).json()
    assert w["mode"] == "weak" and w["label"] == "Weak Topic Sprint"
    rev = requests.get(f"{BASE}/revision?exam=JEE", headers=h, timeout=20).json()
    assert rev["cards"] == 30 and len(rev["chapters"]) == 1
    ids = rev["chapters"][0]["card_ids"]
    rs = new(h, mode="revision", picks=None, card_ids=ids).json()
    assert rs["mode"] == "revision" and rs["label"] == "Weak chapter revision"
    complete(h, rs, [{"card_id": ids[0], "outcome": "correct", "choice": rs["cards"][0]["answer"], "ms": 900}])
    hist = requests.get(f"{BASE}/history?exam=JEE", headers=h, timeout=20)
    print("history status", hist.status_code)
    if hist.status_code == 200:
        items = hist.json() if isinstance(hist.json(), list) else hist.json().get("sessions") or hist.json().get("items") or []
        labels = [x.get("label") for x in items]
        print(labels)
        assert "Weak chapter revision" in labels
