import os  # P116: per-worker DB names
"""Phase 98 R1: the Match JEE release loader and the bundle hash-resync (isolated <DB>_pytest_r1 only)."""
import gzip
import json

import pytest
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.colleges import mode
from features.content import bootstrap
from features.match import release as R
from features.storage import backup74

PYDB = DB_NAME + os.environ.get("PYTEST_XDIST_WORKER", "") + "_pytest_r1"


@pytest.fixture
def db():
    assert PYDB.endswith("_pytest_r1") and PYDB != DB_NAME
    MongoClient(MONGO_URL).drop_database(PYDB)
    yield MongoClient(MONGO_URL)[PYDB]
    MongoClient(MONGO_URL).drop_database(PYDB)


def test_release_files_check_and_hold_only_jee():
    man = json.loads((R.DIR / "manifest.json").read_text())
    assert R.check() == {"chapters": True, "packs": True, "sets": True, "conflicts": True}  # phase 99: conflict pairs ship as content
    assert man["dealable_chapters"] == {"Chemistry": 21, "Mathematics": 25, "Physics": 29} and man["exam"] == "JEE"
    ex = [d["exam"] for _, d in R._docs("chapters", man["files"]["chapters"])]  # P134: NEET's own content ships too, portal OFF
    assert ex.count("JEE") == 75 and set(ex) <= {"JEE", "NEET"} and (ex.count("NEET") == 0) == (not R.SHIP_NEET)
    assert json.loads(R.PORTAL.read_text()) == {"JEE": True, "NEET": False}


def test_load_is_idempotent_never_deletes_and_keeps_old_packs(db):
    db["match_v1_packs"].insert_one({"content_hash": "sha256:old-pack", "sets": []})  # an old round's pack
    db["match_sessions"].insert_one({"session_id": "mr_x", "player_id": "mp_x"})  # player data: never touched
    db["match_v1_sets"].insert_one({"set_id": "zz-not-in-release", "status": "published"})
    man0 = json.loads((R.DIR / "manifest.json").read_text())
    first = R.load(db)
    n_ch = man0["files"]["chapters"]["count"]  # 75 JEE (+ 82 NEET since P134)
    assert first["packs_inserted"] == man0["files"]["packs"]["count"] <= n_ch and first["chapters_replaced"] == n_ch  # empty NEET chapters share one pack
    assert first["sets_replaced"] == man0["files"]["sets"]["count"] and db["match_v1_sets"].count_documents({"chapter_id": {"$regex": "^jee-"}}) == 4442
    assert first["portal"]["flags"] == {"JEE": True, "NEET": False} and db["match_flags_log"].count_documents({}) == 2
    again = R.load(db)
    assert (again["packs_inserted"], again["sets_replaced"], again["chapters_replaced"], again["portal"]["changed"]) == (0, 0, 0, {})
    man = json.loads((R.DIR / "manifest.json").read_text())
    assert first["conflicts_replaced"] == man["files"]["conflicts"]["count"] == db["match_conflicts"].count_documents({}) and again["conflicts_replaced"] == 0
    assert db["match_v1_packs"].count_documents({"content_hash": "sha256:old-pack"}) == 1
    assert db["match_v1_sets"].count_documents({"set_id": "zz-not-in-release"}) == 1 and db["match_sessions"].count_documents({}) == 1
    # a changed set in the DB that the ledger already matches is left alone; a changed release line is re-applied
    led = db[R.LEDGER].find_one({"_id": "state"})
    sid = next(iter(led["shas"]["sets"]))
    db[R.LEDGER].update_one({"_id": "state"}, {"$set": {f"shas.sets.{sid}": "stale"}})
    assert R.load(db)["sets_replaced"] == 1


def test_portal_file_rules_neet_needs_allow_and_rollback(db, monkeypatch, tmp_path):
    p = tmp_path / "portal.json"
    monkeypatch.setattr(R, "PORTAL", p)
    p.write_text(json.dumps({"JEE": True, "NEET": True}))
    assert R.apply_portal(db, "t")["flags"] == {"JEE": True, "NEET": False}  # NEET stays off without allow_neet (W18)
    p.write_text(json.dumps({"JEE": False, "NEET": False}))  # the rollback file
    r = R.apply_portal(db, "t")
    assert r["changed"] == {"JEE": False} and r["flags"] == {"JEE": False, "NEET": False}
    assert [x["on"] for x in db["match_flags_log"].find({"exam": "JEE"}).sort("at", 1)] == [True, False]


@pytest.mark.asyncio
async def test_run_is_production_only(db, monkeypatch):
    monkeypatch.setenv("COLLEGES_MODE", "preview")
    assert (await R.run(db))["status"] == "skipped (preview)" and db["match_v1_chapters"].count_documents({}) == 0
    monkeypatch.setenv("COLLEGES_MODE", "production")
    assert (await R.run(db))["status"] == "ok" and db["match_flags"].count_documents({}) == 1


def _gz(tmp_path, lines):
    p = tmp_path / "w.jsonl.gz"
    p.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode()))
    return p


def test_hash_resync_replaces_changed_inserts_missing_never_deletes_and_resumes(db, tmp_path, monkeypatch):
    lines = [json.dumps({"id": f"wc-{i}", "title": f"t{i}"}, sort_keys=True) for i in range(1203)]
    db["witcards"].insert_many([{"id": "wc-0", "title": "old copy"}, {"id": "wc-keep", "title": "only in this DB"}])
    monkeypatch.setattr(bootstrap, "PAUSE_S", 0)
    calls = {"n": 0}
    real = bootstrap._flush

    def dies_after_two(col, ops):  # a pod killed mid-load: two batches land, then the process dies
        calls["n"] += 1
        if calls["n"] > 2:
            raise SystemExit("killed")
        return real(col, ops)
    monkeypatch.setattr(bootstrap, "_flush", dies_after_two)
    with pytest.raises(SystemExit):
        bootstrap.resync_hash(db, "witcards", "id", _gz(tmp_path, lines))
    assert db[bootstrap.LEDGER].count_documents({"c": "witcards"}) == 2 * bootstrap.BATCH  # two batches recorded
    monkeypatch.setattr(bootstrap, "_flush", real)
    assert bootstrap.resync_hash(db, "witcards", "id", _gz(tmp_path, lines)) == 1203 - 2 * bootstrap.BATCH  # the restart continues where it stopped
    assert db["witcards"].find_one({"id": "wc-0"})["title"] == "t0" and db["witcards"].count_documents({}) == 1204
    assert bootstrap.resync_hash(db, "witcards", "id", _gz(tmp_path, lines)) == 0  # idempotent
    lines[2] = json.dumps({"id": "wc-2", "title": "fixed"}, sort_keys=True)
    assert bootstrap.resync_hash(db, "witcards", "id", _gz(tmp_path, lines)) == 1
    db["webimg_block"].insert_one({"_id": "x"})
    dotted = [json.dumps({"_id": "https://a.b/c.jpg", "on": True}, sort_keys=True)]
    assert bootstrap.resync_hash(db, "webimg_block", "_id", _gz(tmp_path, dotted)) == 1  # dotted keys are fine in the ledger
    assert bootstrap.resync_hash(db, "webimg_block", "_id", _gz(tmp_path, dotted)) == 0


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
    assert backup74.env_prefix() == "production"  # iteration_151: production detection wins over preview files (deployed app ships them)
    monkeypatch.delenv("COLLEGES_MODE")
    assert mode.mode() == "preview"
