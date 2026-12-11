"""TEST-ONLY Phase 22 (REQ-205..212, JRN-183..188/190): NEET UG section defaults. A disposable DB (storage + AI mocked, no network).
Wording (no shift / session), hub order 04 §4, Results + Live-only rule, EXAM_RULES minutes / marking, "Mock type jodo", four subjects,
path line data, PYQ title "NEET UG PYQ · <year>", a second PYQ of a year still saves, Library filter, preview-DB text migration once.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/sections_neet_iso22.py   (drops only its own disposable database)
"""
import asyncio, re, secrets, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from tejas import structure, exam_site  # noqa: E402

DB = H.TDB
ORDER = ['mocks', 'chapters', 'pyq', 'aits', 'neet-2027']
NAMES = ['Mock Tests', 'Chapter-wise Tests', 'PYQ Papers', 'All India NEET Test Series', 'NEET 2027 paper']
PYQ_TEXT = 'Choose a year. Start the full paper or revisit your results.'
BAD = re.compile(r'shift|session', re.I)
OLD = {'pyq': ('PYQ Papers', 'Choose an exam date and shift. Start a full paper or revisit your results.', 1), 'mocks': (None, None, 2),
       'chapters': (None, None, 3), 'aits': ('All India Test Series', 'One paper a day with an all-India rank.', 4), 'neet-2027': (None, None, 5)}


async def secs():
    return await DB.tejas_catalog_sections.find({'exam_slug': 'neet-ug'}, {'_id': 0}).sort('order', 1).to_list(50)


async def hub(stu):
    d = (await stu.get('/api/catalog/exams/neet-ug')).json()
    return [s['slug'] for s in d.get('sections', [])]


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    check('JeeLive defaults kept in code (PYQ text with its date and shift)', structure.SECTION_DEFAULTS['pyq'][1].startswith('Choose an exam date and shift'), structure.SECTION_DEFAULTS['pyq'])
    H.use_neet()
    await structure.seed(); await structure.seed()
    s = await secs()
    check('NEET sections in the 04 §4 hub order: Mock Tests, Chapter-wise, PYQ, All India series, NEET 2027 paper', [x['slug'] for x in s] == ORDER, [x['slug'] for x in s])
    check('NEET section titles', [x['name'] for x in s] == NAMES, [x['name'] for x in s])
    check('PYQ subtitle: "Choose a year. Start the full paper or revisit your results."', next((x['description'] for x in s if x['slug'] == 'pyq'), '') == PYQ_TEXT, [x['description'] for x in s])
    check('no "shift" or "session" in any NEET section name or subtitle', not any(BAD.search((x['name'] or '') + ' ' + (x.get('description') or '')) for x in s), [x['description'] for x in s])
    rules = {x['slug']: x.get('defaults') for x in s}
    check('type minutes / marking from EXAM_RULES: 180 min, +4 / −1 (chapter tests 60 min)', all(rules[k] == {'minutes': 180, 'correct': 4, 'wrong': -1} for k in ('mocks', 'pyq', 'aits', 'neet-2027'))
          and rules['chapters'] == {'minutes': 60, 'correct': 4, 'wrong': -1}, rules)
    # ---- a preview DB seeded before this phase: old text / order move once; an owner's later edit stays
    for k, (name, desc, order) in OLD.items():
        await DB.tejas_catalog_sections.update_one({'_id': f'neet-ug:{k}'}, {'$set': {'order': order, **({'name': name, 'description': desc} if name else {})}})
    await DB.tejas_migrations.delete_many({})
    await structure.seed()
    s = await secs()
    check('old (Phase 21) NEET text and order move to the NEET defaults on the next start', [x['slug'] for x in s] == ORDER and [x['name'] for x in s] == NAMES
          and next(x['description'] for x in s if x['slug'] == 'pyq') == PYQ_TEXT, [(x['slug'], x['name']) for x in s])
    own, _ = await mkstaff('owner', 'own22')
    r = await own.patch('/api/admin/catalog/sections/neet-ug:pyq', json={'name': 'TEST Saal ke paper'})
    ids = [x['id'] for x in s]
    await own.post('/api/admin/catalog/exams/neet-ug/sections/order', json={'ids': [ids[2], *ids[:2], *ids[3:]]})
    await structure.seed()
    s = await secs()
    check("the owner's own name and order stay after a restart", r.status_code == 200 and [x['slug'] for x in s][0] == 'pyq' and s[0]['name'] == 'TEST Saal ke paper', [(x['slug'], x['name']) for x in s])
    await own.patch('/api/admin/catalog/sections/neet-ug:pyq', json={'name': 'PYQ Papers'})
    await own.post('/api/admin/catalog/exams/neet-ug/sections/order', json={'ids': ids})
    # ---- student hub: Live-only, in order, Results is the page's own card
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '97' + f'{secrets.randbelow(10 ** 8):08d}', 'pin': '4826', 'confirm_pin': '4826'})
    check('a student signs up', r.status_code == 200, r.text[:200])
    check('no Live mock anywhere: no section on the hub', await hub(stu) == [], await hub(stu))
    t = time.time()
    await mkset('P22', exam='NEET UG', test_kind='pyq', catalog_section_id='neet-ug:pyq', pyq_year=2025, live_enabled=True)
    await mkset('M22', exam='NEET UG', test_kind='mock', catalog_section_id='neet-ug:mocks', live_enabled=True)
    await mkset('D22', exam='NEET UG', test_kind='chapter', catalog_section_id='neet-ug:chapters', chapter_subject='Botany', chapter_number=1, status='draft')
    check('Live PYQ + Live mock, chapter test only Draft: Mock Tests then PYQ Papers (no Chapter-wise)', await hub(stu) == ['mocks', 'pyq'], await hub(stu))
    await mkset('C22', exam='NEET UG', test_kind='chapter', catalog_section_id='neet-ug:chapters', chapter_subject='Zoology', chapter_number=1, live_enabled=True, start_at=t - 60, end_at=t + 86400)
    await mkset('A22', exam='NEET UG', test_kind='pyq', master_pyq=True, catalog_section_id='neet-ug:neet-2027', pyq_year=2027, pyq_date='2027-05-02', pyq_shift=0,
                attempt_origin='nta', live_enabled=True)
    structure._seen['at'] = -1e9
    check('Phase 36: the Chapter-wise switch starts Off, so its Live chapter test shows nothing: mocks, pyq, neet-2027', await hub(stu) == ['mocks', 'pyq', 'neet-2027'], await hub(stu))
    await H.TDB.tejas_catalog_sections.update_one({'_id': 'neet-ug:chapters'}, {'$set': {'hidden': False}}); structure._seen['at'] = -1e9   # the owner turns it On
    check('with a Live chapter test and the Live NEET 2027 paper: mocks, chapters, pyq, neet-2027 (series off)', await hub(stu) == ['mocks', 'chapters', 'pyq', 'neet-2027'], await hub(stu))
    d = (await stu.get('/api/catalog/exams/neet-ug')).json()
    check('the NEET 2027 paper section: a list with one paper', [(x['slug'], x.get('live_count'), x['layout']) for x in d['sections'] if x['slug'] == 'neet-2027'] == [('neet-2027', 1, 'list')], d['sections'])
    got = [x['id'] for x in (await stu.get('/api/exam-navigation/neet-ug/catalogue?section=neet-2027')).json().get('items', [])]
    check('its catalogue lists that one paper', len(got) == 1 and got[0].startswith('TEST_S173_A22'), got)
    # ---- owner: Mock type jodo, Master views, PYQ titles
    r = await own.post('/api/admin/catalog/exams/neet-ug/sections', json={'name': 'TEST Revision Tests', 'layout': 'list', 'kind': 'custom'})
    check('"Mock type jodo" on NEET UG: a NEET type with 180 min, +4 / −1', r.status_code == 200 and r.json().get('defaults') == {'minutes': 180, 'correct': 4, 'wrong': -1}, r.text[:200])
    r = await own.post('/api/admin/catalog/exams/neet-ug/sections', json={'name': 'PYQ again', 'layout': 'list', 'kind': 'pyq'})
    check('a second PYQ type: 409 as before', r.status_code == 409, r.status_code)
    cat = (await own.get('/api/admin/catalog')).json()['items']
    e = next((x for x in cat if x['slug'] == 'neet-ug'), {})
    check('MasterExam data: four subjects Physics, Chemistry, Botany, Zoology', e.get('subjects') == ['Physics', 'Chemistry', 'Botany', 'Zoology'], e.get('subjects'))
    m = (await own.get('/api/admin/master/types/neet-ug:pyq/mocks')).json()
    check('MasterType data for the path line: exam NEET UG, section PYQ Papers', (m.get('exam') or {}).get('name') == 'NEET UG' and (m.get('section') or {}).get('name') == 'PYQ Papers', (m.get('exam'), m.get('section', {}).get('name')))
    r1 = await own.post('/api/admin/master/types/neet-ug:pyq/written', json={'title': 'TEST paper one', 'year': 2025})
    r2 = await own.post('/api/admin/master/types/neet-ug:pyq/written', json={'title': 'TEST paper two', 'year': 2025})
    check('two PYQs for 2025 both save (the second is only warned about on the page)', r1.status_code == 200 and r2.status_code == 200, (r1.status_code, r1.text[:150], r2.status_code))
    rows = [await DB.tejas_sets.find_one({'id': x.json().get('id')}) or {} for x in (r1, r2)]
    check('PYQ title "NEET UG PYQ · 2025"', [x.get('display_title') for x in rows] == ['NEET UG PYQ · 2025'] * 2, [x.get('display_title') for x in rows])
    items = (await own.get('/api/admin/master/types/neet-ug:pyq/mocks')).json().get('items', [])
    check('Master lists them with that title and their year', sum(1 for x in items if x.get('title') == 'NEET UG PYQ · 2025' and x.get('year') == 2025) == 2, [(x.get('title'), x.get('year')) for x in items])
    r = await own.post('/api/admin/master/types/neet-ug:mocks/written', json={'title': 'TEST Mock 22'})
    check('a mock keeps the title the owner typed', r.status_code == 200 and (await DB.tejas_sets.find_one({'id': r.json().get('id')}) or {}).get('display_title') is None, r.text[:150])
    r = await own.post('/api/admin/master/types/neet-ug:neet-2027/written', json={'title': '2 May 2027 · NTA', 'exam_date': '2027-05-02', 'shift': 1, 'origin': 'nta'})
    # Phase 37: the NEET 2027 section takes one paper and this suite already has its Live one, so a second is refused with its reason
    # (the written paper's shift-free name "2 May 2027 · NTA" is proven in pyq_live_iso37)
    check('NEET 2027 paper: a second paper is refused (409, one paper only)', r.status_code == 409 and 'ek hi paper aata hai' in r.text, (r.status_code, r.text[:150]))
    lib = (await own.get('/api/admin/library')).json()
    check('Library filters offer NEET UG (first)', [x['slug'] for x in lib.get('exams', [])][:1] == ['neet-ug'], lib.get('exams'))
    check('JeeLive default unchanged: no NEET overrides without the site file', exam_site.load('/nonexistent.json')['sections'] == {} and exam_site.load('/nonexistent.json')['pyq_title'] == '')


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
