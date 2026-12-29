# Phase 134: NEET Match content (portal OFF) - NEET's own sets from verified NEET Wit Cards; JEE untouched; budget guard
import json
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
WORK = "/app/memory/product/phase134/work"


def _neet():
    from features.match.store import syllabus_chapters
    return {k: v for k, v in syllabus_chapters().items() if v["exam"] == "NEET"}


def test_every_live_neet_set_is_neet_own_and_from_verified_neet_cards():
    chs = _neet()
    sets = list(DB.match_v1_sets.find({"chapter_id": {"$in": list(chs)}, "status": "published"}, {"_id": 0}))
    assert sets
    ids = {i for x in sets for i in x["source_card_ids"]}
    cards = {c["id"]: c for c in DB.witcards.find({"id": {"$in": list(ids)}}, {"_id": 0, "id": 1, "links": 1, "exams": 1, "hidden": 1})}
    for x in sets:
        assert x["set_id"].startswith("mf-neet-") and x["exams"] == ["NEET"] and x["chapter_id"].startswith("neet-")
        for i in x["source_card_ids"]:
            c = cards[i]
            assert x["chapter_id"] in c["links"] and "NEET" in c["exams"] and not c.get("hidden")
        assert len(x["fact_pool"]) >= 2 and all(f["verify"]["ok"] and f.get("source_quote") for f in x["fact_pool"])


def test_jee_match_unchanged():
    from features.match.store import CHAPTERS
    assert DB.match_v1_sets.count_documents({"chapter_id": {"$regex": "^jee-"}, "set_id": {"$regex": "^mf-neet-"}}) == 0
    base = json.load(open(f"{WORK}/jee_before.json"))
    rp = json.load(open("/app/memory/product/phase134/repack134.json"))  # the one documented re-pack (stale hash, same content)
    assert base[rp["chapter_id"]] == rp["old_hash"]
    base[rp["chapter_id"]] = rp["new_hash"]
    now = {c["chapter_id"]: c.get("content_hash") for c in DB[CHAPTERS].find({"chapter_id": {"$regex": "^jee-"}}, {"_id": 0, "chapter_id": 1, "content_hash": 1})}
    assert now == base


def test_portal_neet_off_and_quarantine_kept():
    p = DB.match_flags.find_one({"flag": "portal"}, {"_id": 0}) or {}
    assert p.get("NEET", False) is False
    rel = json.load(open(f"{WORK}/release.json"))
    assert DB.match_v1_sets.count_documents({"set_id": {"$in": rel["quarantined"]}, "status": "quarantined"}) == len(rel["quarantined"])


def test_budget_bucket():
    from features.witcards.engine import core
    assert core.LAUNCH_BUCKETS["launch-neet-match"] == 12.0 and core.Run.spent_bucket("launch-neet-match") <= 12.0
    assert sum(core.LAUNCH_BUCKETS.values()) == 100.0 and core.LAUNCH_BUCKETS["launch-reserve"] == 10.0


def test_neet_content_hidden_off_preview_and_sets_are_neets_own(monkeypatch):
    import asyncio
    from features.colleges import mode
    from features.match import api_v1
    from features.match.store import CHAPTERS, PACKS
    ch = DB[CHAPTERS].find_one({"chapter_id": {"$regex": "^neet-"}, "set_count": {"$gt": 0}}, {"_id": 0})
    pack = DB[PACKS].find_one({"content_hash": ch["content_hash"]}, {"_id": 0, "sets": 1})
    assert pack["sets"] and all(s["set_id"].startswith("mf-neet-") and "NEET" in s.get("exams", ["NEET"]) for s in pack["sets"])
    monkeypatch.setattr(mode, "dev_routes", lambda: False)  # production / no dev override: the NEET portal is OFF -> no NEET chapter
    from features.match import portal
    portal._flags_memo[1] = None

    async def go():
        return await api_v1._chapter(ch["chapter_id"]), await api_v1._chapter("jee-phy-11-laws-of-motion")
    neet, jee = asyncio.run(go())
    assert neet is None and jee and jee["exam"] == "JEE"
