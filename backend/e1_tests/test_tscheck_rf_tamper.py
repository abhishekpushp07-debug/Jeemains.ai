import uuid, httpx
from pymongo import MongoClient
import os
API = "http://localhost:8001/api"


def test_tampered_completion_scored_by_server():
    g = f"rf-test-tscheck-{uuid.uuid4().hex[:10]}"
    h = {"X-Guest-Id": g}
    with httpx.Client(timeout=30) as c:
        r = c.post(f"{API}/rf/sessions", headers=h, json={"exam": "JEE", "count": 30, "request_id": f"tscheck-{uuid.uuid4().hex}",
                   "picks": [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]})
        assert r.status_code == 200, r.text[:300]
        s = r.json(); sid = s["id"]; cards = s["cards"]
        assert len(cards) == 30
        db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
        key = {d["id"]: int(d["answer"]) for d in db["content_cards"].find({"id": {"$in": [x["id"] for x in cards]}}, {"id": 1, "answer": 1})}
        a, b = cards[0]["id"], cards[1]["id"]
        wrong = (key[b] + 1) % 4
        results = [
            {"card_id": a, "outcome": "correct", "choice": key[a], "ms": 999999},
            {"card_id": a, "outcome": "correct", "choice": key[a], "ms": 100},       # duplicate
            {"card_id": b, "outcome": "correct", "choice": wrong, "ms": 500},        # claims correct, is wrong
            {"card_id": "tscheck-unknown-id", "outcome": "correct", "choice": 0, "ms": 1},
        ]
        r = c.post(f"{API}/rf/sessions/{sid}/complete", headers=h, json={"results": results})
        assert r.status_code == 200, r.text[:300]
        d = r.json(); sm = d["summary"]
        assert sm["total"] == 30 and sm["correct"] == 1 and sm["incorrect"] == 1 and sm["skipped"] == 28, sm
        rows = {x["card_id"]: x for x in d["results"]}
        assert "tscheck-unknown-id" not in rows
        assert rows[a]["ms"] == 21000
        # second completion changes nothing
        r2 = c.post(f"{API}/rf/sessions/{sid}/complete", headers=h,
                    json={"results": [{"card_id": x["id"], "outcome": "correct", "choice": key[x["id"]], "ms": 1} for x in cards]})
        assert r2.status_code == 200
        assert r2.json()["summary"] == sm
