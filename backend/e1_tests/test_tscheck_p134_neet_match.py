"""P134 NEET Match (portal OFF) - grounding, portal-off API, coverage, JEE unchanged, budget/bundle."""
import json, os, subprocess, unicodedata, uuid
from collections import Counter
import httpx, pytest
from pymongo import MongoClient

API = "http://localhost:8001/api"
D = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
W = "/app/memory/product/phase134/work"


def _live():
    return list(D.match_v1_sets.find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0}))


def _guest():
    r = httpx.post(f"{API}/guest", json={"guest_id": f"tscheck-p134-{uuid.uuid4().hex[:10]}"}, timeout=20)
    assert r.status_code in (200, 201), r.text[:200]
    j = r.json()
    return j.get("guest_id") or j.get("id") or (j.get("guest") or {}).get("guest_id") or r.request.content and json.loads(r.request.content)["guest_id"]


# Q-13403
def test_grounding_all_live_neet_facts():
    cache, bad, n = {}, [], 0
    for s in _live():
        for f in s["fact_pool"]:
            n += 1
            cid = f["source_card_id"]
            c = cache.setdefault(cid, D.witcards.find_one({"id": cid}, {"_id": 0}))
            if not c:
                bad.append((s["set_id"], "no card")); continue
            blob = json.dumps(c, ensure_ascii=False, default=str)
            if f["source_quote"] not in blob: bad.append((s["set_id"], "quote not verbatim"))
            if c.get("hidden") or c.get("alias_of") or s["chapter_id"] not in (c.get("links") or []) or "NEET" not in (c.get("exams") or []):
                bad.append((s["set_id"], "card meta"))
            for t in (f["text"], s["anchor"]["text"]):
                # U+00AD is the house soft hyphen (tilefit.SHY, root 21 Dec: the Tile breaks there and shows "-"; 778 JEE sets use it)
                if any(unicodedata.category(ch) in ("Cf", "Cc") and ch != "\u00ad" for ch in t): bad.append((s["set_id"], "invisible char"))
    assert n >= 450 and bad == [], bad[:10]


# JRN-13401 (preview runs DEV_ROUTES=1, so only catalog-hiding is observable over HTTP)
def test_catalog_omits_neet_and_jee_session_ok():
    g = _guest()
    h = {"X-Guest-Id": g}
    cat = httpx.get(f"{API}/match/v1/catalog", headers=h, timeout=30)
    assert cat.status_code == 200 and cat.json()["features"]["portal"] == {"JEE": True, "NEET": False}
    assert "neet-" not in cat.text
    neet = next(e for e in cat.json()["exams"] if e["exam"] == "NEET")
    assert neet["set_count"] == 0
    r = httpx.post(f"{API}/match/v1/sessions", headers=h, json={"chapter_id": "jee-phy-11-laws-of-motion", "level": 20, "rules_version": "2.0.0"}, timeout=30)
    assert r.status_code in (200, 201), r.text[:300]


def test_neet_refused_without_dev_override_unit():
    """the running preview has DEV_ROUTES=1, so refusal is proved by the builder's test with the override removed"""
    p = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_phase134_api.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert p.returncode == 0, p.stdout[-800:]


# JRN-13403
def test_coverage_counts():
    """P134's close (721 live) was cut to 111 by its guard2 follow-up, then all superseded by the P134b writer (root 30 Dec)
    (222 live after the close fix and the full review, release p134b-neet-writer). Counts as of the P134b close (30 Dec, $39.29 of $40)."""
    from_db = Counter(s["chapter_id"] for s in _live())
    # Phase 136 (31 Dec): round 3 on the Emergent key ($38.88 of $40) + the main agent's full manual review
    # Phase 139 (iteration_149): counts follow the reviewed release records (P139 v2 + iteration_149 fixes; round 4 is pending)
    w = json.load(open("/app/memory/product/phase134b/work/release.json"))
    r4 = json.load(open("/app/memory/product/phase139/work/r4/release.json")).get("published", [])  # round 4, hand-reviewed batches
    # P151 (31 Dec): round 5 Physics + the Chemistry JEE->NEET reuse, hand-reviewed and published to the preview release
    r5 = [x for r in ("r5", "chemreuse", "p143") for x in json.load(open(f"/app/memory/product/phase139/work/{r}/release.json")).get("published", [])]
    assert sum(from_db.values()) == len(set(w["published"]) | set(r4) | set(r5))
    assert len([c for c, n in from_db.items() if n >= 9]) >= 51


def test_coverage_report_per_level_with_coming_soon_exists():
    hits = subprocess.run(["grep", "-rl", "Coming soon", "/app/memory/product/phase134", "--exclude=requirement.md", "--exclude=journeys.md"], capture_output=True, text=True).stdout
    assert hits.strip(), "no coverage report (live sets per level per NEET chapter, 'Coming soon') found in phase134"


# JRN-13405
def test_jee_counts_and_goldens():
    assert D.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "status": "published"}) == 4088
    assert D.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "set_id": {"$regex": "^mf-neet-"}}) == 0
    g = json.load(open("/app/frontend/src/match/engine/test/golden_rules_v2.json"))
    assert len(g) == 86
    p = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_match_v2_rounds.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert p.returncode == 0, p.stdout[-500:]


# JRN-13406/13407
def test_budget_bundle_release_log():
    spend = lambda b: sum(x["usd"] for x in D.wc_spend.find({"bucket": b, "kind": {"$ne": "approval"}}, {"usd": 1}))
    assert spend("launch-neet-match") <= 12
    assert round(10 - spend("launch-reserve"), 2) == 5.68
    rel = json.load(open(f"{W}/release.json"))
    assert len(rel["published"]) == 0 and len(rel["quarantined"]) == 1067  # root 30 Dec: all of P134 superseded by P134b
    w = json.load(open("/app/memory/product/phase134b/work/release.json"))
    assert D.match_v1_sets.count_documents({"set_id": {"$in": w["published"]}, "status": "published"}) == len(set(w["published"]))
    from features.match import neet134b
    assert neet134b.spent() <= neet134b.CAP == 40.0
    p = subprocess.run(["python", "/app/memory/product/phase118/bundlecheck118.py"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert "ALL EQUAL" in p.stdout, p.stdout[-500:]
