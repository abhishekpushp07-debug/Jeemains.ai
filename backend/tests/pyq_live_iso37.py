"""TEST-ONLY Phase 37b (REQ-327..329, 331; JRN-302, 303, 305): the TEST PYQs Live with attached and owner (manual) solutions, the student PYQ list
by year with the year filter, start → submit scored +4 / −1 with the solutions shown; the written mock (picture included) Draft → Live and taken by a
TEST student, its picture delivered as a hash-named public part; the NEET 2027 paper section takes exactly one paper (a second refused with its
reason), and attempt_papers / shift_papers are a list of one with no shift wording. Disposable DB; storage mocked; no AI.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/pyq_live_iso37.py   (drops only its own disposable database)
"""
import asyncio, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain, client  # noqa: E402
from pyq_write_iso37 import SUBJ, printed, png, written, doc  # noqa: E402
from tejas import structure  # noqa: E402

DB = H.TDB
SOL = {1: 'TEST worked solution one.', 2: 'TEST worked solution two.', 3: 'TEST worked solution three.'}
MANUAL = 'TEST owner manual solution for Q4.'


def paper(year):
    out = []
    for i, s in enumerate(SUBJ):
        out.append(s)
        for n in range(i * 45 + 1, i * 45 + 46):
            out += [f'{n}. TEST NEET {year} {s} question {n}: choose the keyed option.', '(1) first', '(2) second', '(3) third', '(4) fourth']
    out.append('Answer Key')
    out.append('  '.join(f"{n}. ({'ABCD'.index(printed(n)) + 1})" for n in range(1, 181)))
    out.append('Solutions')
    out += [f'{n}. {t}' for n, t in SOL.items()]
    return '\n'.join(out)


async def live(own, sid):
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': sid}], 'to': 'live'}); await drain(200)
    return r, (await doc(sid))['status']


async def student(tag):
    c = client(); ph = '9' + str(uuid.uuid4().int)[:9]
    await c.post('/api/auth/phone/signup', json={'phone': ph, 'pin': '4826', 'confirm_pin': '4826'})
    await DB.tejas_phone_profiles.update_one({'phone': {'$regex': ph[-8:] + '$'}}, {'$set': {'name': 'TEST ' + tag}})
    return c


async def sit(stu, sid, pick):
    await stu.post(f'/api/sets/{sid}/preflight', json={})
    st = await stu.post(f'/api/sets/{sid}/start', json={'start_key': 'k37-' + uuid.uuid4().hex[:12], 'device_checked': True}); aid = st.json().get('id')
    a = await DB.tejas_attempts.find_one({'id': aid}) or {}
    await DB.tejas_attempts.update_one({'id': aid}, {'$set': {k: a[k] - 400 for k in ('started_at', 'deadline', 'ready_until') if a.get(k)}})
    for q in (await doc(sid))['questions']:
        v = pick(q)
        if v:
            await stu.put(f'/api/attempts/{aid}/answers/{q["id"]}', json={'value': v, 'revision': 1, 'request_id': str(uuid.uuid4())})
    sub = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True}); await drain(100)
    return aid, st.status_code, sub.status_code, (await DB.tejas_attempts.find_one({'id': aid}) or {}).get('summary') or {}


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed(); H.AI_CALLS.update(ask=0, solve=0)
    own, _ = await mkstaff('owner', 'own37b')
    # ---- R / S: a 2025 PYQ with attached solutions + one owner manual solution; a 2024 PYQ
    ids = {}
    for y in (2025, 2024):
        st, p = await written(own, 'neet-ug:pyq', title=f'TEST NEET UG PYQ {y}', year=y)
        await own.post(f"/api/admin/master/written/{p['id']}/paste", json={'text': paper(y)}); ids[y] = p['id']
    s = await doc(ids[2025]); q4 = s['questions'][3]
    body = {**{k: q4['input'][k] for k in ('subject', 'type', 'text', 'options', 'answer')}, 'id': q4['id'], 'solution': MANUAL}
    r = await own.put(f"/api/admin/master/written/{ids[2025]}/questions", json=body)
    s = await doc(ids[2025])
    check('R the pasted Solutions part is attached to Q1–Q3 as worked solutions', [(q['solution'], q['solution_kind']) for q in s['questions'][:3]] == [(t, 'supplied_worked') for t in SOL.values()],
          [(q['solution'][:30], q['solution_kind']) for q in s['questions'][:3]])
    check("S the owner's own (manual) solution is saved on Q4", r.status_code == 200 and s['questions'][3]['solution'] == MANUAL and s['questions'][3]['solution_kind'] == 'supplied_worked', (r.status_code, r.text[:120]))
    check('R the other questions keep the answer-key-only solution', s['questions'][10]['solution'] == f"Answer: {printed(11)}." and s['questions'][10]['solution_kind'] == 'answer_key_only', s['questions'][10]['solution'])
    for y in (2025, 2024):
        r, stt = await live(own, ids[y])
        check(f'Q the {y} PYQ goes Live', stt == 'published', (r.status_code, r.text[:200]))
    lk = await own.post(f"/api/admin/master/written/{ids[2025]}/key-import", json={'text': '1, A'})
    ld = await own.post(f"/api/admin/master/written/{ids[2025]}/key-import/decide", json={'choices': [{'number': 1, 'use': 'imported'}]})
    check('D a Live paper takes no key import or decision (409, change it with Key sudhaaro)', lk.status_code == ld.status_code == 409 and 'Key sudhaaro' in lk.text, (lk.status_code, ld.status_code, lk.text[:120]))
    # ---- P / U: student list by year, year filter
    stu = await student('PYQ')
    cat = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq'})).json()
    check('P/JRN-302 the PYQ list is by year, newest first: 2025 then 2024', [i.get('pyq_year') for i in cat.get('items', [])] == [2025, 2024] and cat.get('years') == [2025, 2024], (cat.get('years'), [i.get('pyq_year') for i in cat.get('items', [])]))
    f25 = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq', 'year': 2025})).json()
    check('U/JRN-302 the year filter 2025 shows only the 2025 paper; the years stay listed', [i['id'] for i in f25.get('items', [])] == [ids[2025]] and f25.get('total') == 1 and f25.get('years') == [2025, 2024], (f25.get('total'), f25.get('years')))
    f23 = (await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'section': 'pyq', 'year': 2023})).json()
    check('U a year with no paper shows none', f23.get('total') == 0, f23.get('total'))
    check('P the item is titled "NEET UG PYQ · 2025" and is the PYQ kind', cat['items'][0].get('title') == 'NEET UG PYQ · 2025' and cat['items'][0].get('test_kind') == 'pyq', (cat['items'][0].get('title'), cat['items'][0].get('test_kind')))
    # ---- Q: start → submit, +4 / −1; solutions shown
    s = await doc(ids[2025])
    wrong = {q['id'] for q in s['questions'][170:]}   # 10 wrong, 170 right
    aid, a, b, sm = await sit(stu, ids[2025], lambda q: 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4] if q['id'] in wrong else q['answer'])
    check('Q/JRN-302 start → submit: 170 right, 10 wrong → 170×4 − 10 = 670 of 720', a == 200 and b in (200, 202) and (sm.get('score'), sm.get('maximum')) == (670, 720), (a, b, sm.get('score'), sm.get('maximum')))
    res = (await stu.get(f'/api/attempts/{aid}/results')).json()
    text = json.dumps(res)
    check('P the player and the result carry the list name "NEET UG PYQ · 2025"', (await DB.tejas_attempts.find_one({'id': aid}) or {}).get('title') == 'NEET UG PYQ · 2025')
    check('R/S/JRN-302 the result shows the attached solutions and the manual one', all(t in text for t in SOL.values()) and MANUAL in text, [t in text for t in (*SOL.values(), MANUAL)])
    # ---- J / H: the written mock Draft → Live, a TEST student takes it, its picture is a public hash-named part
    st, w = await written(own, 'neet-ug:mocks', title='TEST NEET written mock'); wid = w['id']
    fid = (await own.post(f'/api/admin/master/written/{wid}/images', files={'file': ('fig.png', png(), 'image/png')})).json()['id']
    for n, (subj, extra) in enumerate([('Physics', {'image': fid}), ('Botany', {}), ('Zoology', {})], 1):
        await own.put(f'/api/admin/master/written/{wid}/questions', json={'subject': subj, 'type': 'mcq', 'text': f'TEST written {subj} question {n}',
                                                                          'options': [{'text': t} for t in ('one', 'two', 'three', 'four')], 'answer': 'ABCD'[n], **extra})
    check('J the written mock is a Draft first', (await doc(wid))['status'] == 'draft')
    from tejas import exam_site
    keep_cc = exam_site.SITE.get('content_check')
    exam_site.SITE['content_check'] = False   # Phase 102: this proves the written Draft → Live machine path with a 3-question TEST mock; the NEET
    try:                                      # 180 / 45 × 4 content rule (which would now hold it) is proven in content_check_iso102 / dry_run102
        r, stt = await live(own, wid)
    finally:
        exam_site.SITE['content_check'] = keep_cc
    check('J/JRN-303 Draft → Live', stt == 'published', (r.status_code, r.text[:300]))
    stu2 = await student('Written')
    aid2, a, b, sm = await sit(stu2, wid, lambda q: q['answer'])
    check('J/JRN-303 a TEST student takes it: 3 right = 12 of 12', a == 200 and (sm.get('score'), sm.get('maximum')) == (12, 12), (a, b, sm.get('score'), sm.get('maximum')))
    links = (await stu2.get(f'/api/attempts/{aid2}/assets/links')).json(); parts = links.get('parts', [])
    pr = await client().get(parts[0]) if parts else None
    check('H/JRN-303 the written picture reaches students only as a hash-named public part, cached a year, immutable', pr is not None and pr.status_code == 200
          and pr.headers.get('cache-control', '').startswith('public, max-age=31536000') and 'immutable' in pr.headers.get('cache-control', ''), (len(parts), pr and pr.headers.get('cache-control')))
    # ---- K / L: the NEET 2027 section takes one paper
    st1, p1 = await written(own, 'neet-ug:neet-2027', title='TEST 2027 paper', exam_date='2027-05-02', shift=1, origin='nta')
    s1 = await doc(p1['id']) if st1 == 200 else {}
    check('K/JRN-305 the first NEET 2027 paper is accepted, named without a shift', st1 == 200 and s1.get('display_title') == '2 May 2027 · NTA' and 'Shift' not in s1.get('title', ''), (st1, s1.get('display_title')))
    r2 = await own.post('/api/admin/master/types/neet-ug:neet-2027/written', json={'title': 'TEST 2027 paper two', 'exam_date': '2027-05-03', 'shift': 1, 'origin': 'memory'})
    check('K/JRN-305 a second paper is refused with its reason (409)', r2.status_code == 409 and 'ek hi paper aata hai' in r2.text and '2 May 2027 · NTA' in r2.text, (r2.status_code, r2.text[:300]))
    check('K nothing was saved for the refused paper', await DB.tejas_sets.count_documents({'catalog_section_id': 'neet-ug:neet-2027'}) == 1)
    bk = await own.post('/api/admin/books', json={'filename': 'p.pdf', 'title': 'TEST 2027 second', 'sha256': 'a' * 64, 'size': 1000, 'rights_confirmed': True,
                                                  'section_id': 'neet-ug:neet-2027', 'paper': {'date': '2027-05-04', 'shift': 1, 'origin': 'memory'}})
    check('K a second paper by PDF upload is refused too (409)', bk.status_code == 409 and 'ek hi paper aata hai' in bk.text, (bk.status_code, bk.text[:200]))
    q1 = (await doc(p1['id']))['id']
    for n, subj in enumerate(SUBJ, 1):
        await own.put(f'/api/admin/master/written/{q1}/questions', json={'subject': subj, 'type': 'mcq', 'text': f'TEST 2027 {subj} question', 'options': [{'text': t} for t in 'abcd'], 'answer': 'A'})
    exam_site.SITE['content_check'] = False   # Phase 102: the one-paper / no-shift contract of a 2-question TEST paper (content rule: content_check_iso102)
    try:
        r, stt = await live(own, q1)
    finally:
        exam_site.SITE['content_check'] = keep_cc
    stu3 = await student('2027'); structure._seen['at'] = -1e9
    ap = await stu3.get('/api/attempt-papers/neet-2027'); apj = ap.json()
    check('L/JRN-305 attempt_papers is a list of one, with no shift field or word', stt == 'published' and ap.status_code == 200 and apj.get('total') == 1 and len(apj.get('items', [])) == 1
          and 'shift' not in apj['items'][0] and 'Shift' not in json.dumps(apj), (stt, ap.status_code, apj.get('total'), apj.get('items', [{}])[0].keys() if apj.get('items') else None))
    from tejas import shift_papers
    shift_papers._cache.clear()
    sp = (await stu3.get('/api/shift-papers')).json()
    check("L/JRN-305 shift_papers is a list of one, keyed by the paper's date, with no shift field or word", len(sp.get('papers', [])) == 1 and 'shift' not in sp['papers'][0]
          and sp['papers'][0].get('paper') == '2027-05-02' and 'Shift' not in json.dumps(sp) and '-s1' not in json.dumps(sp), sp)
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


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
