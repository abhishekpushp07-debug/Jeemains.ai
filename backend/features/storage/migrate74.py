"""Phase 74c (REQ-7409..7414, 7420, 7437): copy the pipeline's saved pages and the college research files to Supabase
`research-cache`, verified by SHA-256, resumable and idempotent. Local copies are NEVER deleted here (REQ-7420).

  python -m features.storage.migrate74 fetch      # wc_harvest kind=fetch -> research-cache/fetch/<sha>.json.gz
  python -m features.storage.migrate74 colleges   # backend/data/colleges/research_cache/** -> research-cache/colleges/<rel>
  python -m features.storage.migrate74 verify     # full comparison: every recorded object re-read and re-hashed (Q-7401)

A fetch page is stored as gzip(mtime=0) of its canonical JSON {_id, url, value, status, blob, at, chapter}; its SHA-256 is the
hash of that JSON (the source), checked after a read-back + gunzip. The record (wc_harvest.supa = {path, sha256, gz_bytes, at})
is the checkpoint: a re-run skips verified pages, so a restart resumes where it stopped. At most 8 uploads at a time."""
import gzip
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from pymongo import MongoClient, UpdateOne

from . import supa

BUCKET = "research-cache"
COLLEGES = "/app/backend/data/colleges/research_cache"
FIELDS = ("_id", "url", "value", "status", "blob", "at", "chapter")
WORKERS = 8
PROGRESS = "/tmp/witcards/migrate74_progress.json"


def mdb():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def page_bytes(doc: dict) -> bytes:
    return json.dumps({k: doc.get(k) for k in FIELDS}, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str).encode()


def page_path(sha: str, prefix: str = "fetch") -> str:
    return f"{prefix}/{sha}.json.gz"


def copy_page(doc: dict, prefix: str = "fetch") -> dict | None:
    """Upload one page and verify it; the record to store, or None (left for the next run)."""
    raw = page_bytes(doc)
    sha = hashlib.sha256(raw).hexdigest()
    gz = gzip.compress(raw, mtime=0)
    path = page_path(sha, prefix)
    for _ in range(3):  # REQ-7412: a mismatch is re-uploaded
        if not supa.put(BUCKET, path, gz, "application/gzip"):
            continue
        back = supa.get(BUCKET, path)
        if back is not None and hashlib.sha256(gzip.decompress(back)).hexdigest() == sha:
            return {"path": path, "sha256": sha, "gz_bytes": len(gz), "at": datetime.now(timezone.utc).isoformat()}
    return None


def run_fetch(limit: int = 0, query: dict | None = None, coll: str = "wc_harvest", prefix: str = "fetch") -> dict:
    if not supa.configured():
        return {"skipped": "Supabase not configured"}
    W = mdb()[coll]
    q = {"kind": "fetch", "supa.sha256": {"$exists": False}, **(query or {})}
    todo = W.count_documents(q)
    done = failed = 0
    t0 = time.time()
    last = None  # _id-ranged pages, never one long cursor (a cursor idle > 30 min is reaped: CursorNotFound)
    with ThreadPoolExecutor(WORKERS) as ex:
        while True:
            page = list(W.find({**q, **({"_id": {"$gt": last}} if last is not None else {})}, {k: 1 for k in FIELDS}).sort("_id", 1).limit(512))
            if not page:
                break
            last = page[-1]["_id"]
            for i in range(0, len(page), 64):
                done, failed = _flush(W, ex, page[i:i + 64], done, failed, prefix)
            _progress({"todo": todo, "done": done, "failed": failed, "per_s": round(done / max(1, time.time() - t0), 1)})
            if limit and done >= limit:
                break
    out = {"todo_at_start": todo, "copied_verified": done, "failed": failed, "seconds": round(time.time() - t0)}
    _progress(out)
    return out


def _flush(W, ex, batch, done, failed, prefix):
    recs = list(ex.map(lambda d: copy_page(d, prefix), batch))
    ops = [UpdateOne({"_id": d["_id"]}, {"$set": {"supa": r}}) for d, r in zip(batch, recs) if r]
    if ops:
        W.bulk_write(ops, ordered=False)
    return done + len(ops), failed + sum(1 for r in recs if not r)


def _progress(d: dict) -> None:
    os.makedirs("/tmp/witcards", exist_ok=True)
    with open(PROGRESS + ".tmp", "w") as f:
        json.dump({**d, "at": datetime.now(timezone.utc).isoformat()}, f)
    os.replace(PROGRESS + ".tmp", PROGRESS)
    print("MIGRATE74", json.dumps(d), flush=True)


def run_colleges(root: str = COLLEGES, prefix: str = "colleges", coll: str = "storage_objects") -> dict:
    if not supa.configured():
        return {"skipped": "Supabase not configured"}
    S = mdb()[coll]
    files = [os.path.join(dp, f) for dp, _, fs in os.walk(root) for f in fs]
    have = {d["_id"]: d for d in S.find({"_id": {"$regex": f"^{prefix}/"}})}

    def one(p):
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        key = f"{prefix}/{rel}"
        st = os.stat(p)
        h = have.get(key)
        if h and h.get("size") == st.st_size and h.get("mtime") == int(st.st_mtime) and h.get("verified"):
            return key, None  # unchanged and already verified
        data = open(p, "rb").read()
        sha = supa.put_verified(BUCKET, key, data, "application/octet-stream")
        return key, sha and {"_id": key, "bucket": BUCKET, "sha256": sha, "size": st.st_size, "mtime": int(st.st_mtime), "verified": True,
                             "at": datetime.now(timezone.utc).isoformat(), "local": p}

    n = skipped = failed = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        for key, rec in ex.map(one, files):
            if rec is None and key in have:
                skipped += 1
            elif rec:
                S.replace_one({"_id": key}, rec, upsert=True)
                n += 1
            else:
                failed += 1
    return {"files": len(files), "copied_verified": n, "already_verified": skipped, "failed": failed,
            "bytes": sum(os.path.getsize(f) for f in files)}


def verify_all(sample: int = 0) -> dict:
    """Q-7401: every recorded object re-read from Supabase and re-hashed against the SOURCE (Mongo value / local file)."""
    db = mdb()
    ok = bad = missing = 0
    bad_ids = []
    def ranged():  # _id-ranged pages: no long-lived cursor
        last, n = None, 0
        while True:
            page = list(db["wc_harvest"].find({"kind": "fetch", "supa.sha256": {"$exists": True}, **({"_id": {"$gt": last}} if last is not None else {})},
                                              {**{k: 1 for k in FIELDS}, "supa": 1}).sort("_id", 1).limit(512))
            if not page:
                return
            last = page[-1]["_id"]
            for d in page:
                yield d
                n += 1
                if sample and n >= sample:
                    return
    cur = ranged()

    def chk(d):  # a remote-only row (new pages, REQ-7438) has no local text: its recorded hash is the source
        src = d["supa"]["sha256"] if "value" not in d else hashlib.sha256(page_bytes(d)).hexdigest()
        back = supa.get(BUCKET, d["supa"]["path"])
        if back is None:
            return "missing", d["_id"]
        return ("ok" if hashlib.sha256(gzip.decompress(back)).hexdigest() == src == d["supa"]["sha256"] else "bad"), d["_id"]

    # ex.map consumes its whole iterable up front (all page texts in RAM): feed it bounded batches instead
    with ThreadPoolExecutor(WORKERS) as ex:
        while True:
            batch = [d for _, d in zip(range(512), cur)]
            if not batch:
                break
            for r, i in ex.map(chk, batch):
                ok += r == "ok"
                bad += r == "bad"
                missing += r == "missing"
                if r != "ok" and len(bad_ids) < 20:
                    bad_ids.append(i)
            if (ok + bad + missing) % 5120 == 0:
                print("VERIFY74", json.dumps({"ok": ok, "bad": bad, "missing": missing}), flush=True)
    col_ok = col_bad = 0
    for rec in db["storage_objects"].find({"_id": {"$regex": "^colleges/"}}):
        back = supa.get(BUCKET, rec["_id"])
        local = open(rec["local"], "rb").read() if os.path.exists(rec["local"]) else None
        good = back is not None and local is not None and hashlib.sha256(back).hexdigest() == hashlib.sha256(local).hexdigest() == rec["sha256"]
        col_ok += good
        col_bad += not good
    return {"fetch_ok": ok, "fetch_bad": bad, "fetch_missing": missing, "bad_ids": bad_ids, "colleges_ok": col_ok, "colleges_bad": col_bad}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "fetch":
        print("MIGRATE74-DONE", json.dumps(run_fetch(int(sys.argv[2]) if len(sys.argv) > 2 else 0)), flush=True)
    elif what == "colleges":
        print("MIGRATE74-COLLEGES", json.dumps(run_colleges()), flush=True)
    elif what == "verify":
        print("MIGRATE74-VERIFY", json.dumps(verify_all(int(sys.argv[2]) if len(sys.argv) > 2 else 0)), flush=True)
    else:
        print(__doc__)
