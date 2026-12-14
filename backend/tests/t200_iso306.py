"""TEST-ONLY iteration 306: Score 200 (Bloodline) end to end on the real supplied PDF: chunked upload, dry run report, Lagao, crop job,
crop-check gate, Live, student start / grade / solutions, five samples, weightage paper, hold -> back to draft, same-PDF re-apply.
Throw-away isolated DB (dropped at the end); storage mocked in memory; no AI.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/t200_iso306.py
"""
import asyncio
import hashlib
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, err, results, save, staff, student  # noqa: E402

from tejas import t200_papers as P  # noqa: E402
from tejas import t200_store as S  # noqa: E402

A = '/api/admin/score200'
SRC = Path('/root/p2/t200src')


async def upload(c, series, role, path):
    raw = path.read_bytes()
    r = await c.post(A + '/files', json={'series': series, 'role': role, 'filename': path.name, 'size': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    assert r.status_code == 200, r.text
    f = r.json()
    for n in range(f['parts']):
        part = raw[n * S.CHUNK:(n + 1) * S.CHUNK]
        r = await c.put(f"{A}/files/{f['id']}/parts/{n}", params={'sha256': hashlib.sha256(part).hexdigest()}, content=part)
        assert r.status_code == 200, r.text
    return f['id'], await c.post(f"{A}/files/{f['id']}/complete")


async def wait(fn, ok, limit, step=2):
    t = time.time()
    while time.time() - t < limit:
        v = await fn()
        if ok(v):
            return v
        await asyncio.sleep(step)
    return v


async def main():
    assert not H.leftover_real_handles()
    own = await staff('owner')
    riya = await student('9' + str(uuid.uuid4().int)[:9])
    check('student cannot open Super Admin', (await riya.get(A)).status_code == 403)
    h0 = (await riya.get('/api/score200/home')).json()['series']
    check('home lists both tracks, none open yet', [(x['series'], x['live'], x['mocks']) for x in h0] == [('bloodline', False, 0), ('wingfire', False, 0)], h0)

    fid, r = await upload(own, 'bloodline', 'pdf', SRC / 'Wing_Fire_Question_Bank.pdf')
    check('wrong-series PDF refused at completion', r.status_code == 422 and 'Bloodline' in (err(r) or ''), (r.status_code, err(r)))
    pdf, r = await upload(own, 'bloodline', 'pdf', SRC / 'Bloodline_Question_Bank.pdf')
    check('Bloodline PDF kept', r.status_code == 200 and r.json()['state'] == 'kept' and r.json()['pages'] > 3000, r.text[:300])
    r = await own.post(A + '/files', json={'series': 'bloodline', 'role': 'text', 'filename': 'x.txt', 'size': 10, 'sha256': 'a' * 64})
    check('Wing Fire text file refused for Bloodline', r.status_code == 422, r.text[:200])

    r = await own.post(A + '/imports', json={'series': 'bloodline', 'pdf': pdf})
    iid = r.json().get('id')
    t0 = time.time()
    imp = await wait(lambda: own.get(f'{A}/imports/{iid}'), lambda r: r.json()['state'] in ('ready', 'failed'), 240)
    v = imp.json()
    sm = (v.get('report') or {}).get('summary') or {}
    print('dry run seconds', round(time.time() - t0, 1), 'state', v['state'], v.get('say'))
    check('dry run ready', v['state'] == 'ready', v.get('say'))
    check('dry run: 1,800 IDs, 24 mocks, 600 per subject', sm.get('distinct') == 1800 and sm.get('mocks') == 24 and
          sm.get('by_subject') == {'Physics': 600, 'Chemistry': 600, 'Mathematics': 600}, {k: sm.get(k) for k in ('distinct', 'mocks', 'by_subject')})
    print('summary', {k: sm.get(k) for k in ('matched', 'held', 'unresolved', 'supplied', 'credited', 'bands', 'reasons', 'notes', 'mock_issues')})
    print('checks', [(c['name'], c['ok'], c['value']) for c in sm.get('checks') or []])
    check('dry run: every ID accounted for (matched + held + unresolved = 1800)', sm.get('matched', 0) + sm.get('held', 0) + sm.get('unresolved', 0) == 1800, sm)
    check('dry run items page', v['items_total'] == 1800 and len(v['items']) == 75, v['items_total'])
    check('dry run writes nothing students see', (await T.tejas_t200_items.count_documents({})) == 0 and (await T.tejas_choice_papers.count_documents({})) == 0)

    r = await own.post(f'{A}/imports/{iid}/apply')
    check('Lagao: version 1', r.status_code == 200 and r.json()['version'] == 1, r.text[:300])
    check('Lagao twice refused', (await own.post(f'{A}/imports/{iid}/apply')).status_code == 409)
    t0 = time.time()
    ov = await wait(lambda: own.get(A), lambda r: (r.json()['series']['bloodline']['crop'] or {}).get('state') in ('done', 'failed'), 280, 3)
    crop = ov.json()['series']['bloodline']['crop']
    print('crop seconds', round(time.time() - t0, 1), {k: crop.get(k) for k in ('state', 'done', 'total', 'failed', 'say')})
    check('crop job done for every usable item', crop.get('state') == 'done' and crop.get('done') == crop.get('total') and crop.get('total', 0) >= 1700, crop)

    ms = (await own.get(f'{A}/bloodline/mocks')).json()['mocks']
    check('24 mocks listed, none Live', len(ms) == 24 and not any(m['status'] == 'live' for m in ms))
    m1 = next(m for m in ms if m['mock'] == 1)
    print('mock 1', m1['count'], m1['blocked'])
    r = await own.post(f'{A}/bloodline/mocks/1/live', json={'on': True})
    check('Live refused before crop check', r.status_code == 422 and 'Crop' in (err(r) or ''), (r.status_code, err(r)))
    g = (await own.get(f'{A}/bloodline/mocks/1')).json()
    check('gallery: 75 items, each with question + option pieces and a solution picture',
          len(g['items']) == 75 and all(x['pieces'] and x['pieces'][0]['part'] == 'q' and x['solution'] for x in g['items']) and
          all(len(x['pieces']) == (5 if x['format'] == 'mcq' else 1) for x in g['items']), [(x['qid'], len(x['pieces'])) for x in g['items'][:3]])
    pic = await own.get(f"{A}/picture/{g['items'][0]['pieces'][0]['file_id']}")
    check('gallery picture is a PNG (owner only)', pic.status_code == 200 and pic.content[:4] == b'\x89PNG')
    check('student cannot read a gallery picture', (await riya.get(f"{A}/picture/{g['items'][0]['pieces'][0]['file_id']}")).status_code == 403)

    passed = 0
    for m in range(1, 25):
        r = await own.post(f'{A}/bloodline/mocks/{m}/crop-check', json={'ok': True, 'note': 'TEST pass'})
        passed += r.status_code == 200 and r.json()['mock']['crop_passed']
    check('crop check passes on all 24 mocks', passed == 24, passed)
    r = await own.post(f'{A}/bloodline/mocks/1/live', json={'on': True})
    pid = r.json().get('paper_id')
    check('mock 1 Live -> its paper', r.status_code == 200 and pid == 's200-bl-01-r1', r.text[:300])
    p = await T.tejas_choice_papers.find_one({'id': pid})
    check('paper: 75 questions, P25/C25/M25, 180 min, +4/-1/0, supplied order',
          p['count'] == 75 and p['counts'] == {'Physics': 25, 'Chemistry': 25, 'Mathematics': 25} and p['rules']['minutes'] == 180 and
          (p['rules']['correct'], p['rules']['wrong'], p['rules']['skipped']) == (4, -1, 0) and
          [P.qid_of(q) for q in p['questions']] == [x['qid'] for x in g['items']], [q['id'] for q in p['questions']][:3])
    await own.post(f'{A}/bloodline/mocks/2/live', json={'on': True})

    sp0 = (await riya.get('/api/score200/bloodline')).json()
    check('series shows Coming soon until the series switch', sp0['live'] is False and sp0['live_mocks'] == [] and not any(m['open'] for g in sp0['phases'] for m in g['mocks']), sp0.get('live_mocks'))
    r = await own.put(f'{A}/bloodline/switches', json={'weightage_on': True})
    check('Weightage switch refused before samples', r.status_code == 422, r.text[:200])
    await own.put(f'{A}/bloodline/switches', json={'live': True})
    h = (await riya.get('/api/score200/home')).json()['series']
    check('home: Bloodline open with 2 mocks, weightage off; Wing Fire closed', h == [{'series': 'bloodline', 'name': 'Bloodline', 'tag': 'Push to 160', 'live': True, 'weightage_on': False, 'mocks': 2, 'done': 0},
                                                                                 {'series': 'wingfire', 'name': P.NAME['wingfire'], 'tag': P.TAG['wingfire'], 'live': False, 'weightage_on': False, 'mocks': 0, 'done': 0}], h)
    sp = (await riya.get('/api/score200/bloodline')).json()
    check('series page: 6 phases of 4, mock 1 and 2 open, 3 and 4 Coming soon', sp['phases'][0]['label'].startswith('01–04') and len(sp['phases']) == 6
          and [(m['mock'], m['open']) for m in sp['phases'][0]['mocks']] == [(1, True), (2, True), (3, False), (4, False)], sp['phases'][0])
    r = await riya.post('/api/score200/bloodline/weightage', json={})
    check('weightage paper refused while switch is off', r.status_code == 409, r.text[:200])

    r = await riya.post(f'/api/sets/{pid}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    st = r.json()
    check('start: test_kind score200, 75 questions, no key or solution sent', r.status_code == 200 and st.get('test_kind') == 'score200' and st.get('count') == 75
          and '"answer"' not in r.text and 'solution_accessible_text' not in r.text, r.text[:300])
    aid = st['id']
    qs = st.get('questions') or []
    check('delivered question has its pieces (question + 4 options)', qs and len(qs[0].get('pieces') or []) == 5 and qs[0]['type'] == 'mcq', (qs[0] if qs else None))
    a = await riya.get(f'/api/attempts/{aid}/questions/{qs[0]["id"]}/asset/piece/0')
    check('piece picture during the test', a.status_code == 200 and a.content[:4] == b'\x89PNG', a.status_code)
    check('solution picture locked during the test', (await riya.get(f'/api/attempts/{aid}/questions/{qs[0]["id"]}/asset/solution/0')).status_code == 403)
    keys = {q['id']: q['answer'] for q in p['questions']}
    num = next(q for q in p['questions'] if q['type'] == 'integer')
    wrong = next(q for q in p['questions'] if q['type'] == 'mcq' and q['id'] != qs[0]['id'])
    for qid, val in ((qs[0]['id'], keys[qs[0]['id']]), (wrong['id'], 'A' if keys[wrong['id']] != 'A' else 'B'), (num['id'], keys[num['id']])):
        rr = await save(riya, aid, qid, val)
        assert rr.status_code == 200, rr.text
    r = await riya.post(f'/api/attempts/{aid}/submit')
    check('submit', r.status_code in (200, 202), r.text[:200])
    res = (await results(riya, aid)).json()
    check('score +4 +4 -1 = 7 / 300 (numerical key ' + keys[num['id']] + ')', (res.get('summary') or {}).get('score') == 7 and (res.get('summary') or {}).get('maximum') == 300, res.get('summary'))
    s = await riya.get(f'/api/attempts/{aid}/questions/{qs[0]["id"]}/asset/solution/0')
    check('worked solution picture right after submit', s.status_code == 200 and s.content[:4] == b'\x89PNG', s.status_code)
    rq = res['questions'][0]
    check('results carry chapter (topic) and the nine-part solution text', rq.get('topic') and 'Concept' in (rq.get('solution') or ''), (rq.get('topic'), (rq.get('solution') or '')[:80]))
    att = await T.tejas_attempts.find_one({'id': aid}, {'test_kind': 1})
    check('attempt kind score200 (no Rank, no Dream Meter)', att['test_kind'] == 'score200')
    neg = [q for q in p['questions'] if q['type'] == 'integer' and (q['answer'].startswith('-') or q['answer'] == '0')]
    print('negative/zero numerical keys in mock 1:', [(P.qid_of(q), q['answer']) for q in neg])

    r = await own.post(f'{A}/bloodline/mocks/1/samples')
    sm5 = r.json()
    oks = [x for x in sm5.get('papers') or [] if x.get('ok')]
    check('5 sample papers, each passing the independent re-check', r.status_code == 200 and len(oks) == 5 and all(not x['check'] for x in oks), [x.get('shortage') for x in sm5.get('papers') or []][:2])
    check('samples never issued to students', (await T.tejas_t200_issued.count_documents({})) == 0)
    rec = (await own.get(f'{A}/bloodline/recipes')).json()
    check('recipe view: 24 recipes, pool 1800-ish, mock 1 no shortage', len(rec['mocks']) == 24 and rec['pool'] >= 1700 and rec['mocks'][0]['shortage'] == [], rec['pool'])
    check('Weightage switch on after samples', (await own.put(f'{A}/bloodline/switches', json={'weightage_on': True})).status_code == 200)
    r = await riya.post('/api/score200/bloodline/weightage', json={'mock': 7})
    check('weightage on a mock that is not Live is refused', r.status_code == 422, r.text[:200])
    r = await riya.post('/api/score200/bloodline/weightage', json={})
    w = r.json()
    check('weightage paper made (rotation picks a Live recipe)', r.status_code == 200 and w['paper_id'].startswith('s200w-bl-') and w['mock'] in (1, 2), r.text[:300])
    wp = await T.tejas_choice_papers.find_one({'id': w['paper_id']})
    from tejas.t200_engine import check_paper
    m = await T.tejas_t200_mocks.find_one({'_id': f"bloodline:{w['mock']}"})
    rows = [await T.tejas_t200_items.find_one({'_id': f"bloodline:{P.qid_of(q)}"}) for q in wp['questions']]
    check('weightage paper obeys the recipe (independent re-check)', check_paper(m['recipe'], rows) == [], check_paper(m['recipe'], rows))
    check('weightage paper is the student\'s own', wp['user_id'] and not wp['open'] and wp['title'].startswith('Bloodline · Weightage Precised Mock #1'), wp['title'])
    check('second paper within seconds refused', (await riya.post('/api/score200/bloodline/weightage', json={})).status_code == 409)
    other = await student('9' + str(uuid.uuid4().int)[:9])
    check('another student cannot open this paper', (await other.post(f"/api/sets/{w['paper_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})).status_code == 404)
    r = await riya.post(f"/api/sets/{w['paper_id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('student starts own weightage paper', r.status_code == 200 and r.json()['count'] == 75, r.text[:200])
    iss = (await own.get(f'{A}/bloodline/issued')).json()
    check('audit: issued paper with full accounting', iss['total'] == 1 and iss['items'][0]['account']['ids'] and iss['items'][0]['check'] == [], iss['total'])
    kav, key = await student('9' + str(uuid.uuid4().int)[:9]), 'TEST' + uuid.uuid4().hex
    rs = await asyncio.gather(*[kav.post('/api/score200/bloodline/weightage', json={'mock': 2, 'request_key': key}) for _ in range(3)])
    ids = {x.json().get('paper_id') for x in rs if x.status_code == 200}
    again = await kav.post('/api/score200/bloodline/weightage', json={'mock': 2, 'request_key': key})
    kid = (await kav.get('/api/auth/me')).json()
    kid = (kid.get('user') or kid)['id']
    check('same request_key: 3 racing taps and a retry give ONE paper', all(x.status_code == 200 for x in rs) and len(ids) == 1 and again.status_code == 200
          and again.json()['paper_id'] in ids and await T.tejas_t200_issued.count_documents({'user_id': kid}) == 1, [x.status_code for x in rs])


    q1 = g['items'][3]['qid']
    r = await own.post(f'{A}/bloodline/items/{q1}/hold', json={'on': True, 'why': 'TEST crop off'})
    ms = {m['mock']: m for m in (await own.get(f'{A}/bloodline/mocks')).json()['mocks']}
    p = await T.tejas_choice_papers.find_one({'id': pid}, {'open': 1})
    check('hold -> mock 1 back to draft, its paper closed', ms[1]['status'] == 'draft' and p['open'] is False and ms[2]['status'] == 'live', (ms[1]['status'], p))
    check('old attempt results still open after the hold', (await riya.get(f'/api/attempts/{aid}/results')).status_code == 200)
    pool = await P.pool('bloodline')
    check('held item left out of the weightage pool', q1 not in {x['qid'] for x in pool})
    await own.post(f'{A}/bloodline/items/{q1}/hold', json={'on': False, 'why': ''})
    r = await own.post(f'{A}/bloodline/mocks/1/live', json={'on': True})
    check('released -> Live again on the same paper (content unchanged)', r.status_code == 200 and r.json()['paper_id'] == pid, r.text[:200])

    r = await own.post(A + '/imports', json={'series': 'bloodline', 'pdf': pdf})
    iid2 = r.json()['id']
    await wait(lambda: own.get(f'{A}/imports/{iid2}'), lambda r: r.json()['state'] in ('ready', 'failed'), 240)
    r = await own.post(f'{A}/imports/{iid2}/apply')
    check('same PDF again: version 2, nothing changed', r.status_code == 200 and r.json()['version'] == 2 and r.json()['changed'] == 0, r.text[:200])
    ms = {m['mock']: m for m in (await own.get(f'{A}/bloodline/mocks')).json()['mocks']}
    check('same content keeps mocks Live and crop passes', ms[1]['status'] == 'live' and ms[2]['status'] == 'live' and all(m['crop_passed'] for m in ms.values()),
          (ms[1]['status'], ms[1]['blocked']))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
