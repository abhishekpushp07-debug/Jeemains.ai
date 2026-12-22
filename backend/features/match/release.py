"""Phase 98 R1 (root, 22 Dec): the Match JEE content release - how Match reaches production ($0, no secrets, no HTTP writes).

Production runs its own managed MongoDB (features.colleges.mode: a non-localhost MONGO_URL), so nothing written on the preview
reaches it unless it travels with the code. This module exports the JEE Match content to backend/data/match_release/ and, on a
PRODUCTION server start (background, after the app is up), loads it:
  packs     insert-only by content_hash (old packs stay, so old rounds still replay);
  sets      replaced by set_id only when the bundle copy's sha differs from the last one this loader applied (ledger);
  chapters  replaced by chapter_id the same way, and only once the pack its content_hash names is present;
  portal    data/match_release/portal.json -> the match_flags doc, logged to match_flags_log when it changes.
Idempotent: a restart with the same files changes 0 documents. It never deletes and never touches player data (sessions, stats,
rewards, learning). On the PREVIEW it does nothing: the preview database is the source and the portal CLI stays in charge.
NEET: only JEE chapters are exported, and NEET is forced off unless portal.json also says "allow_neet": true (W18).

    cd /app/backend && python -m features.match.release export      # preview: rebuild the files from the preview DB
    python -m features.match.release check                           # sha256 of every file against manifest.json
Rollback: set portal.json to {"JEE": false, "NEET": false} and Deploy (or the platform's Rollback)."""
import asyncio
import gzip
import hashlib
import io
import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from bson import json_util
from pymongo import ReplaceOne, UpdateOne

from features.colleges import mode
from features.match.store import CHAPTERS, PACKS, SETS

DIR = Path(__file__).resolve().parents[2] / "data" / "match_release"
PORTAL = DIR / "portal.json"
LEDGER = "match_release_state"
FLAGS, FLAGS_LOG, EXAMS = "match_flags", "match_flags_log", ("JEE", "NEET")
JOPT = json_util.JSONOptions(json_mode=json_util.JSONMode.RELAXED, tz_aware=True, tzinfo=timezone.utc)
log = logging.getLogger("match.release")
state: dict = {"status": "idle"}


def _line(d: dict) -> str:
    return json_util.dumps(d, sort_keys=True, ensure_ascii=False, json_options=JOPT)


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _write(path: Path, lines: list) -> str:
    raw = ("\n".join(lines) + "\n").encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:  # mtime 0: the same content gives the same bytes
        g.write(raw)
    path.write_bytes(buf.getvalue())
    return hashlib.sha256(raw).hexdigest()


def export(db) -> dict:
    """preview only (sync pymongo): the current JEE Match content -> data/match_release/"""
    DIR.mkdir(parents=True, exist_ok=True)
    chs = sorted(db[CHAPTERS].find({"exam": "JEE"}, {"_id": 0}), key=lambda d: d["chapter_id"])
    ids, hashes = [c["chapter_id"] for c in chs], sorted({c["content_hash"] for c in chs if c.get("content_hash")})
    packs = sorted(db[PACKS].find({"content_hash": {"$in": hashes}}, {"_id": 0}), key=lambda d: d["content_hash"])
    sets = sorted(db[SETS].find({"chapter_id": {"$in": ids}}, {"_id": 0}), key=lambda d: d["set_id"])
    assert len(packs) == len(hashes), "a chapter names a pack that is missing"
    files = {}
    for name, docs, key in (("chapters", chs, "chapter_id"), ("packs", packs, "content_hash"), ("sets", sets, "set_id")):
        files[name] = {"file": f"{name}.jsonl.gz", "key": key, "count": len(docs), "sha256": _write(DIR / f"{name}.jsonl.gz", [_line(d) for d in docs])}
    subjects: dict = {}
    for c in chs:
        if c.get("set_count"):
            subjects[c["subject"]] = subjects.get(c["subject"], 0) + 1
    release = "mr-" + _sha("".join(files[n]["sha256"] for n in sorted(files)))[:12]
    man = {"release": release, "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "exam": "JEE", "files": files,
           "dealable_chapters": dict(sorted(subjects.items())), "published_sets": sum(1 for s in sets if s.get("status") == "published")}
    (DIR / "manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    if not PORTAL.exists():
        PORTAL.write_text(json.dumps({"JEE": True, "NEET": False}) + "\n")
    return man


def _docs(name: str, m: dict):
    raw = gzip.open(DIR / m["file"], "rb").read()
    if hashlib.sha256(raw).hexdigest() != m["sha256"]:
        raise RuntimeError(f"match release {m['file']} failed its checksum")
    for ln in raw.decode("utf-8").splitlines():
        if ln:
            yield _sha(ln)[:24], json_util.loads(ln, json_options=JOPT)


def check() -> dict:
    man = json.loads((DIR / "manifest.json").read_text())
    return {n: sum(1 for _ in _docs(n, m)) == m["count"] for n, m in man["files"].items()}


async def load(db) -> dict:
    """apply the release files to this database (production start). Idempotent; never deletes; player data untouched."""
    t0 = time.monotonic()
    man = json.loads((DIR / "manifest.json").read_text())
    led = await db[LEDGER].find_one({"_id": "state"}) or {}
    shas = {k: dict(v) for k, v in (led.get("shas") or {}).items()}
    out = {"release": man["release"]}
    await db[PACKS].create_index("content_hash", unique=True)
    await db[SETS].create_index("set_id", unique=True)
    await db[SETS].create_index([("chapter_id", 1), ("status", 1), ("level", 1), ("set_id", 1)])
    await db[CHAPTERS].create_index("chapter_id", unique=True)
    ops = [UpdateOne({"content_hash": d["content_hash"]}, {"$setOnInsert": d}, upsert=True) for _, d in _docs("packs", man["files"]["packs"])]
    n = 0
    for i in range(0, len(ops), 20):  # packs are large (up to ~1 MB): small batches
        n += (await db[PACKS].bulk_write(ops[i:i + 20], ordered=False)).upserted_count
    out["packs_inserted"] = n
    have_packs = set(await db[PACKS].distinct("content_hash"))
    for name, key in (("sets", "set_id"), ("chapters", "chapter_id")):
        led_c, ops, new = shas.get(name, {}), [], {}
        for sha, d in _docs(name, man["files"][name]):
            if name == "chapters" and d.get("content_hash") not in have_packs:
                continue  # never point a chapter at a pack this database does not hold
            new[d[key]] = sha
            if led_c.get(d[key]) != sha:
                ops.append(ReplaceOne({key: d[key]}, d, upsert=True))
        for i in range(0, len(ops), 500):
            await db[name == "sets" and SETS or CHAPTERS].bulk_write(ops[i:i + 500], ordered=False)
        out[f"{name}_replaced"] = len(ops)
        shas[name] = {**led_c, **new}
    out["portal"] = await apply_portal(db, man["release"])
    await db[LEDGER].update_one({"_id": "state"}, {"$set": {"release": man["release"], "shas": shas, "applied_at": datetime.now(timezone.utc)}}, upsert=True)
    out["seconds"] = round(time.monotonic() - t0, 2)
    return out


async def apply_portal(db, release: str) -> dict:
    want = json.loads(PORTAL.read_text())
    doc = await db[FLAGS].find_one({"flag": "portal"}, {"_id": 0}) or {}
    now, changed = datetime.now(timezone.utc), {}
    for e in EXAMS:
        on = bool(want.get(e)) and (e != "NEET" or bool(want.get("allow_neet")))
        if bool(doc.get(e, False)) != on or e not in doc:
            changed[e] = on
            await db[FLAGS_LOG].insert_one({"flag": "portal", "exam": e, "on": on, "by": f"release {release}: data/match_release/portal.json", "at": now})
    if changed:
        await db[FLAGS].update_one({"flag": "portal"}, {"$set": {"flag": "portal", **changed, "updated_at": now, "updated_by": f"release {release}"}}, upsert=True)
    return {"changed": changed, "flags": {e: bool({**doc, **changed}.get(e, False)) for e in EXAMS}}


async def run(db) -> dict:
    """the server-start hook: production only, never raises (the app keeps serving; /api/health/content shows it)"""
    if not mode.production() or not (DIR / "manifest.json").exists():
        state.update(status="skipped (preview)" if not mode.production() else "skipped (no release files)")
        return state
    state.update(status="loading", started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    try:
        state.update(await load(db), status="ok", finished_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        log.warning("match release: %s", {k: v for k, v in state.items() if k != "status"})
    except Exception as e:  # noqa: BLE001
        state.update(status=f"error: {type(e).__name__}: {e}")
        log.exception("match release failed")
    return state


def main(argv: list) -> int:
    from features.match.store import sync_db
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "export":
        print(json.dumps(export(sync_db()), indent=1))
    elif cmd == "check":
        r = check()
        print(r)
        return 0 if all(r.values()) else 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
