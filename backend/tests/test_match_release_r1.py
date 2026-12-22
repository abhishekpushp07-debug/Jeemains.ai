"""Phase 98 R1: the Match JEE release loader and the bundle hash-resync (isolated <DB>_pytest_r1 only)."""
import asyncio
import gzip
import json

import pytest
import pytest_asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.colleges import mode
from features.content import bootstrap
from features.match import release as R
from features.storage import backup74

PYDB = DB_NAME + "_pytest_r1"


@pytest_asyncio.fixture
async def db():
    assert PYDB.endswith("_pytest_r1") and PYDB != DB_NAME
    MongoClient(MONGO_URL).drop_database(PYDB)
    d = AsyncIOMotorClient(MONGO_URL)[PYDB]
    yield d
    MongoClient(MONGO_URL).drop_database(PYDB)


def test_release_files_check_and_hold_only_jee():
    man = json.loads((R.DIR / "manifest.json").read_text())
    assert R.check() == {"chapters": True, "packs": True, "sets": True}
    assert man["dealable_chapters"] == {"Chemistry": 21, "Mathematics": 25, "Physics": 29} and man["exam"] == "JEE"
    assert all(d["exam"] == "JEE" for _, d in R._docs("chapters", man["files"]["chapters"]))
    assert json.loads(R.PORTAL.read_text()) == {"JEE": True, "NEET": False}


@pytest.mark.asyncio
async def test_load_is_idempotent_never_deletes_and_keeps_old_packs(db):
    await db["match_v1_packs"].insert_one({"content_hash": "sha256:old-pack", "sets": []})  # an old round's pack
    await db["match_sessions"].insert_one({"session_id": "mr_x", "player_id": "mp_x"})  # player data: never touched
    await db["match_v1_sets"].insert_one({"set_id": "zz-not-in-release", "status": "published"})
    first = await R.load(db)
    assert first["packs_inserted"] == 75 and first["sets_replaced"] == 4442 and first["chapters_replaced"] == 75
    assert first["portal"]["flags"] == {"JEE": True, "NEET": False} and await db["match_flags_log"].count_documents({}) == 2
    again = await R.load(db)
    assert (again["packs_inserted"], again["sets_replaced"], again["chapters_replaced"], again["portal"]["changed"]) == (0, 0, 0, {})
    assert await db["match_v1_packs"].count_documents({"content_hash": "sha256:old-pack"}) == 1
    assert await db["match_v1_sets"].count_documents({"set_id": "zz-not-in-release"}) == 1 and await db["match_sessions"].count_documents({}) == 1
    # a changed set in the DB that the ledger already matches is left alone; a changed release line is re-applied
    led = await db[R.LEDGER].find_one({"_id": "state"})
    sid = next(iter(led["shas"]["sets"]))
    await db[R.LEDGER].update_one({"_id": "state"}, {"$set": {f"shas.sets.{sid}": "stale"}})
    assert (await R.load(db))["sets_replaced"] == 1


@pytest.mark.asyncio
async def test_portal_file_rules_neet_needs_allow_and_rollback(db, monkeypatch, tmp_path):
    p = tmp_path / "portal.json"
    monkeypatch.setattr(R, "PORTAL", p)
    p.write_text(json.dumps({"JEE": True, "NEET": True}))
    assert (await R.apply_portal(db, "t"))["flags"] == {"JEE": True, "NEET": False}  # NEET stays off without allow_neet (W18)
    p.write_text(json.dumps({"JEE": False, "NEET": False}))  # the rollback file
    r = await R.apply_portal(db, "t")
    assert r["changed"] == {"JEE": False} and r["flags"] == {"JEE": False, "NEET": False}
    assert [x["on"] async for x in db["match_flags_log"].find({"exam": "JEE"}).sort("at", 1)] == [True, False]


@pytest.mark.asyncio
async def test_run_is_production_only(db, monkeypatch):
    monkeypatch.setenv("COLLEGES_MODE", "preview")
    assert (await R.run(db))["status"] == "skipped (preview)" and await db["match_v1_chapters"].count_documents({}) == 0
    monkeypatch.setenv("COLLEGES_MODE", "production")
    assert (await R.run(db))["status"] == "ok" and await db["match_flags"].count_documents({}) == 1


@pytest.mark.asyncio
async def test_hash_resync_replaces_changed_inserts_missing_never_deletes(db):
    lines = [json.dumps({"id": f"wc-{i}", "title": f"t{i}"}, sort_keys=True) for i in range(5)]
    await db["witcards"].insert_many([{"id": "wc-0", "title": "old copy"}, {"id": "wc-keep", "title": "only in this DB"}])
    assert await bootstrap.resync_hash(db, "witcards", "id", ("\n".join(lines) + "\n").encode()) == 5
    assert (await db["witcards"].find_one({"id": "wc-0"}))["title"] == "t0" and await db["witcards"].count_documents({}) == 6
    assert await bootstrap.resync_hash(db, "witcards", "id", ("\n".join(lines) + "\n").encode()) == 0  # idempotent
    lines[2] = json.dumps({"id": "wc-2", "title": "fixed"}, sort_keys=True)
    assert await bootstrap.resync_hash(db, "witcards", "id", ("\n".join(lines) + "\n").encode()) == 1


def test_bundle_carries_every_witcard_ring_and_takedown_and_old_entries_are_unchanged():
    man = json.loads((bootstrap.BUNDLE / "manifest.json").read_text())
    for name in ("witcards", "story_rings", "webimg_block"):
        assert man["collections"][name]["resync"] == "hash"
    raw = gzip.open(bootstrap.BUNDLE / "witcards.jsonl.gz", "rb").read()
    ids = [json.loads(ln)["id"] for ln in raw.decode().splitlines() if ln]
    assert len(ids) == man["collections"]["witcards"]["count"] > 14000 and "wc-phy11-lom-01" in ids  # retired ids travel (alias rows)
    assert man["collections"]["content_cards"].get("sync_mark") and "resync" not in man["collections"]["content_cards"]


def test_backup_env_follows_production_detection(monkeypatch):
    monkeypatch.delenv("WITCARDS_ENV", raising=False)
    monkeypatch.delenv("preview_endpoint", raising=False)
    monkeypatch.setattr(backup74, "_preview_container", lambda: False)
    monkeypatch.setenv("COLLEGES_MODE", "production")
    assert backup74.env_prefix() == "production"
    monkeypatch.setattr(backup74, "_preview_container", lambda: True)
    assert backup74.env_prefix() == "preview"  # the preview pod stays preview
    monkeypatch.delenv("COLLEGES_MODE")
    assert mode.mode() == "preview"
