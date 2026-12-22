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
import json
import logging
from pathlib import Path

import time
from datetime import datetime, timezone

from bson import json_util
from pymongo import ASCENDING, ReplaceOne, UpdateOne
from pymongo.errors import OperationFailure

from core.db import get_db

BACKEND = Path(__file__).resolve().parents[2]
BUNDLE = BACKEND / "data" / "bundle"
log = logging.getLogger("bootstrap")
state: dict = {"status": "pending", "inserted": {}, "resynced_hash": {}, "files_ok": None, "progress": None}
LEDGER = "content_release_state"
JOPT = json_util.JSONOptions(json_mode=json_util.JSONMode.RELAXED, tz_aware=True, tzinfo=timezone.utc)


def _loads(line: str) -> dict:
    return json_util.loads(line, json_options=JOPT)  # plain JSON reads the same; R1 files keep dates as {"$date": …}


async def resync_hash(db, name: str, key: str, raw: bytes) -> int:
    """production: replace / insert every document whose bundle line changed since the last apply; never delete"""
    led = (await db[LEDGER].find_one({"_id": name}) or {}).get("shas") or {}
    new, ops, n = {}, [], 0
    for ln in raw.decode("utf-8").splitlines():
        if not ln:
            continue
        sha = hashlib.sha256(ln.encode("utf-8")).hexdigest()[:24]
        d = _loads(ln)
        k = str(d[key])
        new[k] = sha
        if led.get(k) != sha:
            ops.append(ReplaceOne({key: d[key]}, d, upsert=True))
        if len(ops) >= 500:
            await db[name].bulk_write(ops, ordered=False)
            n += len(ops)
            ops = []
            state["progress"] = {"collection": name, "applied": n}
    if ops:
        await db[name].bulk_write(ops, ordered=False)
        n += len(ops)
    await db[LEDGER].update_one({"_id": name}, {"$set": {"shas": {**led, **new}, "at": datetime.now(timezone.utc)}}, upsert=True)
    if n:
        log.warning("bootstrap: %s re-applied %d documents from the bundle", name, n)
    return n


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _mark(d: dict) -> str:
    """When the Phase 33 sync last changed, hid, held or released this card ("" = never)."""
    wc = d.get("wc") or {}
    return max((wc.get("synced") or {}).get("at") or "", (wc.get("removed") or {}).get("at") or "")


async def resync(col, raw: bytes) -> int:
    """Phase 33: a database filled before a sync apply has old copies of the cards that apply changed, hid or held.
    Replace exactly those whose bundle copy is newer (by wc.synced.at / wc.removed.at), insert any missing; content
    cards only, never user data. Idempotent: once replaced, the marks are equal and nothing more happens."""
    docs = [d for d in (json.loads(line) for line in raw.decode("utf-8").splitlines() if line) if _mark(d)]
    have = {d["id"]: _mark(d) async for d in col.find({"id": {"$in": [d["id"] for d in docs]}}, {"_id": 0, "id": 1, "wc.synced": 1, "wc.removed": 1})}
    ops = [ReplaceOne({"id": d["id"]}, d, upsert=True) for d in docs if _mark(d) > have.get(d["id"], "")]
    for i in range(0, len(ops), 1000):
        await col.bulk_write(ops[i:i + 1000], ordered=False)
    if ops:
        log.warning("bootstrap: content_cards re-applied %d synced cards", len(ops))
    return len(ops)


async def fill() -> dict:
    from features.colleges import mode
    db = get_db()
    prod = mode.production()
    manifest = json.loads((BUNDLE / "manifest.json").read_text())
    for name, m in manifest["collections"].items():
        raw = gzip.open(BUNDLE / m["file"], "rb").read()
        if hashlib.sha256(raw).hexdigest() != m["sha256"]:
            raise RuntimeError(f"content bundle {m['file']} failed its checksum")
        for ix in m["indexes"]:
            try:
                await db[name].create_index([(k, ASCENDING if v == 1 else v) for k, v in ix["keys"]], unique=ix["unique"], name=ix.get("name"))
            except OperationFailure as e:
                if e.code not in (85, 86):  # 85/86: the same index already exists under another name: fine
                    raise
        if name == "content_cards" and m.get("sync_mark"):
            state["resynced"] = await resync(db[name], raw)
        if m.get("resync") == "hash" and prod:
            state["resynced_hash"][name] = await resync_hash(db, name, m["key"], raw)
            state["inserted"][name] = 0
            continue
        if await db[name].count_documents({}) >= m["count"]:
            state["inserted"][name] = 0
            continue
        docs = [_loads(line) for line in raw.decode("utf-8").splitlines() if line]
        key, added = m["key"], 0
        for i in range(0, len(docs), 1000):  # insert only what is missing; never touch a stored document
            res = await db[name].bulk_write([UpdateOne({key: d[key]}, {"$setOnInsert": d}, upsert=True) for d in docs[i:i + 1000]], ordered=False)
            added += res.upserted_count
        state["inserted"][name] = added
        log.warning("bootstrap: %s +%d (now %d)", name, added, await db[name].count_documents({}))
    files = json.loads((BUNDLE / "files.json").read_text())
    bad = [p for p, h in files.items() if not (BACKEND / p).exists() or _sha(BACKEND / p) != h]
    state["files_ok"] = not bad
    if bad:
        log.error("bootstrap: %d data/static files missing or changed, e.g. %s", len(bad), bad[:3])
    return state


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
