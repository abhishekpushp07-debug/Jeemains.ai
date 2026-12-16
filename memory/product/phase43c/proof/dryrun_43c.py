"""Phase 43c pocket b proof (REQ-1079..1086, Q-431/432, JRN-594..597): the deploy dry-run, in scratch databases on the
preview's Mongo server (never the preview database itself; scratch databases are left in place, nothing is dropped).
 1. empty scratch DB, load the bundle -> counts equal to the manifest; load again -> "already applied", 0 changes
    (every collection's content hash identical before / after the second load).
 2. a DB that already has a NEWER IIT Bombay About version -> it stays live (never downgrade).
 3. a tampered bundle (one byte of one file changed) -> refused, nothing written.
 4. a bundle with one picture key that is not in object storage -> reported, that record off live (missing: true).
 5. a production-mode server (COLLEGES_MODE=production) on DB 4: test colleges 404, index without test rows, the 5 pilots
    open, the missing-key college shows the honest fallback.
    cd /app/backend && python3 /app/memory/product/phase43c/proof/dryrun_43c.py"""
import asyncio, gzip, hashlib, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, "/app/backend")
from core import config  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402
from features.colleges import release as R  # noqa: E402

HERE = Path(__file__).parent
TS = time.strftime("%Y%m%d%H%M%S")
cli = AsyncIOMotorClient(config.MONGO_URL)
PILOT = ["iit-bombay", "nit-trichy", "vellore-institute-of-technology-vellore", "aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"]


async def digest(db) -> dict:
    out = {}
    for coll in R.KEYS:
        docs = sorted([json.dumps({k: v for k, v in d.items() if k != "_id"}, sort_keys=True, default=str) async for d in db[coll].find({})])
        out[coll] = (len(docs), hashlib.sha256("\n".join(docs).encode()).hexdigest()[:16])
    return out


def copy_bundle(name: str) -> Path:
    d = Path("/tmp") / f"release_{name}_{TS}"
    shutil.copytree(R.DIR, d)
    return d


def rewrite(d: Path, coll: str, fn) -> None:
    """Change one file's documents and write a CONSISTENT manifest (a valid bundle with different data)."""
    p = d / f"{coll}.jsonl.gz"
    docs = fn(R._read_docs(p))
    gz = gzip.compress("".join(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for x in docs).encode(), mtime=0)
    p.write_bytes(gz)
    man = json.loads((d / "manifest.json").read_text())
    man["files"][p.name]["sha256"] = R._sha(gz)
    man["bundle_sha256"] = R._sha("".join(f"{n}:{f['sha256']}" for n, f in sorted(man["files"].items())).encode())
    man["release"] = "r-" + man["bundle_sha256"][:16]
    (d / "manifest.json").write_text(json.dumps(man, indent=1))


async def main():
    out = {}
    man = R.check()["manifest"]
    # 1. empty scratch DB, twice
    db1 = cli[f"scratch_43c_dryrun_{TS}"]
    first = await R.apply(db1)
    counts = {c: await db1[c].count_documents({}) for c in R.KEYS}
    live = {f"{c}_live": await db1[c].count_documents({"live": True}) for c in R.VERSIONED}
    want = {c: man["counts"][c] for c in R.KEYS}
    want_live = {f"{c}_live": man["counts"][f"{c}_live"] for c in R.VERSIONED}
    d1 = await digest(db1)
    second = await R.apply(db1)
    d2 = await digest(db1)
    out["q432"] = {"db": db1.name, "first_status": first["status"], "counts": counts, "manifest": want, "counts_equal": counts == want,
                   "live_equal": live == want_live, "live": live, "missing_keys_first_load": len(first.get("missing_picture_keys") or []),
                   "pictures_checked": first.get("pictures_checked"), "first_seconds": first.get("seconds"),
                   "second_status": second["status"], "second_changed": second["changed"], "second_identical": d1 == d2,
                   "tests_in_db": await db1["colleges"].count_documents({"id": {"$regex": "^test-"}})}
    # 2. newer IIT Bombay About in the DB
    db2 = cli[f"scratch_43c_newer_{TS}"]
    await db2["college_stories"].insert_one({"college_id": "iit-bombay", "story": "about", "version": 99, "live": True, "file": "newer-in-db", "imported_at": "2026-12-31", "data": {"format": "college.v3", "tabs": []}})
    r2 = await R.apply(db2, pictures=False)
    keep = await db2["college_stories"].find_one({"college_id": "iit-bombay", "story": "about", "live": True}, {"_id": 0, "version": 1})
    out["never_downgrade"] = {"status": r2["status"], "kept_newer_in_db": r2["kept_newer_in_db"], "live_about_version": keep["version"]}
    # 3. tampered bundle
    t = copy_bundle("tampered")
    p = t / "college_stories.jsonl.gz"
    b = bytearray(p.read_bytes()); b[len(b) // 2] ^= 0x01; p.write_bytes(bytes(b))
    db3 = cli[f"scratch_43c_tampered_{TS}"]
    r3 = await R.apply(db3, t)
    out["tampered"] = {"status": r3["status"], "why": r3.get("why"), "colleges_written": await db3["colleges"].count_documents({}), "stories_written": await db3["college_stories"].count_documents({})}
    # 4. one missing picture key (IIT Bombay campus, first live photo)
    m = copy_bundle("missing")
    gone = {}

    def drop_key(docs):
        for x in docs:
            if x["college_id"] == "iit-bombay" and x["story"] == "campus" and x.get("live"):
                gone["key"] = x["key_full"] = x["key_full"].replace(".webp", "-not-in-storage.webp")
                break
        return docs
    rewrite(m, "college_story_images", drop_key)
    db4 = cli[f"scratch_43c_missing_{TS}"]
    r4 = await R.apply(db4, m)
    rec = await db4["college_story_images"].find_one({"key_full": gone["key"]}, {"_id": 0, "live": 1, "missing": 1})
    out["missing_key"] = {"status": r4["status"], "reported": gone["key"] in (r4.get("missing_picture_keys") or []), "record": rec,
                          "reported_count": len(r4.get("missing_picture_keys") or [])}
    # 5. a production-mode server on DB 4
    env = {**os.environ, "DB_NAME": db4.name, "COLLEGES_MODE": "production"}
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--port", "8079"], cwd="/app/backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        base = "http://127.0.0.1:8079/api"
        for _ in range(120):
            try:
                urllib.request.urlopen(base + "/health/colleges", timeout=5); break
            except Exception:
                time.sleep(1)

        def code(u):
            try:
                return urllib.request.urlopen(base + u, timeout=60).status
            except urllib.error.HTTPError as e:
                return e.code
        probe = {u: code(u) for u in ["/colleges/test-engineering", "/colleges/test-max", "/colleges/test-medical", "/colleges/test-v3",
                                      "/colleges/test-max/section/campus", "/colleges/test-engineering?cover=1"]}
        idx = {s: json.loads(urllib.request.urlopen(f"{base}/colleges/index?stream={s}", timeout=60).read())["colleges"] for s in ("engineering", "medical")}
        pilots = {c: code(f"/colleges/{c}?cover=1") for c in PILOT}
        camp = json.loads(urllib.request.urlopen(f"{base}/colleges/iit-bombay/section/campus", timeout=60).read())
        health = json.loads(urllib.request.urlopen(base + "/health/colleges", timeout=30).read())
        out["production_server"] = {"mode": health["mode"], "applied": health["applied"], "test_college_status": probe,
                                    "index_rows": {s: len(v) for s, v in idx.items()}, "index_test_rows": sum(1 for v in idx.values() for r in v if r["id"].startswith("test-")),
                                    "pilots": pilots, "iitb_campus_pictures": [p.get("full", "")[-40:] for p in camp.get("pictures", [])],
                                    "missing_key_served": any(gone["key"].split("/")[-1] in (p.get("full") or "") for p in camp.get("pictures", []))}
    finally:
        srv.terminate()
    out["q431_bundle_test_colleges"] = sum(1 for d in R._read_docs(R.DIR / "colleges.jsonl.gz") if d["id"].startswith("test-")) + \
        sum(1 for c in ("college_stories", "college_sections", "college_story_images", "college_images") for d in R._read_docs(R.DIR / f"{c}.jsonl.gz") if str(d.get("college_id", "")).startswith("test-"))
    out["q431_production_served"] = sum(1 for s in out["production_server"]["test_college_status"].values() if s != 404) + out["production_server"]["index_test_rows"]
    (HERE / "dryrun_43c.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, default=str)[:3000])


asyncio.run(main())
