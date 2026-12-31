import uuid, httpx
API = "http://localhost:8001/api/match/v1"

def test_jee_and_neet_rounds_300s_any_level():
    h = {"X-Guest-Id": f"tscheck-p140-r3-{uuid.uuid4().hex[:8]}"}
    with httpx.Client(base_url=API, timeout=30) as c:
        for cid in ("jee-phy-11-laws-of-motion", "neet-bio-11-biological-classification"):
            for lvl in (1, 40, 90):
                r = c.post("/sessions", headers=h, json={"chapter_id": cid, "level": lvl, "rules_version": "3.0.0"})
                assert r.status_code == 201, r.text[:300]
                d = r.json()
                assert d["time_limit_s"] == 300 and d["config"]["time_limit_s"] == 300 and d["rules_version"] == "3.0.0"

def test_boards_season_period():
    h = {"X-Guest-Id": f"tscheck-p140-b-{uuid.uuid4().hex[:8]}"}
    r = httpx.get(f"{API}/boards/all-india", headers=h, timeout=30)
    assert r.status_code == 200 and r.json()["period"]["start_label"] == "31 Dec 2026", r.text[:300]

def test_jee_published_count():
    from pymongo import MongoClient; import os
    D = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
    assert D.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "status": "published"}) == 4088
