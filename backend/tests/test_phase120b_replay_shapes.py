"""P120b root retest (iteration 131): RF Replay never 500s. One case per distinct rf_sessions / rf_duels shape found in the
preview DB (fresh/rival/daily/revision/weak/repeat_missed, picks with or without "chapter", offline rows, a finished duel
without card ids): replay answers 200 or a clean 4xx."""
import os
import uuid

import pytest
import requests
from pymongo import MongoClient

BASE = os.environ.get("WC_TEST_BASE", "http://localhost:8001/api")
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
SHAPES = [("fresh", {"picks.0.chapter": {"$exists": True}}), ("fresh", {"picks.0": {"$exists": True}, "picks.0.chapter": {"$exists": False}}),
          ("fresh", {"picks": None, "offline": True}), ("fresh", {"offline": True, "picks.0": {"$exists": True}}), ("daily", {}), ("rival", {}),
          ("revision", {}), ("weak", {}), ("repeat_missed", {})]


def _case(mode, extra):
    return db.rf_sessions.find_one({"status": "completed", "mode": mode, "user_id": {"$regex": "^g:"}, **extra}, {"_id": 0, "id": 1, "user_id": 1, "exam": 1})


@pytest.mark.parametrize("mode,extra", SHAPES, ids=[f"{m}-{i}" for i, (m, _) in enumerate(SHAPES)])
def test_rf_replay_shape_never_500(mode, extra):
    s = _case(mode, extra)
    if not s:
        pytest.skip("shape not in this DB")
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": s["exam"], "request_id": uuid.uuid4().hex, "replay_of": s["id"]},
                      headers={"X-Guest-Id": s["user_id"][2:]}, timeout=30)
    assert r.status_code in (200, 404, 422), (r.status_code, r.text[:200])
    if r.status_code == 200:
        assert r.json()["cards"] and r.json()["replay_of"] == s["id"]


def test_legacy_pick_without_chapter_replays():  # the exact bug: picks [{"subject": "Physics"}]
    gid = "p120b-legacy-" + uuid.uuid4().hex[:8]
    ids = [d["id"] for d in db.content_cards.find({"wc.served": True, "exam": "JEE"}, {"_id": 0, "id": 1}).limit(10)]
    sid = str(uuid.uuid4())
    db.rf_sessions.insert_one({"id": sid, "user_id": f"g:{gid}", "exam": "JEE", "mode": "fresh", "picks": [{"subject": "Physics"}], "card_ids": ids + ["gone-card-x"],
                               "status": "completed", "label": "Physics", "is_test": True})
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": "JEE", "request_id": uuid.uuid4().hex, "replay_of": sid}, headers={"X-Guest-Id": gid}, timeout=30)
    assert r.status_code == 200, r.text[:300]
    assert r.json()["card_ids"][:len(ids)] == ids


def test_duel_without_cards_is_clean_404():
    d = db.rf_duels.find_one({"status": "finished", "$or": [{"card_ids": {"$exists": False}}, {"card_ids": []}]}, {"_id": 0, "id": 1, "players": 1, "exam": 1})
    if not d or not d.get("players"):
        pytest.skip("no such duel")
    uid = d["players"][0]["uid"]
    if not uid.startswith("g:"):
        pytest.skip("account player")
    r = requests.post(f"{BASE}/rf/sessions", json={"exam": d.get("exam") or "JEE", "request_id": uuid.uuid4().hex, "replay_of": d["id"]}, headers={"X-Guest-Id": uid[2:]}, timeout=30)
    assert r.status_code in (404, 422)
