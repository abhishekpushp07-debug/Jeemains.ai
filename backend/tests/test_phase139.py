"""Phase 139 v2 STEP A: NMC 2026 map, the 4-class tile check, the import guard, the Beyond NCERT tag, JEE unchanged."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.match import neet134b as W  # noqa: E402
from features.match import tilecheck139 as T  # noqa: E402
from features.match.store import CHAPTERS, SETS, content_hash, engine_view  # noqa: E402

MAPF = Path("/app/backend/data/match/nmc2026_neet_map.json")


def test_nmc_map_covers_every_neet_chapter():
    m = json.loads(MAPF.read_text())
    assert m["source"]["url"] == "https://nmc.org.in/whats-new/download/431" and m["source"]["units"] == 50 and not m["unmapped"]
    ids = set(W.db()[CHAPTERS].distinct("chapter_id", {"exam": "NEET"}))
    assert ids == set(m["chapters"]) and len(ids) == 82
    assert all(len(v["topics"]) > 100 for v in m["chapters"].values())
    pb = m["chapters"]["neet-chem-12-p-block-elements"]
    assert pb["units"] == ["Unit 10: P- Block Elements"] and "unique behaviour of the first element" in pb["topics"]
    assert "What is living?" in m["chapters"]["neet-bio-11-the-living-world"]["topics"]


def test_prompt_and_classes():
    assert T.cls_of("N 4.2") == ("N", "4.2") and T.cls_of("b NEET 2019") == ("B", "NEET 2019") and T.cls_of("") == ("U", "")
    assert T.cls_of("D vague") == ("D", "vague") and T.cls_of("maybe") == ("U", "maybe")
    assert "pre-2023" in T.book(T.PBLOCK) and "rationalised" in T.book("neet-phy-11-gravitation")


def test_gate_keeps_n_b_tags_b_and_refuses_the_rest(monkeypatch):
    sets = [{"set_id": "s1", "anchor": {"text": "Vitamin E"}, "fact_pool": [{"text": "Chemical name: tocopherols"}, {"text": "Fat-soluble vitamin"}, {"text": "Cures scurvy"}]},
            {"set_id": "s2", "anchor": {"text": "Holistic health"}, "fact_pool": [{"text": "Body functions are optimal"}, {"text": "Social: stable family life"}]}]
    ans = {"s1|A": ("N", "19.6"), "s1|Chemical name: tocopherols": ("B", "pre-2023 NCERT XII 14"), "s1|Fat-soluble vitamin": ("N", "19.6"),
           "s1|Cures scurvy": ("D", "wrong"), "s2|A": ("U", ""), "s2|Body functions are optimal": ("D", "vague"), "s2|Social: stable family life": ("N", "7.1")}
    monkeypatch.setattr(T, "judge", lambda ch, items, model, tag, size=30: {k: ans[k] for k, _ in items})
    good, bad = T.gate(sets, "neet-chem-12-biomolecules")
    assert [s["set_id"] for s in good] == ["s1"] and [f["text"] for f in good[0]["fact_pool"]] == ["Chemical name: tocopherols", "Fat-soluble vitamin"]
    assert good[0]["beyond_ncert"] == {"source": "pre-2023 NCERT XII 14"} and bad[0]["_check_why"].startswith("tile check: anchor U")


def test_import_guard_wired_and_card_pool_neet_plus():
    src = Path(W.__file__).read_text()
    assert "tilecheck139.gate(good, ch, model=SONNET)" in src and "source card outside the NMC NEET 2026 syllabus" in src
    from features.match import neet134
    assert "not c.get(\"not_in_neet\")" in Path(neet134.__file__).read_text()


def test_beyond_tag_is_display_only_and_leaves_other_hashes_alone():
    d = W.db()
    jee = list(d[SETS].find({"chapter_id": "jee-phy-11-laws-of-motion", "status": "published"}, {"_id": 0}))
    assert jee and all("beyond_ncert" not in engine_view(x) for x in jee)
    row = d[CHAPTERS].find_one({"chapter_id": "jee-phy-11-laws-of-motion"})
    assert content_hash(jee) == row["content_hash"]  # JEE pack unchanged by the new key
    x = dict(jee[0], beyond_ncert={"source": "NEET 2019", "by": "p139", "at": "t"})
    assert engine_view(x)["beyond_ncert"] == {"source": "NEET 2019"}


def test_live_beyond_sets_have_a_source_line():
    d = W.db()
    tagged = list(d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published", "beyond_ncert": {"$exists": True}}, {"_id": 0, "beyond_ncert": 1, "chapter_id": 1}))
    assert all(t["beyond_ncert"]["source"].strip() for t in tagged)
    assert not d[SETS].count_documents({"chapter_id": {"$regex": "^jee-|^bitsat-"}, "beyond_ncert": {"$exists": True}})


def test_spend_within_cap_and_emergent_only():
    d = W.db()
    usd = sum(r["usd"] for r in d[W.SPEND].find({"bucket": T.CHECK_BUCKET}, {"usd": 1}))
    assert usd <= T.CHECK_CAP
    assert set(d[W.SPEND].distinct("model", {"bucket": T.CHECK_BUCKET})) <= {W.SONNET, W.HAIKU, W.OPUS}
