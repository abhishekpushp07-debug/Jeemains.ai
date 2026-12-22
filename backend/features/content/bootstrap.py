"""First-start content fill for a fresh database (deploy). Reads only data/bundle/ (checked in with the app):
verifies each file's sha256 against manifest.json, then inserts the documents that are missing by their key.
It never deletes a stored document, so running it on every start is safe.
It also checks the static files (Rank data, avatars, squad art, Rapid Fire art) against their recorded checksums.

Phase 98 R1 (root, 22 Dec): collections whose manifest entry says "resync": "hash" (witcards, story_rings, webimg_block - content
only, never student data) are kept equal to the bundle on a PRODUCTION server (features.colleges.mode): a document is replaced when
its bundle line's sha differs from the one this loader last applied (ledger content_release_state), inserted when missing, never
deleted. Old ids keep working through the cards' aliases. On the preview the database is the source, so only the insert-missing
rule runs (as before). The whole fill runs in the background after the app is up (server lifespan); state shows the progress."""
import asyncio
import gzip
import hashlib
import asyncio
import json
import logging
from pathlib import Path

import time
from datetime import datetime, timezone

from bson import json_util
from pymongo import ASCENDING, ReplaceOne, UpdateOne
from pymongo.errors import OperationFailure


BACKEND = Path(__file__).resolve().parents[2]
BUNDLE = BACKEND / "data" / "bundle"
log = logging.getLogger("bootstrap")
state: dict = {"status": "pending", "inserted": {}, "resynced_hash": {}, "files_ok": None, "progress": None}
LEDGER = "content_release_state"
JOPT = json_util.JSONOptions(json_mode=json_util.JSONMode.RELAXED, tz_aware=True, tzinfo=timezone.utc)


BATCH, BATCH_BYTES, PAUSE_S = 50, 128 * 1024, 0.03  # R1 fix: small batches (BSON encoding holds the GIL) and a short sleep keep a 250m-CPU pod's API responsive


def _loads(line) -> dict:
    return json_util.loads(line, json_options=JOPT)  # plain JSON reads the same; R1 files keep dates as {"$date": …}


def _sdb():
    """the loader's own sync client: all parsing and writes run in a worker thread, never on the event loop"""
    from pymongo import MongoClient

    from core.config import DB_NAME, MONGO_URL
    return MongoClient(MONGO_URL, serverSelectionTimeoutMS=20000)[DB_NAME]


def _lines(path: Path):
    """stream a .jsonl.gz line by line (bytes); the file is never held in memory whole"""
    with gzip.open(path, "rb") as g:
        for ln in g:
            ln = ln.rstrip(b"\n")
            if ln:
                yield ln


def _gz_sha(path: Path) -> str:
    h = hashlib.sha256()
    with gzip.open(path, "rb") as g:
        for chunk in iter(lambda: g.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _flush(col, ops: list) -> int:
    if not ops:
        return 0
    col.bulk_write(ops, ordered=False)
    time.sleep(PAUSE_S)
    return len(ops)


def _save_ledger(db, name: str, pend: dict) -> None:
    if pend:
        now = datetime.now(timezone.utc)
        db[LEDGER].bulk_write([UpdateOne({"_id": f"{name}|{k}"}, {"$set": {"c": name, "sha": v, "at": now}}, upsert=True) for k, v in pend.items()], ordered=False)


def resync_hash(db, name: str, key: str, path: Path) -> int:
    """production: replace / insert every document whose bundle line changed since the last apply; never delete.
    Resumable: the ledger (one row per document: _id "<collection>|<key>", sha) is saved after every batch, so a restart
    mid-load continues where it stopped; replace-on-differ is idempotent."""
    db[LEDGER].create_index([("c", ASCENDING)], name="by_collection")
    led = {d["_id"].split("|", 1)[1]: d["sha"] for d in db[LEDGER].find({"c": name}, {"sha": 1})}
    ops, pend, n, size = [], {}, 0, 0
    for ln in _lines(path):
        sha = hashlib.sha256(ln).hexdigest()[:24]
        d = _loads(ln)
        k = str(d[key])
        if led.get(k) != sha:
            ops.append(ReplaceOne({key: d[key]}, d, upsert=True))
            pend[k] = sha
            size += len(ln)
        if len(ops) >= BATCH or size >= BATCH_BYTES:  # big documents (Stories rings) go a few at a time
            size = 0
            n += _flush(db[name], ops)
            _save_ledger(db, name, pend)
            ops, pend = [], {}
            state["progress"] = {"collection": name, "applied": n}
    n += _flush(db[name], ops)
    _save_ledger(db, name, pend)
    if n:
        log.warning("bootstrap: %s re-applied %d documents from the bundle", name, n)
    return n


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mark(d: dict) -> str:
    """When the Phase 33 sync last changed, hid, held or released this card ("" = never)."""
    wc = d.get("wc") or {}
    return max((wc.get("synced") or {}).get("at") or "", (wc.get("removed") or {}).get("at") or "")


def resync(col, path: Path) -> int:
    """Phase 33: a database filled before a sync apply has old copies of the cards that apply changed, hid or held.
    Replace exactly those whose bundle copy is newer (by wc.synced.at / wc.removed.at), insert any missing; content
    cards only, never user data. Idempotent: once replaced, the marks are equal and nothing more happens. (R1: streamed.)"""
    n, batch = 0, []

    def apply(batch):
        have = {d["id"]: _mark(d) for d in col.find({"id": {"$in": [d["id"] for d in batch]}}, {"_id": 0, "id": 1, "wc.synced": 1, "wc.removed": 1})}
        return _flush(col, [ReplaceOne({"id": d["id"]}, d, upsert=True) for d in batch if _mark(d) > have.get(d["id"], "")])
    size = 0
    for ln in _lines(path):
        d = _loads(ln)
        if _mark(d):
            batch.append(d)
            size += len(ln)
        if len(batch) >= BATCH or size >= BATCH_BYTES:
            size = 0
            n += apply(batch)
            batch = []
            state["progress"] = {"collection": col.name, "resynced": n}
    if batch:
        n += apply(batch)
    if n:
        log.warning("bootstrap: content_cards re-applied %d synced cards", n)
    return n


def fill_sync(db) -> dict:
    from features.colleges import mode
    prod = mode.production()
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    for name, m in manifest["collections"].items():
        path = BUNDLE / m["file"]
        if _gz_sha(path) != m["sha256"]:
            raise RuntimeError(f"content bundle {m['file']} failed its checksum")
        for ix in m["indexes"]:
            try:
                db[name].create_index([(k, ASCENDING if v == 1 else v) for k, v in ix["keys"]], unique=ix["unique"], name=ix.get("name"))
            except OperationFailure as e:
                if e.code not in (85, 86):  # 85/86: the same index already exists under another name: fine
                    raise
        if name == "content_cards" and m.get("sync_mark"):
            state["resynced"] = resync(db[name], path)
        if m.get("resync") == "hash" and prod:
            state["resynced_hash"][name] = resync_hash(db, name, m["key"], path)
            state["inserted"][name] = 0
            continue
        if db[name].count_documents({}) >= m["count"]:
            state["inserted"][name] = 0
            continue
        key, added, ops, size = m["key"], 0, [], 0
        for ln in _lines(path):  # insert only what is missing; never touch a stored document
            d = _loads(ln)
            ops.append(UpdateOne({key: d[key]}, {"$setOnInsert": d}, upsert=True))
            size += len(ln)
            if len(ops) >= BATCH or size >= BATCH_BYTES:
                size = 0
                added += db[name].bulk_write(ops, ordered=False).upserted_count
                ops = []
                time.sleep(PAUSE_S)
                state["progress"] = {"collection": name, "inserted": added}
        if ops:
            added += db[name].bulk_write(ops, ordered=False).upserted_count
        state["inserted"][name] = added
        log.warning("bootstrap: %s +%d (now %d)", name, added, db[name].count_documents({}))
    files = json.loads((BUNDLE / "files.json").read_text())
    bad = [p for p, h in files.items() if not (BACKEND / p).exists() or _sha(BACKEND / p) != h]
    state["files_ok"] = not bad
    if bad:
        log.error("bootstrap: %d data/static files missing or changed, e.g. %s", len(bad), bad[:3])
    return state


async def fill() -> dict:
    return await asyncio.to_thread(fill_sync, _sdb())


async def run() -> None:
    t0 = time.monotonic()
    state.update(status="loading", started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    try:
        await fill()
        state["status"] = "ok"
    except Exception as e:  # the app keeps serving; /api/health/content shows the problem
        state["status"] = f"error: {e}"
        log.exception("bootstrap failed")
    state.update(progress=None, seconds=round(time.monotonic() - t0, 2), finished_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    log.warning("bootstrap: %s in %.1f s %s", state["status"], state["seconds"], {"inserted": state["inserted"], "resynced_hash": state["resynced_hash"]})


def start() -> asyncio.Task:
    return asyncio.create_task(run())
