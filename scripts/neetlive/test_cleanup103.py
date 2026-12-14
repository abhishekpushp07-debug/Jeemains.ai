"""Phase 103e G (REQ-599/600, Q-68): remove every TEST fixture from ONE target DB, and refuse before writing if a non-TEST document would go.
TEST means: an id / _id / slug starting "TEST" or "test-", a title / name / display_name starting "TEST", test_account true, or a test_fixture
field. Kinds: students (+ their sessions), papers, attempts, results (score versions, board entries), series, guides (+ pictures).
A cascade row (an attempt on a TEST paper, a session, a result) that belongs to a non-TEST student is a conflict: nothing is written and the ids
are printed (exit 3). Dry run by default; --apply writes. The preview DB (backend/.env DB_NAME) is refused unless --this-is-the-preview-db.
Run: cd /app/backend && python ../scripts/neetlive/test_cleanup103.py --db <name> [--apply]"""
import argparse, json, os, re, sys
from pymongo import MongoClient

TEST_ID = re.compile(r'^(TEST|test-)')
TEST_NAME = re.compile(r'^TEST\b')
OWN = {'tejas_phone_profiles': 'students', 'tejas_sets': 'papers', 'tejas_attempts': 'attempts', 'tejas_series': 'series', 'tejas_guides': 'guides'}


def is_test(d):
    if d.get('test_account') is True or 'test_fixture' in d:
        return True
    if any(isinstance(d.get(k), str) and TEST_ID.match(d[k]) for k in ('id', '_id', 'slug')):
        return True
    return any(isinstance(d.get(k), str) and TEST_NAME.match(d[k]) for k in ('title', 'name', 'display_name'))


def key(d):
    return d.get('id') if d.get('id') is not None else d['_id']


def plan(db):
    names = set(db.list_collection_names())
    out, conflicts = {}, []
    test = {c: {key(d) for d in db[c].find({}, {'_id': 1, 'id': 1, 'slug': 1, 'title': 1, 'name': 1, 'display_name': 1, 'test_account': 1, 'test_fixture': 1}) if is_test(d)}
            for c in OWN if c in names}
    users, papers = test.get('tejas_phone_profiles', set()), test.get('tejas_sets', set())
    real_users = {key(d) for d in db.tejas_phone_profiles.find({}, {'_id': 1, 'id': 1, 'display_name': 1, 'name': 1, 'test_account': 1, 'test_fixture': 1})} - users if 'tejas_phone_profiles' in names else set()
    out.update({c: set(v) for c, v in test.items()})
    if 'tejas_attempts' in names:
        for a in db.tejas_attempts.find({'$or': [{'user_id': {'$in': list(users)}}, {'set_id': {'$in': list(papers)}}]}, {'_id': 1, 'id': 1, 'user_id': 1, 'set_id': 1}):
            if a.get('user_id') in real_users and key(a) not in test.get('tejas_attempts', set()):
                conflicts.append(('tejas_attempts', key(a), f"a non-TEST student ({a.get('user_id')}) sat TEST paper {a.get('set_id')}"))
            else:
                out['tejas_attempts'].add(key(a))
    attempts = out.get('tejas_attempts', set())
    for c, field, ids in (('tejas_sessions', 'user_id', users), ('tejas_score_versions', 'attempt_id', attempts),
                          ('tejas_class_entries', 'attempt_id', attempts), ('tejas_guide_pics', 'guide_id', out.get('tejas_guides', set()))):
        if c in names and ids:
            out[c] = {key(d) for d in db[c].find({field: {'$in': list(ids)}}, {'_id': 1, 'id': 1})}
    return {c: sorted(map(str, v)) for c, v in out.items() if v}, conflicts, out


def remove(db, ids):
    gone = {}
    for c, v in ids.items():
        v = list(v)
        if not v:
            continue
        by_id = db[c].delete_many({'id': {'$in': v}}).deleted_count
        by_oid = db[c].delete_many({'_id': {'$in': v}, 'id': {'$exists': False}}).deleted_count
        gone[c] = by_id + by_oid
    return gone


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--db', required=True)
    p.add_argument('--apply', action='store_true')
    p.add_argument('--this-is-the-preview-db', action='store_true')
    a = p.parse_args(argv)
    if a.db == os.environ.get('DB_NAME') and not a.this_is_the_preview_db:
        print(f'REFUSED: {a.db} is the preview DB (backend/.env DB_NAME); the tester depends on its TEST fixtures'); return 2
    db = MongoClient(os.environ['MONGO_URL'])[a.db]
    shown, conflicts, ids = plan(db)
    print('PLAN', json.dumps({c: len(v) for c, v in shown.items()}))
    if conflicts:
        print(f'STOPPED before writing: {len(conflicts)} non-TEST document(s) would be removed')
        for c, i, why in conflicts:
            print(f'  {c} {i}: {why}')
        return 3
    if not a.apply:
        print('DRY RUN (nothing written); add --apply'); return 0
    print('REMOVED', json.dumps(remove(db, ids)))
    left, _, _ = plan(db)
    print('LEFT', json.dumps({c: len(v) for c, v in left.items()}))
    return 0 if not left else 4


if __name__ == '__main__':
    sys.exit(main())
