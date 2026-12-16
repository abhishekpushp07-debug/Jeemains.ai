"""Phase 43c JRN-593..597, 601: release bundle, loader on scratch DBs, production-mode server, error log.
Scratch DBs are named tscheck_p43c_* and never touch the preview DB."""
import asyncio, gzip, json, os, shutil, subprocess, sys, time, uuid
from pathlib import Path

import httpx
import pytest
from motor.motor_asyncio import AsyncIOMotorClient

sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from features.colleges import release as R  # noqa: E402

API = "http://localhost:8001/api"
SUF = uuid.uuid4().hex[:8]
PILOTS = ["iit-bombay", "nit-trichy", "vellore-institute-of-technology-vellore", "aiims-delhi-new-delhi",
          "madras-medical-college-and-government-general-hospital-chenn"]
TESTS = ["test-engineering", "test-medical", "test-max", "test-v3"]
STATE = {}


LOOP = asyncio.new_event_loop()


def run(coro):
    return LOOP.run_until_complete(coro)


def call(fn):
    async def _():
        return await fn()
    return run(_())


def db(name):
    async def mk():
        return AsyncIOMotorClient(config.MONGO_URL)[f"tscheck_p43c_{name}_{SUF}"]
    return run(mk())


def copy_bundle(name):
    d = Path("/tmp") / f"tscheck_p43c_{name}_{SUF}"
    shutil.copytree(R.DIR, d)
    return d


def test_release_export_manifest():
    c = R.check()
    assert c["ok"], c["why"]
    man = c["manifest"]
    assert man["counts"]["colleges"] == 382 and man["counts"]["keys_in_test_folders"] == 0
    ids = [d["id"] for d in R._read_docs(R.DIR / "colleges.jsonl.gz")]
    assert len(ids) == 382
    assert set(PILOTS) <= set(ids)
    assert not (set(TESTS) & set(ids)) and not any(i.startswith("test-") for i in ids)
    for coll in ("college_images", "college_story_images", "college_drawings"):
        for d in R._read_docs(R.DIR / f"{coll}.jsonl.gz"):
            if d.get("college_id", "").startswith("test-"):
                continue
            for k in ("key_full", "key_mid", "key_thumb"):
                assert "/test-" not in (d.get(k) or ""), (coll, d.get(k))
    for name, f in man["files"].items():
        assert R._sha((R.DIR / name).read_bytes()) == f["sha256"]


def test_loader_idempotent_newer_tampered():
    man = R.check()["manifest"]
    d1 = db("empty")
    first = run(R.apply(d1, pictures=False))
    assert first["status"] == "applied"

    async def counts(d):
        return {c: await d[c].count_documents({}) for c in R.KEYS}
    got = run(counts(d1))
    assert got == {c: man["counts"][c] for c in R.KEYS}, got
    second = run(R.apply(d1, pictures=False))
    assert second["status"] == "already applied" and second["changed"] == 0
    assert run(counts(d1)) == got
    # newer IITB version kept
    d2 = db("newer")
    call(lambda: d2["college_stories"].insert_one({"college_id": "iit-bombay", "story": "about", "version": 99, "live": True,
                                          "file": "tscheck-newer", "data": {"format": "college.v3", "tabs": []}}))
    r2 = run(R.apply(d2, pictures=False))
    assert r2["status"] == "applied" and r2["kept_newer_in_db"] >= 1
    live = call(lambda: d2["college_stories"].find_one({"college_id": "iit-bombay", "story": "about", "live": True}))
    assert live["version"] == 99
    # tampered
    t = copy_bundle("tampered")
    p = t / "college_stories.jsonl.gz"
    b = bytearray(p.read_bytes()); b[len(b) // 2] ^= 1; p.write_bytes(bytes(b))
    d3 = db("tampered")
    r3 = run(R.apply(d3, t))
    assert r3["status"] == "refused" and "sha256" in r3["why"]
    assert call(lambda: d3["colleges"].count_documents({})) == 0 and call(lambda: d3["college_stories"].count_documents({})) == 0


def test_missing_picture_key_then_production_server():
    m = copy_bundle("missing")
    p = m / "college_story_images.jsonl.gz"
    docs = R._read_docs(p)
    gone = None
    for x in docs:
        if x["college_id"] == "iit-bombay" and x["story"] == "campus" and x.get("live"):
            gone = x["key_full"] = x["key_full"].replace(".webp", "-tscheck-missing.webp")
            break
    assert gone
    gz = gzip.compress("".join(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for x in docs).encode(), mtime=0)
    p.write_bytes(gz)
    man = json.loads((m / "manifest.json").read_text())
    man["files"][p.name]["sha256"] = R._sha(gz)
    man["bundle_sha256"] = R._sha("".join(f"{n}:{f['sha256']}" for n, f in sorted(man["files"].items())).encode())
    man["release"] = "r-" + man["bundle_sha256"][:16]
    (m / "manifest.json").write_text(json.dumps(man, indent=1))
    d4 = db("missing")
    r4 = run(R.apply(d4, m))
    assert r4["status"] == "applied"
    assert gone in (r4.get("missing_picture_keys") or []), r4.get("missing_picture_keys")
    rec = call(lambda: d4["college_story_images"].find_one({"key_full": gone}))
    assert rec["live"] is False and rec["missing"] is True
    # production-mode server on that scratch DB
    env = {**os.environ, "DB_NAME": d4.name, "COLLEGES_MODE": "production"}
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--port", "8093"], cwd="/app/backend", env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        base = "http://localhost:8093/api"
        for _ in range(90):
            try:
                if httpx.get(f"{base}/health/colleges", timeout=3).status_code == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        h = httpx.get(f"{base}/health/colleges", timeout=10).json()
        assert h["mode"] == "production" and "applied" in h and "last_run" in h
        for t in ("test-engineering", "test-max", "test-medical", "test-v3"):
            assert httpx.get(f"{base}/colleges/{t}", timeout=20).status_code == 404
            assert httpx.get(f"{base}/colleges/{t}?cover=1", timeout=20).status_code == 404
        idx = httpx.get(f"{base}/colleges/index", timeout=30).text
        assert '"test-' not in idx
        for pid in PILOTS:
            assert httpx.get(f"{base}/colleges/{pid}?cover=1", timeout=30).status_code == 200, pid
        campus = httpx.get(f"{base}/colleges/iit-bombay", timeout=30).text
        assert gone not in campus and "tscheck-missing" not in campus
        STATE["prod_ok"] = True
    finally:
        srv.kill(); srv.wait(10)


def test_error_log_unknown_section():
    log = Path("/app/backend/logs/college_errors.log")
    before = log.read_text().count("\n") if log.exists() else 0
    key = f"tscheck-nosection-{SUF}"
    r = httpx.get(f"{API}/colleges/iit-bombay/section/{key}", headers={"Authorization": "Bearer tscheck-secret"}, timeout=20)
    assert r.status_code == 404 and "detail" in r.json()
    time.sleep(0.5)
    lines = [l for l in log.read_text().splitlines()[before - 1 if before else 0:] if key in l]
    assert len(lines) == 1, lines
    rec = json.loads(lines[0])
    assert set(rec) == {"time", "method", "route", "path", "status", "error"}, rec
    assert rec["status"] == 404 and rec["route"] == "/api/colleges/{cid}/section/{key}"
    assert "tscheck-secret" not in lines[0] and "127.0.0.1" not in lines[0]
