"""TEST-ONLY (NeetLive Phase 38 S1): the preview's TEST storage clean-up. --dry-run lists; --apply does it. Only TEST items (title starting
"TEST"), and of those only the objects inside each item's own folder under neetlive/ (tejas_storage.delete_folder asserts it). The recorded
fixture TEST_NEET_FIXTURE_MOCK_1 is kept. Emergent object storage has no delete API: --apply removes what the storage can remove (Supabase:
nothing is configured here) and records every other object in tejas_storage_left, so it is removed the day the platform allows it.
Counts → memory/neetlive/CLEANUP_P38.json. Run: cd /app/backend && python ../scripts/neetlive/p38_test_cleanup.py --dry-run | --apply"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, '/app/backend')
for line in open('/app/backend/.env'):
    if '=' in line and not line.startswith('#'):
        k, v = line.strip().split('=', 1); os.environ.setdefault(k, v.strip('"'))
from pymongo import MongoClient  # noqa: E402
import tejas_storage as S  # noqa: E402

APPLY = '--apply' in sys.argv
db = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
KEEP = {'TEST_NEET_FIXTURE_MOCK_1'}
OUT = Path('/app/memory/neetlive/CLEANUP_P38.json')


def main():
    plan, refused = [], []
    for b in db.tejas_books.find({'payload.title': {'$regex': '^TEST'}}, {'payload': 1}):
        folder = S.own_folder('books', b['_id']); mine = S._rooted(folder)
        paths = [f['path'] for f in db.tejas_files.find({'book_import_id': b['_id'], 'path': {'$exists': True}}, {'path': 1})] + [x for x in (b['payload'].get('source_path'),) if x]
        inside = [p for p in paths if not p.startswith(S.SB) and S._rooted(p).startswith(mine)]
        try:
            got = S.delete_folder(folder, inside)
        except ValueError as e:
            refused.append({'item': b['_id'], 'why': str(e)}); continue
        plan.append({'kind': 'book', 'id': b['_id'], 'title': b['payload'].get('title', '')[:60], 'folder': mine, 'objects': len(got['left']),
                     'outside_kept': len(paths) - len(inside)})
    for s in db.tejas_sets.find({'title': {'$regex': '^TEST'}, 'written': True, 'id': {'$nin': sorted(KEEP)}}, {'id': 1, 'title': 1}):
        folder = S.own_folder('written', s['id'])
        paths = [f['path'] for f in db.tejas_files.find({'set_id': s['id'], 'path': {'$regex': '^jeelive/written/'}}, {'path': 1})]
        got = S.delete_folder(folder, paths)
        plan.append({'kind': 'written', 'id': s['id'], 'title': s['title'][:60], 'folder': S._rooted(folder), 'objects': len(got['left'])})
    probes = ['neetlive/test/p38_delete_probe.txt']
    res = {'mode': 'apply' if APPLY else 'dry-run', 'at': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), 'items': plan, 'refused': refused,
           'objects': sum(p['objects'] for p in plan) + len(probes), 'probes': probes, 'kept_fixture': sorted(KEEP), 'removed_from_storage': 0,
           'why_not_removed': 'Emergent object storage has no delete API (DELETE /objects/{path} answers 405); Supabase is not configured on this preview.'}
    if APPLY:
        for p in plan:
            db.tejas_storage_left.update_one({'_id': p['id']}, {'$set': {'folder': p['folder'], 'objects': p['objects'], 'at': res['at'], 'why': res['why_not_removed'], 'test': True}}, upsert=True)
        db.tejas_storage_left.update_one({'_id': 'probes-p38'}, {'$set': {'paths': probes, 'at': res['at'], 'test': True}}, upsert=True)
        res['recorded_left'] = db.tejas_storage_left.count_documents({'test': True})
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data[res['mode']] = res; OUT.write_text(json.dumps(data, indent=1) + '\n')
    print(json.dumps(res)[:1500])


main()
