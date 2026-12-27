"""P118 incident guards (root, 27 Dec): a production-mode start can never re-publish an older release over newer content,
and a Unix-socket Mongo URL is never mistaken for production."""
import json
import uuid

import pytest
from pymongo import MongoClient, ReplaceOne

from core.config import MONGO_URL
from features.colleges import mode
from features.content import bootstrap
from features.match import release as R


@pytest.fixture
def scratch():
    name = f"scratch_p118guard_{uuid.uuid4().hex[:8]}"
    c = MongoClient(MONGO_URL)
    yield c[name]
    c.drop_database(name)  # a throwaway test database made by this test


def test_socket_url_is_not_production(monkeypatch):
    monkeypatch.delenv("COLLEGES_MODE", raising=False)
    monkeypatch.setattr(mode.config, "MONGO_URL", "mongodb://%2Ftmp%2Fmongodb-27017.sock/?retryWrites=true")
    assert mode.mode() == "preview"
    monkeypatch.setattr(mode.config, "MONGO_URL", "mongodb://127.0.0.1:27017")
    assert mode.mode() == "preview"
    monkeypatch.setattr(mode.config, "MONGO_URL", "mongodb+srv://user:pw@cluster0.example.mongodb.net/db")
    assert mode.mode() == "production"


def test_match_release_refuses_when_the_db_has_newer_content(scratch, monkeypatch):
    monkeypatch.delenv("WC_RELEASE_FORCE", raising=False)
    man = json.loads((R.DIR / "manifest.json").read_text())
    scratch[R.PACKS].insert_one({"chapter_id": "jee-x", "content_hash": "sha256:newer", "created_at": "2099-01-01T00:00:00+00:00", "sets": []})
    out = R.load(scratch)
    assert "newer than this release" in out["refused"]
    assert scratch[R.SETS].count_documents({}) == 0 and scratch[R.CHAPTERS].count_documents({}) == 0  # nothing written
    monkeypatch.setenv("WC_RELEASE_FORCE", "1")
    assert R.older_than_db(scratch, man, {}) == ""


def test_match_release_refuses_an_older_release_than_the_ledger(scratch, monkeypatch):
    monkeypatch.delenv("WC_RELEASE_FORCE", raising=False)
    man = json.loads((R.DIR / "manifest.json").read_text())
    led = {"release": "mr-later", "exported_at": "2099-01-01T00:00:00+00:00"}
    assert "already has release mr-later" in R.older_than_db(scratch, man, led)
    assert R.older_than_db(scratch, man, {"release": "mr-earlier", "exported_at": "2000-01-01T00:00:00+00:00"}) == ""


def test_first_load_and_reload_of_the_same_release_still_work(scratch, monkeypatch):
    monkeypatch.delenv("WC_RELEASE_FORCE", raising=False)
    first = R.load(scratch)
    assert "refused" not in first and scratch[R.SETS].count_documents({}) > 0
    assert "refused" not in R.load(scratch)  # same release again: resumable, no refusal


def test_bundle_never_overwrites_a_document_edited_after_the_bundle(scratch, monkeypatch):
    monkeypatch.delenv("WC_RELEASE_FORCE", raising=False)
    col = scratch["witcards"]
    col.insert_many([{"id": "new", "formula": "fixed", "text_history": [{"at": "2026-12-27T08:00:00+00:00"}]},
                     {"id": "old", "formula": "x", "text_history": [{"at": "2026-12-20T08:00:00+00:00"}]}])
    ops = [ReplaceOne({"id": "new"}, {"id": "new", "formula": "stale"}), ReplaceOne({"id": "old"}, {"id": "old", "formula": "y"})]
    kept = bootstrap._keep_newer(col, "id", ops, "2026-12-27T02:26:30+00:00")
    assert [op._filter["id"] for op in kept] == ["old"]
