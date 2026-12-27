"""P118 pre-deploy: the Deploy bundles equal the integrity-checked preview DB, line for line.
    cd /app/backend && python3 /app/memory/product/phase118/bundlecheck118.py
Content bundle (data/bundle): every collection's lines vs the DB documents (same cleaning as the exporter).
Match release (data/match_release): every set / chapter / pack line vs the DB, for the JEE chapters it carries."""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from bson import json_util  # noqa: E402
from pymongo import MongoClient  # noqa: E402

from content_build.export_bundle import clean  # noqa: E402
from features.match import release as R  # noqa: E402

db = MongoClient("mongodb://localhost:27017/")["test_database"]
B = Path("/app/backend/data/bundle")
man = json.loads((B / "manifest.json").read_text())
rows = []


def norm(d):
    return json.loads(json_util.dumps(d, sort_keys=True, json_options=json_util.RELAXED_JSON_OPTIONS))


for name, c in man["collections"].items():
    key = c["key"]
    lines = [json_util.loads(x) for x in gzip.open(B / c["file"], "rt", encoding="utf-8") if x.strip()]
    q = {"id": {"$not": {"$regex": "^test-"}}} if name == "colleges" else {}  # test colleges never ship
    dbd = {str(d[key]): norm(clean(d)) for d in db[name].find(q)}
    same = sum(1 for x in lines if dbd.get(str(x[key])) == norm(x))
    rows.append((f"bundle {name}", c["count"], len(lines), len(dbd), same))

# Colleges ship through their own versioned, insert-only college release (data/colleges/release, Phase 43c); the content
# bundle's colleges file is the fixed P31 base layer (379, pinned by test_phase31_pipeline), so it is shown, not required equal.
from features.colleges import release as CR  # noqa: E402
cm = json.loads((CR.DIR / "manifest.json").read_text())
for coll in ("colleges", "college_sections", "college_stories"):
    docs = CR._read_docs(CR.DIR / f"{coll}.jsonl.gz")
    cur = {tuple(d.get(k) for k in CR.KEYS[coll]): norm({k: v for k, v in d.items() if k != "_id"}) for d in db[coll].find({"college_id" if coll != "colleges" else "id": {"$not": {"$regex": "^test-"}}})}
    same = sum(1 for d in docs if cur.get(CR._key(coll, d)) == norm({k: v for k, v in d.items() if k != "_id"}))
    rows.append((f"college_release {coll}", cm["counts"][coll], len(docs), len(cur), same))

rm = json.loads((R.DIR / "manifest.json").read_text())
for kind, coll, key in (("sets", R.SETS, "set_id"), ("chapters", R.CHAPTERS, "chapter_id"), ("packs", R.PACKS, "content_hash")):
    lines = [d for _sha, d in R._docs(kind, rm["files"][kind])]
    keys = [x[key] for x in lines]
    dbd = {d[key]: norm(d) for d in db[coll].find({key: {"$in": keys}}, {"_id": 0})}
    same = sum(1 for x in lines if dbd.get(x[key]) == norm(x))
    rows.append((f"match_release {kind}", rm["files"][kind]["count"], len(lines), len(dbd), same))

print(f"content bundle release: {man['release']}   match release: {rm['release']} exported {rm['exported_at']}")
print("| file | manifest count | lines | DB docs | lines equal to DB |")
print("|---|---|---|---|---|")
for r in rows:
    print("| " + " | ".join(str(x) for x in r) + " |")
bad = [r for r in rows if not (r[1] == r[2] == r[4]) and r[0] != "bundle colleges"]
print("ALL EQUAL" if not bad else f"DRIFT: {bad}")
