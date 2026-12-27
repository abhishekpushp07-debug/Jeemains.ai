"""Phase 4 checks (Wit Cards server side, JRN-94..110). Run: cd /app/backend && python -m pytest tests/test_phase4.py -q
Read-mostly: marks are written only for the fixed TEST account test-1 and reset by update, never deleted."""
import gzip
import json
import statistics
import time
from pathlib import Path

import httpx
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.content.service import chapter_index
from features.witcards.importer import check_card, import_cards

from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
API = "http://localhost:8001/api"
db = MongoClient(MONGO_URL)[DB_NAME]  # read-only here: tests/conftest.py blocks every write to the live witcards collection
TEST_DB = MongoClient(MONGO_URL)[DB_NAME + "_pytest"]  # root (iteration 93): the import test writes only here, and cleans up
SAMPLE = json.loads(Path("/app/content_kit/samples/sample_phase4.json").read_text())["cards"]
CH = {"jee-phy-11-laws-of-motion", "jee-chem-11-some-basic-concepts-of-chemistry", "jee-math-12-integrals", "neet-bio-11-cell-the-unit-of-life"}


def test_sample_is_40_cards_10_per_chapter_all_complete():  # REQ sample
    assert len(SAMPLE) == 40
    for ch in CH:
        assert sum(c["chapter_id"] == ch for c in SAMPLE) == 10
    idx = chapter_index()
    for c in SAMPLE:
        assert c["diagram"] and c["shortcut"] and c["insight"] and c["ncert"]
        assert check_card(c, idx) == [], c["id"]


def test_import_idempotent_and_reports_failures():  # JRN-106
    bad = [{**SAMPLE[0], "id": "wc-test-bad-01", "title": "x", "core": " ".join(["w"] * 61)},
           {**SAMPLE[1], "id": "wc-test-bad-02", "title": "y", "chapter_id": "jee-nope"},
           {**SAMPLE[2], "id": "wc-test-bad-03", "title": "z", "formula": r"\frac{1"}]
    TEST_DB.drop_collection("witcards")
    try:
        first = import_cards(TEST_DB, SAMPLE)
        r = import_cards(TEST_DB, SAMPLE + bad)  # idempotent: the same 40 again add nothing
        assert first["imported"] == 40 and first["added"] == 40
        assert r["imported"] == 40 and r["added"] == 0
        reasons = {f["id"]: " ".join(f["reasons"]) for f in r["failures"]}
        assert "60 words" in reasons["wc-test-bad-01"] and "unknown chapter_id" in reasons["wc-test-bad-02"] and "LaTeX" in reasons["wc-test-bad-03"]
        assert TEST_DB.witcards.count_documents({"id": {"$regex": "^wc-test-bad"}}) == 0
    finally:
        TEST_DB.drop_collection("witcards")
    assert db.witcards.count_documents({"id": {"$regex": "^wc-test-bad"}}) == 0


def test_live_witcards_is_write_guarded():  # root (iteration 93)
    import pytest
    from features.witcards.importer import LiveWitcardsWrite
    with pytest.raises(LiveWitcardsWrite):
        import_cards(db, SAMPLE[:1])
    with pytest.raises(LiveWitcardsWrite):
        db.witcards.update_one({"id": "wc-none"}, {"$set": {"x": 1}})


def test_chapter_cards_etag_gzip_and_formula_svg():  # JRN-98, Q-30
    r = httpx.get(f"{API}/witcards/chapter/jee-math-12-integrals", headers={"Accept-Encoding": "gzip"})
    assert r.status_code == 200 and r.headers.get("content-encoding") == "gzip"
    cards = r.json()["cards"]
    assert len(cards) >= 60 and all(c["subtopic_key"] for c in cards)  # Integrals XII rebuilt as v3 (root, 19 Dec)
    assert any((c.get("formula_svg") or "").startswith("<svg") for c in cards)
    r2 = httpx.get(f"{API}/witcards/chapter/jee-math-12-integrals", headers={"If-None-Match": r.headers["etag"]})
    assert r2.status_code == 304
    assert httpx.get(f"{API}/witcards/chapter/jee-nope").status_code == 404


def test_shared_physics_card_reaches_neet():  # REQ-117b carried into Wit Cards
    n = httpx.get(f"{API}/witcards/counts?exam=NEET").json()
    j = httpx.get(f"{API}/witcards/counts?exam=JEE").json()
    # Phase 60: Laws of Motion is the engine pilot (120 cards; 3 duplicates retired + aliased in the final audit); still shared JEE -> NEET
    # P116 triage (stale): iteration 99/100 dedup retired 13 duplicates (hidden + aliased): 104 live
    assert j["jee-phy-11-laws-of-motion"] >= 100 and n.get("neet-phy-11-laws-of-motion") == j["jee-phy-11-laws-of-motion"]
    assert n["neet-bio-11-cell-the-unit-of-life"] >= 70  # Phase 62: Cell drafted (v3), was the 10-card seed


def test_marks_roundtrip_and_merge():  # JRN-101..104
    s = httpx.post(f"{API}/account/signin", json={"phone": T.phone(1), "pin": T.pin(1)}).json()
    h = {"Authorization": f"Bearer {s['token']}"}
    assert httpx.put(f"{API}/me/favourites", json={"cards": ["wc-phy11-lom-01"], "chapters": ["jee-math-12-integrals"]}, headers=h).status_code == 200
    assert httpx.post(f"{API}/me/seen", json={"ids": ["wc-phy11-lom-02"]}, headers=h).status_code == 200
    m = httpx.get(f"{API}/me/witcards", headers=h).json()
    # P116 triage (stale): lom-01/02 were retired as duplicates in iteration 99/100; the API now answers their live alias
    live = {a: d["id"] for d in httpx.get(f"{API}/witcards/chapter/jee-phy-11-laws-of-motion").json()["cards"] for a in [d["id"], *(d.get("aliases") or [])]}
    assert m["fav_cards"] == [live["wc-phy11-lom-01"]] and ({live["wc-phy11-lom-02"], "wc-phy11-lom-02"} & set(m["seen"]))
    gid = f"guest-test-{time.time_ns()}"
    s2 = httpx.post(f"{API}/account/signin", json={"phone": T.phone(1), "pin": T.pin(1), "guest_id": gid, "fav_cards": ["wc-mat12-int-01"], "seen": ["wc-mat12-int-01"]}).json()
    m2 = httpx.get(f"{API}/me/witcards", headers={"Authorization": f"Bearer {s2['token']}"}).json()
    assert set(m2["fav_cards"]) == {live["wc-phy11-lom-01"], "wc-mat12-int-01"}  # P116 triage (stale): the retired id answers as its live alias
    assert httpx.get(f"{API}/me/witcards").status_code == 401
    db.witcard_marks.update_one({"account_id": db.accounts.find_one({"phone": T.phone(1)})["_id"]}, {"$set": {"fav_cards": [], "fav_chapters": [], "seen": []}})


def test_chapter_speed():  # Q-29 server side: chapter cards p95 well under 300 ms locally
    t = []
    for _ in range(20):
        a = time.perf_counter()
        httpx.get(f"{API}/witcards/chapter/jee-phy-11-laws-of-motion")
        t.append((time.perf_counter() - a) * 1000)
    p95 = statistics.quantiles(t, n=20)[-1]
    body = httpx.get(f"{API}/witcards/chapter/jee-phy-11-laws-of-motion").content
    print(f"chapter p95 {p95:.1f} ms, raw {len(body)} B, gzip {len(gzip.compress(body))} B")
    assert p95 < 300
