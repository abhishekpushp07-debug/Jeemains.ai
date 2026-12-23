"""Phase 34a: the Stories importer (command line only).

    cd /app/backend && python -m features.stories.importer FILE.json [FILE.json …] [--dry-run]

Checks each story.v1 file (a bad slide, e.g. LaTeX that doesn't render, is flagged with a plain reason and left out;
the good slides publish; a bad file is refused), pre-renders its formulas to SVG (light + navy) into Emergent
Object Storage, and stores the ring as a new version in `story_rings` (one document per ring and version, key
"<ring>@<version>"; older versions are kept, the read API serves the newest). A file identical to the newest version
is skipped. Then the content bundle gets the collection (bootstrap inserts new versions on deploy)."""
import argparse
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from features.stories import svg
from features.stories.check import CheckError, check

BUNDLE = Path(__file__).resolve().parents[2] / "data" / "bundle"
COLL = "story_rings"


def import_file(db, path: Path, dry_run=False, put=None) -> dict:
    raw = path.read_bytes()
    doc = check(json.loads(raw), render=svg.errors)
    flagged = doc.pop("flagged")
    note = {"flagged": flagged} if flagged else {}
    sha = hashlib.sha256(raw).hexdigest()
    col = db[COLL]
    last = col.find_one({"id": doc["id"]}, sort=[("version", -1)], projection={"_id": 0, "version": 1, "sha256": 1})
    if last and last["sha256"] == sha:
        return {"ring": doc["id"], "status": "unchanged", "version": last["version"], "slides": len(doc["slides"]), **note}
    if dry_run:
        return {"ring": doc["id"], "status": "would import", "version": (last or {}).get("version", 0) + 1, "slides": len(doc["slides"]), **note}
    stored = {d["name"] for d in db.story_svgs.find({}, {"_id": 0, "name": 1})}
    before = set(stored)
    shapes = svg.render_and_store([s["latex"] for s in doc["slides"] if s.get("latex")], stored, put)
    if stored - before:
        db.story_svgs.insert_many([{"name": n} for n in sorted(stored - before)])
    for s in doc["slides"]:
        if s.get("latex"):
            s["svg"] = shapes[s["latex"]]
    v = (last or {}).get("version", 0) + 1
    col.insert_one({**doc, "key": f"{doc['id']}@{v}", "version": v, "sha256": sha, "file": path.name, "flagged": flagged,
                    "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    return {"ring": doc["id"], "status": "imported", "version": v, "slides": len(doc["slides"]), "svgs_new": len(stored - before), **note}


def bundle(db, out: Path = BUNDLE) -> dict:
    docs = sorted(({k: v for k, v in d.items() if k != "_id"} for d in db[COLL].find({})), key=lambda d: d["key"])
    path = out / f"{COLL}.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as f:
        for d in docs:
            f.write(json.dumps(d, sort_keys=True, ensure_ascii=False) + "\n")
    m = json.loads((out / "manifest.json").read_text())
    # Phase 102: keep the entry's release settings (Phase 98 "resync": "hash", so production picks up changed rings) and
    # the index names production already has (key_1); a re-export once dropped both
    prev = m["collections"].get(COLL, {})
    m["collections"][COLL] = {"key": "key", "file": path.name, "count": len(docs), "sha256": hashlib.sha256(gzip.open(path, "rb").read()).hexdigest(),
                              "indexes": [{"keys": [["key", 1]], "unique": True, "name": "key_1"}, {"keys": [["id", 1], ["version", -1]], "unique": False, "name": "id_version"}],
                              "resync": prev.get("resync", "hash")}
    (out / "manifest.json").write_text(json.dumps(m, indent=1))
    return {"count": len(docs)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m features.stories.importer")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    from pymongo import MongoClient
    from core.config import DB_NAME, MONGO_URL
    db = MongoClient(MONGO_URL)[DB_NAME]
    db[COLL].create_index("key", unique=True)
    failed = 0
    for f in a.files:
        try:
            out = import_file(db, Path(f), a.dry_run)
            flagged = out.pop("flagged", [])
            print(json.dumps(out))
            for x in flagged:
                print(f"  FLAGGED slide {x['slide']} ({x['id']}): " + "; ".join(x["problems"]))
        except CheckError as e:
            failed += 1
            print(f"{f}: REFUSED\n  - " + "\n  - ".join(e.problems))
    if not a.dry_run and not failed:
        print("bundle:", bundle(db))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
