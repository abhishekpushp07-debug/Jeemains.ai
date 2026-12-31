"""P152 (iteration_152): every published NEET Beyond NCERT source line names the NMC NEET 2026 syllabus topic, is never empty or
vague ("standard textbook", "past papers") and never says "JEE"; the two-thing anchors carry no tile true for only one of them."""
import os
import sys

from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
from features.match import beyond152 as B  # noqa: E402

db = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
NEET = {"chapter_id": {"$regex": "^neet-"}, "status": "published"}


def test_every_neet_beyond_source_is_nmc_and_specific():
    xs = list(db.match_v1_sets.find({**NEET, "beyond_ncert": {"$exists": True, "$ne": None}}, {"_id": 0, "set_id": 1, "beyond_ncert": 1}))
    assert len(xs) >= 250
    bad = [(x["set_id"], (x["beyond_ncert"] or {}).get("source")) for x in xs if not B.ok_line((x["beyond_ncert"] or {}).get("source", ""))]
    assert not bad, bad[:10]


def test_guard_rejects_empty_vague_and_jee_lines():
    for s in ("", "standard textbook", "NEET 2019", "JEE syllabus (beyond NCERT)", "NMC NEET 2026 syllabus · ",
              "NMC NEET 2026 syllabus · Optics (standard textbook)", "NMC NEET 2026 syllabus · Kinematics (JEE Main)"):
        assert not B.ok_line(s), s
    assert B.ok_line("NMC NEET 2026 syllabus · Valence bond theory (NCERT Exemplar)")


def test_two_thing_anchor_tiles_fixed():
    s = db.match_v1_sets.find_one({"set_id": "mf-neetw-wc-phy12-ce-v3-037"})
    assert s["anchor"]["text"] == "Nichrome and Manganin" and "Use: standard resistors" not in [f["text"] for f in s["fact_pool"]]
    h = db.match_v1_sets.find_one({"set_id": "mf-neetw-wc-chem12-hah-v3-003"})
    assert "Halogen on C=C carbon" not in [f["text"] for f in h["fact_pool"]]


def test_no_playable_chapter_below_nine():
    from collections import Counter
    n = Counter(x["chapter_id"] for x in db.match_v1_sets.find(NEET, {"chapter_id": 1}))
    assert all(v >= 9 for v in n.values()) and len(n) == 82, sorted((v, k) for k, v in n.items())[:5]
