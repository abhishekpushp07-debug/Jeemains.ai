"""TEST-ONLY iteration 266: Pocket 4 of the 2027 Jan Attempt. A built paper of the attempt reaches Matched by itself, the AI reads each
question once, what stopped is named and goes on with "Dobara", the AITS line, and an old PYQ paper is still added by hand.
Throw-away isolated DB (dropped at the end); storage mocked; the AI is a script (no paid call, ever).
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/matched_intake_iso266.py
"""
import asyncio
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attempt_iso264 import RESULTS, H, T, check, client, err, paper, staff, student
from matched_iso246 import SAME, settle

from tejas import astra, structure
from tejas import jobs as J
from tejas import matched_ai as A
from tejas import matched_intake as I
from tejas import matched_rubric as R
from tejas import matched_store as S
from tejas import question_records as QR

FP = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE',
      'F6': 'lens formula, sign convention', 'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
META = {'model': 'gpt-6-astra', 'prompt_hash': 'TEST'}
CARDS = ((1, 'Physics'), (2, 'Physics'), (26, 'Chemistry'), (51, 'Mathematics'))
CALLS = {k: [] for k in ('aits', 'real', 'short', 'deep')}
SCRIPT = {'fail': {}, 'pick': {}, 'verdict': {}, 'down': False}
SITE = ('tejas_sets', 'tejas_attempts', 'tejas_question_records', 'tejas_books', 'tejas_book_mocks', 'tejas_files', 'tejas_catalog_sections')
MINE = ('tejas_matched_papers', 'tejas_matched_reals', 'tejas_matched_pairs')
PAPERS, SUMMARY = '/api/admin/matched/papers', '/api/admin/matched/summary'


def fake(system, text, images):
    """The model, scripted. SCRIPT['fail'][(step, question)] = how many nonsense replies come first; 'down': the provider is away."""
    if SCRIPT['down']:
        raise astra.AstraUnavailable('TEST: provider away')
    d = json.loads(text)
    kind, name = (('aits', d['id']) if system == A.READ_AITS else ('real', d['question_text']) if system == A.READ_REAL
                  else ('short', d['real']['stem']) if system == A.SHORTLIST else ('deep', d['REAL']['stem']))
    CALLS[kind].append(name)
    left = SCRIPT['fail'].get((kind, name), 0)
    if left:
        SCRIPT['fail'][(kind, name)] = left - 1
        return ['TEST nonsense'], META
    if kind == 'aits':
        return {'visual': {'type': 'None', 'description': ''}, 'fingerprint': FP, 'key_agrees': True, 'problems': []}, META
    if kind == 'real':
        return {'stem': name, 'options': ['1', '2', '3', '4'], 'visual': {'type': 'None'}, 'solution': {'concept': 'x', 'steps': [], 'answer': 'B'}, 'key_agrees': True,
                'paths': [{'family': 'TEST family ' + d['subject'], 'topic': 'TEST topic', 'subtopic_family': 'TEST subtopic', 'is_new': False}],
                'alt_families': [], 'fingerprint': FP, 'problems': []}, META
    if kind == 'short':
        want = SCRIPT['pick'].get(name)
        return {'picks': [{'aits_id': want, 'why': 'TEST same template'}] if want else [], 'none_reason': None if want else 'TEST no card'}, META
    out = []
    for c in d['AITS']:
        v, same, transfer = SCRIPT['verdict'].get(c['aits_id'], (SAME, True, 'DIRECT'))
        out.append({'aits_id': c['aits_id'], 'verdicts': {f: {'v': x, 'why': 't'} for f, x in v.items()}, 'same_data': same,
                    'transfer': {'answer': transfer, 'why': 't'}, 'visual_checked': True, 'differences': []})
    return {'pairs': out}, META


async def seed_cards():
    """Four AITS cards of Mock 01, as an applied import leaves them (no source rows needed for this pocket)."""
    await S.col('cards').insert_many([{
        '_id': R.card_key(1, q), 'mock': 1, 'q': q, 'aits_id': R.aits_id(1, q), 'revision': 0, 'flags': [], 'link': {'state': 'waiting'},
        'brief': {'subject': s, 'format': 'mcq', 'printed_answer': 'B'}, 'family': {'family': 'TEST family ' + s, 'subject': s},
        'paths': [['TEST family ' + s, 'TEST topic', 'TEST subtopic']], 'words': ['lens', 'image', 'distance']} for q, s in CARDS])


async def seed_jod(run, records=True):
    """The website's own Jod of AITS Mock 01, as question_records leaves it after "Jod banao"."""
    if records:
        await T.tejas_question_records.insert_many([{
            '_id': f'TEST-rec-{q}', 'exam_slug': 'jee-main', 'series': 'AITS Mock', 'mock': 1, 'q': q, 'address': f'AITS Mock 01 / Q{q}', 'type': 'mcq', 'answer': 'B',
            'subject': s, 'text': f'TEST AITS M1 Q{q} words', 'words_sha': hashlib.sha1(f'w{q}'.encode()).hexdigest(), 'has_paper': True, 'state': 'paper',
            'places': [{'side': 'paper', 'set_id': 'TEST_AITS_M01', 'qid': f'TEST_AITS_M01-q{q}'}]} for q, s in CARDS])
    mark = await QR.signature(await QR.sources('jee-main'))
    await T.tejas_operations.update_one({'_id': QR.OP + 'jee-main'}, {'$set': {'run': run, 'ran_at': time.time(), 'signature': mark, 'lease_until': 0}}, upsert=True)
    I._aits['value'] = None


async def snap(names):
    h = hashlib.sha256()
    for n in names:
        async for d in T[n].find({}).sort('_id', 1):
            h.update(json.dumps(d, sort_keys=True, default=str).encode())
    return h.hexdigest()


async def auto(c):
    r = await c.get(PAPERS)
    assert r.status_code == 200, r.text
    return {p['set_id']: p for p in r.json()['auto']}, r.json()


async def ai(on):
    await S.save_settings({'ai_on': on}, (await S.settings())['revision'], 'TEST')


def calls():
    return sum(map(len, CALLS.values()))


def q(pid, i):
    return f'TEST {pid} question {i}'


def work(total, read, shortlisted, checked, stopped=0, failed=0):
    return {'total': total, 'read': read, 'shortlisted': shortlisted, 'checked': checked, 'stopped': stopped, 'failed': failed, 'waiting': total - checked - stopped}


async def main():
    A.call_model = fake   # before any request: the app may start its worker by itself
    await structure.seed()
    await seed_cards()
    own, kid, anon = await staff('owner'), await student('9812300266'), client()
    add = T.tejas_sets.insert_one

    # A. nothing yet; owner only
    r = await own.get(PAPERS)
    check('A. before any paper: the attempt list is empty and nothing is written', r.status_code == 200 and r.json()['auto'] == [] and not await S.col('papers').count_documents({}), err(r))
    check('A. owner only: a student 403, no sign-in 401', (await kid.get(PAPERS)).status_code == 403 and (await anon.get(PAPERS)).status_code == 401
          and (await kid.post(PAPERS + '/TEST_M1/retry')).status_code == 403 and (await anon.post(PAPERS + '/TEST_M1/retry')).status_code == 401)

    # B. a Draft never comes in
    await add(paper('TEST_D1', '2027-01-21', 1, 'memory', status='draft'))
    rows, _ = await auto(own)
    check('B. a Draft never comes in', rows == {} and not await S.col('reals').count_documents({}), rows)

    # C. a Live paper comes in by itself (AI switch off, to see it wait)
    await ai(False)
    await add(paper('TEST_M1', '2027-01-22', 1, 'memory', n=6))
    site = await snap(SITE)
    rows, body = await auto(own)
    m1 = rows.get('TEST_M1') or {'site': {}}
    check('C. a Live paper comes in by itself with its name, shift and kind, and stands for its shift', m1.get('origin') == 'memory' and m1.get('auto') and m1.get('on')
          and m1['site'].get('state') == 'live' and m1.get('counted') and m1.get('title') == '22 Jan 2027 · Shift 1 · Memory-based' and (m1.get('date'), m1.get('shift')) == ('2027-01-22', 1), m1)
    check('C. one record per question, all waiting; the switch being off is said; no AI call', m1.get('work') == work(6, 0, 0, 0) and m1.get('why') == 'switch' and not m1.get('busy')
          and not calls() and await S.col('reals').count_documents({'paper': 'TEST_M1', 'stage': 'queued'}) == 6, m1)
    mine = await snap(MINE)
    await auto(own)
    await own.get(SUMMARY)
    await I.routine()
    check('C. looked at again (the page, the first page, the 15-minute run): nothing is written twice', await snap(MINE) == mine)
    check('C. the website itself is not written (papers, attempts, records, uploads, files)', await snap(SITE) == site)
    check('C. it is not in the by-hand list; it cannot be added by hand (404) or given another kind in Matched (422)', all(x['set_id'] != 'TEST_M1' for x in body['items'])
          and (await own.post(PAPERS, json={'set_id': 'TEST_M1', 'origin': 'nta'})).status_code == 404 and (await own.put(PAPERS + '/TEST_M1', json={'origin': 'nta'})).status_code == 422)

    # D. the AI reads once. In a paper the subjects go Chemistry, Mathematics, Physics, ...
    SCRIPT['pick'] = {q('TEST_M1', 1): 'AITS-M01-Q26', q('TEST_M1', 3): 'AITS-M01-Q01'}
    await ai(True)
    await settle()
    texts = sorted(q('TEST_M1', i) for i in range(1, 7))
    check('D. every question read once: 6 reads, 6 shortlists, 2 deep checks (never more than 3 calls a question)', sorted(CALLS['real']) == texts and sorted(CALLS['short']) == texts
          and sorted(CALLS['deep']) == [q('TEST_M1', 1), q('TEST_M1', 3)] and not CALLS['aits'], {k: len(v) for k, v in CALLS.items()})
    rows, _ = await auto(own)
    m1 = rows['TEST_M1']
    check('D. the line: read 6 / 6, shortlist 6, checked 6, stopped 0, 2 pairs', m1['work'] == work(6, 6, 6, 6) and m1['pairs'] == 2 and m1['why'] == '' and not m1['busy'], m1)
    p = await S.col('pairs').find_one({'paper': 'TEST_M1', 'card': 'M01-Q26'}) or {}
    check('D. an identical question on a memory-based paper is held at B', p.get('machine_grade') == 'B' and p.get('status') == 'SUGGESTED', p.get('machine_grade'))
    n = calls()
    await settle()
    await auto(own)
    await I.routine()
    await settle()
    check('D. a second run, the page and the 15-minute run read nothing again', calls() == n, calls() - n)

    # E. what stops is named; "Dobara" goes on from the step that stopped
    SCRIPT['fail'] = {('real', q('TEST_M2', 1)): 2, ('short', q('TEST_M2', 2)): 2}
    SCRIPT['pick'][q('TEST_M2', 3)] = 'AITS-M01-Q01'
    await add(paper('TEST_M2', '2027-01-24', 2, 'memory'))
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    m2 = rows['TEST_M2']
    check('E. two questions stop after 2 tries each, each named with its step; the third goes on', m2['work'] == work(3, 2, 1, 1, stopped=2, failed=2)
          and [(s['number'], s['where']) for s in m2['stopped']] == [(1, 'queued'), (2, 'read')] and CALLS['real'].count(q('TEST_M2', 1)) == 2
          and CALLS['short'].count(q('TEST_M2', 2)) == 2 and not m2['busy'], m2)
    n = calls()
    await settle()
    await I.routine()
    await settle()
    check('E. a stopped question is not tried in a loop', calls() == n, calls() - n)
    check('E. "Dobara": a student 403; a paper Matched does not hold 404', (await kid.post(PAPERS + '/TEST_M2/retry')).status_code == 403 and (await own.post(PAPERS + '/NOPE/retry')).status_code == 404)
    r = await own.post(PAPERS + '/TEST_M2/retry')
    await settle()
    rows, _ = await auto(own)
    m2 = rows['TEST_M2']
    check('E. "Dobara": both go on from the step that stopped; what was read is not read again', r.status_code == 200 and r.json() == {'queued': 2} and m2['work'] == work(3, 3, 3, 3)
          and CALLS['real'].count(q('TEST_M2', 2)) == 1 and CALLS['real'].count(q('TEST_M2', 1)) == 3 and CALLS['short'].count(q('TEST_M2', 2)) == 3, (err(r), m2))

    # F. a question the AI cannot read yet: no subject
    m3 = paper('TEST_M3', '2027-01-23', 1, 'memory', n=2)
    m3['questions'][0].update(subject='', section='')
    await add(m3)
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    m3 = rows['TEST_M3']
    check('F. a question without a subject is held and named, not read; the other one is read', m3['work'] == work(2, 1, 1, 1, stopped=1) and m3['stopped'] == [{'id': m3['stopped'][0]['id'], 'number': 1, 'where': 'subject'}]
          and q('TEST_M3', 1) not in CALLS['real'] and CALLS['real'].count(q('TEST_M3', 2)) == 1, m3)
    await T.tejas_sets.update_one({'id': 'TEST_M3', 'questions.id': 'TEST_M3-q1'}, {'$set': {'questions.$.subject': 'Physics'}, '$inc': {'revision': 1}})  # the owner's Fix on the website
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    check('F. subject given on the website: it is read, once', rows['TEST_M3']['work'] == work(2, 2, 2, 2) and CALLS['real'].count(q('TEST_M3', 1)) == 1 and CALLS['real'].count(q('TEST_M3', 2)) == 1, rows['TEST_M3'])

    # G. the NTA paper of a shift
    await ai(False)
    await add(paper('TEST_N1', '2027-01-22', 1, 'nta', n=4))
    rows, body = await auto(own)
    check('G. the NTA paper stands for its shift as soon as it is a test; the memory-based one keeps its reads and pairs', rows['TEST_N1']['counted'] and not rows['TEST_M1']['counted']
          and rows['TEST_M1']['stand_in'] == '22 Jan 2027 · Shift 1 · NTA' and rows['TEST_M1']['work'] == work(6, 6, 6, 6) and rows['TEST_M1']['pairs'] == 2, rows['TEST_M1'])
    check('G. newest date first; within a shift the NTA paper first', [p['set_id'] for p in body['auto']] == ['TEST_M2', 'TEST_M3', 'TEST_N1', 'TEST_M1'], [p['set_id'] for p in body['auto']])
    ladder = (await own.get('/api/admin/matched/ladder')).json()
    shifts = {(s['date'], s['shift']): s['set_id'] for s in ladder['shifts']}
    check('G. the count takes one paper per shift, the NTA one', ladder['papers_counted'] == 3 and shifts.get(('2027-01-22', 1)) == 'TEST_N1' and len(ladder['shifts']) == 3, shifts)
    await add(paper('TEST_M4', '2027-01-25', 1, 'memory'))
    await auto(own)
    await add(paper('TEST_N4', '2027-01-25', 1, 'nta', n=2))
    rows, _ = await auto(own)
    check('G. unread questions of a memory-based paper wait once the NTA paper is there', await S.col('reals').count_documents({'paper': 'TEST_M4', 'stage': 'parked'}) == 3
          and rows['TEST_M4']['work'] == work(3, 0, 0, 0) and not rows['TEST_M4']['counted'] and rows['TEST_M4']['why'] == '', rows['TEST_M4'])
    await ai(True)
    await settle()
    check('G. the AI reads the NTA papers, each question once, and not the waiting memory-based one', all(CALLS['real'].count(q(pid, i)) == 1 for pid, k in (('TEST_N1', 4), ('TEST_N4', 2)) for i in range(1, k + 1))
          and not any('TEST_M4' in x for x in CALLS['real']), [x for x in CALLS['real'] if 'M4' in x or 'N4' in x or 'N1' in x])
    r = await own.put(PAPERS + '/TEST_N4', json={'on': False})
    await settle()
    rows, _ = await auto(own)
    check('G. "Count se hatao" on the NTA paper: the memory-based one stands again and its waiting questions are read, once', r.status_code == 200 and rows['TEST_M4']['counted']
          and not rows['TEST_N4']['counted'] and rows['TEST_M4']['work'] == work(3, 3, 3, 3) and all(CALLS['real'].count(q('TEST_M4', i)) == 1 for i in (1, 2, 3)), rows['TEST_M4'])
    await own.put(PAPERS + '/TEST_N4', json={'on': True})

    # H. Pehchaan changed on the website
    n = calls()
    r = await own.post('/api/admin/attempt-papers/identity', json={'kind': 'set', 'id': 'TEST_M2', 'date': '2027-01-24', 'shift': 2, 'origin': 'nta'})
    rows, _ = await auto(own)
    p = await S.col('pairs').find_one({'paper': 'TEST_M2', 'card': 'M01-Q01'}) or {}
    check('H. Pehchaan changed to NTA on the website: Matched follows, the pair is regraded B -> A, no AI call', r.status_code == 200 and rows['TEST_M2']['origin'] == 'nta'
          and rows['TEST_M2']['title'] == '24 Jan 2027 · Shift 2 · NTA' and p.get('machine_grade') == 'A' and calls() == n, (err(r), rows['TEST_M2'], p.get('machine_grade')))

    # I. switched Off on the website
    r = await own.post('/api/admin/master/status', json={'items': [{'kind': 'set', 'id': 'TEST_M2'}], 'to': 'off'})
    rows, _ = await auto(own)
    check('I. switched Off on the website: still a test, still counted, its reads kept, no AI call', r.status_code == 200 and r.json()['done'] == 1 and rows['TEST_M2']['site']['state'] == 'unlive'
          and rows['TEST_M2']['counted'] and rows['TEST_M2']['work'] == work(3, 3, 3, 3) and calls() == n, (err(r), rows['TEST_M2']))

    # J. a question corrected on the website (the website counts a revision)
    def fix(text):
        return T.tejas_sets.update_one({'id': 'TEST_M2', 'questions.id': 'TEST_M2-q2'}, {'$set': {'questions.$.text': text}, '$inc': {'revision': 1}})
    await fix(q('TEST_M2', 2) + ' corrected')
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    old = await S.col('reals').find_one({'paper': 'TEST_M2', 'qid': 'TEST_M2-q2', 'stage': 'gone'}) or {}
    ladder = (await own.get('/api/admin/matched/ladder')).json()
    check('J. a corrected question is read once more, only it; its old read is kept aside and not counted', calls() == n + 2 and CALLS['real'].count(q('TEST_M2', 2) + ' corrected') == 1
          and bool(old.get('read')) and rows['TEST_M2']['work'] == work(3, 3, 3, 3) and next(s['read'] for s in ladder['shifts'] if s['set_id'] == 'TEST_M2') == 3, (calls() - n, rows['TEST_M2']))
    n = calls()
    await fix(q('TEST_M2', 2))
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    check('J. put back as it was: its first read returns, nothing is read again', calls() == n and rows['TEST_M2']['work'] == work(3, 3, 3, 3)
          and await S.col('reals').count_documents({'paper': 'TEST_M2', 'qid': 'TEST_M2-q2', 'stage': 'done'}) == 1 and await S.col('reals').count_documents({'paper': 'TEST_M2', 'stage': 'gone'}) == 1, calls() - n)

    # K. a question taken out; L. the Library and back; M. deleted
    await T.tejas_sets.update_one({'id': 'TEST_M3'}, {'$pull': {'questions': {'id': 'TEST_M3-q2'}}, '$inc': {'revision': 1}})
    rows, _ = await auto(own)
    check('K. a question taken out of the paper leaves the line; its read is kept', rows['TEST_M3']['work'] == work(1, 1, 1, 1) and rows['TEST_M3']['questions'] == 1
          and await S.col('reals').count_documents({'paper': 'TEST_M3', 'qid': 'TEST_M3-q2', 'stage': 'gone', 'read': {'$exists': True}}) == 1, rows['TEST_M3'])
    r = await own.post('/api/admin/library/archive', json={'ids': ['TEST_M3']})
    rows, _ = await auto(own)
    ladder = (await own.get('/api/admin/matched/ladder')).json()
    check('L. moved to the Library: put aside with its reads, out of the count', r.status_code == 200 and r.json().get('tests') == 1 and rows['TEST_M3']['site'] == {'state': 'gone', 'gone': True, 'why': 'library'}
          and not rows['TEST_M3']['counted'] and all(s['set_id'] != 'TEST_M3' for s in ladder['shifts']) and await S.col('reals').count_documents({'paper': 'TEST_M3', 'read': {'$exists': True}}) >= 2, (err(r), rows['TEST_M3']))
    r = await own.post('/api/admin/library/restore', json={'ids': ['TEST_M3']})
    rows, _ = await auto(own)
    await settle()
    check('L. restored from the Library: back in the count, nothing read again', r.status_code == 200 and rows['TEST_M3']['counted'] and not rows['TEST_M3']['site']['gone'] and rows['TEST_M3']['work'] == work(1, 1, 1, 1) and calls() == n, (err(r), rows['TEST_M3']))
    await T.tejas_sets.update_one({'id': 'TEST_N4'}, {'$set': {'is_deleted': True}})   # deleted the way the website marks it: nothing is removed
    await S.col('papers').insert_one({'_id': 'TEST_GHOST', 'auto': True, 'on': True, 'origin': 'memory', 'title': 'TEST ghost', 'date': '2027-01-29', 'shift': 1, 'questions': 0,
                                      'site': {'state': 'live', 'gone': False, 'why': '', 'mark': 'x'}})   # a paper Matched holds whose row is not on the website at all
    rows, _ = await auto(own)
    gone = {'state': 'gone', 'gone': True, 'why': 'deleted'}
    check('M. deleted on the website: Matched keeps the row and everything it read, marked as gone; the other paper of the shift stands', rows['TEST_N4']['site'] == gone
          and rows['TEST_M4']['counted'] and await S.col('reals').count_documents({'paper': 'TEST_N4', 'read': {'$exists': True}}) == 2, rows['TEST_N4'])
    check('M. a paper whose row is not on the website any more is marked the same way; nothing raises', I.left(None) == 'deleted' and rows['TEST_GHOST']['site'] == gone and not rows['TEST_GHOST']['counted'], rows['TEST_GHOST'])

    # N. no page opened: the 15-minute run; the provider away; picked up again
    SCRIPT['down'] = True
    await add(paper('TEST_M5', '2027-01-28', 2, 'memory', n=2))
    await J.maintenance()
    await settle()
    m5 = await S.col('papers').find_one({'_id': 'TEST_M5'}) or {}
    check('N. no page opened: the 15-minute run brings the paper in', m5.get('auto') is True and await S.col('reals').count_documents({'paper': 'TEST_M5'}) == 2, m5)
    rows, _ = await auto(own)
    await settle()
    rows, _ = await auto(own)
    m5 = rows.get('TEST_M5') or {}
    check('N. the provider is away: nothing is marked failed, the questions wait, the reason is shown', m5.get('work') == work(2, 0, 0, 0) and 'AI ruk gaya' in m5.get('why', '') and not m5.get('busy')
          and not any('TEST_M5' in x for x in CALLS['real']), m5)
    SCRIPT['down'] = False
    await I.routine()
    await settle()
    rows, _ = await auto(own)
    check('N. the next 15-minute run picks them up by itself; each is read once', rows['TEST_M5']['work'] == work(2, 2, 2, 2) and all(CALLS['real'].count(q('TEST_M5', i)) == 1 for i in (1, 2)) and rows['TEST_M5']['why'] == '', rows['TEST_M5'])

    # X. put aside while the AI was reading it
    await ai(False)
    await add(paper('TEST_M6', '2027-01-27', 1, 'memory', n=1))
    await auto(own)
    r6 = await S.col('reals').find_one({'paper': 'TEST_M6'})
    await add(paper('TEST_N6', '2027-01-27', 1, 'nta', n=1))
    await auto(own)
    got = await A._read_real(dict(r6), {})   # the worker had taken it just before its paper was put aside
    now6 = await S.col('reals').find_one({'_id': r6['_id']})
    check('X. put aside while being read: the read is kept and the question stays aside', got is None and now6['stage'] == 'parked' and now6.get('back') == 'read' and bool(now6.get('read')), now6)
    await own.put(PAPERS + '/TEST_N6', json={'on': False})
    await ai(True)
    await settle()
    now6 = await S.col('reals').find_one({'_id': r6['_id']})
    check('X. when its paper stands again it goes on from the shortlist: never read twice', CALLS['real'].count(q('TEST_M6', 1)) == 1 and now6['stage'] == 'done' and q('TEST_N6', 1) not in CALLS['real'], now6['stage'])

    # Y. each step has its own two tries
    SCRIPT['fail'] = {('short', q('TEST_M7', 3)): 1, ('deep', q('TEST_M7', 3)): 1}
    SCRIPT['pick'][q('TEST_M7', 3)] = 'AITS-M01-Q01'
    await add(paper('TEST_M7', '2027-01-20', 2, 'memory'))
    await auto(own)
    await settle()
    rows, _ = await auto(own)
    m7 = rows['TEST_M7']
    check('Y. one nonsense reply at the shortlist and one at the deep check: each step has its own two tries, the question is not stopped', m7['work'] == work(3, 3, 3, 3) and m7['pairs'] == 1
          and CALLS['real'].count(q('TEST_M7', 3)) == 1 and CALLS['short'].count(q('TEST_M7', 3)) == 2 and CALLS['deep'].count(q('TEST_M7', 3)) == 2, m7)

    # Q. another server is bringing the papers in right now: the page is told to ask again
    held = await S.take('intake', 60)
    await add(paper('TEST_M8', '2027-01-21', 2, 'memory', n=1))
    rows, body = await auto(own)
    s = (await own.get(SUMMARY)).json()
    check('Q. another server is at the intake: both pages are told to ask again, the paper is not taken in twice', bool(held) and body['syncing'] is True and s['syncing'] is True
          and 'TEST_M8' not in rows, (held, body.get('syncing'), s.get('syncing'), list(rows)))
    await S.release('intake', held)
    rows, body = await auto(own)
    await settle()
    check('Q. free again: the paper comes in and the page stops asking', body['syncing'] is False and 'TEST_M8' in rows and await S.col('reals').count_documents({'paper': 'TEST_M8'}) == 1,
          (body.get('syncing'), list(rows)))

    # O. the AITS line and the website's Jod
    a = (await own.get(SUMMARY)).json()['aits']
    check('O. AITS line before the Jod: 0 of 50 mocks on the website, Jod not made, cards never joined', a['mocks_site'] == 0 and a['mocks_total'] == 50 and not a['jod']['made'] and a['joined_at'] is None, a)
    await seed_jod('TEST-run-1')
    await own.get(SUMMARY)
    await settle()
    s = (await own.get(SUMMARY)).json()
    join = await S.col('settings').find_one({'_id': 'join'}) or {}
    check("O. the website's Jod was made: the cards are held against it by themselves", s['cards'].get('attached') == 4 and s['aits']['mocks_site'] == 1 and s['aits']['jod']['made'] and s['aits']['jod']['fresh']
          and s['aits']['joined_at'] == join.get('at') and join.get('jod_run') == 'TEST-run-1', (s['cards'], s['aits'], join))
    check('O. each attached AITS question is read once', sorted(CALLS['aits']) == sorted(R.aits_id(1, x) for x, _ in CARDS), CALLS['aits'])
    await own.get(SUMMARY)
    await own.get(PAPERS)
    await I.routine()
    check('O. the same Jod is not joined a second time', (await S.col('settings').find_one({'_id': 'join'}))['at'] == join['at'])
    await seed_jod('TEST-run-2', records=False)
    await own.get(SUMMARY)
    again = await S.col('settings').find_one({'_id': 'join'})
    check('O. "Jod banao" pressed again on the website: joined once more, by itself', again['at'] > join['at'] and again['jod_run'] == 'TEST-run-2', again)
    r = await own.post('/api/admin/matched/join')
    await settle()
    check('O. "Dobara jodo" by hand still answers; no AITS question is read twice', r.status_code == 200 and r.json()['attached'] == 4 and len(CALLS['aits']) == 4, (err(r), len(CALLS['aits'])))

    # P. an old PYQ paper, by hand (rehearsal)
    old = paper('TEST_OLD', '2026-01-21', 1, 'memory', n=2, catalog_section_id='jee-main:pyq', pyq_year=2026)
    old.pop('attempt_origin')
    await add(old)
    rows, body = await auto(own)
    check('P. an old PYQ paper is offered for adding by hand and is not taken in by itself', any(x['set_id'] == 'TEST_OLD' and not x['registered'] for x in body['items']) and 'TEST_OLD' not in rows
          and not await S.col('papers').find_one({'_id': 'TEST_OLD'}))
    r = await own.post(PAPERS, json={'set_id': 'TEST_OLD', 'origin': 'memory'})
    await settle()
    doc = await S.col('papers').find_one({'_id': 'TEST_OLD'}) or {}
    rows, body = await auto(own)
    await I.routine()
    check('P. added by hand: read once, shown in the by-hand list, never touched by the intake', r.status_code == 200 and all(CALLS['real'].count(q('TEST_OLD', i)) == 1 for i in (1, 2)) and not doc.get('auto')
          and 'TEST_OLD' not in rows and await S.col('papers').find_one({'_id': 'TEST_OLD'}) == doc and any(x['set_id'] == 'TEST_OLD' and x['registered'] for x in body['items'])
          and (await own.get(PAPERS + '/TEST_OLD')).status_code == 200, (err(r), doc))
    r = await own.put(PAPERS + '/TEST_OLD', json={'origin': 'nta'})
    check('P. a paper added by hand keeps its "NTA banao / Memory-based banao" button', r.status_code == 200 and r.json()['origin'] == 'nta', err(r))

    # Z. nothing of the website was deleted, students see nothing, the real database was never touched
    await structure.visibility(force=True)
    r = await kid.get('/api/attempt-papers/jan-2027')
    check('Z. the students\' paper list answers as before (one card per shift, NTA first)', r.status_code == 200 and 'TEST_N1' in [i['id'] for i in r.json()['items']] and 'TEST_M1' not in [i['id'] for i in r.json()['items']], r.text[:300])
    check('Z. Matched never deleted a read: every record it made is still there', await S.col('reals').count_documents({'paper': {'$in': ['TEST_M1', 'TEST_M2', 'TEST_M3', 'TEST_N4']}}) == 6 + 4 + 3 + 2)
    check('Z. no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        if others:   # whatever the app started by itself (the AI worker, the 15-minute run's helpers) ends before its database goes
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
