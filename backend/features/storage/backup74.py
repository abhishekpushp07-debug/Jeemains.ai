"""Phase 74e (REQ-7421..7429): daily MongoDB backup to Supabase `backups`, through the app's own export code (no mongodump).

Every collection of DB_NAME is exported as canonical Extended JSON lines (bson.json_util: ObjectId / dates / bytes survive a
restore), gzip, in parts of <= 150 MB raw. The saved web-page text (wc_harvest kind=fetch `value`, now in research-cache) is the
only thing left out; kind=ai paid replies are included. Layout: backups/<env>/daily/<IST date>/<collection>.<nnn>.jsonl.gz plus
manifest.json (count per collection, SHA-256 + count per file), uploaded LAST so a folder without a manifest is incomplete.
env: WITCARDS_ENV (preview | production) if set, else "preview" when this is the preview container, else "unknown-env" - so
one environment never writes into the other's folder. Retention: the newest 14 dates + the newest 8 Sundays.
Schedule (start_loop, backend lifespan): from 03:00 IST, one run a day; a Mongo lock means only one worker runs it; a failure
is retried up to 3 times an hour apart, then the lane alert "Backup failed" (data/witcards_watchdog.log).

  python -m features.storage.backup74 run            # back up now (today's IST date)
  python -m features.storage.backup74 drill [date]   # restore into a scratch DB, compare counts, drop it (REQ-7427)"""
import asyncio
import gzip
import hashlib
import io
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

from bson import json_util
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError

from . import supa

BUCKET = "backups"
IST = timezone(timedelta(hours=5, minutes=30))
PART_RAW = 150 * 1024 * 1024
ALERTS = "/app/backend/data/witcards_watchdog.log"
OPTS = json_util.JSONOptions(json_mode=json_util.JSONMode.CANONICAL)


def env_prefix() -> str:
    e = os.environ.get("WITCARDS_ENV", "").strip().lower()
    if e in ("preview", "production"):
        return e
    # iteration_151 (12-31 backup incident): the deployed app ships the repo's mobile/.env too, so the packager check said
    # "preview" in production and its daily dump overwrote preview/daily/<date>/ files. The managed (non-localhost) MongoDB
    # is checked FIRST: a deployed backend is "production" whatever its files say.
    from features.colleges import mode  # R1: the deployed app is told apart by its managed (non-localhost) MongoDB, no secret needed
    if mode.production():
        return "production"
    if os.environ.get("preview_endpoint") or _preview_container():
        return "preview"
    return "unknown-env"


def verify(date: str, env: str | None = None) -> list:
    """iteration_151: every part of a backup still matches its manifest SHA-256. Returns the bad paths ([] = good)."""
    env = env or env_prefix()
    raw = supa.get(BUCKET, f"{env}/daily/{date}/manifest.json", fresh=True)
    if raw is None:
        return ["manifest.json missing"]
    bad = []
    for meta in json.loads(raw)["collections"].values():
        for p in meta["parts"]:
            data = supa.get(BUCKET, p["path"], timeout=120, fresh=True)
            if data is None or hashlib.sha256(data).hexdigest() != p["sha256"]:
                bad.append(p["path"])
    return bad


def _preview_container() -> bool:
    """The preview pod runs the Expo dev server: its protected mobile/.env points the packager at *.preview.emergentagent.com.
    A deployed backend has no Metro dev server, so it never matches (set WITCARDS_ENV=production there)."""
    try:
        for ln in open("/app/mobile/.env"):
            if ln.startswith("EXPO_PACKAGER_PROXY_URL=") and ".preview.emergentagent.com" in ln:
                return True
    except OSError:
        pass
    return False


def mdb(name: str | None = None):
    return MongoClient(os.environ["MONGO_URL"])[name or os.environ["DB_NAME"]]


def _doc_out(coll: str, d: dict) -> dict:
    if coll == "wc_harvest" and d.get("kind") == "fetch":
        d.pop("value", None)  # the page text lives in research-cache (d["supa"] says where)
    return d


def export(date: str, root: str | None = None) -> dict:
    """Export + upload one backup; returns the manifest. Raises on any failure (the scheduler retries)."""
    if not supa.configured():
        raise RuntimeError("Supabase not configured")
    db = mdb()
    root = root or f"{env_prefix()}/daily/{date}"
    man = {"format": "witcards.mongo.backup.v1", "env": root.split("/")[0], "date": date, "db": "DB_NAME",
           "made_at": datetime.now(timezone.utc).isoformat(), "collections": {}}
    for coll in sorted(c for c in db.list_collection_names() if not c.startswith("system.")):
        parts, n_all, part, buf, raw = [], 0, 0, io.BytesIO(), 0
        gz = gzip.GzipFile(fileobj=buf, mode="wb", mtime=0)

        def ship():
            nonlocal buf, gz, raw, part
            gz.close()
            data = buf.getvalue()
            path = f"{root}/{coll}.{part:03d}.jsonl.gz"
            sha = supa.put_verified(BUCKET, path, data, "application/gzip", cache="no-cache")
            if not sha:
                raise RuntimeError(f"upload failed: {coll} part {part}")
            parts.append({"path": path, "sha256": sha, "bytes": len(data), "count": cnt[0]})
            part += 1
            buf, raw, cnt[0] = io.BytesIO(), 0, 0
            gz = gzip.GzipFile(fileobj=buf, mode="wb", mtime=0)

        cnt = [0]
        for d in db[coll].find({}, batch_size=500):
            line = (json_util.dumps(_doc_out(coll, d), json_options=OPTS) + "\n").encode()
            gz.write(line)
            raw += len(line)
            cnt[0] += 1
            n_all += 1
            if raw >= PART_RAW:
                ship()
        if cnt[0] or not parts:
            ship()
        man["collections"][coll] = {"count": n_all, "parts": parts}
    body = json.dumps(man, indent=1).encode()
    if not supa.put_verified(BUCKET, f"{root}/manifest.json", body, "application/json", cache="no-cache"):
        raise RuntimeError("manifest upload failed")
    return man


def retention(env: str | None = None) -> list:
    """Keep the newest 14 backup dates + the newest 8 Sunday dates; delete the rest. Returns the dates removed."""
    env = env or env_prefix()
    dates = sorted({e["name"] for e in supa.listing(BUCKET, f"{env}/daily/") if not e.get("id") and len(e["name"]) == 10}, reverse=True)
    keep = set(dates[:14]) | set([d for d in dates if datetime.strptime(d, "%Y-%m-%d").weekday() == 6][:8])
    gone = [d for d in dates if d not in keep]
    for d in gone:
        files = [f"{env}/daily/{d}/{e['name']}" for e in supa.listing(BUCKET, f"{env}/daily/{d}/") if e.get("id")]
        supa.delete(BUCKET, files)
    return gone


# ---------- schedule: once a day from 03:00 IST, locked, 3 tries an hour apart ----------
def _alert(msg: str) -> None:
    with open(ALERTS, "a") as f:
        f.write(time.strftime("%Y-%m-%dT%H:%M:%S+00:00 ", time.gmtime()) + msg + "\n")


def tick(now: datetime | None = None, run=export) -> str:
    """One scheduler step (also the unit-testable core). Returns what it did."""
    now = (now or datetime.now(timezone.utc)).astimezone(IST)
    if now.hour < 3 or not supa.configured():
        return "idle"
    date, env = now.strftime("%Y-%m-%d"), env_prefix()
    J = mdb()["job_runs"]
    jid = f"backup74:{env}:{date}"
    job = J.find_one({"_id": jid}) or {}
    if job.get("state") in ("done", "failed"):
        return job["state"]
    if job.get("tries", 0) and (now.timestamp() - job.get("last_try", 0)) < 3600:
        return "waiting"
    try:  # the lock: one worker per run, even with several backend workers
        mdb()["job_locks"].insert_one({"_id": jid, "at": time.time()})
    except DuplicateKeyError:  # a released row (released_at set) or a stale lock (crashed worker) is free; taken atomically
        free = {"_id": jid, "$or": [{"released_at": {"$exists": True}}, {"at": {"$lt": time.time() - 3 * 3600}}]}
        if not mdb()["job_locks"].update_one(free, {"$set": {"at": time.time()}, "$unset": {"released_at": ""}}).modified_count:
            return "locked"
    tries = job.get("tries", 0) + 1
    J.update_one({"_id": jid}, {"$set": {"tries": tries, "last_try": now.timestamp(), "state": "running"}}, upsert=True)
    try:
        man = run(date)
        if run is export:  # iteration_151: a write race during the dump fails the try (retried; alert after 3)
            bad = verify(date, env)
            if bad:
                raise RuntimeError(f"verify: {len(bad)} part(s) differ, first {bad[0]}")
            prev = (now - timedelta(days=1)).strftime("%Y-%m-%d")  # and yesterday's set must still be intact (overwrite check)
            if supa.get(BUCKET, f"{env}/daily/{prev}/manifest.json") is not None and (pbad := verify(prev, env)):
                _alert(f"LANE-ALERT backup: Backup {env} {prev} no longer matches its manifest ({len(pbad)} part(s), first {pbad[0]})")
        gone = retention(env) if run is export else []
        if run is export:
            archive_copy()  # REQ-7428: new / changed checkpoints ride along with the daily backup
        J.update_one({"_id": jid}, {"$set": {"state": "done", "collections": len(man["collections"]), "removed": gone,
                                             "manifest": f"{BUCKET}/{env}/daily/{date}/manifest.json"}})
        return "done"
    except Exception as e:  # noqa: BLE001 - every failure is counted and retried
        state = "failed" if tries >= 3 else "retry"
        J.update_one({"_id": jid}, {"$set": {"state": state, "error": f"{type(e).__name__}: {str(e)[:160]}"}})
        if state == "failed":
            _alert(f"LANE-ALERT backup: Backup failed ({env} {date}) after 3 tries: {type(e).__name__}")
        return state
    finally:
        mdb()["job_locks"].update_one({"_id": jid}, {"$set": {"released_at": time.time()}})  # released, never deleted


def start_loop() -> None:
    async def loop():
        while True:
            try:
                await asyncio.to_thread(tick)
            except Exception as e:  # noqa: BLE001 - the backend never stops for a backup problem
                print("BACKUP74 loop warning:", type(e).__name__, flush=True)
            await asyncio.sleep(300)
    asyncio.get_event_loop().create_task(loop())


# ---------- restore drill ----------
def drill(date: str | None = None, env: str | None = None) -> dict:
    env = env or env_prefix()
    if not date:
        dates = sorted({e["name"] for e in supa.listing(BUCKET, f"{env}/daily/") if not e.get("id")}, reverse=True)
        date = next((d for d in dates if supa.get(BUCKET, f"{env}/daily/{d}/manifest.json")), None)
    man = json.loads(supa.get(BUCKET, f"{env}/daily/{date}/manifest.json", fresh=True))
    scratch = f"scratch_restoredrill_{int(time.time())}"
    sdb = mdb(scratch)
    res, same = {}, 0
    try:
        for coll, meta in man["collections"].items():  # one collection at a time, dropped after its count check (low disk)
            n = 0
            for p in meta["parts"]:
                data = supa.get(BUCKET, p["path"], fresh=True)
                if data is None or hashlib.sha256(data).hexdigest() != p["sha256"]:
                    raise RuntimeError(f"{p['path']}: missing or SHA-256 differs")
                docs = [json_util.loads(ln) for ln in gzip.decompress(data).decode().splitlines() if ln]
                for i in range(0, len(docs), 1000):
                    sdb[coll].insert_many(docs[i:i + 1000], ordered=False)
                n += len(docs)
            got = sdb[coll].count_documents({})
            res[coll] = [meta["count"], got]
            same += got == meta["count"]
            sdb[coll].drop()
    finally:
        MongoClient(os.environ["MONGO_URL"]).drop_database(scratch)
    return {"date": date, "env": env, "collections": len(res), "counts_equal": same,
            "differ": {c: v for c, v in res.items() if v[0] != v[1]}, "scratch_dropped": scratch}


# ---------- 74f: the checkpoint archive + completed lane checkpoints -> backups/archive/ (local copies kept) ----------
P62 = "/app/memory/product/phase62"


def archive_copy() -> dict:
    """REQ-7428: ckpt_archive_20261219.tar.gz and every lane checkpoint file (*.ckpt.json) in phase62, verified by SHA-256;
    recorded in storage_objects (archive/<name>); an unchanged, verified file is skipped on the next run."""
    if not supa.configured():
        return {"skipped": "Supabase not configured"}
    S = mdb()["storage_objects"]
    names = sorted(n for n in os.listdir(P62) if n.endswith(".ckpt.json") or n.startswith("ckpt_archive_"))
    n = skipped = failed = 0
    for name in names:
        p, key = f"{P62}/{name}", f"archive/phase62/{name}"
        st = os.stat(p)
        h = S.find_one({"_id": key}) or {}
        if h.get("verified") and h.get("size") == st.st_size and h.get("mtime") == int(st.st_mtime):
            skipped += 1
            continue
        sha = supa.put_verified(BUCKET, key, open(p, "rb").read(), "application/octet-stream")
        if not sha:
            failed += 1
            continue
        S.replace_one({"_id": key}, {"_id": key, "bucket": BUCKET, "sha256": sha, "size": st.st_size, "mtime": int(st.st_mtime),
                                     "verified": True, "local": p, "at": datetime.now(timezone.utc).isoformat()}, upsert=True)
        n += 1
    return {"files": len(names), "copied_verified": n, "already_verified": skipped, "failed": failed}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        m = export(datetime.now(IST).strftime("%Y-%m-%d"))
        print("BACKUP74", json.dumps({"env": m["env"], "date": m["date"], "collections": len(m["collections"]),
                                      "docs": sum(c["count"] for c in m["collections"].values()),
                                      "bytes": sum(p["bytes"] for c in m["collections"].values() for p in c["parts"])}))
    elif cmd == "archive":
        print("ARCHIVE74", json.dumps(archive_copy()))
    elif cmd == "drill":
        print("DRILL74", json.dumps(drill(sys.argv[2] if len(sys.argv) > 2 else None)))
    else:
        print(__doc__)
