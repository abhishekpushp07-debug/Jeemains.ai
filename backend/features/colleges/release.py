"""Phase 43c (REQ-1077..1086, Q-431/432): the checked college release bundle, and its once-only loader.

    cd /app/backend && python -m features.colleges.release export          # preview DB -> data/colleges/release/
    cd /app/backend && python -m features.colleges.release check           # manifest + sha256 of every file
    cd /app/backend && python -m features.colleges.release load DB_NAME    # apply to that database (same Mongo server)

Export: every non-test college (the fixtures test-* are left out, REQ-1078) with ALL its section / story versions (the
`live` flag is the version pointer), its picture records (keys into object storage; pictures are never copied) and the
shared drawings. Files are sorted, gzip'd with mtime 0 and listed in manifest.json with counts and sha256, so the same
data always gives the same bundle; the release id is the hash of the file hashes.

Loader (server start, in the background, `start()`; or `load`): one `college_releases` lookup when this release is
already applied (REQ-1080, nothing else runs). Otherwise it checks every sha256 (a mismatch applies NOTHING and records
the reason, REQ-1082), then: inserts missing colleges, section / story versions and picture records; moves a section's
live pointer only UP (a bundle's older version never replaces a newer one in the database, REQ-1081); never deletes or
overwrites a document (REQ-1085). Then it asks object storage for every live picture key (HEAD); a missing key is
reported, and that picture record is taken off live (`missing: true`, never deleted) so the viewer shows its honest
photo fallback instead of a broken image (REQ-1083)."""
import asyncio
import datetime as dt
import gzip
import hashlib
import json
import logging
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from features.colleges import mode, storage

DIR = Path(__file__).resolve().parents[2] / "data" / "colleges" / "release"
FORMAT = "college-release.v1"
RELEASES = "college_releases"
# collection -> the fields that make a document unique (its key)
PICTURE_COLLS = ("college_images", "college_story_images", "college_drawings")  # Phase 55
KEYS = {"colleges": ("id",), "college_sections": ("college_id", "section", "version"), "college_stories": ("college_id", "story", "version"),
        "college_images": ("college_id", "slot", "key_full"), "college_story_images": ("college_id", "story", "key_full"), "college_drawings": ("key_full",)}
VERSIONED = {"college_sections": "section", "college_stories": "story"}
# Phase 50 (REQ-1173): versioned data files the server reads, shipped (and sha256-checked) in the same bundle
DATA = Path(__file__).resolve().parents[2] / "data" / "colleges"
DATA_FILES = {"neet_mcc_2025.json.gz": "neet/mcc_2025.json", "medical_copy.json.gz": "templates/medical_copy.json",
              "medical_fees.json.gz": "medical_fees.json"}  # Phase 51: the verified official fee documents
PICTURES = {"college_images": "slot", "college_story_images": "story"}
log = logging.getLogger("college_release")
_last: dict = {"status": "not run"}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _key(coll: str, d: dict) -> tuple:
    return tuple(d.get(k) for k in KEYS[coll])


# ---------- export ----------
def export(db, out: Path = DIR) -> dict:
    """db: a pymongo (sync) database. Writes the bundle; returns the manifest."""
    out.mkdir(parents=True, exist_ok=True)
    test = lambda d: mode.is_test(d["id"]) or d.get("test_data") is True  # an id "test-..." or the fixtures' own test_data mark
    colleges = sorted((d for d in db["colleges"].find({}, {"_id": 0}) if not test(d)), key=lambda d: d["id"])
    ids = {c["id"] for c in colleges}
    left_out = sorted(d["id"] for d in db["colleges"].find({}, {"_id": 0, "id": 1, "test_data": 1}) if test(d))
    files, counts = {}, {}
    for coll in KEYS:
        docs = colleges if coll == "colleges" else [d for d in db[coll].find({}, {"_id": 0}) if coll == "college_drawings" or d.get("college_id") in ids]
        from features.colleges import photos
        if photos.OFF:  # Phase 55: a release carries no picture records and no Campus (photos-only) story versions
            docs = [] if coll in PICTURE_COLLS else [d for d in docs if not (coll == "college_stories" and d.get("story") == "campus")]
        docs.sort(key=lambda d: json.dumps(_key(coll, d), default=str))
        raw = "".join(json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str) + "\n" for d in docs).encode()
        name = f"{coll}.jsonl.gz"
        gz = gzip.compress(raw, mtime=0)
        (out / name).write_bytes(gz)
        files[name] = {"collection": coll, "count": len(docs), "sha256": _sha(gz), "bytes": len(gz)}
        counts[coll] = len(docs)
        if coll in VERSIONED:
            counts[f"{coll}_live"] = sum(1 for d in docs if d.get("live"))
            counts[f"{coll}_colleges"] = len({d["college_id"] for d in docs})
    for name, rel_path in DATA_FILES.items():
        raw = (DATA / rel_path).read_bytes()
        gz = gzip.compress(raw, mtime=0)
        (out / name).write_bytes(gz)
        meta = json.loads(raw)
        files[name] = {"data": rel_path, "version": meta.get("version") or meta.get("format"), "sha256": _sha(gz), "bytes": len(gz),
                       "source_sha256": _sha(raw), **({"rows": len(meta["rows"])} if "rows" in meta else {})}
    keys = 0
    for coll in ("college_images", "college_story_images", "college_drawings"):
        for d in _read_docs(out / f"{coll}.jsonl.gz"):
            keys += sum(1 for k in ("key_full", "key_mid", "key_thumb") if d.get(k))
    counts["picture_keys"] = keys
    # REQ-1078: no picture of a real college may live in a test college's folder (43b re-homed them; this proves it)
    counts["keys_in_test_folders"] = sum(1 for coll in ("college_images", "college_story_images") for d in _read_docs(out / f"{coll}.jsonl.gz")
                                         for k in ("key_full", "key_mid", "key_thumb") if "/test-" in str(d.get(k) or ""))
    counts["versions"] = counts["college_sections"] + counts["college_stories"]
    rel = "r-" + _sha("".join(f"{n}:{f['sha256']}" for n, f in sorted(files.items())).encode())[:16]
    man = {"format": FORMAT, "release": rel, "exported_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "counts": counts, "files": files, "test_colleges_left_out": left_out,
           "bundle_sha256": _sha("".join(f"{n}:{f['sha256']}" for n, f in sorted(files.items())).encode())}
    old = json.loads((out / "manifest.json").read_text()) if (out / "manifest.json").exists() else {}
    if old.get("bundle_sha256") == man["bundle_sha256"]:
        man["exported_at"] = old.get("exported_at", man["exported_at"])  # same data: same manifest, byte for byte
    (out / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    return man


def _read_docs(p: Path) -> list:
    return [json.loads(line) for line in gzip.decompress(p.read_bytes()).decode("utf-8").splitlines() if line]


# ---------- check ----------
def check(src: Path = DIR) -> dict:
    """-> {"ok": bool, "why": str, "manifest": {...}}: format, every file's sha256, the bundle hash, no test college."""
    mp = src / "manifest.json"
    if not mp.exists():
        return {"ok": False, "why": "no release bundle (manifest.json missing)"}
    man = json.loads(mp.read_text())
    if man.get("format") != FORMAT:
        return {"ok": False, "why": f"unknown format {man.get('format')!r}", "manifest": man}
    for name, f in man["files"].items():
        p = src / name
        if not p.exists():
            return {"ok": False, "why": f"{name} missing", "manifest": man}
        if _sha(p.read_bytes()) != f["sha256"]:
            return {"ok": False, "why": f"sha256 mismatch: {name}", "manifest": man}
    if _sha("".join(f"{n}:{f['sha256']}" for n, f in sorted(man["files"].items())).encode()) != man.get("bundle_sha256"):
        return {"ok": False, "why": "sha256 mismatch: bundle_sha256", "manifest": man}
    for name, f in man["files"].items():  # Phase 50: a shipped data file is the one the server reads
        if f.get("data") and (DATA / f["data"]).exists() and _sha((DATA / f["data"]).read_bytes()) != f["source_sha256"]:
            return {"ok": False, "why": f"data file differs from the bundle: {f['data']}", "manifest": man}
    return {"ok": True, "why": "every sha256 matches", "manifest": man}


# ---------- load ----------
async def apply(db, src: Path = DIR, pictures: bool = True) -> dict:
    """db: a motor database. Idempotent; see the module doc."""
    t0 = asyncio.get_running_loop().time()
    c = check(src)
    if not c["ok"]:
        res = {"status": "refused", "why": c["why"], "release": (c.get("manifest") or {}).get("release"), "changed": 0}
        log.warning("college release refused: %s", c["why"])
        return await _record(db, res, store=bool(res["release"]))
    man = c["manifest"]
    done = await db[RELEASES].find_one({"_id": man["release"], "status": "applied"}, {"_id": 1})
    if done:
        res = {"status": "already applied", "release": man["release"], "changed": 0}
        _last.clear(); _last.update({**res, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})  # health shows it; no write
        return res
    bundle = {coll: _read_docs(src / f"{coll}.jsonl.gz") for coll in KEYS}
    from features.colleges import photos
    if photos.OFF:  # Phase 55 (owner order): an older release never re-adds picture records or photo tabs a newer version removed
        for coll in PICTURE_COLLS:
            bundle[coll] = []
        bundle["college_stories"] = [d for d in bundle["college_stories"] if d.get("story") != "campus"]
    tests = [d["id"] for d in bundle["colleges"] if mode.is_test(d["id"])]
    if tests:  # never let a test college in, whatever the bundle says
        return await _record(db, {"status": "refused", "why": f"test-marked colleges in the bundle: {tests[:3]}", "release": man["release"], "changed": 0})
    ins, up, kept = {}, 0, 0
    fresh_groups = {}
    for coll, docs in bundle.items():
        have = set()
        async for d in db[coll].find({}, {"_id": 0, **{k: 1 for k in KEYS[coll]}}):
            have.add(_key(coll, d))
        if coll in PICTURES:
            g = PICTURES[coll]
            fresh_groups[coll] = {(d["college_id"], d[g]) for d in docs} - {(k[0], k[1]) for k in have}
        new = [d for d in docs if _key(coll, d) not in have]
        if coll in VERSIONED:
            new = [{**d, "live": False} for d in new]  # live pointers move below, only up
        elif coll in PICTURES:
            new = [{**d, "live": d.get("live", False) and (d["college_id"], d[PICTURES[coll]]) in fresh_groups[coll]} for d in new]
        for i in range(0, len(new), 500):
            await db[coll].insert_many([dict(x) for x in new[i:i + 500]])
        ins[coll] = len(new)
    upgraded = []
    for coll, field in VERSIONED.items():
        for d in (x for x in bundle[coll] if x.get("live")):
            cur = await db[coll].find_one({"college_id": d["college_id"], field: d[field], "live": True}, {"_id": 0, "version": 1})
            if cur and cur["version"] >= d["version"]:
                kept += 1 if cur["version"] > d["version"] else 0
                continue
            await db[coll].update_many({"college_id": d["college_id"], field: d[field], "live": True}, {"$set": {"live": False}})
            await db[coll].update_one({"college_id": d["college_id"], field: d[field], "version": d["version"]}, {"$set": {"live": True}})
            up += 1
            upgraded.append((d["college_id"], d[field]))
    # an upgraded story takes the bundle's picture set for that story (the older records stay, off live)
    pic_moves = 0
    for cid, story in upgraded:
        rows = [d for d in bundle["college_story_images"] if d["college_id"] == cid and d["story"] == story]
        if rows and (cid, story) not in fresh_groups["college_story_images"]:
            live_keys = [d["key_full"] for d in rows if d.get("live")]
            await db["college_story_images"].update_many({"college_id": cid, "story": story, "live": True, "key_full": {"$nin": live_keys}}, {"$set": {"live": False}})
            r = await db["college_story_images"].update_many({"college_id": cid, "story": story, "key_full": {"$in": live_keys}, "missing": {"$ne": True}}, {"$set": {"live": True}})
            pic_moves += r.modified_count
    missing = await _check_pictures(db, bundle) if pictures else None
    res = {"status": "applied", "release": man["release"], "inserted": ins, "live_upgraded": up, "kept_newer_in_db": kept, "picture_moves": pic_moves,
           "changed": sum(ins.values()) + up + pic_moves + len((missing or {}).get("records", [])),
           "missing_picture_keys": (missing or {}).get("keys"), "pictures_checked": (missing or {}).get("checked"),
           "seconds": round(asyncio.get_running_loop().time() - t0, 1)}
    return await _record(db, res)


async def _check_pictures(db, bundle: dict) -> dict:
    keys = sorted({d[k] for coll in ("college_images", "college_story_images", "college_drawings") for d in bundle[coll] if d.get("live")
                   for k in ("key_full", "key_mid", "key_thumb") if d.get(k)})

    def head(k):
        try:
            r = requests.head(f"{storage._url()}/objects/{k}", headers={"X-Storage-Key": storage.init()}, timeout=30)
            return k, r.status_code
        except Exception as e:  # unreachable storage is reported, never treated as "missing"
            return k, f"error {type(e).__name__}"
    with ThreadPoolExecutor(8) as ex:
        got = await asyncio.get_running_loop().run_in_executor(None, lambda: list(ex.map(head, keys)))
    missing = [k for k, s in got if s == 404]
    errors = [k for k, s in got if s not in (200, 404)]
    recs = []
    for coll in ("college_images", "college_story_images", "college_drawings"):
        q = {"live": True, "$or": [{"key_full": {"$in": missing}}, {"key_mid": {"$in": missing}}, {"key_thumb": {"$in": missing}}]}
        async for d in db[coll].find(q, {"_id": 1, "college_id": 1, "key_full": 1}):
            await db[coll].update_one({"_id": d["_id"]}, {"$set": {"live": False, "missing": True, "missing_since": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}})
            recs.append({"collection": coll, "college_id": d.get("college_id"), "key_full": d["key_full"]})
    if missing:
        log.warning("college release: %d picture keys missing from object storage", len(missing))
    return {"checked": len(keys), "keys": missing, "unreachable": len(errors), "records": recs}


async def _record(db, res: dict, store: bool = True) -> dict:
    global _last
    _last = {**res, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    if store and res.get("release"):
        await db[RELEASES].update_one({"_id": f"{res['release']}" if res["status"] == "applied" else f"{res['release']}:{res['status']}"},
                                      {"$set": {k: v for k, v in _last.items() if k != "_id"}}, upsert=True)
    return res


def start() -> None:
    """Server start: apply in the background (the API never waits for it)."""
    from core.db import get_db

    async def run():
        try:
            r = await apply(get_db())
            log.info("college release: %s %s", r.get("status"), r.get("release"))
        except Exception as e:  # never stops the server
            log.exception("college release loader failed")
            _last.update({"status": "error", "why": type(e).__name__})
    if (DIR / "manifest.json").exists():
        asyncio.get_running_loop().create_task(run())


async def status() -> dict:
    from core.db import get_db
    man = json.loads((DIR / "manifest.json").read_text()) if (DIR / "manifest.json").exists() else {}
    db_rec = await get_db()[RELEASES].find_one({"_id": man.get("release", "-")}, {"_id": 0}) if man else None
    return {"mode": mode.mode(), "bundle": man.get("release"), "bundle_counts": man.get("counts"), "applied": bool(db_rec and db_rec.get("status") == "applied"),
            "last_run": _last, "applied_record": db_rec}


def main(argv: list) -> int:
    from pymongo import MongoClient
    from core import config
    if argv[:1] == ["export"]:
        man = export(MongoClient(config.MONGO_URL)[config.DB_NAME])
        print(json.dumps({"release": man["release"], "counts": man["counts"], "test_colleges_left_out": man["test_colleges_left_out"]}))
        return 0
    if argv[:1] == ["check"]:
        c = check()
        print(json.dumps({"ok": c["ok"], "why": c["why"], "release": (c.get("manifest") or {}).get("release")}))
        return 0 if c["ok"] else 1
    if argv[:1] == ["load"] and len(argv) >= 2:
        from motor.motor_asyncio import AsyncIOMotorClient

        async def go():
            r = await apply(AsyncIOMotorClient(config.MONGO_URL)[argv[1]], pictures="--no-pictures" not in argv)
            print(json.dumps(r, default=str))
            return r
        r = asyncio.run(go())
        return 0 if r["status"] in ("applied", "already applied") else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
