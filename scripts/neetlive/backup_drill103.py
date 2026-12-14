"""Phase 103e E (REQ-596/597, Q-71): backup + restore drill. Exports every collection of a SOURCE DB (BSON, one file per collection, plus
index specs), restores the files into a TARGET DB, then compares document counts, content hashes (sha256 over the documents' BSON in _id
order) and index specs. Any difference exits 1 and names the collection. --corrupt COLL changes one restored document on purpose (drill check).
Only tejas_isolated_* names are accepted for the TARGET (it is dropped first), so the preview DB can never be overwritten.
Run: cd /app/backend && python ../scripts/neetlive/backup_drill103.py --source <db> --target tejas_isolated_restore_<x> --dir /tmp/drill [--corrupt C]"""
import argparse, hashlib, json, os, sys
from pathlib import Path
import bson
from pymongo import MongoClient


def digest(coll):
    h, n = hashlib.sha256(), 0
    for d in coll.find({}).sort('_id', 1):
        h.update(bson.encode(d)); n += 1
    return n, h.hexdigest()


def indexes(coll):
    return sorted(json.dumps({k: v for k, v in spec.items() if k not in ('v', 'ns')}, sort_keys=True, default=str) for spec in coll.list_indexes())


def export(db, out):
    out.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for c in sorted(n for n in db.list_collection_names() if not n.startswith('system.')):
        with open(out / f'{c}.bson', 'wb') as f:
            for d in db[c].find({}).sort('_id', 1):
                f.write(bson.encode(d))
        n, h = digest(db[c])
        manifest[c] = {'count': n, 'sha256': h, 'indexes': [json.loads(i) for i in indexes(db[c])]}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=1, default=str))
    return manifest


def restore(db, src):
    manifest = json.loads((src / 'manifest.json').read_text())
    for c, m in manifest.items():
        docs = bson.decode_all((src / f'{c}.bson').read_bytes())
        db.create_collection(c)
        if docs:
            db[c].insert_many(docs, ordered=True)
        for spec in m['indexes']:
            if spec['name'] == '_id_':
                continue
            keys = list(spec.pop('key').items()); name = spec.pop('name')
            db[c].create_index(keys, name=name, **spec)
    return manifest


def compare(manifest, db):
    bad = []
    names = sorted(n for n in db.list_collection_names() if not n.startswith('system.'))
    for c in sorted(set(manifest) | set(names)):
        if c not in manifest or c not in names:
            bad.append((c, 'collection missing on one side')); continue
        n, h = digest(db[c])
        if n != manifest[c]['count']:
            bad.append((c, f"count {manifest[c]['count']} → {n}"))
        elif h != manifest[c]['sha256']:
            bad.append((c, 'content hash differs'))
        elif indexes(db[c]) != sorted(json.dumps(i, sort_keys=True, default=str) for i in manifest[c]['indexes']):
            bad.append((c, 'index specs differ'))
    return bad


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--source', required=True); p.add_argument('--target', required=True)
    p.add_argument('--dir', required=True); p.add_argument('--corrupt', default='')
    a = p.parse_args(argv)
    if not a.target.startswith('tejas_isolated_') or a.target == a.source:
        print('REFUSED: the target must be a disposable tejas_isolated_* DB'); return 2
    cli = MongoClient(os.environ['MONGO_URL'])
    src, dst, out = cli[a.source], cli[a.target], Path(a.dir)
    cli.drop_database(a.target)
    manifest = export(src, out)
    restore(dst, out)
    if a.corrupt:
        d = dst[a.corrupt].find_one({})
        dst[a.corrupt].update_one({'_id': d['_id']}, {'$set': {'_drill_corrupted': True}})
    bad = compare(manifest, dst)
    print('DRILL', json.dumps({'collections': len(manifest), 'documents': sum(m['count'] for m in manifest.values()), 'differences': len(bad)}))
    for c, why in bad:
        print(f'DIFFERS {c}: {why}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
