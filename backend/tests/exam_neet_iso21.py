"""TEST-ONLY Phase 21 (REQ-197..204, JRN-177/178/180/181): NEET UG is the built-in exam. A disposable DB (storage + AI mocked, no network):
a fresh DB seeds NEET UG only, three seeds (= restarts) leave one record, old JEE / BITSAT / COMEDK records get hidden with their data kept.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/exam_neet_iso21.py   (drops only its own disposable database)
"""
import asyncio, secrets, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from tejas import structure, exam_site  # noqa: E402

DB = H.TDB
KINDS = ['mocks', 'chapters', 'pyq', 'aits', 'neet-2027']   # Phase 22: the 04 §4 hub order
OLD = [('jee-main', 'JEE Main', 'JEE', ['Physics', 'Chemistry', 'Mathematics'], 1), ('bitsat', 'BITSAT', 'BITS', ['Physics', 'Chemistry', 'Mathematics'], 2),
       ('comedk', 'COMEDK', 'COMEDK', ['Physics', 'Chemistry', 'Mathematics'], 3)]


def items(r):
    return [e['slug'] for e in r.json().get('items', [])]


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    check('JeeLive default kept when a site has no file', exam_site.load('/nonexistent/site.json') == exam_site.JEELIVE, exam_site.load('/nonexistent/site.json'))
    check('JeeLive default seeds JEE Main, BITSAT, COMEDK (code kept)', [e[0] for e in structure.KNOWN_EXAMS if e[0] in exam_site.JEELIVE['builtin']] == ['jee-main', 'bitsat', 'comedk'])
    H.use_neet()
    check('this site (LOCAL file) seeds NEET UG only', [e[0] for e in structure.builtin()] == ['neet-ug'], structure.builtin())
    check("EXAM_RULES['NEET UG'] == (180, 4, -1); JEE / BITSAT / COMEDK rules kept",
          structure.EXAM_RULES['NEET UG'] == (180, 4, -1) and {'JEE Main', 'BITSAT', 'COMEDK'} <= set(structure.EXAM_RULES), structure.EXAM_RULES)
    # ---- fresh DB, three starts
    for _ in range(3):
        await structure.seed()
    ex = await DB.tejas_catalog_exams.find({}, {'_id': 0}).to_list(20)
    check('fresh DB, 3 starts: exactly one exam, NEET UG', [e['slug'] for e in ex] == ['neet-ug'], [e['slug'] for e in ex])
    e = ex[0] if ex else {}
    check('NEET UG: key, short, 4 subjects, its colour, built in, shown',
          (e.get('key'), e.get('short'), e.get('subjects'), e.get('color'), e.get('builtin'), e.get('shown')) == ('NEET UG', 'NEET', ['Physics', 'Chemistry', 'Botany', 'Zoology'], 'neet-ug', True, True), e)
    secs = await DB.tejas_catalog_sections.find({}, {'_id': 0}).sort('order', 1).to_list(50)
    check('sections: neet-ug mocks, chapters, pyq, aits, neet-2027 (each once, nothing else)', [(s['exam_slug'], s['slug']) for s in secs] == [('neet-ug', k) for k in KINDS], [(s['exam_slug'], s['slug']) for s in secs])
    rules = {s['slug']: s.get('defaults') for s in secs}
    check('section rules from EXAM_RULES: 180 min / +4 / -1 (chapters 60 min)', rules.get('mocks') == {'minutes': 180, 'correct': 4, 'wrong': -1}
          and rules.get('pyq') == rules.get('mocks') and rules.get('chapters') == {'minutes': 60, 'correct': 4, 'wrong': -1}, rules)
    ser = await DB.tejas_series.find({}, {'_id': 0}).to_list(10)
    check('one series: All India NEET, its section, hidden from students', [(c['id'], c['section_id'], c['shown']) for c in ser] == [('all-india-neet-2026-27', 'neet-ug:aits', False)], ser)
    check('no JEE record seeded anywhere (exams, sections, series)', not await DB.tejas_catalog_exams.find_one({'_id': {'$ne': 'neet-ug'}})
          and not await DB.tejas_catalog_sections.find_one({'exam_slug': {'$ne': 'neet-ug'}}) and not await DB.tejas_series.find_one({'exam_slug': {'$ne': 'neet-ug'}}))
    # ---- records from the old seed (as in the preview DB): hidden, never deleted
    t = time.time()
    for slug, key, short, subjects, order in OLD:
        await DB.tejas_catalog_exams.insert_one({'_id': slug, 'slug': slug, 'key': key, 'name': key, 'short': short, 'subjects': subjects, 'color': slug,
                                                 'builtin': True, 'shown': True, 'order': order, 'created_at': t})
        await DB.tejas_catalog_sections.insert_one({'_id': f'{slug}:mocks', 'id': f'{slug}:mocks', 'exam_slug': slug, 'slug': 'mocks', 'kind': 'mocks', 'name': 'Mock Tests',
                                                    'description': '', 'layout': 'list', 'builtin': True, 'hidden': False, 'order': 2, 'created_at': t})
    jee = await mkset('JEE21', exam='JEE Main', test_kind='mock', catalog_section_id='jee-main:mocks', live_enabled=True)
    att = {'id': 'TEST_A21_' + uuid.uuid4().hex[:6], 'set_id': jee, 'user_id': 'TEST_U21', 'status': 'completed', 'exam': 'JEE Main', 'created_at': t}
    await DB.tejas_attempts.insert_one(dict(att))
    before = {c: await DB[c].find({}, {'_id': 0}).sort('id', 1).to_list(100) for c in ('tejas_sets', 'tejas_attempts', 'tejas_catalog_sections')}
    await structure.seed(); await structure.seed()
    old = {x['_id']: x for x in await DB.tejas_catalog_exams.find({'_id': {'$in': [o[0] for o in OLD]}}).to_list(10)}
    check('old JEE Main / BITSAT / COMEDK records still there, now shown False (the state the code has)', sorted(old) == ['bitsat', 'comedk', 'jee-main'] and all(x['shown'] is False for x in old.values()), {k: v.get('shown') for k, v in old.items()})
    check('their other fields untouched', all((x['key'], x['subjects'], x['builtin'], x['order']) == (o[1], o[3], True, o[4]) for o in OLD for x in [old.get(o[0], {})] if x), old)
    after = {c: await DB[c].find({}, {'_id': 0}).sort('id', 1).to_list(100) for c in before}
    check('sets, attempts and sections unchanged byte for byte', after == before, [c for c in before if after[c] != before[c]])
    n = await DB.tejas_audits.count_documents({'action': 'Built-in exams hidden (not seeded on this site)'})
    check('hiding is audited once (the second start changes nothing)', n == 1, n)
    check('still one NEET UG after the old records came back', await DB.tejas_catalog_exams.count_documents({'_id': 'neet-ug'}) == 1)
    # ---- students
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '97' + f'{secrets.randbelow(10 ** 8):08d}', 'pin': '4826', 'confirm_pin': '4826'})
    check('a student signs up', r.status_code == 200, r.text[:200])
    r = await stu.get('/api/catalog/exams'); check('student catalogue lists only NEET UG', r.status_code == 200 and items(r) == ['neet-ug'], items(r))
    hubs = {s: (await stu.get(f'/api/catalog/exams/{s}')).status_code for s in ('neet-ug', 'jee-main', 'bitsat', 'comedk')}
    check('student: NEET UG hub 200; JEE Main / BITSAT / COMEDK hubs 404 (the website sends them to /exams/neet-ug)', hubs == {'neet-ug': 200, 'jee-main': 404, 'bitsat': 404, 'comedk': 404}, hubs)
    for path in (f'/api/sets/{jee}', f'/api/my/sets/{jee}'):
        r = await stu.get(path); check(f'student: hidden JEE test {path.split(jee)[0]}… 404', r.status_code == 404, r.status_code)
    r = await stu.get('/api/exam-navigation/jee-main/catalogue?section=mocks'); check('student: JEE catalogue 404', r.status_code == 404, r.status_code)
    r = await stu.get('/api/series'); check('student series list: neither the NEET (off) nor any JEE series', r.status_code == 200 and r.json().get('items') == [], r.text[:200])
    r = await stu.get('/api/catalog/exams/neet-ug'); d = r.json()
    check('NEET hub: name, 4 subjects, no section before a Live test (Results only on the page)', (d.get('name'), d.get('subjects'), d.get('sections')) == ('NEET UG', ['Physics', 'Chemistry', 'Botany', 'Zoology'], []), d)
    live = await mkset('NEET21', exam='NEET UG', test_kind='mock', catalog_section_id='neet-ug:mocks', live_enabled=True)
    d = (await stu.get('/api/catalog/exams/neet-ug')).json()
    check('NEET hub lists Mock Tests once one is Live', [(s['slug'], s.get('live_count')) for s in d.get('sections', [])] == [('mocks', 1)], d.get('sections'))
    got = [x['id'] for x in (await stu.get('/api/exam-navigation/neet-ug/catalogue?section=mocks')).json().get('items', [])]
    check('NEET mocks catalogue lists it', got == [live], got)
    # ---- owner
    own, _ = await mkstaff('owner', 'own21')
    r = await own.get('/api/admin/catalog'); cards = r.json().get('items', [])
    check('Super Admin Master: one exam card, NEET UG in its colour', r.status_code == 200 and [(c['slug'], c['color']) for c in cards] == [('neet-ug', 'neet-ug')], [(c['slug'], c['color']) for c in cards])
    check('the card has the five section kinds', [s['name'] for s in (cards[0]['sections'] if cards else [])] == ['Mock Tests', 'Chapter-wise Tests', 'PYQ Papers', 'All India NEET Test Series', 'NEET 2027 paper'],
          [s['name'] for s in (cards[0]['sections'] if cards else [])])
    r = await own.get('/api/catalog/exams'); check('owner exam list: NEET UG only (old ones not listed)', items(r) == ['neet-ug'], items(r))
    r = await own.get(f'/api/my/sets/{jee}'); check('owner can still open the hidden JEE test (data kept)', r.status_code == 200, r.status_code)
    r = await own.patch('/api/admin/catalog/exams/neet-ug', json={'shown': False}); check('NEET UG is built in: PATCH 422', r.status_code == 422, r.status_code)
    r = await own.post('/api/admin/catalog/exams', json={'name': 'neet ug', 'short': 'X', 'subjects': ['P'], 'color': 'teal'})
    check('a custom exam named like NEET UG: 409', r.status_code == 409, r.status_code)
    r = await own.post('/api/admin/catalog/exams', json={'name': 'TEST Custom21', 'short': 'TC', 'subjects': ['Physics'], 'color': 'teal'})
    check('a custom exam is still listed for the owner (hidden until shown)', r.status_code == 200 and r.json()['slug'] in items(await own.get('/api/catalog/exams')), r.text[:200])
    check('student hub still NEET only', items(await stu.get('/api/catalog/exams')) == ['neet-ug'])


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
