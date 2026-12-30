"""P134b NEET Match writer sets - grounding, board limits, portal OFF, P134 never dealt, JEE unchanged."""
import json, os, re, subprocess, uuid
import httpx
from pymongo import MongoClient

API = "http://localhost:8001/api"
D = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]


def _vis(t):
    return len(t.replace("\u00ad", ""))


def _live():
    return list(D.match_v1_sets.find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))


def test_only_p134b_sets_live():
    live = _live()
    assert len(live) == 275
    assert all(s["set_id"].startswith("mf-neetw-") for s in live)
    assert D.match_v1_sets.count_documents({"set_id": {"$regex": "^mf-neet-"}, "status": "published"}) == 0


# Q-13453
def test_grounding_p134b():
    cache, bad, n = {}, [], 0
    for s in _live():
        for f in s["fact_pool"]:
            n += 1
            cid = f.get("source_card_id")
            c = cache.setdefault(cid, D.witcards.find_one({"id": cid}, {"_id": 0}))
            if not c:
                bad.append((s["set_id"], "no card")); continue
            blob = json.dumps(c, ensure_ascii=False, default=str)
            if not f.get("source_quote") or f["source_quote"] not in blob:
                bad.append((s["set_id"], f["fact_id"], "quote not verbatim"))
            if c.get("hidden") or c.get("alias_of") or c.get("quarantined") or c.get("status") in ("quarantined", "hidden"):
                bad.append((s["set_id"], "card hidden/quarantined"))
            if s["chapter_id"] not in (c.get("links") or []) or "NEET" not in (c.get("exams") or []):
                bad.append((s["set_id"], "card not NEET-linked"))
            if c.get("verified") is False or (c.get("verify") or {}).get("ok") is False:
                bad.append((s["set_id"], "card not verified"))
    assert n >= 550 and bad == [], bad[:10]


def test_board_limits():
    bad = []
    for s in _live():
        if _vis(s["anchor"]["text"]) > 24: bad.append((s["set_id"], "anchor", s["anchor"]["text"]))
        if len(s["fact_pool"]) < 2: bad.append((s["set_id"], "<2 facts"))
        for f in s["fact_pool"]:
            if _vis(f["text"]) > 28: bad.append((s["set_id"], f["text"]))
    assert bad == [], bad[:10]


def test_portal_off_catalog_and_jee_session():
    h = {"X-Guest-Id": f"tscheck-p134b-{uuid.uuid4().hex[:10]}"}
    httpx.post(f"{API}/guest", json={"guest_id": h["X-Guest-Id"]}, timeout=20)
    cat = httpx.get(f"{API}/match/v1/catalog", headers=h, timeout=30)
    assert cat.status_code == 200 and cat.json()["features"]["portal"]["NEET"] is False
    assert "neet-" not in cat.text
    r = httpx.post(f"{API}/match/v1/sessions", headers=h, json={"chapter_id": "jee-phy-11-laws-of-motion", "level": 20, "rules_version": "2.0.0"}, timeout=30)
    assert r.status_code in (200, 201), r.text[:300]
    assert "mf-neet" not in r.text


def test_neet_refused_without_override_unit():
    p = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_phase134_api.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert p.returncode == 0, p.stdout[-800:]


def test_jee_counts_and_goldens():
    assert D.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "status": "published"}) == 4088
    assert len(json.load(open("/app/frontend/src/match/engine/test/golden_rules_v2.json"))) == 86
    p = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_match_v2_rounds.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert p.returncode == 0, p.stdout[-500:]
