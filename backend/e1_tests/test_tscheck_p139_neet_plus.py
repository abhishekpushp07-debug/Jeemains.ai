"""Phase 139 (NEET-plus, v2 policy) read-only checks: specific items, pool sweep, tag rule, pack delivery, JEE."""
import gzip, json, httpx
from pymongo import MongoClient

API = "http://localhost:8001/api/match/v1"
db = MongoClient()["test_database"]
Q = {"set_id": {"$regex": "^mf-neet"}, "status": "published"}


def card(cid):
    return db.witcards.find_one({"id": cid}) or db.content_cards.find_one({"id": cid}) or {}


def test_jrn13902_specific_items():
    for i, word in (("mf-neetw-wc-bio12-e-v3-109", "Omne"), ("mf-neetw-wc-chem12-b-v3-125", "tocopherol")):
        s = db.match_v1_sets.find_one({"set_id": i})
        assert s["status"] == "published" and s.get("beyond_ncert", {}).get("source", "").strip(), i
        assert any(word.lower() in f["text"].lower() for f in s["fact_pool"]), i
    s = db.match_v1_sets.find_one({"set_id": "mf-neetw-wc-bio12-srifp-v3-046"})
    assert not any("rice" in f["text"].lower() for f in s["fact_pool"])


def test_restored_and_pyq_sets_tagged():
    bad = [s["set_id"] for s in db.match_v1_sets.find(Q) if ("pyq" in s["set_id"] or s.get("restored")) and not s.get("beyond_ncert")]
    assert bad == [], bad


def test_tagged_sets_have_source():
    t = list(db.match_v1_sets.find({**Q, "beyond_ncert": {"$exists": True}}))
    assert len(t) >= 95
    assert all(x["beyond_ncert"].get("source", "").strip() for x in t)


def test_no_live_set_from_not_in_neet_card():
    bad = [s["set_id"] for s in db.match_v1_sets.find(Q) if any(card(c).get("not_in_neet") for c in s["source_card_ids"])]
    assert bad == [], bad


def test_beyond_card_sets_carry_tag():
    bad = [s["set_id"] for s in db.match_v1_sets.find(Q) if not s.get("beyond_ncert") and any(card(c).get("beyond_ncert") for c in s["source_card_ids"])]
    assert bad == [], bad


def test_pack_delivers_beyond_tag():
    ch = "neet-bio-11-biological-classification"
    r = httpx.get(f"{API}/packs/{ch}", timeout=30)
    assert r.status_code == 200
    body = r.content
    try:
        body = gzip.decompress(body)
    except OSError:
        pass
    d = json.loads(body)
    sets = d.get("sets", d) if isinstance(d, dict) else d
    tagged = {x["set_id"] for x in db.match_v1_sets.find({**Q, "chapter_id": ch, "beyond_ncert": {"$exists": True}})}
    got = {x["set_id"] for x in sets if x.get("beyond_ncert", {}).get("source")}
    assert tagged and tagged <= got, (tagged, got)


def test_jee_count_unchanged():
    assert db.match_v1_sets.count_documents({"status": "published", "exams": "JEE"}) == 4088


def _st(i):
    return (db.match_v1_sets.find_one({"set_id": "mf-neetw-wc-" + i}) or {})


def test_retest_specific_items_iter150():
    s = _st("bio11-baeog-pyq-001")
    assert s["status"] == "published" and s["beyond_ncert"]["source"].strip()
    s = _st("chem12-apae-v3-126")  # Phase 152 hand scope decision: methanol toxicity is outside NMC NEET 2026 -> quarantined, kept
    assert s["status"] == "published" and s["beyond_ncert"]["source"].strip() or (s["status"] == "quarantined" and s["quarantine"]["why"])
    for i in ("chem12-e-v3-086", "bio11-pgad-v3-007"):
        assert _st(i)["status"] != "published", i
    assert not db.match_v1_sets.find_one({**Q, "fact_pool.text": {"$regex": "40%"}, "anchor.text": {"$regex": "Fuel cell"}})
    a, b = "mf-neetw-wc-bio11-rip-v3-001", "mf-neetw-wc-bio11-rip-v3-003"
    assert db.match_conflicts.find_one({"active": True, "$or": [{"a": a, "b": b}, {"a": b, "b": a}]})
    assert db.match_conflicts.count_documents({"active": True, "reasons": {"$regex": "p139 iteration_149"}}) >= 7


def test_pool_quotes_and_limits():
    bad = []
    for s in db.match_v1_sets.find(Q):
        if len(s["anchor"]["text"].replace("\u00ad", "")) > 24:
            bad.append((s["set_id"], "anchor"))
        cards = {c: card(c) for c in s["source_card_ids"]}
        for f in s["fact_pool"]:
            if len(f["text"].replace("\u00ad", "")) > 28:
                bad.append((s["set_id"], f["text"]))
            c = cards.get(f.get("source_card_id")) or {}
            blob = json.dumps(c, ensure_ascii=False, default=str)
            if c and f.get("source_quote") and f["source_quote"] not in blob:
                bad.append((s["set_id"], "quote", f["source_quote"][:40]))
    assert bad == [], bad[:10]


def test_counts_consistent():
    # iteration_150: Round 4 batches publish through the release, so the live count follows the exported manifest (597 before R4)
    import json as _j
    from pathlib import Path as _P
    m = _j.loads(_P("/app/backend/data/match_release/manifest.json").read_text())["neet"]
    assert db.match_v1_sets.count_documents(Q) == m["published_sets"] >= 597
