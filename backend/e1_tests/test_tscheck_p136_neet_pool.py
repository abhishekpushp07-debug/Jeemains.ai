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
    assert R["live"] == 587 and R["playable"] == 52
    s = R["subj"]
    assert (s["Physics"][0], s["Chemistry"][0], s["Botany"][0], s["Zoology"][0]) == (5, 16, 17, 14), s
    assert sum(v[1] for v in s.values()) == 587


def test_spend_r3_under_cap_and_no_direct_openai_anthropic():
    db = MongoClient()["test_database"]
    tot = {r["_id"]: r for r in db.p134b_spend.aggregate([{"$group": {"_id": "$bucket", "usd": {"$sum": {"$toDouble": "$usd"}}, "last": {"$max": "$at"}}}])}
    assert tot["neet-match-emergent-r3"]["usd"] <= 40.0 and abs(tot["neet-match-emergent-r3"]["usd"] - 38.88) < 0.01
    assert tot["neet-match-openai"]["last"] < "2026-12-30T20:12"  # nothing booked on OpenAI after round 3 started


def test_policy_sweep_beyond_lab_pre2023():
    import re
    db = MongoClient()["test_database"]
    PRACT = {"neet-phy-12-experimental-skills", "neet-chem-12-principles-related-to-practical-chemistry"}
    bad = []
    for s in A.sets:
        ids = set(s["source_card_ids"]) | {f["source_card_id"] for f in s["fact_pool"]}
        for cid in ids:
            c = db.witcards.find_one({"id": cid}) or db.content_cards.find_one({"id": cid}) or {}
            n = str(c.get("ncert"))
            note = (s.get("ncert_review") or {}).get("note", "")
            pre = "pre-2023" in n
            if "pyq" in cid or (c.get("beyond_ncert") and not pre):
                bad.append(("beyond", s["set_id"]))
            if pre and not re.search(r"rationalised NCERT .*Ch \d+", note):
                bad.append(("pre2023-no-note", s["set_id"]))
            if "Lab Manual" in n and s["chapter_id"] not in PRACT and "textbook" not in note:
                bad.append(("lab-outside", s["set_id"]))
    assert bad == [], bad
