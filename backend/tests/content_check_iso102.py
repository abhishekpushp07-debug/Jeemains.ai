"""TEST-ONLY Phase 102 (REQ-630–638, Q-80, JRN-552–555 / 557–559): the content checker on disposable NEET DBs. No AI, no preview data.
552 a correct 180-question paper passes every check and publishes · 553 seven broken papers are named with exact question numbers and
cannot be published (paper unchanged) · 554 chapter pool counts + short chapters · 555 bulk publish preview, only passing papers go Live
· 557 "Ab kya karna hai" follows real state · 558 search (masked phone only) · 559 student 403 / signed-out 401 · handbook = memory files
· JeeLive (flag off): the gate is a no-op.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/content_check_iso102.py"""
import asyncio, copy, json, os, re, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, check, RESULTS, mkstaff, client  # noqa: E402
from publish_neet_iso35 import student  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from tejas import structure, exam_site, content_check as CC  # noqa: E402
from tejas.content import publish_validated  # noqa: E402

SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
RULES = {'minutes': 200, 'correct': 4, 'wrong': -1, 'skipped': 0, 'solution_release': 'after_submit', 'navigation': 'free', 'numeric_policy': 'integer_exact'}
MEM = Path('/app/memory/neetlive/handbook')


def J(r):
    d = r.json()
    return d.get('data', d) if isinstance(d, dict) and 'data' in d and 'error' in d else d


def qs(tag):
    return [{'id': f'{tag}-q{n + 1}', 'number': n + 1, 'type': 'mcq', 'subject': SUBJ[n // 45], 'section': SUBJ[n // 45],
             'options': {L: f'TEST {tag} option {L} {n + 1}' for L in 'ABCD'}, 'answer': 'ABCD'[n % 4], 'text': f'TEST {tag} {SUBJ[n // 45]} question {n + 1}',
             'solution': 'TEST solution', 'solution_number': n + 1, 'approved': True, 'chapter': 'Units and Measurements'} for n in range(180)]


async def paper(tag, questions, status='draft', **extra):
    sid = f'{tag}-{uuid.uuid4().hex[:6]}'
    await H.TDB.tejas_sets.insert_one({'id': sid, 'status': status, 'audience': 'all', 'title': f'NEET Check {tag}', 'version': 0, 'revision': 1, 'exam': 'NEET UG',
                                      'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': questions, 'rules': dict(RULES), 'source': 'TEST',
                                      'attribution': 'TEST', 'rights_upload': True, 'rights_publish': True, 'rights_report': True, 'created_at': 0, **extra})
    return sid


def broken():
    out = {}
    q = qs('n179'); out['count 179'] = (q[:179], 'count', [])
    q = qs('p46'); q[135]['subject'] = 'Physics'; out['46 Physics'] = (q, 'subjects', [])
    q = qs('key'); q[16]['answer'] = ''; out['key missing Q17'] = (q, 'key', [17])
    q = qs('opt'); q[49]['options'].pop('D'); out['3 options Q50'] = (q, 'options', [50])
    q = qs('pic'); q[59]['c_refs'] = [{'file_id': 'TEST-missing-file', 'part': 'q'}]; out['broken picture Q60'] = (q, 'pictures', [60])
    q = qs('txt'); q[89]['text'] = ''; out['empty text Q90'] = (q, 'text', [90])
    q = qs('dup'); q[120]['text'], q[120]['options'] = q[119]['text'], dict(q[119]['options']); out['duplicate Q120 / Q121'] = (q, 'duplicates', [120, 121])
    q = qs('mark'); q[9]['scoring'] = {'correct': 4, 'wrong': 0, 'skipped': 0}; out['marking Q10'] = (q, 'marking', [10])
    return out


async def try_publish(sid, u):
    try:
        await publish_validated(sid, {'confirm': True}, u)
        return 200, ''
    except HTTPException as exc:
        return exc.status_code, str(exc.detail)


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    exam_site.SITE['released_holds'] = list(set((exam_site.SITE.get('released_holds') or []) + ['publication']))
    own, _ = await mkstaff('owner', 'own102'); ou = {'id': 'TEST-owner-102', 'role': 'owner'}
    kid = await student('CC102')
    anon = client()

    # 559 + handbook
    doors = [('GET', '/api/admin/content-check/papers'), ('GET', '/api/admin/content-check/sets/x'), ('POST', '/api/admin/content-check/bulk-preview'),
             ('POST', '/api/admin/content-check/bulk-publish'), ('GET', '/api/admin/content-check/chapters'), ('GET', '/api/admin/next-steps'),
             ('GET', '/api/admin/search?q=te'), ('GET', '/api/admin/handbook')]
    got = [((await kid.request(m, p, json={'items': ['x']} if m == 'POST' else None)).status_code, (await anon.request(m, p, json={'items': ['x']} if m == 'POST' else None)).status_code) for m, p in doors]
    check('559 / REQ-637 / 638: checker, handbook, next steps and search answer 403 to a student and 401 signed out', all(g == (403, 401) for g in got), got)
    hb = J(await own.get('/api/admin/handbook'))
    files = sorted(MEM.glob('*.md'))
    check('551 / REQ-629: the handbook route gives every memory/neetlive/handbook file, word for word, with a section list',
          [s['id'] for s in hb['sections']] == [f.stem for f in files] and all(s['text'] == f.read_text() for s, f in zip(hb['sections'], files)) and len(files) >= 6,
          [s['id'] for s in hb['sections']])

    # 557 empty
    n0 = {i['key']: i for i in J(await own.get('/api/admin/next-steps'))['items']}
    check('557: on an empty DB "Ab kya karna hai" says 0 papers Live, series / Student Choice / Witcircle / Wit Card not done, each with its screen',
          not n0['published']['done'] and n0['published']['line'].startswith('0 paper') and n0['published']['go'] == '/super-admin/exam/neet-ug' and not n0['choice']['done']
          and not n0['witcircle']['done'] and not n0['witcard']['done'] and all(i['go'].startswith('/super-admin') for i in n0.values()), {k: (v['done'], v['line']) for k, v in n0.items()})

    # 552 good paper
    good = await paper('good', qs('good'))
    r = J(await own.get(f'/api/admin/content-check/sets/{good}'))
    check('552: a correct 180-question paper passes every check (count, 45 × 4, A–D, key, text, duplicates, marking 720, pictures)',
          r['ok'] and [c['key'] for c in r['checks']] == ['count', 'subjects', 'options', 'key', 'text', 'duplicates', 'marking', 'pictures'], [(c['key'], c['line']) for c in r['checks'] if not c['ok']])
    st = await try_publish(good, ou)
    doc = await H.TDB.tejas_sets.find_one({'id': good})
    check('552: …and it publishes', st[0] == 200 and doc['status'] == 'published', (st, doc.get('status')))

    # 553 broken papers
    for name, (q, key, numbers) in broken().items():
        sid = await paper('b' + key, copy.deepcopy(q))
        before = await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
        r = J(await own.get(f'/api/admin/content-check/sets/{sid}'))
        c = next(x for x in r['checks'] if x['key'] == key)
        st = await try_publish(sid, ou)
        after = await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
        named = (c['numbers'] == numbers) and all(f'{n}' in c['line'] for n in numbers)
        check(f'553 / Q-80: {name}: the check "{key}" fails in Hinglish with its exact question numbers; publishing is blocked; the paper is unchanged',
              not r['ok'] and not c['ok'] and named and st[0] == 400 and after == before and after['status'] == 'draft', (c['line'], c['numbers'], st))

    # JeeLive: the gate is a no-op with the flag off
    exam_site.SITE['content_check'] = False
    try:
        sid = await paper('jee', qs('jee')[:179])
        st = await try_publish(sid, ou)
    finally:
        exam_site.SITE['content_check'] = True
    check('REQ-642: with the site flag off (JeeLive), a 179-question paper publishes as before (the gate does nothing)', st[0] == 200, st)

    # Z1: Off → Live after an edit (digest of what passed)
    async def offlive(sid, edit=None):
        off = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'off'})
        if edit:
            await H.TDB.tejas_sets.update_one({'id': sid}, edit)
        before = await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
        r = J(await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'}))
        return off.status_code, r, before, await H.TDB.tejas_sets.find_one({'id': sid}, {'_id': 0})
    d0 = (await H.TDB.tejas_sets.find_one({'id': good}))['content_check_digest']
    o1, r1, _, a1 = await offlive(good)
    check('Z1 case 1: a paper that passed keeps its digest; untouched Off → Live is allowed (no re-check: digest unchanged)',
          d0 == CC.digest(a1) and o1 == 200 and r1['done'] == 1 and not a1.get('owner_unlive') and a1['content_check_digest'] == d0, (o1, r1, a1.get('owner_unlive')))
    o2, r2, _, a2 = await offlive(good, {'$set': {'questions.4.text': 'TEST good Physics question 5 (edited, still fine)'}})
    check('Z1 case 2: edited but still valid → Off → Live allowed, and the digest moves to the new content',
          r2['done'] == 1 and not a2.get('owner_unlive') and a2['content_check_digest'] == CC.digest(a2) != d0, (r2, a2.get('owner_unlive')))
    o3, r3, b3, a3 = await offlive(good, {'$unset': {'questions.49.options.D': ''}})
    check('Z1 case 3: edited into broken (Q50 lost option D) → Live refused with the Hinglish held reason; the paper stays Off and unchanged',
          r3['done'] == 0 and any('Live nahi hua' in x.get('reason', '') and '50' in x.get('reason', '') for x in r3['skipped']) and a3.get('owner_unlive') and a3 == b3, (r3, a3.get('owner_unlive')))
    legacy = await paper('legacy', qs('legacy')[:179], status='published', owner_unlive=True, start_at=0, version=1)
    r4 = J(await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': legacy}], 'to': 'live'}))
    l4 = await H.TDB.tejas_sets.find_one({'id': legacy}, {'_id': 0})
    check('Z1 legacy: a published paper with no digest (e.g. preview TEST fixtures) goes Off → Live exactly as before, even if it would fail',
          r4['done'] == 1 and not l4.get('owner_unlive') and 'content_check_digest' not in l4, (r4, l4.get('owner_unlive')))
    exam_site.SITE['content_check'] = False
    try:
        r5 = J(await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': good}], 'to': 'live'}))
    finally:
        exam_site.SITE['content_check'] = True
    a5 = await H.TDB.tejas_sets.find_one({'id': good}, {'_id': 0})
    check('Z1 JeeLive (flag off): the same broken edited paper goes Live as before', r5['done'] == 1 and not a5.get('owner_unlive'), r5)

    # 555 bulk: three Off papers, one broken
    ids = [await paper(f'bulk{i}', qs(f'bulk{i}') if i < 2 else qs(f'bulk{i}')[:179], status='published', owner_unlive=True, start_at=0, version=1) for i in range(3)]
    pre = J(await own.post('/api/admin/content-check/bulk-preview', json={'items': ids}))
    pub = J(await own.post('/api/admin/content-check/bulk-publish', json={'items': ids}))
    states = [await H.TDB.tejas_sets.find_one({'id': i}, {'_id': 0, 'owner_unlive': 1}) for i in ids]
    check('555 / REQ-633: the preview lists all 3 with results; only the 2 passing go Live; the broken one stays Off with its reason',
          [r['id'] for r in pre['items']] == ids and pre['publishable'] == ids[:2] and pre['blocked'] == ids[2:] and pub['done'] == 2
          and [bool(s.get('owner_unlive')) for s in states] == [False, False, True] and pub['blocked'][0]['id'] == ids[2] and '179' in pub['blocked'][0]['reason'],
          (pre.get('publishable'), pub.get('done'), pub.get('skipped'), [s.get('owner_unlive') for s in states]))

    # 554 chapter pool
    for subj, chap, n in (('Physics', 'Units and Measurements', 30), ('Physics', 'Motion in a Straight Line', 1), ('Botany', 'The Living World', 12)):
        await H.TDB.tejas_sets.insert_one({'id': f'ch-{uuid.uuid4().hex[:6]}', 'status': 'published', 'audience': 'all', 'title': chap, 'exam': 'NEET UG', 'catalog_section_id': 'neet-ug:chapters',
                                          'test_kind': 'chapter', 'chapter_subject': subj, 'chapter_number': 1, 'live_enabled': True, 'version': 1, 'revision': 1, 'rules': dict(RULES), 'source': 'TEST', 'attribution': 'TEST',
                                          'questions': [{'id': f'c{i}', 'number': i + 1, 'type': 'mcq', 'answer': 'A', 'options': {L: L for L in 'ABCD'}} for i in range(n)]})
    await own.patch('/api/admin/catalog/sections/neet-ug:chapters', json={'hidden': False})
    from tejas import choice as CHO
    CHO._pool.update(value=None, at=-1e9)
    pool = J(await own.get('/api/admin/content-check/chapters'))
    by = {s['subject']: s for s in pool['subjects']}
    ph = {c['name']: c for c in by['Physics']['chapters']}
    check('554 / REQ-632: ready counts per subject and chapter; chapters below the minimum for the Student Choice limits are flagged',
          by['Physics']['ready'] == 31 and by['Botany']['ready'] == 12 and by['Physics']['need'] == 45 and by['Physics']['short'] and ph['Units and Measurements']['ready'] == 30
          and not ph['Units and Measurements']['short'] and ph['Motion in a Straight Line']['short'] and by['Chemistry']['ready'] == 0 and by['Chemistry']['short_chapters'] == len(by['Chemistry']['chapters']),
          {s: (v['ready'], v['need'], v['short_chapters']) for s, v in by.items()})

    # 557 partial state: one Live paper now, a read upload with a missing key
    mq = qs('mock'); mq[4]['answer'] = ''
    await H.TDB.tejas_book_mocks.insert_one({'_id': 'TEST-mock-102', 'book_id': 'TEST-book-102', 'label': 'NEET Check upload', 'state': 'held', 'set_id': None, 'questions': mq, 'rules': {**RULES, 'exam': 'NEET UG'}})
    n1 = {i['key']: i for i in J(await own.get('/api/admin/next-steps'))['items']}
    check('557: with content the list changes: papers Live, 1 upload to fix, 1 paper with an incomplete key, each linking to its screen',
          n1['published']['done'] and not n1['published']['line'].startswith('0') and n1['fix']['line'].startswith('1 ') and n1['key']['line'].startswith('1 ') and n1['key']['go'] == '/super-admin/content-check',
          {k: (v['done'], v['line']) for k, v in n1.items()})

    # 558 search
    prof = await H.TDB.tejas_phone_profiles.find_one({'name': 'TEST CC102'}, {'phone': 1, 'id': 1})
    await H.TDB.tejas_phone_profiles.update_one({'id': prof['id']}, {'$set': {'display_name': 'Ananya TEST'}})
    full = re.sub(r'\D', '', prof['phone'])
    by_name = J(await own.get('/api/admin/search', params={'q': 'Check good'}))
    by_id = J(await own.get('/api/admin/search', params={'q': good}))
    by_phone = J(await own.get('/api/admin/search', params={'q': full[-4:]}))
    by_dn = J(await own.get('/api/admin/search', params={'q': 'Ananya'}))
    blob = json.dumps([by_name, by_id, by_phone, by_dn], ensure_ascii=False)
    check('558 / REQ-636: search finds the paper by name and id, the student by the last 4 digits and by display name, and each opens its screen',
          any(p['id'] == good for p in by_name['papers']) and by_id['papers'][0]['id'] == good and by_id['papers'][0]['go'].startswith('/super-admin/exam/neet-ug/')
          and any(s['id'] == prof['id'] for s in by_phone['students']) and any(s['id'] == prof['id'] for s in by_dn['students'])
          and by_dn['students'][0]['go'] == f'/super-admin/students?q={full[-4:]}', (by_id['papers'][:1], by_dn['students'][:1]))
    check('558: no full phone number in any search result (masked •••••• last 4 only)', full not in blob and full[-10:] not in blob and '•••••• ' + full[-4:] in blob, by_dn['students'][:1])
    print(f'TOTAL {len(RESULTS)} PASS {sum(1 for r in RESULTS if r[1])} FAIL {sum(1 for r in RESULTS if not r[1])}', flush=True)


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)


if __name__ == '__main__':
    asyncio.run(run())
