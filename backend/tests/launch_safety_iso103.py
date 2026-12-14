"""TEST-ONLY Phase 103e E + G + L proofs on disposable tejas_isolated_* DBs (the preview DB is only read for its name):
- REQ-601 / JRN-531: a fresh start (server lifespan, as production starts it) on an empty DB creates no TEST fixture; public pages answer calmly.
- REQ-596 / 597 / JRN-529: backup drill export → restore is identical; a corrupted restore fails and names the collection.
- REQ-599 / 600 / JRN-530: the TEST cleanup removes every TEST fixture and keeps every non-TEST document; a run that would hit a non-TEST
  document stops before writing and prints its id; the preview DB name is refused.
- REQ-609 / 610 / JRN-539: the disposable-DB cleanup drops only tejas_isolated_* DBs no process holds; any other name is never dropped.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/launch_safety_iso103.py"""
import hashlib, io, json, os, secrets, subprocess, sys, time
from contextlib import redirect_stdout
from pathlib import Path
import bson
from dotenv import dotenv_values
from pymongo import MongoClient

HERE = Path(__file__).resolve().parent
for k, v in dotenv_values(HERE.parent / '.env').items():
    os.environ.setdefault(k, v)
sys.path.insert(0, '/app/scripts/neetlive')
import backup_drill103 as BD  # noqa: E402
import test_cleanup103 as TC  # noqa: E402
import drop_isolated_dbs as DI  # noqa: E402

TAG = secrets.token_hex(3)
FRESH, RESTORE = f'tejas_isolated_fresh103_{TAG}', f'tejas_isolated_restore103_{TAG}'
CLI = MongoClient(os.environ['MONGO_URL'])
PREVIEW = os.environ['DB_NAME']
RESULTS = []


def check(name, ok, info=''):
    RESULTS.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(info)[:400]), flush=True)


def run(fn, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = fn(argv)
    return rc, buf.getvalue()


def db_hash(db):
    h = hashlib.sha256()
    for c in sorted(db.list_collection_names()):
        for d in db[c].find({}).sort('_id', 1):
            h.update(c.encode()); h.update(bson.encode(d))
    return h.hexdigest()


FRESH_START = r'''
import asyncio, json, sys, httpx
sys.path.insert(0, '.')
import server
async def go():
    async with server.lifespan(server.app):
        await asyncio.sleep(2)
        t = httpx.ASGITransport(app=server.app)
        async with httpx.AsyncClient(transport=t, base_url='https://fresh.test') as c:
            out = {p: (await c.get(p)).status_code for p in ('/api/health', '/api/sets', '/api/series/all-india-neet', '/api/live/status')}
    print('STATUS', json.dumps(out))
asyncio.run(go())
'''


def fresh_start():
    env = {**os.environ, 'DB_NAME': FRESH}
    r = subprocess.run([sys.executable, '-c', FRESH_START], cwd=str(HERE.parent), env=env, capture_output=True, text=True, timeout=240)
    line = next((x for x in r.stdout.splitlines() if x.startswith('STATUS ')), 'STATUS {}')
    status = json.loads(line[7:])
    db = CLI[FRESH]
    found = {c: [TC.key(d) for d in db[c].find({}) if TC.is_test(d)] for c in db.list_collection_names()}
    found = {c: v for c, v in found.items() if v}
    check('REQ-601 a fresh start on an empty DB ran (lifespan, the production start path)', r.returncode == 0 and db.list_collection_names(), r.stderr[-400:])
    check('Q-68 / REQ-601 the fresh start created 0 TEST fixtures (every collection scanned)', not found, found)
    check('JRN-531 public pages answer calmly on the empty DB (health, papers, series, live status 200)', status and all(v == 200 for v in status.values()), status)
    seeds = [p.name for p in (HERE.parent / 'tejas').glob('*.py') if 'seed_preview' in p.read_text()] + (['server.py'] if 'seed_preview' in (HERE.parent / 'server.py').read_text() else [])
    check('REQ-601 no seed_preview_* script is wired into the app code', not seeds, seeds)


def put(coll, docs):
    for d in docs:
        coll.replace_one({'id': d['id']}, d, upsert=True)


def seed_fixtures(db, extra_conflict=False):
    t = time.time()
    put(db.tejas_phone_profiles, [
        {'_id': 'TEST_U103_a', 'id': 'TEST_U103_a', 'phone': '+916000000103', 'test_account': True, 'display_name': 'TEST Launch'},
        {'_id': 'p103_real_u', 'id': 'p103_real_u', 'phone': '+919999999103', 'display_name': 'Real Student'}])
    put(db.tejas_sessions, [{'id': 'p103_s_test', 'user_id': 'TEST_U103_a'}, {'id': 'p103_s_real', 'user_id': 'p103_real_u'}])
    put(db.tejas_sets, [{'id': 'TEST_S103_paper', 'title': 'TEST NEET launch paper', 'status': 'published'},
                               {'id': 'p103_real_paper', 'title': 'NEET UG Mock 1', 'status': 'published'}])
    put(db.tejas_attempts, [{'id': 'p103_a_test', 'start_key': 'p103_a_test', 'user_id': 'TEST_U103_a', 'set_id': 'TEST_S103_paper', 'started_at': t},
                                   {'id': 'p103_a_test_on_real', 'start_key': 'p103_a_test_on_real', 'user_id': 'TEST_U103_a', 'set_id': 'p103_real_paper', 'started_at': t},
                                   {'id': 'p103_a_real', 'start_key': 'p103_a_real', 'user_id': 'p103_real_u', 'set_id': 'p103_real_paper', 'started_at': t}])
    put(db.tejas_score_versions, [{'id': 'p103_sv_test', 'attempt_id': 'p103_a_test'}, {'id': 'p103_sv_real', 'attempt_id': 'p103_a_real'}])
    put(db.tejas_class_entries, [{'id': 'p103_ce_test', 'attempt_id': 'p103_a_test'}, {'id': 'p103_ce_real', 'attempt_id': 'p103_a_real'}])
    put(db.tejas_series, [{'id': 'TEST-p103-series', 'title': 'TEST series'}, {'id': 'p103-real-series', 'title': 'All India NEET'}])
    put(db.tejas_guides, [{'id': 'p103_g_test', 'slug': 'test-p103-guide', 'title': 'TEST guide'}, {'id': 'p103_g_real', 'slug': 'neet-plan', 'title': 'NEET plan'}])
    put(db.tejas_guide_pics, [{'id': 'p103_gp_test', 'guide_id': 'p103_g_test'}, {'id': 'p103_gp_real', 'guide_id': 'p103_g_real'}])
    if extra_conflict:
        put(db.tejas_attempts, [{'id': 'p103_a_real_on_test', 'start_key': 'p103_a_real_on_test', 'user_id': 'p103_real_u', 'set_id': 'TEST_S103_paper', 'started_at': t}])


REAL = {'tejas_phone_profiles': ['p103_real_u'], 'tejas_sessions': ['p103_s_real'], 'tejas_sets': ['p103_real_paper'], 'tejas_attempts': ['p103_a_real'],
        'tejas_score_versions': ['p103_sv_real'], 'tejas_class_entries': ['p103_ce_real'], 'tejas_series': ['p103-real-series'],
        'tejas_guides': ['p103_g_real'], 'tejas_guide_pics': ['p103_gp_real']}


def drill():
    rc, out = run(BD.main, ['--source', FRESH, '--target', RESTORE, '--dir', f'/tmp/drill103_{TAG}'])
    check('REQ-596 backup drill: export → restore gives identical counts, content hashes and indexes (exit 0)', rc == 0 and 'DIFFERS' not in out, out[-400:])
    print('  ' + out.strip().splitlines()[0])
    rc, out = run(BD.main, ['--source', FRESH, '--target', RESTORE, '--dir', f'/tmp/drill103_{TAG}b', '--corrupt', 'tejas_catalog_exams'])
    check('REQ-597 a corrupted restore fails (exit 1) and names the collection', rc == 1 and 'DIFFERS tejas_catalog_exams: content hash differs' in out, out[-400:])
    rc, out = run(BD.main, ['--source', FRESH, '--target', PREVIEW, '--dir', f'/tmp/drill103_{TAG}c'])
    check('the drill refuses any target that is not tejas_isolated_* (the preview DB name)', rc == 2, out)


def cleanup():
    db = CLI[FRESH]
    rc, out = run(TC.main, ['--db', PREVIEW])
    check('REQ-599 the TEST cleanup refuses the preview DB by name (exit 2, nothing read or written)', rc == 2 and 'REFUSED' in out, out)
    seed_fixtures(db)
    before = db_hash(db)
    rc, out = run(TC.main, ['--db', FRESH])
    check('dry run lists the plan and writes nothing', rc == 0 and 'DRY RUN' in out and db_hash(db) == before, out)
    rc, out = run(TC.main, ['--db', FRESH, '--apply'])
    left = {c: [TC.key(d) for d in db[c].find({}) if TC.is_test(d)] for c in db.list_collection_names()}
    gone = {c: db[c].count_documents({'id': {'$in': ['p103_s_test', 'p103_a_test', 'p103_a_test_on_real', 'p103_sv_test', 'p103_ce_test', 'p103_gp_test']}}) for c in db.list_collection_names()}
    check('REQ-599 every TEST fixture is gone (students, sessions, papers, attempts, results, board entries, series, guides, pictures)',
          rc == 0 and not {c: v for c, v in left.items() if v} and not any(gone.values()), (out, left, gone))
    kept = {c: db[c].count_documents({'id': {'$in': ids}}) == len(ids) for c, ids in REAL.items()}
    check('every non-TEST document is kept (each kind)', all(kept.values()), kept)
    seed_fixtures(db, extra_conflict=True)
    before = db_hash(db)
    rc, out = run(TC.main, ['--db', FRESH, '--apply'])
    check('REQ-600 a run that would remove a non-TEST document stops before writing (exit 3) and prints its id', rc == 3 and 'p103_a_real_on_test' in out and 'STOPPED' in out, out)
    check('REQ-600 nothing was written on that refused run (DB hash identical)', db_hash(db) == before)


def isolated_cleanup():
    pre = f'tejas_isolated_p103L_{TAG}_'
    a, b, decoy = pre + 'a', pre + 'b', f'tejas_isolatedX_p103L_{TAG}'
    for n in (a, b, decoy):
        CLI[n].marker.insert_one({'TEST': True})
    holder = subprocess.Popen(['sleep', '60'], env={'HOLD_DB': b, 'PATH': os.environ['PATH']})
    try:
        others = sorted(n for n in CLI.list_database_names() if not n.startswith('tejas_isolated_'))
        counts = {PREVIEW: {c: CLI[PREVIEW][c].estimated_document_count() for c in ('tejas_sets', 'tejas_attempts', 'tejas_phone_profiles')}}
        rc, out = run(DI.main, ['--only-prefix', 'tejas_isolatedX', '--lock', f'/tmp/p103L_{TAG}.lock'])
        check('REQ-610 an --only-prefix outside tejas_isolated_ is refused', rc == 2, out)
        rc, out = run(DI.main, ['--apply', '--only-prefix', pre, '--lock', f'/tmp/p103L_{TAG}.lock', '--wait', '5'])
        names = CLI.list_database_names()
        check('REQ-609 a leftover tejas_isolated_* DB no process holds is dropped', rc == 0 and a not in names, out)
        check('a tejas_isolated_* DB held by a running process is kept', b in names and 'kept (held): ' + b in out, out)
        check('REQ-610 a name not starting tejas_isolated_ is never dropped (decoy, preview, admin…)', decoy in names
              and sorted(n for n in names if not n.startswith('tejas_isolated_')) == others, (others, names[:10]))
        check('the preview DB is untouched (same counts)', counts[PREVIEW] == {c: CLI[PREVIEW][c].estimated_document_count() for c in counts[PREVIEW]})
    finally:
        holder.kill(); holder.wait()
        for n in (b, decoy):
            CLI.drop_database(n)


def main():
    try:
        fresh_start()
        drill()
        cleanup()
        isolated_cleanup()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        for n in (FRESH, RESTORE):
            CLI.drop_database(n)
        print('dropped', FRESH, RESTORE)
    bad = RESULTS.count(False)
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - bad} FAIL {bad}', flush=True)


if __name__ == '__main__':
    main()
