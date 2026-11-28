"""TEST-ONLY T1 iteration 241: adversarial probes of Misfire Mock (door A/C, list, settle, exclusions) on a throw-away isolated DB.
Reuses the iteration 240 harness. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/misfire_adv_t1_241.py
"""
import asyncio, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, staff, student, err, check, RESULTS, choice, drain, results, save, client  # noqa: E402
from misfire_iso240 import reseed, sit, synced, settings, mk, right, wrong, MIN, QID, entries, sit_mock  # noqa: E402
from tejas import misfire_mock as MM  # noqa: E402

PICK_ON = {'pick': True, 'random': False, 'max_questions': 75, 'max_per_subject': None, 'minutes_per_question': MIN}


async def home(c):
    return (await c.get('/api/my/misfire/mock-home')).json()


async def door_a(owner, ravi):
    # Door A: byte identity with misfire Off, never 5xx
    r = await ravi.get('/api/choice/bank', params={'exam': 'jee-main'})
    check('A all Off -> 404', r.status_code == 404, r.status_code)
    await settings(owner, pick=True)
    r1 = await ravi.get('/api/choice/bank', params={'exam': 'jee-main'})
    check('A pick On, misfire Off: exact old body, no misfire key', r1.status_code == 200 and r1.json() == PICK_ON and b'misfire' not in r1.content, r1.text)
    await settings(owner, pick=True, misfire=True)
    r2 = await ravi.get('/api/choice/bank', params={'exam': 'jee-main'})
    check('A pick On + misfire On: same + misfire true (exact bool)', r2.status_code == 200 and r2.json() == {**PICK_ON, 'misfire': True} and r2.json()['misfire'] is True, r2.text)
    await settings(owner, pick=True, misfire=False)
    r3 = await ravi.get('/api/choice/bank', params={'exam': 'jee-main'})
    import json as _j
    strip = lambda r: _j.dumps(_j.loads(r.content)['data'], separators=(',', ':'))  # noqa: E731  meta.request_id differs per call
    check('A misfire back Off: data byte-identical to before', strip(r3) == strip(r1), (strip(r1), strip(r3)))
    codes = []
    for p in ({'exam': 'bitsat'}, {}, {'exam': 'x' * 500}, {'exam': ''}, {'exam': 'jee-main', 'extra': '1'}):
        codes.append((await ravi.get('/api/choice/bank', params=p)).status_code)
    codes.append((await client().get('/api/choice/bank', params={'exam': 'jee-main'})).status_code)
    check('A odd params / no session never 5xx', all(c < 500 for c in codes), codes)
    await settings(owner, pick=False, misfire=False)


async def owner_save(owner):
    r = await settings(owner, misfire_daily_limit=9)
    check('S limit 9 saved (switch stays Off)', r.status_code == 200 and r.json()['settings']['misfire_daily_limit'] == 9 and r.json()['settings']['misfire'] is False, r.text[:200])
    r = await settings(owner, misfire=True)
    check('S save without limit keeps 9', r.status_code == 200 and r.json()['settings']['misfire_daily_limit'] == 9 and r.json()['settings']['misfire'] is True, r.text[:200])
    r = await settings(owner)
    check('S save without any misfire field keeps On + 9', r.status_code == 200 and r.json()['settings']['misfire'] is True and r.json()['settings']['misfire_daily_limit'] == 9, r.text[:200])
    for lim, ok in ((1, True), (50, True), (0, False), (51, False), (5.0, False), ('5', False), (-1, False)):
        r = await settings(owner, misfire_daily_limit=lim)
        check(f'S limit {lim!r} -> {"200" if ok else "422"}', (r.status_code == 200) == ok and r.status_code < 500, (r.status_code, r.text[:150]))
    r = await settings(owner, misfire=None)
    check('S misfire null = unchanged (200, still On)', r.status_code == 200 and r.json()['settings']['misfire'] is True, (r.status_code, r.text[:150]))
    r = await settings(owner, misfire=1)
    check('S misfire 1 (int) refused', r.status_code == 422, r.status_code)
    await settings(owner, misfire=True, misfire_daily_limit=50)


async def bodies(owner, ravi):
    before = (await home(ravi))['made_today']
    cases = [('float count', {'counts': {'Physics': 2.0}}), ('bool count', {'counts': {'Physics': True}}), ('null count', {'counts': {'Physics': None}}),
             ('string count', {'counts': {'Physics': '2'}}), ('extra subject', {'counts': {'Physics': 1, 'Biology': 1}}),
             ('extra top key', {'counts': {'Physics': 1}, 'junk': 1}), ('101 chapter names', {'counts': {'Physics': 1}, 'chapters': {'Physics': [f'c{i}' for i in range(101)]}}),
             ('201-char name', {'counts': {'Physics': 1}, 'chapters': {'Physics': ['x' * 201]}}), ('chapters as string', {'counts': {'Physics': 1}, 'chapters': {'Physics': 'TEST Physics chapter 1'}}),
             ('chapter name not str', {'counts': {'Physics': 1}, 'chapters': {'Physics': [5]}}), ('extra chapter subject', {'counts': {'Physics': 1}, 'chapters': {'Biology': ['a']}}),
             ('counts as list', {'counts': [1, 2, 3]})]
    for name, body in cases:
        r = await mk(ravi, **body)
        check(f'C strict body: {name} -> 422, not 5xx', r.status_code == 422, (r.status_code, r.text[:150]))
    r = await mk(ravi, counts=None)
    check('C counts null -> 422 range sentence', r.status_code == 422 and err(r) == MM.RANGE, (r.status_code, err(r)))
    r = await mk(ravi, counts={'Physics': 25, 'Chemistry': 25, 'Mathematics': 26})
    check('C 26 in one subject -> range sentence', r.status_code == 422 and err(r) == MM.RANGE, (r.status_code, err(r)))
    r = await ravi.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': '', 'mode': 'misfire', 'counts': {'Physics': 1}})
    check('C empty request_key -> 422', r.status_code == 422, r.status_code)
    r = await ravi.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': 'k' * 201, 'mode': 'misfire', 'counts': {'Physics': 1}})
    check('C 201-char request_key -> 422', r.status_code == 422, r.status_code)
    names = ['TEST Physics chapter 1'] + [f'TEST_nochapter {i}' for i in range(99)]
    r = await mk(ravi, counts={'Physics': 2}, chapters={'Physics': names})
    check('C 100 chapter names (1 real) accepted', r.status_code == 200 and r.json()['given'] == {'Physics': 2, 'Chemistry': 0, 'Mathematics': 0}, (r.status_code, r.text[:200]))
    r = await mk(ravi, counts={'Physics': 2}, chapters={'Physics': ['TEST_nochapter only']})
    check('C only an unknown chapter -> 422 exact empty sentence', r.status_code == 422 and err(r) == MM.EMPTY, (r.status_code, err(r)))
    r = await mk(ravi, counts={'Chemistry': 5})
    check('C count for a subject with 0 open -> 422 empty sentence', r.status_code == 422 and err(r) == MM.EMPTY, (r.status_code, err(r)))
    r = await mk(ravi, counts={'Physics': 2, 'Chemistry': 5})
    check('C Physics 2 + Chemistry 5 (none open) -> given Chemistry 0', r.status_code == 200 and r.json()['given'] == {'Physics': 2, 'Chemistry': 0, 'Mathematics': 0} and
          r.json()['asked'] == {'Physics': 2, 'Chemistry': 5, 'Mathematics': 0}, r.text[:300])
    after = (await home(ravi))['made_today']
    check('C refused bodies took no slot (only the 2 made)', after == before + 2, (before, after))
    # chapters for a 0-count subject are ignored: same fingerprint as without
    k = str(uuid.uuid4())
    r1 = await mk(ravi, k, counts={'Physics': 2}, chapters={'Chemistry': ['TEST_zzz'], 'Mathematics': ['TEST Mathematics chapter 1']})
    r2 = await mk(ravi, k, counts={'Physics': 2, 'Chemistry': 0})
    r3 = await mk(ravi, k, counts={'Physics': 2}, chapters={'Physics': []})
    r4 = await mk(ravi, k, counts={'Physics': 2}, chapters={'Physics': ['TEST Physics chapter 1']})
    check('C chapters of a 0-count subject ignored -> same mock', r1.status_code == 200 and r2.status_code == 200 and r1.json() == r2.json(), (r1.text[:200], r2.text[:200]))
    check('C empty chapter list = no filter -> same mock', r3.status_code == 200 and r3.json() == r1.json(), r3.text[:200])
    check('C same key, real chapter filter -> 409 exact sentence', r4.status_code == 409 and err(r4) == MM.SAME, (r4.status_code, err(r4)))
    check('C repeats took no extra slot', (await home(ravi))['made_today'] == after + 1)
    return r1.json()


async def concurrency(owner, ravi):
    made = (await home(ravi))['made_today']
    nums_before = [x['number'] for x in (await ravi.get('/api/my/misfire/mocks')).json()['items']]
    await settings(owner, misfire=True, misfire_daily_limit=made + 3)
    rs = await asyncio.gather(*[mk(ravi, counts={'Physics': 1}) for _ in range(8)])
    codes = sorted(r.status_code for r in rs)
    check('L 8 parallel new keys, 3 slots left -> exactly 3 made, 5 x 429', codes == [200] * 3 + [429] * 5, codes)
    check('L 429s carry the exact daily sentence', all(err(r) == MM.DAILY for r in rs if r.status_code == 429), [err(r) for r in rs])
    nums = sorted(r.json()['number'] for r in rs if r.status_code == 200)
    top = max(nums_before) if nums_before else 0
    check('L numbers unique, no gaps, titles match', nums == [top + 1, top + 2, top + 3] and all(r.json()['title'] == f"Misfire Mock #{r.json()['number']}" for r in rs if r.status_code == 200),
          (top, nums))
    k = str(uuid.uuid4())
    await settings(owner, misfire=True, misfire_daily_limit=made + 4)
    rs = await asyncio.gather(*[mk(ravi, k, counts={'Physics': 1}) for _ in range(5)])
    check('L same key x5 in parallel -> one mock', all(r.status_code == 200 for r in rs) and len({r.json()['set_id'] for r in rs}) == 1 and len({r.json()['number'] for r in rs}) == 1,
          [(r.status_code, r.text[:80]) for r in rs])
    check('L ... one slot only (limit reached exactly)', (await home(ravi))['made_today'] == made + 4)
    r = await mk(ravi, k, counts={'Physics': 1})
    check('L limit full: repeat of a made key still 200 same mock', r.status_code == 200 and r.json()['set_id'] == rs[0].json()['set_id'], r.status_code)
    r = await mk(ravi, counts={'Physics': 1})
    check('L limit full: new key 429', r.status_code == 429 and err(r) == MM.DAILY, (r.status_code, err(r)))
    await settings(owner, misfire=False)
    r = await mk(ravi, k, counts={'Physics': 1})
    check('L switch Off: repeat of a made key -> same mock (200)', r.status_code == 200 and r.json()['set_id'] == rs[0].json()['set_id'], (r.status_code, err(r)))
    r = await mk(ravi, k, counts={'Physics': 2})
    check('L switch Off: same key other body -> 409 SAME', r.status_code == 409 and err(r) == MM.SAME, (r.status_code, err(r)))
    await settings(owner, misfire=True, misfire_daily_limit=50)


async def isolation(ravi, sona, mock):
    sid = mock['set_id']
    check('I other student: my/sets 404', (await sona.get(f'/api/my/sets/{sid}')).status_code == 404)
    check('I other student: start 404', (await sona.post(f'/api/sets/{sid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})).status_code == 404)
    check('I other student: preflight refused', (await sona.post(f'/api/sets/{sid}/preflight', json={'test_response': 'ok'})).status_code in (403, 404))
    l = (await sona.get('/api/my/misfire/mocks')).json()
    check('I other student: list empty', l['total'] == 0 and l['items'] == [], l)
    h = await home(sona)
    check('I other student: home shows 0 open, 0 made', h.get('on') is True and h['made_today'] == 0 and all(s['open'] == 0 for s in h['subjects']), h)
    r = await mk(sona, counts={'Physics': 1})
    check('I other student with no open questions -> 422 empty', r.status_code == 422 and err(r) == MM.EMPTY, (r.status_code, err(r)))
    aid, _ = await sit_mock(ravi, sid, lambda i, q: None)
    check('I other student: results of his attempt 404', (await sona.get(f'/api/attempts/{aid}/results')).status_code in (403, 404))
    p = await T.tejas_choice_papers.find_one({'id': sid})
    q = p['questions'][0]
    r = await sona.get(f"/api/attempts/{aid}/questions/{q['id']}/asset/question/0")
    check('I other student: asset of his attempt refused', r.status_code in (403, 404), r.status_code)
    k = 'TEST_shared_key_241'
    r1 = await mk(ravi, k, counts={'Physics': 1})
    r2 = await mk(sona, k, counts={'Physics': 1})
    check('I same request_key, two students: separate (no 409 leak)', r1.status_code == 200 and r2.status_code == 422 and err(r2) == MM.EMPTY, (r1.status_code, r2.status_code, err(r2)))


async def from_choice(owner, ravi):
    """A Misfire Mock built from questions he first saw inside a Student Choice paper."""
    await settings(owner, pick=True, misfire=True)
    toks = [choice.token_of('TEST_C2', QID(f'TEST_C2-q{i}')) for i in (1, 2, 3)]
    r = await ravi.post('/api/choice/papers', json={'exam': 'jee-main', 'request_key': str(uuid.uuid4()), 'mode': 'pick', 'question_ids': toks})
    check('X Student Choice pick paper of TEST_C2 made', r.status_code == 200, r.text[:200])
    cs = r.json()['set_id']
    await sit(ravi, cs)
    await synced(ravi)
    st_before = (await owner.get('/api/admin/choice/jee-main')).json()['stats']
    h = await home(ravi)
    chem = next(s for s in h['subjects'] if s['name'] == 'Chemistry')
    check('X home: 3 open Chemistry from the choice paper', chem['open'] == 3, chem)
    r = await mk(ravi, counts={'Chemistry': 3})
    check('X mock from the choice questions: 3 given', r.status_code == 200 and r.json()['given']['Chemistry'] == 3, r.text[:200])
    m = r.json()
    p = await T.tejas_choice_papers.find_one({'id': m['set_id']})
    check('X copies point at the original sealed question (TEST_C2)', all(q['source_set_id'] == 'TEST_C2' for q in p['questions']) and
          sorted(q['source_question_id'] for q in p['questions']) == sorted(QID(f'TEST_C2-q{i}') for i in (1, 2, 3)), [(q.get('source_set_id'), q.get('source_question_id')) for q in p['questions']])
    check('X copies keep text and options of the original', all(q['text'].startswith('TEST Chemistry 2 question') and q['options'] for q in p['questions']))
    st_after = (await owner.get('/api/admin/choice/jee-main')).json()['stats']
    keys = ('today', 'total', 'pick', 'random', 'creators', 'creators_today', 'started')
    check('X owner stats: Student Choice numbers unchanged by the misfire mock', {k: st_before[k] for k in keys} == {k: st_after[k] for k in keys},
          ({k: st_before[k] for k in keys}, {k: st_after[k] for k in keys}))
    check('X owner stats: misfire block counted it', st_after['misfire']['total'] == st_before['misfire']['total'] + 1, (st_before['misfire'], st_after['misfire']))
    aid, res = await sit_mock(ravi, m['set_id'], lambda i, q: right(q))
    check('X all right -> understood 3/3', res.get('misfire') == {'understood': 3, 'total': 3}, res.get('misfire'))
    left = await T.tejas_misfires.count_documents({'set_id': cs, 'status': 'open'})
    check('X the choice-paper entries moved to fixed', left == 0, left)
    await settings(owner, pick=False, misfire=True)


async def settling(owner, ravi):
    r = await mk(ravi, counts={'Mathematics': 4})
    m = r.json()
    p = await T.tejas_choice_papers.find_one({'id': m['set_id']})
    ids = [x for i in p['items'] for x in i['misfire_ids']]
    chapters_before = (await ravi.get('/api/my/chapters')).json()
    # fresh attempt 1: q0 right, rest wrong; two parallel result reads
    r = await ravi.post(f"/api/sets/{m['set_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    a1 = r.json()['id']
    for i, q in enumerate(p['questions']):
        await save(ravi, a1, q['id'], right(q) if i == 0 else wrong(q))
    await ravi.post(f'/api/attempts/{a1}/submit')
    for _ in range(20):
        await drain()
        if (await T.tejas_attempts.find_one({'id': a1}, {'ledger': 1})).get('ledger'):
            break
        await asyncio.sleep(0.2)
    ra, rb = await asyncio.gather(ravi.get(f'/api/attempts/{a1}/results'), ravi.get(f'/api/attempts/{a1}/results'))
    check('R two parallel result reads: same card 1/4', ra.json().get('misfire') == rb.json().get('misfire') == {'understood': 1, 'total': 4}, (ra.status_code, ra.json().get('misfire'), rb.json().get('misfire')))
    check('R one outcome row for the attempt', await T.tejas_misfire_mock_results.count_documents({'_id': a1}) == 1)
    res1 = ra.json()
    check('R result: test_kind misfire, title Misfire Mock #n', res1.get('test_kind') == 'misfire' and res1.get('title') == m['title'], (res1.get('test_kind'), res1.get('title')))
    # fresh attempt 2: q0 and q1 right -> only q1 newly moved
    a2, res2 = await sit_mock(ravi, m['set_id'], lambda i, q: right(q) if i < 2 else None)
    check('R second fresh attempt counts only newly moved (1/4)', res2.get('misfire') == {'understood': 1, 'total': 4}, res2.get('misfire'))
    e = await entries(ids)
    first = p['items'][0]['misfire_ids']; second = p['items'][1]['misfire_ids']
    check('R fixed_by marks: q0 by attempt 1, q1 by attempt 2', all(e[x]['fixed_by'] == a1 for x in first) and all(e[x]['fixed_by'] == a2 for x in second),
          [(e[x].get('fixed_by'), e[x]['status']) for x in first + second])
    # retry of attempt 2's wrong/left questions: answer all right; nothing moves, no field, no outcome row
    rr = await ravi.post(f'/api/attempts/{a2}/retry', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('R retry started', rr.status_code == 200, rr.text[:200])
    rid = rr.json().get('id')
    ra2 = await ravi.get(f'/api/attempts/{rid}')
    qs = ra2.json().get('questions') or [q for q in p['questions'] if q['id'] not in {p['questions'][0]['id'], p['questions'][1]['id']}]
    for q in qs:
        src = next(x for x in p['questions'] if x['id'] == q['id'])
        await save(ravi, rid, q['id'], right(src))
    await ravi.post(f'/api/attempts/{rid}/submit')
    rres = (await results(ravi, rid)).json()
    e2 = await entries(ids)
    check('R retry result: no misfire field', 'misfire' not in rres, rres.get('misfire'))
    check('R retry: nothing moved (q2,q3 still open)', all(e2[x]['status'] == 'open' for i in p['items'][2:] for x in i['misfire_ids']),
          [e2[x]['status'] for i in p['items'][2:] for x in i['misfire_ids']])
    check('R retry: no outcome row', not await T.tejas_misfire_mock_results.find_one({'_id': rid}))
    l = (await ravi.get('/api/my/misfire/mocks')).json()
    row = next((x for x in l['items'] if x['set_id'] == m['set_id']), {})
    check('R list: attempt = newest fresh attempt (not the retry)', (row.get('attempt') or {}).get('id') == a2, (row.get('attempt') or {}).get('id'))
    # exclusions
    mt = (await ravi.get('/api/my/tests', params={'tab': 'completed'})).json()
    row = next((x for x in mt['items'] if x['id'] == a1), {})
    check('E my tests row: test_kind misfire', row.get('test_kind') == 'misfire' and row.get('compare_eligible') is False, row)
    hist = (await ravi.get('/api/exam-navigation/jee-main/history')).json()
    hrow = next((x for x in hist.get('items', []) if x['id'] == a1), {})
    check('E exam history row: test_kind misfire', hrow.get('test_kind') == 'misfire', hrow)
    co = await ravi.get(f'/api/attempts/{a1}/cohort')
    check('E cohort: "Is test par Rank nahi banta."', co.status_code == 200 and co.json().get('reason') == 'Is test par Rank nahi banta.', co.text[:200])
    from tejas import dreams
    full = await T.tejas_attempts.find_one({'id': a1}, {'_id': 0, 'questions': 0})
    check('E dreams.is_full false', not dreams.is_full('jee', full) and not dreams.is_full('jee', {**full, 'count': 75, 'summary': {'maximum': 300}}))
    await synced(ravi)
    chapters_after = (await ravi.get('/api/my/chapters')).json()
    check('E /api/my/chapters unchanged in papers count by mock attempts', chapters_after.get('papers') == chapters_before.get('papers'), (chapters_before.get('papers'), chapters_after.get('papers')))
    check('E no misfire entries created from mock attempts', not await T.tejas_misfires.find_one({'attempt_id': {'$in': [a1, a2, rid]}}))


async def pictures_and_pages(owner, ravi):
    await sit(ravi, 'TEST_PO')
    await synced(ravi)
    r = await mk(ravi, counts={'Physics': 3}, chapters={'Physics': ['TEST Physics chapter 3']})
    check('P picture chapter mock made', r.status_code == 200, r.text[:200])
    if r.status_code == 200:
        st = (await ravi.post(f"/api/sets/{r.json()['set_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})).json()
        withpic = [q for q in st['questions'] if q.get('asset_count')]
        pr = await ravi.get(f"/api/attempts/{st['id']}/questions/{withpic[0]['id']}/asset/question/0") if withpic else None
        check('P picture asset loads in the mock attempt', bool(withpic) and pr.status_code == 200 and pr.headers['content-type'].startswith('image/'), (len(withpic), pr and pr.status_code))
    # pages: make until > 20 mocks
    total = (await ravi.get('/api/my/misfire/mocks')).json()['total']
    for _ in range(max(0, 22 - total)):
        await mk(ravi, counts={'Physics': 1})
    p1 = (await ravi.get('/api/my/misfire/mocks', params={'page': 1})).json()
    p2 = (await ravi.get('/api/my/misfire/mocks', params={'page': 2})).json()
    nums = [x['number'] for x in p1['items'] + p2['items']]
    check('P list: 20 a page, 2 pages, newest first, numbers cover all', len(p1['items']) == 20 and p1['pages'] == 2 and p2['page'] == 2 and
          len(nums) == p1['total'] and nums == sorted(nums, reverse=True) and len(set(nums)) == len(nums), (p1['total'], p1['pages'], [(x['number'], x['created_at']) for x in p1['items'] if x['number'] < 9]))
    check('P list: numbers 1..n with no gaps', sorted(nums) == list(range(1, len(nums) + 1)), sorted(nums))
    codes = [(await ravi.get('/api/my/misfire/mocks', params={'page': v})).status_code for v in (0, -1, 'x', 1001)]
    check('P list: bad page -> 422, never 5xx', all(c == 422 for c in codes), codes)


async def main():
    assert not H.leftover_real_handles()
    choice.reset()
    await reseed()
    owner, ravi, sona = await staff('owner'), await student('9811124101'), await student('9811124102')
    await door_a(owner, ravi)
    await owner_save(owner)
    for sid in ('TEST_P1', 'TEST_M1'):
        await sit(ravi, sid)
    await synced(ravi)
    mock = await bodies(owner, ravi)
    await concurrency(owner, ravi)
    await isolation(ravi, sona, mock)
    await from_choice(owner, ravi)
    await settling(owner, ravi)
    await pictures_and_pages(owner, ravi)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
