"""Phase 74 (Supabase file storage, step 1). Isolated: Mongo writes only in <DB_NAME>_pytest; Supabase objects only under a
_test74/<tag>/ prefix, deleted at the end. Never touches live witcards / wc_harvest. Key values are never printed."""
import gzip
import hashlib
import json
import os
import random
import string
from datetime import datetime, timezone

import httpx
import pytest
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
from features.storage import backup74, migrate74, supa  # noqa: E402

TAG = "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
PFX = f"_test74/{TAG}"
TDB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"] + "_pytest"]
BASE = os.environ["SUPABASE_URL"].rstrip("/") + "/storage/v1"


@pytest.fixture(scope="module", autouse=True)
def cleanup():
    yield
    for b in ("research-cache", "backups", "witcards-media"):
        objs = []

        def walk(prefix):
            for e in supa.listing(b, prefix):
                p = f"{prefix}/{e['name']}" if prefix else e["name"]
                if e.get("id"):
                    objs.append(p)
                else:
                    walk(p)
        walk(PFX)
        supa.delete(b, objs)
    for c in ("wc_harvest", "job_runs", "job_locks", "backupsrc"):
        TDB[c].delete_many({"_id": {"$regex": TAG}})


def test_buckets_settings():
    s = supa.ensure_buckets()
    assert s["witcards-media"]["public"] is True and s["witcards-media"]["file_size_limit"] == 5 * 1024 * 1024
    assert set(s["witcards-media"]["allowed_mime_types"]) == {"image/webp", "image/png", "image/jpeg", "image/svg+xml"}
    assert s["research-cache"]["public"] is False and s["backups"]["public"] is False


def test_media_bucket_rejects_non_images_and_big_files():
    assert not supa.put("witcards-media", f"{PFX}/a.txt", b"hello", "text/plain")
    assert not supa.put("witcards-media", f"{PFX}/big.png", b"\x89PNG" + b"0" * (5 * 1024 * 1024 + 10), "image/png")


def test_private_buckets_refuse_anonymous_reads_and_all_writes():
    """Q-7404: 20 random private objects are not readable without the service-role key; anonymous writes are refused."""
    paths = []
    for b, prefix in (("research-cache", "fetch"), ("research-cache", "colleges"), ("backups", "preview/daily")):
        es = supa.listing(b, prefix, limit=200, max_items=200)  # P116 triage (env): research-cache grew to thousands; one page is enough
        files = [f"{prefix}/{e['name']}" for e in es if e.get("id")]
        if not files and es:  # a folder level: one level deeper
            sub = es[0]["name"]
            files = [f"{prefix}/{sub}/{e['name']}" for e in supa.listing(b, f"{prefix}/{sub}", limit=200) if e.get("id")]
        paths += [(b, p) for p in random.sample(files, min(7, len(files)))]
    paths = paths[:20]
    assert len(paths) >= 10, paths
    readable = 0
    for b, p in paths:
        for url in (f"{BASE}/object/public/{b}/{p}", f"{BASE}/object/{b}/{p}", f"{BASE}/object/authenticated/{b}/{p}"):
            readable += httpx.get(url, timeout=20).status_code == 200
    assert readable == 0
    for b in ("research-cache", "backups", "witcards-media"):
        r = httpx.post(f"{BASE}/object/{b}/{PFX}/anon.png", content=b"\x89PNG", headers={"Content-Type": "image/png"}, timeout=20)
        assert r.status_code in (400, 401, 403), (b, r.status_code)


def test_not_configured_is_one_log_line_and_no_crash(monkeypatch, capsys):
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    monkeypatch.setattr(supa, "_warned", set())
    monkeypatch.setattr(supa, "_client", None)
    assert supa.get("research-cache", "x") is None and supa.put("backups", "x", b"1") is False and supa.ensure_buckets() == {}
    assert migrate74.run_fetch() == {"skipped": "Supabase not configured"}
    out = capsys.readouterr().out
    assert out.count("Supabase not configured") == 1


def _seed(n=12):
    docs = [{"_id": f"{TAG}-{i:03d}", "kind": "fetch", "url": f"https://example.org/{TAG}/{i}", "value": f"<p>page {i} {TAG}</p>" * 50,
             "at": datetime.now(timezone.utc).isoformat(), "chapter": "test"} for i in range(n)]
    docs.append({"_id": f"{TAG}-404", "kind": "fetch", "url": "https://example.org/missing", "value": None, "status": 404, "chapter": "test"})
    TDB["wc_harvest"].insert_many(docs)
    return docs


def test_migration_verified_idempotent_resumable():
    docs = _seed()
    q = {"_id": {"$regex": f"^{TAG}-"}}
    TDB_name = TDB.name
    old = migrate74.mdb
    migrate74.mdb = lambda: MongoClient(os.environ["MONGO_URL"])[TDB_name]
    try:
        r1 = migrate74.run_fetch(query=q, prefix=f"{PFX}/fetch")
        assert r1["copied_verified"] == len(docs) and r1["failed"] == 0
        r2 = migrate74.run_fetch(query=q, prefix=f"{PFX}/fetch")  # a re-run skips verified pages (idempotent / resumes)
        assert r2["todo_at_start"] == 0 and r2["copied_verified"] == 0
        for d in TDB["wc_harvest"].find(q):  # every object's SHA-256 equals the source (Q-7401 on the test set)
            raw = gzip.decompress(supa.get("research-cache", d["supa"]["path"]))
            assert hashlib.sha256(raw).hexdigest() == hashlib.sha256(migrate74.page_bytes(d)).hexdigest() == d["supa"]["sha256"]
            assert json.loads(raw)["value"] == d["value"]
            assert d["value"] is None or "value" in d  # the local copy is still there (REQ-7420)
    finally:
        migrate74.mdb = old


def test_read_path_supabase_then_local_then_refetch(monkeypatch):
    from features.witcards.engine import core
    monkeypatch.setattr(core, "db", lambda: TDB)
    run = core.Run("test-74", 0.0)
    url = f"https://example.org/{TAG}/read"
    key = run._key("fetch", url, False)
    raw = migrate74.page_bytes({"_id": key, "url": url, "value": "FROM-SUPABASE"})
    sha = hashlib.sha256(raw).hexdigest()
    path = f"{PFX}/fetch/{sha}.json.gz"
    assert supa.put("research-cache", path, gzip.compress(raw, mtime=0), "application/gzip")
    TDB["wc_harvest"].insert_one({"_id": key, "kind": "fetch", "url": url, "value": "FROM-LOCAL", "supa": {"path": path, "sha256": sha}, "tag": TAG})
    assert run.fetch(url) == "FROM-SUPABASE"  # 1) research-cache first
    TDB["wc_harvest"].update_one({"_id": key}, {"$set": {"supa.path": f"{PFX}/fetch/missing.json.gz"}})
    assert run.fetch(url) == "FROM-LOCAL"  # 2) unreachable / missing -> the local copy, no crash
    TDB["wc_harvest"].update_one({"_id": key}, {"$unset": {"value": ""}})
    called = {}

    class R:
        status_code, text = 200, "FRESH"
    monkeypatch.setattr(core.requests, "get", lambda *a, **k: called.setdefault("n", R()))
    monkeypatch.setattr(run, "_allowed", lambda u: True)
    assert run.fetch(url) == "FRESH" and "n" in called  # 3) both missing -> the existing re-fetch ($0, no model call)
    TDB["wc_harvest"].delete_one({"_id": key})


def test_backup_lock_retries_and_alert(monkeypatch, tmp_path):
    monkeypatch.setattr(backup74, "mdb", lambda name=None: TDB)
    monkeypatch.setattr(backup74, "ALERTS", str(tmp_path / "alerts.log"))
    monkeypatch.setattr(backup74, "env_prefix", lambda: f"envtest-{TAG}")
    t = datetime(2026, 12, 21, 0, 0, tzinfo=timezone.utc)  # 05:30 IST
    jid = f"backup74:envtest-{TAG}:2026-12-21"
    TDB["job_locks"].insert_one({"_id": jid, "at": __import__("time").time()})
    assert backup74.tick(t, run=lambda d: {"collections": {}}) == "locked"  # another worker holds the lock: never twice
    TDB["job_locks"].delete_one({"_id": jid})

    def boom(d):
        raise RuntimeError("test failure")
    assert backup74.tick(t, run=boom) == "retry"
    assert backup74.tick(t.replace(minute=30), run=boom) == "waiting"  # < 1 h since the last try
    assert backup74.tick(t.replace(hour=1, minute=1), run=boom) == "retry"
    assert backup74.tick(t.replace(hour=2, minute=2), run=boom) == "failed"
    assert "Backup failed" in open(tmp_path / "alerts.log").read()
    assert backup74.tick(t.replace(hour=3, minute=3), run=boom) == "failed"  # no 4th try
    assert backup74.tick(datetime(2026, 12, 20, 20, 0, tzinfo=timezone.utc), run=boom) == "idle"  # 01:30 IST: before 03:00


def test_env_prefix(monkeypatch):
    monkeypatch.setenv("WITCARDS_ENV", "production")
    assert backup74.env_prefix() == "production"
    monkeypatch.setenv("WITCARDS_ENV", "weird")
    monkeypatch.setattr(backup74, "_preview_container", lambda: False)
    monkeypatch.delenv("preview_endpoint", raising=False)
    assert backup74.env_prefix() == "unknown-env"


def test_backup_and_restore_drill_round_trip(monkeypatch):
    """A small export of pytest-DB collections under the test prefix, then the restore drill compares counts and drops the scratch DB."""
    from bson import ObjectId
    TDB[f"backupsrc_{TAG}"].insert_many([{"_id": ObjectId(), "n": i, "at": datetime.now(timezone.utc), "tag": TAG} for i in range(250)])
    monkeypatch.setattr(backup74, "mdb", lambda name=None: TDB if name is None else MongoClient(os.environ["MONGO_URL"])[name])
    real_list = TDB.list_collection_names
    monkeypatch.setattr(type(TDB), "list_collection_names", lambda self: [c for c in real_list() if c.startswith(f"backupsrc_{TAG}")])
    man = backup74.export("2026-12-21", root=f"{PFX}/daily/2026-12-21")
    assert man["collections"][f"backupsrc_{TAG}"]["count"] == 250
    monkeypatch.setattr(supa, "listing", lambda b, p, limit=1000: [{"name": "2026-12-21"}])
    real_get = supa.get
    monkeypatch.setattr(supa, "get", lambda b, p, timeout=30.0, fresh=False: real_get(b, p.replace(f"envx/daily", f"{PFX}/daily"), fresh=fresh))
    res = backup74.drill(env="envx")
    assert res["counts_equal"] == res["collections"] == 1 and not res["differ"]
    assert res["scratch_dropped"] not in MongoClient(os.environ["MONGO_URL"]).list_database_names()
    TDB[f"backupsrc_{TAG}"].drop()


def test_new_pages_go_to_research_cache_only(monkeypatch):
    """REQ-7438..7440: a new page -> research-cache + an index row (no text); Commons keeps its licence spans; a failed upload
    keeps the text locally (supa_pending) for the retry."""
    from features.witcards.engine import core
    monkeypatch.setattr(core, "db", lambda: TDB)
    real_copy = migrate74.copy_page
    monkeypatch.setattr(migrate74, "copy_page", lambda d, prefix="fetch": real_copy(d, prefix=f"{PFX}/fetch"))
    run = core.Run("test-74", 0.0)
    u1, u2 = f"https://example.org/{TAG}/new", f"https://commons.wikimedia.org/wiki/File:{TAG}.png"
    k1, k2 = run._key("fetch", u1, False), run._key("fetch", u2, False)
    run.save_page(k1, u1, "NEW PAGE TEXT")
    run.save_page(k2, u2, '<span class="licensetpl_short">CC BY-SA 4.0</span>')
    r1, r2 = TDB["wc_harvest"].find_one({"_id": k1}), TDB["wc_harvest"].find_one({"_id": k2})
    assert "value" not in r1 and r1["remote_only"] and r1["supa"]["sha256"]
    assert r2["value"].startswith("<span") and not r2["remote_only"]
    assert run.fetch(u1) == "NEW PAGE TEXT"  # read back through the 74d path
    monkeypatch.setattr(migrate74, "copy_page", lambda d, prefix="fetch": None)  # Supabase down
    k3 = run._key("fetch", u1 + "/down", False)
    run.save_page(k3, u1 + "/down", "KEPT LOCALLY")
    r3 = TDB["wc_harvest"].find_one({"_id": k3})
    assert r3["value"] == "KEPT LOCALLY" and r3["supa_pending"] and "supa" not in r3
    TDB["wc_harvest"].delete_many({"_id": {"$in": [k1, k2, k3]}})
