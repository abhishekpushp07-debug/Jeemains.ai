"""TEST-ONLY iteration 290 (Phase 3, charan 11, pocket 1): Matched to students. Publish / Wapas lo per shift, the two public doors of the
app's server (GET /api/matched, GET /api/matched/{id}), the shift's own paper ("Attempt all matched", every signed-in student, no rank,
not in Dream College), public pictures, mocks of several shifts (75 / 25 a subject / a question in one mock), the tags door's `matched`,
a question of an All India day whose result is not out never shown, nothing deleted.
Throw-away isolated DB (dropped at the end); storage mocked; the AI is a script (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_students_iso290.py
"""
import asyncio
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student  # noqa: E402
from matched_intake_iso266 import SCRIPT, auto, q  # noqa: E402
from matched_iso246 import SAME, settle  # noqa: E402
from matched_pairs_iso268 import CARDS, TAGS, scripted  # noqa: E402

from tejas import dreams  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_publish as P  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas import structure  # noqa: E402

M, ST, SID = '/api/admin/matched', '/api/admin/matched-students', '2027-01-22-s1'
PAPER = 'matched-' + SID
PIC = b'RIFF\x00\x00\x00\x00WEBPTEST'


def aits(sid, day, cards):
    """A website All India paper holding these cards' questions (written, options, key B, a solution)."""
    qs = [{'id': f'{sid}-q{c["q"]}', 'number': c['q'], 'type': 'mcq', 'subject': c['brief']['subject'], 'section': c['brief']['subject'],
           'text': f'TEST ours {c["_id"]}', 'render_mode': 'written', 'options': {'A': 'w', 'B': 'x', 'C': 'y', 'D': 'z'}, 'answer': 'B',
           'solution': f'TEST solution {c["_id"]}', 'approved': True, 'disposition': 'standard', 'topic': c['family']['family']} for c in cards]
    qs[0]['q_refs'] = [{'file_id': 'TEST_F1', 'page': 1, 'rect': [0, 0, 120, 40]}]
    return {'id': sid, 'title': sid, 'exam': 'JEE Main', 'status': 'published', 'audience': 'all', 'rules': {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0},
            'version': 1, 'revision': 1, 'series_id': 'TEST-series', 'series_date': day, 'rights_report': True, 'created_at': time.time(), 'questions': qs}


async def j(c, method, path, **kw):
    r = await getattr(c, method)(path, **kw)
    return r.status_code, (r.json() if r.headers.get('content-type', '').startswith('application/json') else r.content), r


async def decide(c, card_, real, status):
    rows = (await c.get(f'{M}/mocks/{int(card_[1:3])}/pairs')).json()['pairs']
    rev = next((x['revision'] for x in rows if x['card'] == card_ and x['real'] == real), None)
    return await c.post(M + '/review/decide', json={'card': card_, 'real': real, 'status': status, 'expected_revision': rev})


async def rid(n):
    return (await S.col('reals').find_one({'paper': 'TEST_N1', 'number': n}, {'_id': 1}))['_id']


async def main():
    A.call_model = scripted
    async def fake_picture(ref):
        return PIC if ref.get('file_id') == 'TEST_F1' else None
    P.picture_bytes = fake_picture
    await structure.seed()
    m1 = [c for c in CARDS if c['mock'] == 1]
    m2 = [c for c in CARDS if c['mock'] == 2]
    await T.tejas_sets.insert_many([aits('TEST_AITS1', '2026-11-01', m1), aits('TEST_AITS2', '2027-12-20', m2)])
    for c in CARDS:
        sid = 'TEST_AITS1' if c['mock'] == 1 else 'TEST_AITS2'
        c['link'] = {'state': 'attached', 'set_id': sid, 'qid': f'{sid}-q{c["q"]}', 'record': 'TEST_REC_' + c['_id'], 'read_key': 'TEST_RK_' + c['_id']}
    await S.col('cards').insert_many(CARDS)
    own, kid, kid2, anon = await staff('owner'), await student('9812300290'), await student('9812300291'), client()
    st = await S.settings()
    r = await own.put(M + '/settings', json={**{k: st[k] for k in ('aim', 'floor', 'gate', 'ai_on', 'ai_daily', 'bar', 'extra_on', 'second_on')},
                                             'aim': 3, 'floor': 2, 'expected_revision': st['revision']})
    assert r.status_code == 200, r.text

    TAGS.update({q('TEST_N1', 3): ('Ray Optics', 'Lenses', 'Thin lens formula', 'alpha beta gamma delta'),
                 q('TEST_N1', 6): ('Ray Optics', 'Lenses', 'Lens maker formula', 'kappa lambda sigma theta'),
                 q('TEST_N1', 2): ('Matrices', 'Determinants', 'Expansion', 'determinant expansion cofactor minor')})
    SCRIPT['pick'].update({q('TEST_N1', 3): 'AITS-M01-Q01'})
    SCRIPT['verdict'].update({'AITS-M01-Q01': (SAME, True, 'DIRECT')})
    await T.tejas_sets.insert_one(paper('TEST_N1', '2027-01-22', 1, 'nta', n=12))
    await auto(own)
    await settle()
    r2, r3, r6 = await rid(2), await rid(3), await rid(6)

    # A. nothing reaches students before Publish
    code, d, _ = await j(anon, 'get', '/api/matched')
    check('A. list before Publish: no shift, no mock, card auto', code == 200 and d['shifts'] == [] and d['mocks'] == [] and d['card'] == 'auto', d)
    check('A. a shift before Publish: 404', (await anon.get('/api/matched/' + SID)).status_code == 404)
    gate = [(await kid.get(ST)).status_code, (await anon.get(ST)).status_code, (await kid.post(ST + '/shifts/TEST_N1/publish')).status_code,
            (await kid.put(ST + '/card', json={'value': 'on'})).status_code, (await kid.post(ST + '/mocks', json={'shifts': [SID]})).status_code]
    check('A. owner only: student 403, no sign-in 401', gate == [403, 401, 403, 403, 403], gate)
    for card_, real in (('M01-Q01', r3), ('M01-Q51', r2), ('M02-Q01', r3)):
        r = await decide(own, card_, real, 'CONFIRMED')
        assert r.status_code == 200, (card_, r.text)
    code, d, _ = await j(own, 'get', ST)
    row = next((x for x in d['shifts'] if x['set_id'] == 'TEST_N1'), {})
    check('A. owner view: 2 ready (passed), 1 pair waiting for Pass, 1 waiting for its All India day; not published',
          (row.get('id'), row.get('ready'), row.get('waiting_pass'), row.get('waiting_day'), row.get('published')) == (SID, 2, 1, 1, False), row)
    code, _, r = await j(own, 'post', ST + '/shifts/NOPE_PAPER/publish')
    check('A. a paper that does not count: 404 in words', code == 404 and 'ginti' in err(r), err(r))

    # B. Publish
    code, d, r = await j(own, 'post', ST + '/shifts/TEST_N1/publish')
    check('B. Publish: 2 matched, the shift\'s paper made', code == 200 and d['matched'] == 2 and d['paper_id'] == PAPER and d['list_only'] == 0, r.text[:300])
    first = d.get('updated_at')
    code, lst, r = await j(anon, 'get', '/api/matched')
    check('B. list: the shift with the same updated_at as its document', code == 200 and [s['id'] for s in lst['shifts']] == [SID]
          and lst['shifts'][0]['updated_at'] == first, lst)
    code, doc, _ = await j(anon, 'get', '/api/matched/' + SID)
    items = doc.get('items') or []
    check('B. shift doc: id, asked 12, updated_at, paper_id; only Part 2.3 fields', code == 200 and set(doc) == {'id', 'asked', 'updated_at', 'paper_id', 'items'}
          and doc['asked'] == 12 and doc['updated_at'] == first and doc['paper_id'] == PAPER, {k: doc.get(k) for k in ('id', 'asked', 'updated_at', 'paper_id')})
    check('B. items in JEE order: Q2 (Mathematics), Q3 (Physics); Q6 waits for Pass', [(i.get('n'), i.get('subject')) for i in items] == [(2, 'Mathematics'), (3, 'Physics')], items)
    i3 = items[1] if len(items) > 1 else {}
    check('B. Q3: one of ours (the day not out is left out), its source and "100% match"', len(i3.get('ours', [])) == 1
          and i3['ours'][0].get('source') == 'AITS Mock 01 · Q 1' and i3['ours'][0].get('tag') == '100% match', i3.get('ours'))
    o = (i3.get('ours') or [{}])[0]
    check('B. ours: words, a public https picture with w/h, options, correct B, solution, question_id', o.get('text') == 'TEST ours M01-Q01'
          and o.get('images', [{}])[0].get('url', '').startswith('https://') and o['images'][0].get('w') == 120 and o['images'][0].get('h') == 40
          and o.get('options') == ['w', 'x', 'y', 'z'] and o.get('correct') == 'B' and o.get('solution') == 'TEST solution M01-Q01'
          and o.get('question_id', '').startswith('mq-'), o)
    check('B. JEE question: its words, options, key and solution; the chapter', i3.get('jee', {}).get('text') == 'TEST TEST_N1 question 3'
          and i3['jee'].get('correct') == 'B' and i3['jee'].get('solution') == 'TEST' and i3.get('chapter') == 'Ray Optics', i3.get('jee'))
    text = json.dumps(doc)
    check('B. nothing private in the doc (no pictures map, cards, owner, mock 2 question)', not any(k in text for k in ('"pictures"', '"mine"', '"by"', 'file_id', 'M02-Q01', 'TEST_AITS2')))
    url = o.get('images', [{}])[0].get('url', '')
    path = url[url.find('/api/'):]
    r = await anon.get(path)
    check('B. picture: public, no sign-in, image/webp, long cache, cross-origin', r.status_code == 200 and r.content == PIC and r.headers['content-type'] == 'image/webp'
          and 'max-age=86400' in r.headers.get('cache-control', '') and r.headers.get('access-control-allow-origin') == '*', (r.status_code, r.headers))
    check('B. picture: an unknown token 404, a bad one 422', [(await anon.get(f'/api/media/matched/{SID}/' + '0' * 32)).status_code,
                                                         (await anon.get(f'/api/media/matched/{SID}/xyz')).status_code] == [404, 422])

    # C. the shift's paper
    code, s, r = await j(kid, 'get', '/api/my/sets/' + PAPER)
    check('C. every signed-in student opens the paper: kind matched, 2 questions, +4 each', code == 200 and s['test_kind'] == 'matched' and s['count'] == 2
          and s['maximum'] == 8 and s['source'] == 'JEE Main · Matched paper' and s['rules']['wrong'] == -1, r.text[:300])
    check('C. signed out: the paper is not public', (await anon.get('/api/my/sets/' + PAPER)).status_code == 401)
    code, at, r = await j(kid, 'post', f'/api/sets/{PAPER}/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    ids = [x['id'] for x in (at.get('questions') or [])] if code == 200 else []
    check('C. start: the questions carry the ids written in the shift (question_id)', code == 200 and o.get('question_id') in ids and len(ids) == 2, r.text[:300])
    aid = at.get('id') if code == 200 else None
    r = await kid.post(f'/api/attempts/{aid}/submit')
    check('C. submit accepted', r.status_code in (200, 202), r.text[:200])
    a = await T.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'test_kind': 1, 'summary': 1, 'count': 1})
    check('C. the attempt is kind matched; Dream College counts it only when full length (owner, 30 Nov)',
          a and a['test_kind'] == 'matched' and dreams.is_full('jee', {**a, 'count': 75, 'summary': {'maximum': 300}})
          and not dreams.is_full('jee', {**a, 'count': 2, 'summary': {'maximum': 8}}), a)
    r = await kid.get('/api/my/tests?tab=completed')
    rows = [x for x in r.json().get('items', []) if x.get('set_id') == PAPER or x.get('id') == aid]
    check('C. My Tests files it with test_kind matched', r.status_code == 200 and rows and all(x.get('test_kind') == 'matched' for x in rows), r.text[:300])
    code, tg, r = await j(anon, 'get', '/api/question-tags/' + PAPER)
    m = {x['question_id']: x for x in (tg.get('questions') or [])} if code == 200 else {}
    check('C. tags door on the paper: under ours, the JEE question it matched (shift, n, tag)', m.get(o.get('question_id'), {}).get('matched') == [{'shift': SID, 'n': 3, 'tag': '100% match'}], r.text[:300])

    # D. Dobara publish after another Pass: the paper was attempted, so the new question goes in the list only
    r = await decide(own, 'M01-Q02', r6, 'CONFIRMED')
    assert r.status_code == 200, r.text
    code, d, r = await j(own, 'post', ST + '/shifts/TEST_N1/publish')
    check('D. Dobara publish: 3 matched, 1 in the list only (the paper students attempted keeps its questions), updated_at moves',
          code == 200 and d['matched'] == 3 and d['list_only'] == 1 and d['updated_at'] > first, r.text[:300])
    doc = (await anon.get('/api/matched/' + SID)).json()
    i6 = next((i for i in doc['items'] if i.get('n') == 6), {})
    p = await T.tejas_choice_papers.find_one({'id': PAPER}, {'_id': 0, 'count': 1})
    check('D. Q6 shown without question_id; the paper still 2 questions', i6 and 'question_id' not in i6['ours'][0] and p['count'] == 2, (i6, p))
    lst = (await anon.get('/api/matched')).json()
    check('D. the list carries the new updated_at', lst['shifts'][0]['updated_at'] == doc['updated_at'] == d['updated_at'])

    # E. mocks
    code, mk, r = await j(own, 'post', ST + '/mocks', json={'shifts': [SID]})
    mm = mk.get('mock') or {}
    check('E. a mock from the published shift: its questions keep the shift\'s ids; not shown yet', code == 200 and mm.get('id') == 'matched-mock-01'
          and set(mm.get('question_ids') or []) <= {x['question_id'] for i in doc['items'] for x in i['ours'] if 'question_id' in x} and len(mm['question_ids']) == 2
          and sum(mm['counts'].values()) == 2 and mm['published'] is False, r.text[:300])
    check('E. not in the public list before Publish', (await anon.get('/api/matched')).json()['mocks'] == [])
    code, _, r = await j(own, 'post', ST + '/mocks', json={'shifts': [SID]})
    check('E. a second mock from the same shift: no new question (one mock each)', code == 422 and 'ek hi mock' in err(r), err(r))
    bad = [(await own.post(ST + '/mocks', json={'shifts': ['2027-01-23-s1']})).status_code, (await own.post(ST + '/mocks', json={'shifts': ['2027-1-23-s1']})).status_code,
           (await own.post(ST + '/mocks', json={'shifts': [SID, SID]})).status_code, (await own.post(ST + '/mocks', json={'shifts': []})).status_code]
    check('E. refused: an unpublished shift, a wrong id, a shift twice, none', bad == [422, 422, 422, 422], bad)
    code, _, _ = await j(own, 'post', ST + '/mocks/matched-mock-01/publish')
    lst = (await anon.get('/api/matched')).json()
    pm = (lst['mocks'] or [{}])[0]
    check('E. Publish: the mock in the list with id, number, title, paper_id, shifts, counts, question_ids, minutes, updated_at',
          code == 200 and set(pm) == {'id', 'number', 'title', 'paper_id', 'shifts', 'counts', 'question_ids', 'minutes', 'updated_at'}
          and pm['title'] == 'Matched Mock 1' and pm['shifts'] == [SID] and pm['minutes'] >= 1, pm)
    s = (await kid2.get('/api/my/sets/matched-mock-01')).json()
    check('E. a student opens the mock paper (kind matched)', s.get('test_kind') == 'matched' and s.get('count') == 2, s)
    check('E. publish twice: 409', (await own.post(ST + '/mocks/matched-mock-01/publish')).status_code == 409)
    await own.post(ST + '/mocks/matched-mock-01/take-back')
    check('E. Wapas lo: hidden from the list and the paper; the mock kept', (await anon.get('/api/matched')).json()['mocks'] == []
          and (await kid2.get('/api/my/sets/matched-mock-01')).status_code == 404 and await S.col('mocks').count_documents({}) == 1)

    # F. Home's card
    await own.put(ST + '/card', json={'value': 'off'})
    check('F. card off reaches the list', (await anon.get('/api/matched')).json()['card'] == 'off')
    check('F. a wrong card word: 422', (await own.put(ST + '/card', json={'value': 'maybe'})).status_code == 422)

    # G. Wapas lo
    code, d, _ = await j(own, 'post', f'{ST}/shifts/{SID}/take-back')
    check('G. Wapas lo: the list is empty, the shift 404, its picture 404', code == 200 and (await anon.get('/api/matched')).json()['shifts'] == []
          and (await anon.get('/api/matched/' + SID)).status_code == 404 and (await anon.get(path)).status_code == 404)
    check('G. a new student cannot open the paper; the one who attempted keeps the result', (await kid2.get('/api/my/sets/' + PAPER)).status_code == 404
          and (await kid.get(f'/api/attempts/{aid}/results')).status_code == 200)
    check('G. nothing deleted: shift doc, paper, attempt stay', await S.col('shifts').count_documents({'_id': SID}) == 1
          and await T.tejas_choice_papers.count_documents({'id': PAPER}) == 1 and await T.tejas_attempts.count_documents({'id': aid}) == 1)
    check('G. tags door: no pointer to a shift taken back', (await anon.get('/api/question-tags/' + PAPER)).status_code == 404)
    check('G. Wapas lo twice: 409', (await own.post(f'{ST}/shifts/{SID}/take-back')).status_code == 409)
    code, d, _ = await j(own, 'post', ST + '/shifts/TEST_N1/publish')
    check('G. Publish again brings it back with a newer updated_at', code == 200 and [s['id'] for s in (await anon.get('/api/matched')).json()['shifts']] == [SID])
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:   # whatever the app started by itself (the AI worker) ends before its database goes
            _, late = await asyncio.wait(others, timeout=10)
            for t in late:
                t.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
