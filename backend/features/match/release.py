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
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from bson import json_util
from pymongo import ReplaceOne, UpdateOne

from features.colleges import mode
from features.match.conflicts import CONFLICTS
from features.match.store import CHAPTERS, PACKS, SETS

DIR = Path(__file__).resolve().parents[2] / "data" / "match_release"
PORTAL = DIR / "portal.json"
LEDGER = "match_release_state"
FLAGS, FLAGS_LOG, EXAMS = "match_flags", "match_flags_log", ("JEE", "NEET")
JOPT = json_util.JSONOptions(json_mode=json_util.JSONMode.RELAXED, tz_aware=True, tzinfo=timezone.utc)
PAUSE_S = 0.03  # R1 fix: a short sleep between batches keeps a 250m-CPU pod's API responsive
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


SHIP_NEET = True  # P134 release flag: NEET's own Match content travels with the code; P139 (iteration_150): portal.json opens NEET


def export(db) -> dict:
    """preview only (sync pymongo): the current JEE Match content (+ NEET's own content since P134, portal OFF) -> data/match_release/"""
    DIR.mkdir(parents=True, exist_ok=True)
    chs = sorted(db[CHAPTERS].find({"exam": {"$in": ["JEE", "NEET"] if SHIP_NEET else ["JEE"]}}, {"_id": 0}), key=lambda d: d["chapter_id"])
    ids, hashes = [c["chapter_id"] for c in chs], sorted({c["content_hash"] for c in chs if c.get("content_hash")})
    packs = sorted(db[PACKS].find({"content_hash": {"$in": hashes}}, {"_id": 0}), key=lambda d: d["content_hash"])
    sets = sorted(db[SETS].find({"chapter_id": {"$in": ids}}, {"_id": 0}), key=lambda d: d["set_id"])
    conf = sorted(db[CONFLICTS].find({"chapter_id": {"$in": ids}}, {"_id": 0}), key=lambda d: d["pair_id"])  # phase 99: conflict pairs are content
    assert len(packs) == len(hashes), "a chapter names a pack that is missing"
    files = {}
    for name, docs, key in (("chapters", chs, "chapter_id"), ("packs", packs, "content_hash"), ("sets", sets, "set_id"), ("conflicts", conf, "pair_id")):
        files[name] = {"file": f"{name}.jsonl.gz", "key": key, "count": len(docs), "sha256": _write(DIR / f"{name}.jsonl.gz", [_line(d) for d in docs])}
    subjects: dict = {}
    neet: dict = {}
    for c in chs:
        if c.get("set_count"):
            tgt = neet if c.get("exam") == "NEET" else subjects
            tgt[c["subject"]] = tgt.get(c["subject"], 0) + 1
    release = "mr-" + _sha("".join(files[n]["sha256"] for n in sorted(files)))[:12]
    man = {"release": release, "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "exam": "JEE", "files": files,
           "dealable_chapters": dict(sorted(subjects.items())), "published_sets": sum(1 for s in sets if s.get("status") == "published" and s["chapter_id"].startswith("jee-")),
           "neet": {"dealable_chapters": dict(sorted(neet.items())),
                    "portal": "on" if PORTAL.exists() and (lambda w: w.get("NEET") and w.get("allow_neet"))(json.loads(PORTAL.read_text())) else "off",
                    "published_sets": sum(1 for s in sets if s.get("status") == "published" and s["chapter_id"].startswith("neet-"))}}
    (DIR / "manifest.json").write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    if not PORTAL.exists():
        PORTAL.write_text(json.dumps({"JEE": True, "NEET": False}) + "\n")
    return man


def _docs(name: str, m: dict, verify: bool = True):
    """stream (line sha, doc) pairs; the checksum is verified in a first streaming pass (R1 fix: never the whole file in memory)"""
    path = DIR / m["file"]
    if verify:
        h = hashlib.sha256()
        with gzip.open(path, "rb") as g:
            for chunk in iter(lambda: g.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != m["sha256"]:
            raise RuntimeError(f"match release {m['file']} failed its checksum")
    with gzip.open(path, "rb") as g:
        for ln in g:
            ln = ln.rstrip(b"\n")
            if ln:
                yield _sha(ln.decode("utf-8"))[:24], json_util.loads(ln, json_options=JOPT)


def check() -> dict:
    man = json.loads((DIR / "manifest.json").read_text())
    return {n: sum(1 for _ in _docs(n, m)) == m["count"] for n, m in man["files"].items()}


def _bulk(col, ops: list, size: int) -> int:
    n = 0
    for i in range(0, len(ops), size):
        r = col.bulk_write(ops[i:i + size], ordered=False)
        n += r.upserted_count
        time.sleep(PAUSE_S)
    return n


def older_than_db(db, man: dict, led: dict) -> str:
    """P118 (27 Dec incident: a start that wrongly thought it was production re-published the 22 Dec release over the P113
    fixes). A reason string when this release is older than what the database already holds, else "":
    - the last applied release (ledger) was exported after this one: an older release;
    - no export time in the ledger yet, and the database has a Match pack made after this release was exported: the
      database holds newer content than this release (in production every pack comes from a release, so packs are never
      newer than the release that brought them).
    WC_RELEASE_FORCE=1 overrides (owner decision, logged)."""
    if os.environ.get("WC_RELEASE_FORCE") == "1":
        return ""
    exp = man.get("exported_at") or ""
    if led.get("exported_at") and str(led["exported_at"]) > exp:
        return f"the database already has release {led.get('release')} exported {led['exported_at']}, newer than {man['release']} ({exp})"
    if not led.get("exported_at"):
        p = db[PACKS].find_one({"created_at": {"$gt": exp}}, {"_id": 0, "chapter_id": 1, "created_at": 1}, sort=[("created_at", -1)])
        if p:
            return f"the database has Match content newer than this release ({p['chapter_id']} pack {p['created_at']} > exported {exp})"
    return ""


def load(db) -> dict:
    """apply the release files to this database (production start; sync pymongo, run in a worker thread). Idempotent and
    resumable (packs insert-only; sets / chapters replace-on-differ); never deletes; player data untouched."""
    t0 = time.monotonic()
    man = json.loads((DIR / "manifest.json").read_text())
    led = db[LEDGER].find_one({"_id": "state"}) or {}
    shas = {k: dict(v) for k, v in (led.get("shas") or {}).items()}
    out = {"release": man["release"]}
    why = older_than_db(db, man, led)
    if why:  # P118 guard: never re-publish an older release over newer Match content
        log.warning("match release %s refused: %s", man["release"], why)
        return {**out, "refused": why}
    db[PACKS].create_index("content_hash", unique=True)
    db[SETS].create_index("set_id", unique=True)
    db[SETS].create_index([("chapter_id", 1), ("status", 1), ("level", 1), ("set_id", 1)])
    db[CHAPTERS].create_index("chapter_id", unique=True)
    have = set(db[PACKS].distinct("content_hash"))
    n, ops = 0, []
    for _, d in _docs("packs", man["files"]["packs"]):  # packs are large (up to ~1 MB): one small batch at a time
        if d["content_hash"] not in have:
            ops.append(UpdateOne({"content_hash": d["content_hash"]}, {"$setOnInsert": d}, upsert=True))
        if ops:  # one pack per write: a pack is up to ~1 MB of BSON to encode
            n += _bulk(db[PACKS], ops, 1)
            ops = []
            state["progress"] = {"packs_inserted": n}
    out["packs_inserted"] = n
    have_packs = set(db[PACKS].distinct("content_hash"))
    db[CONFLICTS].create_index("pair_id", unique=True)
    db[CONFLICTS].create_index([("a", 1), ("b", 1), ("active", 1)])
    for name, key, col in (("sets", "set_id", SETS), ("conflicts", "pair_id", CONFLICTS), ("chapters", "chapter_id", CHAPTERS)):
        if name not in man["files"]:
            continue  # a release from before phase 99 has no conflicts file
        led_c, ops, new, done = shas.get(name, {}), [], {}, 0
        for sha, d in _docs(name, man["files"][name]):
            if name == "chapters" and d.get("content_hash") not in have_packs:
                continue  # never point a chapter at a pack this database does not hold
            new[d[key]] = sha
            if led_c.get(d[key]) != sha:
                ops.append(ReplaceOne({key: d[key]}, d, upsert=True))
            if len(ops) >= 50:
                _bulk(db[col], ops, 50)
                done += len(ops)
                ops = []
                state["progress"] = {name: done}
        _bulk(db[col], ops, 50)
        out[f"{name}_replaced"] = done + len(ops)
        shas[name] = {**led_c, **new}
    out["portal"] = apply_portal(db, man["release"])
    db[LEDGER].update_one({"_id": "state"}, {"$set": {"release": man["release"], "exported_at": man["exported_at"], "shas": shas,
                                                      "applied_at": datetime.now(timezone.utc)}}, upsert=True)
    out["seconds"] = round(time.monotonic() - t0, 2)
    return out


def apply_portal(db, release: str) -> dict:
    want = json.loads(PORTAL.read_text())
    doc = db[FLAGS].find_one({"flag": "portal"}, {"_id": 0}) or {}
    now, changed = datetime.now(timezone.utc), {}
    for e in EXAMS:
        on = bool(want.get(e)) and (e != "NEET" or bool(want.get("allow_neet")))
        if bool(doc.get(e, False)) != on or e not in doc:
            changed[e] = on
            db[FLAGS_LOG].insert_one({"flag": "portal", "exam": e, "on": on, "by": f"release {release}: data/match_release/portal.json", "at": now})
    if changed:
        db[FLAGS].update_one({"flag": "portal"}, {"$set": {"flag": "portal", **changed, "updated_at": now, "updated_by": f"release {release}"}}, upsert=True)
    return {"changed": changed, "flags": {e: bool({**doc, **changed}.get(e, False)) for e in EXAMS}}


async def run(db=None) -> dict:
    """the server-start hook: production only, never raises (the app keeps serving; /api/health/content shows it).
    db: a SYNC pymongo database (default: a fresh client on this server's MONGO_URL / DB_NAME); the work runs in a thread."""
    if not mode.production() or not (DIR / "manifest.json").exists():
        state.update(status="skipped (preview)" if not mode.production() else "skipped (no release files)")
        return state
    state.update(status="loading", started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    try:
        if db is None:
            from features.match.store import sync_db
            db = sync_db()
        res = await asyncio.to_thread(load, db)
        state.update(res, status="refused" if res.get("refused") else "ok", progress=None, finished_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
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
