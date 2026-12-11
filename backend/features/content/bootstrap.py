"""First-start content fill for a fresh database (deploy). Reads only data/bundle/ (checked in with the app):
verifies each file's sha256 against manifest.json, then inserts the documents that are missing by their key.
Update-only: it never overwrites, edits or deletes a stored document, so running it on every start is safe.
It also checks the static files (Rank data, avatars, squad art, Rapid Fire art) against their recorded checksums."""
import asyncio
import gzip
import hashlib
import json
import logging
from pathlib import Path

from pymongo import ASCENDING, UpdateOne
from pymongo.errors import OperationFailure

from core.db import get_db

BACKEND = Path(__file__).resolve().parents[2]
BUNDLE = BACKEND / "data" / "bundle"
log = logging.getLogger("bootstrap")
state: dict = {"status": "pending", "inserted": {}, "files_ok": None}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


async def fill() -> dict:
    db = get_db()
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
        if await db[name].count_documents({}) >= m["count"]:
            state["inserted"][name] = 0
            continue
        docs = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line]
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
    try:
        await fill()
        state["status"] = "ok"
    except Exception as e:  # the app keeps serving; /api/health/content shows the problem
        state["status"] = f"error: {e}"
        log.exception("bootstrap failed")


def start() -> asyncio.Task:
    return asyncio.create_task(run())
