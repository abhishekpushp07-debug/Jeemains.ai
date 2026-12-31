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


def test_iteration_149_fixes():
    import re
    d = W.db()
    live = list(d[SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "published"}, {"_id": 0, "set_id": 1, "source_card_ids": 1, "beyond_ncert": 1}))
    bey = re.compile(r"pre-2023|Beyond|PYQ|NEET 20|question", re.I)
    for s in live:
        cards = list(d["witcards"].find({"id": {"$in": s.get("source_card_ids") or []}}, {"_id": 0, "ncert": 1, "beyond_ncert": 1, "not_in_neet": 1, "ncert_review": 1}))
        assert not any(c.get("not_in_neet") for c in cards), s["set_id"]
        if any((c.get("beyond_ncert") or bey.search(str(c.get("ncert", "")))) and not c.get("ncert_review") for c in cards):
            assert (s.get("beyond_ncert") or {}).get("source"), s["set_id"]
    st = {x["set_id"]: x["status"] for x in d[SETS].find({"set_id": {"$in": ["mf-neetw-wc-bio11-pgad-v3-007", "mf-neetw-wc-chem12-e-v3-086"]}}, {"set_id": 1, "status": 1})}
    assert set(st.values()) == {"quarantined"}
    assert d[SETS].find_one({"set_id": "mf-neetw-wc-chem12-apae-v3-126"})["beyond_ncert"]["source"]
    from features.match.conflicts import pair_id
    assert d["match_conflicts"].find_one({"pair_id": pair_id("mf-neetw-wc-bio11-rip-v3-001", "mf-neetw-wc-bio11-rip-v3-003"), "active": True})
    assert d["match_conflicts"].count_documents({"reasons": {"$regex": "iteration_149"}, "active": True}) == 7


def test_autosolve_hook_is_preview_only():
    src = Path("/app/frontend/src/devRoutes.ts").read_text()
    assert 'PREVIEW_DEV = process.env.EXPO_PUBLIC_DEV_ROUTES === "1" && PREVIEW_BACKEND' in src
    play = Path("/app/frontend/src/match/ui/game/PlayScreen.tsx").read_text()
    assert "PREVIEW_DEV && m.phase === \"playing\" ? <PressScale testID=\"match-dev-autosolve\"" in play and 'p.autosolve !== "1"' in play
    assert "if (!PREVIEW_DEV) return;" in Path("/app/frontend/src/match/ui/game/useMatchGame.ts").read_text()


def test_neet_portal_on_only_playable_chapters_open():
    """iteration_150: NEET Match ON in preview; a NEET chapter opens at 9 live sets, the rest are Coming soon and refused (409)"""
    import httpx
    pj = json.loads(Path("/app/backend/data/match_release/portal.json").read_text())
    assert pj == {"JEE": True, "NEET": True, "allow_neet": True}
    assert json.loads(Path("/app/backend/data/match_release/manifest.json").read_text())["neet"]["portal"] == "on"
    from features.match.portal import NEET_MIN_LIVE
    h = {"X-Guest-Id": "tscheck-p139-portal"}
    with httpx.Client(base_url="http://localhost:8001/api/match/v1", timeout=30) as c:
        cat = c.get("/catalog", headers=h).json()
        assert cat["features"]["portal"] == {"JEE": True, "NEET": True}
        neet = [ch for e in cat["exams"] if e["exam"] == "NEET" for s in e["subjects"] for ch in s["chapters"]]
        live = {x["chapter_id"]: x["set_count"] for x in W.db()[CHAPTERS].find({"exam": "NEET"}, {"chapter_id": 1, "set_count": 1})}
        for ch in neet:
            if live[ch["chapter_id"]] < NEET_MIN_LIVE:
                assert ch["set_count"] == 0 and ch["coming_soon"] and ch["live_sets"] == live[ch["chapter_id"]]
            else:
                assert ch["set_count"] == live[ch["chapter_id"]] and "coming_soon" not in ch
        ok = next(k for k, n in live.items() if n >= NEET_MIN_LIVE)
        empty = next((k for k, n in live.items() if n == 0), None)
        if empty:  # a chapter with no live sets is refused with a clear 4xx too
            r = c.post("/sessions", json={"chapter_id": empty, "level": 10, "rules_version": "3.0.0"}, headers=h)
            assert 400 <= r.status_code < 500, r.text
        soon = next((k for k, n in live.items() if 0 < n < NEET_MIN_LIVE), None)
        if soon is None:  # Round 4 lifted every partly-filled chapter to 9+; nothing left in 1..8
            return
        r = c.post("/sessions", json={"chapter_id": soon, "level": 10, "rules_version": "3.0.0"}, headers=h)
        assert r.status_code == 409 and r.json()["error"]["code"] == "chapter_coming_soon"
        r = c.post("/sessions", json={"chapter_ids": [ok, soon], "level": 10, "rules_version": "3.0.0"}, headers=h)
        assert r.status_code == 409
        r = c.post("/sessions", json={"chapter_id": ok, "level": 10, "rules_version": "3.0.0"}, headers=h)
        assert r.status_code == 201 and r.json()["config"]["tuning"] == 7
        W.db()["match_sessions"].delete_many({"player_id": {"$regex": "tscheck-p139-portal"}})
    assert sum(1 for n in live.values() if n >= NEET_MIN_LIVE) >= 35
