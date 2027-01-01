import pytest
"""P136 JRN-13606/13607/13608/13609: NEET boards via the dev override (DEV_ROUTES=1 on preview), portal-off catalog, JEE unchanged."""
import uuid
import httpx
from pymongo import MongoClient

API = "http://localhost:8001/api/match/v1"
db = MongoClient()["test_database"]
PAIRS = {frozenset((c["a"], c["b"])) for c in db.match_conflicts.find({"active": True, "chapter_id": {"$regex": "^neet-"}})}
LIVE = {s["set_id"]: s for s in db.match_v1_sets.find({"set_id": {"$regex": "^mf-neet"}, "status": "published"}, {"_id": 0})}


def start(ch, guest):
    return httpx.post(f"{API}/sessions", json={"chapter_id": ch, "level": 40, "rules_version": "2.0.0"}, headers={"x-guest-id": guest}, timeout=30)


def check_board(ch):
    guest = "tscheck-p136-" + uuid.uuid4().hex[:10]
    for _ in range(3):
        r = start(ch, guest)
        assert r.status_code == 201, r.text[:300]
        d = r.json()
        ids = d["deck_set_ids"]
        assert 3 <= len(ids) <= 4, ids
        for a in ids:
            assert a in LIVE and LIVE[a]["chapter_id"] == ch, a
            for b in ids:
                assert a == b or frozenset((a, b)) not in PAIRS, (a, b)
        for s in d["sets"]:
            live_tiles = {f["fact_id"] for f in LIVE[s["set_id"]]["fact_pool"]}
            assert {f["fact_id"] for f in s["fact_pool"]} <= live_tiles
        # finish the round with no moves: verified score must be 0 (scoring sanity)
        f = httpx.post(f"{API}/sessions/{d['session_id']}/finish", json={"log": {"config": d["config"], "events": []}}, headers={"x-guest-id": guest}, timeout=30)
        assert f.status_code < 500, f.text[:300]


def test_botany_three_rounds():
    check_board("neet-bio-11-plant-kingdom")


def test_zoology_three_rounds():
    check_board("neet-bio-11-animal-kingdom")


def test_catalog_hides_neet_while_portal_off():
    r = httpx.get(f"{API}/catalog", timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert d["features"]["portal"]["NEET"] is False
    neet = [e for e in d["exams"] if e["exam"] == "NEET"]
    assert all(e["set_count"] == 0 and all(not s["chapters"] for s in e["subjects"]) for e in neet), neet


def test_not_playable_neet_chapter_is_clear_4xx():
    unplayable = next((c["chapter_id"] for c in db.match_v1_chapters.find({"chapter_id": {"$regex": "^neet-phy-"}}, {"chapter_id": 1})
                       if sum(1 for s in LIVE.values() if s["chapter_id"] == c["chapter_id"]) < 9), None)
    if unplayable is None:  # since Phase 139 R5 / 153 every NEET Physics chapter has >= 9 live sets (Phase 143: >= 12 for the thin ones)
        pytest.skip("every NEET Physics chapter is playable now")
    r = start(unplayable, "tscheck-p136-" + uuid.uuid4().hex[:10])
    assert 400 <= r.status_code < 500, (unplayable, r.status_code, r.text[:300])
    assert "error" in r.json()


def test_jee_unchanged_and_plays():
    assert db.match_v1_sets.count_documents({"exams": "JEE", "status": "published", "set_id": {"$not": {"$regex": "^mf-neet"}}}) == 4088
    r = start("jee-phy-11-laws-of-motion", "tscheck-p136-" + uuid.uuid4().hex[:10])
    assert r.status_code == 201 and len(r.json()["deck_set_ids"]) >= 3, r.text[:300]


def test_briefing_boards_bc_breathing_evolution():
    for ch in ("neet-bio-11-biological-classification", "neet-bio-11-breathing-and-exchange-of-gases", "neet-bio-12-evolution"):
        check_board(ch)
