"""P134b retest: sibling pairs never co-dealt; previously failing ids quarantined; 40-set review sample (seed 134512)."""
import os, re, uuid
import httpx
from pymongo import MongoClient

API = "http://localhost:8001/api"
D = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
SIB = "/app/memory/product/phase134b/siblings_reviewed.txt"
OLD_BAD = ["phy12-roaoi-v3-105", "phy12-roaoi-v3-063", "bio12-rh-v3-073", "bio12-rh-v3-078",
           "chem11-sbc-v3-017", "phy12-ac-v3-012", "bio12-hhad-v3-046"]


def _pairs():
    out = set()
    for ln in open(SIB):
        m = re.match(r"\s*(\S+)\s+(\S+)\s*\|", ln)
        if m:
            out.add(frozenset("mf-neetw-wc-" + x for x in m.groups()))
    return out


def test_old_failing_ids_quarantined():
    for b in OLD_BAD:
        assert D.match_v1_sets.count_documents({"set_id": {"$regex": "^mf-neetw-wc-" + b + "$"}, "status": "published"}) == 0, b


def _deal(ch, n=10):
    pairs, res = _pairs(), []
    for i in range(n):
        g = f"tscheck-p134b-sib-{uuid.uuid4().hex[:8]}"
        r = httpx.post(f"{API}/match/v1/sessions", headers={"X-Guest-Id": g}, timeout=30, json={"chapter_ids": [ch], "level": 20, "rules_version": "2.0.0"})
        assert r.status_code < 300, (ch, r.status_code, r.text[:200])
        deck = set(r.json()["deck_set_ids"])
        assert not any(s.endswith(b) for s in deck for b in OLD_BAD), deck
        res.append([sorted(p) for p in pairs if p <= deck])
    return res


def test_siblings_playable_chapters():
    for ch in ["neet-chem-12-solutions", "neet-phy-12-atoms", "neet-chem-12-haloalkanes-and-haloarenes", "neet-phy-12-alternating-current"]:
        hits = [h for h in _deal(ch) if h]
        assert hits == [], (ch, hits[:3])


def test_siblings_briefing_chapters_ray_optics_evolution():
    for ch in ["neet-phy-12-ray-optics-and-optical-instruments", "neet-bio-12-evolution"]:
        hits = [h for h in _deal(ch) if h]
        assert hits == [], (ch, len(hits), hits[:2])
