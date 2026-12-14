"""TEST-ONLY Phase 32 (REQ-285..292, JRN-261..268): G3 proof on a disposable NEET DB. Health names neetlive.ai (LOCAL); /api/openapi.json:
signed-out 401, student 403, owner 200, never public (no docs / openapi_url); a legacy TEST JEE exam record stays hidden with its data intact
(owner sees it, students never); the student catalogue is NEET UG only; the G3 records are present and FIX_P32.csv has 0 open.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/g3_proof_iso32.py   (drops only its own disposable database)
"""
import asyncio, csv, json, os, sys
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from neet180_iso23 import J  # noqa: E402
from tejas import structure  # noqa: E402

MEM, OUT = Path('/app/memory'), {}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    anon = client()
    r = await anon.get('/api/health'); d = J(r)
    check('JRN-261 health 200 and names neetlive.ai (LOCAL site.json service)', r.status_code == 200 and d.get('service') == 'neetlive.ai', d)
    r = await anon.get('/api/openapi.json')
    check('JRN-261 signed-out /api/openapi.json → 401', r.status_code == 401, (r.status_code, r.text[:120]))
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '94' + os.urandom(4).hex()[:8].translate(str.maketrans('abcdef', '123456')), 'pin': '8261', 'confirm_pin': '8261'})
    r = await stu.get('/api/openapi.json')
    check('JRN-261 a student gets 403 (owner only)', r.status_code == 403, (r.status_code, r.text[:120]))
    own, _ = await mkstaff('owner', 'own32')
    r = await own.get('/api/openapi.json'); paths = (J(r) or r.json()).get('paths', {}) if r.status_code == 200 else {}
    OUT['openapi'] = (r.status_code, len(paths))
    check('JRN-261 the owner gets 200 with every route (≥ 492 paths)', r.status_code == 200 and len(paths) >= 492, OUT['openapi'])
    check('JRN-261 never public: FastAPI docs_url / redoc_url / openapi_url are off; the route is not in the schema',
          H.app.docs_url is None and H.app.redoc_url is None and H.app.openapi_url is None and '/api/openapi.json' not in paths)
    for p in ('/docs', '/redoc', '/openapi.json', '/api/docs'):
        r = await anon.get(p)
        check(f'JRN-261 {p} is not served to anyone signed out', r.status_code in (401, 404), r.status_code)
    await H.TDB.tejas_catalog_exams.insert_one({'slug': 'jee-main', 'key': 'JEE Main', 'name': 'TEST legacy JEE Main', 'short': 'JEE', 'subjects': ['Physics'],
                                                 'builtin': False, 'shown': False, 'order': 9, 'legacy_test': True})
    await H.TDB.tejas_sets.insert_one({'id': 'TEST_P32_LEGACY_JEE', 'title': 'TEST legacy JEE paper', 'exam': 'JEE Main', 'exam_slug': 'jee-main', 'status': 'published',
                                        'questions': [{'id': 'q1', 'subject': 'Physics', 'type': 'mcq'}], 'rules': {'minutes': 180}, 'test_kind': 'mock'})
    await structure.seed()
    e = await H.TDB.tejas_catalog_exams.find_one({'slug': 'jee-main'})
    s = await H.TDB.tejas_sets.find_one({'id': 'TEST_P32_LEGACY_JEE'})
    check('JRN-264 the legacy TEST JEE record stays hidden with its data intact after a re-seed (nothing deleted)', e and e['shown'] is False and e.get('legacy_test') and s and len(s['questions']) == 1, e and e.get('shown'))
    ex = J(await stu.get('/api/catalog/exams'))
    slugs = [x.get('slug') for x in (ex if isinstance(ex, list) else ex.get('items', ex.get('exams', [])))]
    OUT['student_exams'] = slugs
    check('JRN-264 students see NEET UG only', slugs == ['neet-ug'], slugs)
    r = await stu.get('/api/catalog/exams/jee-main')
    check('JRN-264 the hidden JEE exam is not open to students (404)', r.status_code == 404, r.status_code)
    ad = J(await own.get('/api/admin/catalog'))
    owner_slugs = sorted(x.get('slug') for x in (ad.get('items') or []))
    OUT['owner_exams'] = owner_slugs
    kept = await H.TDB.tejas_catalog_exams.count_documents({'slug': 'jee-main', 'legacy_test': True})
    jee = next((x for x in ad.get('items') or [] if x.get('slug') == 'jee-main'), {})
    check('JRN-264 the owner sees the JEE record marked hidden (shown false) with its data intact; NEET UG shown', 'neet-ug' in owner_slugs and jee.get('shown') is False and kept == 1, (owner_slugs, jee.get('shown'), kept))
    need = {'FIX_P32.csv': MEM / 'neetlive/FIX_P32.csv', 'G3 gate record': MEM / 'neetlive/G3_GATE.md', 'owner summary': MEM / 'neetlive/G3_OWNER_SUMMARY.md',
            'app notes': MEM / 'neetlive/APP_CONTRACT_NOTES.md', 'pending review': MEM / 'neetlive/PENDING_OWNER.md', 'changelog': MEM / 'CHANGELOG.md'}
    have = {k: p.exists() for k, p in need.items()}
    check('JRN-267 G3 records present (FIX_P32, gate record, owner summary, app notes, pending review, changelog)', all(have.values()), have)
    rows = list(csv.DictReader(need['FIX_P32.csv'].open())) if have['FIX_P32.csv'] else []
    check('JRN-267 FIX_P32.csv: every finding closed (0 open)', rows and not [x for x in rows if x['status'] == 'open'], [x for x in rows if x['status'] == 'open'][:3])
    cl = need['changelog'].read_text() if have['changelog'] else ''
    check('JRN-267 CHANGELOG has the Phase 32 / G3 line', 'Phase 32' in cl)
    g3 = need['G3 gate record'].read_text() if have['G3 gate record'] else ''
    check('JRN-268 the gate record lists phases 23–32 with their iterations', all(f'Phase {n}' in g3 for n in range(23, 33)), g3[:200])


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:1500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
