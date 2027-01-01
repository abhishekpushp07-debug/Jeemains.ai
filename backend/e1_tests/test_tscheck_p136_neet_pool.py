"""P136: grounding + limits (Q-13605), coverage vs DB (JRN-13604), spend (Q-13603/13607). Read-only."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import p136_audit as A
from pymongo import MongoClient

R = A.run()


def test_grounding_zero_misses():
    assert R["misses"] == 0, R["miss_sample"]


def test_limits_and_invisible_chars():
    assert R["n_over"] == 0, R["over"]
    assert R["invis"] == [], R["invis"]


def test_coverage_matches_doc():
    """P139 (iteration_149): no frozen counts - the pool changes by reviewed releases (P139 v2 restores/quarantines, round 4).
    The audit's live count and per-subject playable chapters must equal the DB and the integrity118 release record."""
    db = MongoClient()["test_database"]
    live = db.match_v1_sets.count_documents({"chapter_id": {"$regex": "^neet-"}, "status": "published"})
    assert R["live"] == live and sum(v[1] for v in R["subj"].values()) == live
    assert R["playable"] == sum(v[0] for v in R["subj"].values())
    import json
    rel = set(json.load(open("/app/memory/product/phase134/work/release.json"))["published"]) | set(json.load(open("/app/memory/product/phase134b/work/release.json"))["published"]) | set(json.load(open("/app/memory/product/phase139/work/r4/release.json")).get("published", []))
    rel |= {x for r in ("r5", "chemreuse", "p143") for x in json.load(open(f"/app/memory/product/phase139/work/{r}/release.json")).get("published", [])}  # P151
    assert db.match_v1_sets.count_documents({"set_id": {"$in": sorted(rel)}, "status": "published"}) == live


def test_spend_r3_under_cap_and_no_direct_openai_anthropic():
    db = MongoClient()["test_database"]
    tot = {r["_id"]: r for r in db.p134b_spend.aggregate([{"$group": {"_id": "$bucket", "usd": {"$sum": {"$toDouble": "$usd"}}, "last": {"$max": "$at"}}}])}
    assert tot["neet-match-emergent-r3"]["usd"] <= 40.0 and abs(tot["neet-match-emergent-r3"]["usd"] - 38.88) < 0.01
    assert tot["neet-match-openai"]["last"] < "2026-12-30T20:12"  # nothing booked on OpenAI after round 3 started


def test_policy_sweep_beyond_lab_pre2023():
    """P139 v2 NEET-plus rule (replaces the retired NCERT-only sweep): no live set from a not_in_neet card; every live set whose card
    is Beyond NCERT / a NEET PYQ / pre-2023 / a lab manual outside the practical units carries the Beyond NCERT tag with a source."""
    db = MongoClient()["test_database"]
    PRACT = {"neet-phy-12-experimental-skills", "neet-chem-12-principles-related-to-practical-chemistry"}
    bad = []
    for s in A.sets:
        ids = set(s["source_card_ids"]) | {f["source_card_id"] for f in s["fact_pool"]}
        tag = (s.get("beyond_ncert") or {}).get("source", "").strip()
        for cid in ids:
            c = db.witcards.find_one({"id": cid}) or db.content_cards.find_one({"id": cid}) or {}
            n = str(c.get("ncert"))
            if c.get("not_in_neet"):
                bad.append(("not_in_neet", s["set_id"]))
            beyond = "pyq" in cid or c.get("beyond_ncert") or "pre-2023" in n or n.startswith("Beyond") or ("Lab Manual" in n and s["chapter_id"] not in PRACT)
            if beyond and not tag and not c.get("ncert_review"):
                bad.append(("untagged", s["set_id"]))
    assert bad == [], bad
