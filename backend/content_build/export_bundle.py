"""Deploy bundle: Wit Cards' own content, exported once from the built database so a fresh production database fills
itself on first start (features/content/bootstrap.py). Never reads the reference folder.

    cd /app/backend && set -a && . ./.env && set +a && python -m content_build.export_bundle

Writes data/bundle/<collection>.jsonl.gz (one JSON document per line, sorted by key, ObjectIds dropped) and
data/bundle/manifest.json (counts, sha256 of each file, the indexes to build).

Phase 98 R1: `--only witcards,story_rings,webimg_block` re-exports just those collections and MERGES them into the existing
manifest (the other entries - content_cards with its sync mark, content_tables, content_meta - stay byte-identical). R1 files keep
dates as extended JSON ({"$date": …}), gzip with mtime 0 (same content, same bytes), and carry "resync": "hash" so a production
start keeps them equal to the bundle (features/content/bootstrap.py)."""
import gzip
import hashlib
import json
import os
from pathlib import Path

from bson import ObjectId
from pymongo import MongoClient

OUT = Path(__file__).resolve().parent.parent / "data" / "bundle"
# collection -> the field that identifies a document (content_tables/content_meta use their string _id)
KEYS = {"content_cards": "id", "witcards": "id", "content_tables": "_id", "content_meta": "_id"}
R1 = {"witcards": "id", "story_rings": "key", "webimg_block": "_id"}  # phase 98 R1: content kept equal to the bundle in production


def export_r1(db, names: list) -> dict:
    import io

    from bson import json_util
    opt = json_util.JSONOptions(json_mode=json_util.JSONMode.RELAXED)
    man_path = OUT / "manifest.json"
    manifest = json.loads(man_path.read_text())
    for name in names:
        key = R1[name]
        docs = sorted((clean(d) for d in db[name].find({})), key=lambda d: str(d[key]))
        raw = "".join(json_util.dumps(d, sort_keys=True, ensure_ascii=False, json_options=opt) + "\n" for d in docs).encode("utf-8")
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
            g.write(raw)
        path = OUT / f"{name}.jsonl.gz"
        path.write_bytes(buf.getvalue())
        idx = [{"keys": list(i["key"].items()), "unique": bool(i.get("unique")), "name": i["name"]} for i in db[name].list_indexes() if i["name"] != "_id_"]
        manifest["collections"][name] = {"key": key, "count": len(docs), "file": path.name, "sha256": hashlib.sha256(raw).hexdigest(), "indexes": idx, "resync": "hash"}
        print(name, len(docs), f"{path.stat().st_size // 1024} KB")
    man_path.write_text(json.dumps(manifest, indent=1))
    return manifest


def clean(doc: dict) -> dict:
    if isinstance(doc.get("_id"), ObjectId):
        doc.pop("_id")
    return doc


def main() -> None:
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"collections": {}}
    for name, key in KEYS.items():
        docs = sorted((clean(d) for d in db[name].find({})), key=lambda d: str(d[key]))
        path = OUT / f"{name}.jsonl.gz"
        with gzip.open(path, "wt", encoding="utf-8", compresslevel=9) as f:
            for d in docs:
                f.write(json.dumps(d, sort_keys=True, ensure_ascii=False, default=str) + "\n")
        idx = [{"keys": list(i["key"].items()), "unique": bool(i.get("unique")), "name": i["name"]} for i in db[name].list_indexes() if i["name"] != "_id_"]
        manifest["collections"][name] = {"key": key, "count": len(docs), "file": path.name,
                                         "sha256": hashlib.sha256(gzip.open(path, "rb").read()).hexdigest(), "indexes": idx}
        print(name, len(docs), f"{path.stat().st_size // 1024} KB")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--only":
        export_r1(MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]], sys.argv[2].split(","))
    else:
        main()
