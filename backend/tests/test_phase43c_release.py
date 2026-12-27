# Phase 43c: release bundle + loader, production mode, college error log. Scratch databases only (never the preview DB;
# nothing is dropped). The full proof with pictures + a production-mode server: memory/product/phase43c/proof/dryrun_43c.py
import asyncio
import json
import shutil
import time
import uuid

import requests
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from core import config
from features.colleges import mode, release as R

API = "http://localhost:8001/api"


def test_mode_preview_here_and_override(monkeypatch):
    assert mode.mode() == "preview"  # local Mongo = this preview pod
    monkeypatch.setenv("COLLEGES_MODE", "production")
    assert mode.production() and mode.hidden("test-max") and not mode.hidden("iit-bombay")
    monkeypatch.setattr(mode.config, "MONGO_URL", "mongodb+srv://u:p@cluster0.example.mongodb.net")
    monkeypatch.delenv("COLLEGES_MODE")
    assert mode.mode() == "production"  # a managed database = the deployed app


def test_export_is_deterministic_and_has_no_test_college(tmp_path):
    db = MongoClient(config.MONGO_URL)[config.DB_NAME]
    a, b = R.export(db, tmp_path / "a"), R.export(db, tmp_path / "b")
    assert a["bundle_sha256"] == b["bundle_sha256"] and a["release"] == b["release"]
    assert a["test_colleges_left_out"] == ["test-engineering", "test-max", "test-medical", "test-v3"]
    for coll in R.KEYS:
        for d in R._read_docs(tmp_path / "a" / f"{coll}.jsonl.gz"):
            assert not str(d.get("id") if coll == "colleges" else d.get("college_id", "")).startswith("test-")


def test_checked_in_bundle_is_valid():
    c = R.check()
    assert c["ok"], c["why"]
    assert c["manifest"]["counts"]["colleges"] >= 382 and c["manifest"]["counts"]["keys_in_test_folders"] == 0


def test_tampered_bundle_is_refused(tmp_path):
    d = tmp_path / "rel"
    shutil.copytree(R.DIR, d)
    p = d / "colleges.jsonl.gz"
    b = bytearray(p.read_bytes()); b[100] ^= 1; p.write_bytes(bytes(b))
    assert R.check(d) == {**R.check(d), "ok": False, "why": "sha256 mismatch: colleges.jsonl.gz"}


def test_load_twice_into_an_empty_scratch_db():
    async def go():
        db = AsyncIOMotorClient(config.MONGO_URL)[f"scratch_43c_test_{uuid.uuid4().hex[:8]}"]
        one = await R.apply(db, pictures=False)
        counts = {c: await db[c].count_documents({}) for c in R.KEYS}
        two = await R.apply(db, pictures=False)
        again = {c: await db[c].count_documents({}) for c in R.KEYS}
        return one, two, counts, again
    one, two, counts, again = asyncio.run(go())
    man = R.check()["manifest"]
    assert one["status"] == "applied" and counts == {c: man["counts"][c] for c in R.KEYS}
    assert two == {"status": "already applied", "release": man["release"], "changed": 0} and again == counts


def test_health_and_error_log():
    h = requests.get(f"{API}/health/colleges", timeout=30).json()
    assert h["mode"] == "preview" and h["bundle"]
    before = R.DIR.parents[2] / "logs" / "college_errors.log"
    n = len(before.read_text().splitlines()) if before.exists() else 0
    r = requests.get(f"{API}/colleges/iit-bombay/section/no-such-section", headers={"X-Guest-Id": "g-secret-123"}, timeout=30)
    assert r.status_code == 404
    time.sleep(0.5)
    lines = before.read_text().splitlines()
    # P116 triage (env): in a parallel run other workers append to the same log, so find OUR line among the new ones
    mine = [x for x in lines[n:] if "/api/colleges/iit-bombay/section/no-such-section" in x]
    assert len(mine) == 1, lines[n:][-3:]
    last = json.loads(mine[0])
    assert set(last) == {"time", "method", "route", "path", "status", "error"} and last["status"] == 404
    assert last["route"] == "/api/colleges/{cid}/section/{key}" and not any("g-secret" in x for x in lines[n:])
    assert requests.get(f"{API}/colleges/test-max?cover=1", timeout=30).status_code == 200  # the preview keeps its fixtures
