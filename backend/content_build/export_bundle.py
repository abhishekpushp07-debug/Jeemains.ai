"""Deploy bundle: Wit Cards' own content, exported once from the built database so a fresh production database fills
itself on first start (features/content/bootstrap.py). Never reads the reference folder.

    cd /app/backend && set -a && . ./.env && set +a && python -m content_build.export_bundle

Writes data/bundle/<collection>.jsonl.gz (one JSON document per line, sorted by key, ObjectIds dropped) and
data/bundle/manifest.json (counts, sha256 of each file, the indexes to build)."""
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
    main()
