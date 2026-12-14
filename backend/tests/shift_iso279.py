"""TEST-ONLY iteration 279 (Phase 3, charan 9): 2027 Jan Attempt for the app. Kind 'shift', time by the ratio, GET /api/shift-papers (anon + signed in,
first attempt, NTA over memory), each paper's own level sheet (dry run, all rows or none, owner only), the "2027 Jan Attempt" switch, analysis levels.
Isolated DB (kept, written down in /root/p2/kept_test_dbs.txt); storage and AI mocked.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/shift_iso279.py
"""
import asyncio
import hashlib
import io
import json
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, err, staff, student  # noqa: E402
from attempt_iso264 import SID, paper  # noqa: E402
from misfire_iso240 import sit  # noqa: E402
from levels_iso271 import analysis, flip  # noqa: E402

from openpyxl import Workbook  # noqa: E402

from tejas import levels as LV  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_sources as MS  # noqa: E402
from tejas import shift_papers as SP  # noqa: E402
from tejas import structure  # noqa: E402

LIST, SHEET = '/api/shift-papers', '/api/admin/shift-papers/{}/level-sheet'
LEVELS = '/api/admin/levels/jee-main'
SIX = [MS.RATING_HEADERS[k] for k in R.INPUTS]


def QID(old):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'TEST279:' + old))   # answers are saved by UUID question ids


def uuids(p):
    p['questions'] = [{**q, 'id': QID(q['id'])} for q in p['questions']]
    return p


def book(rows, heads=None, name='Question Tags'):
    """A level sheet: rows of {header: value}."""
    wb = Workbook()
    ws = wb.active
    ws.title = name
    heads = heads or ['Question', 'Subject', *SIX, 'Difficulty /100']
    ws.append(heads)
    for r in rows:
        ws.append([r.get(h) for h in heads])
    o = io.BytesIO()
    wb.save(o)
    return o.getvalue()


def six(v):
    return {h: v for h in SIX}


def sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


async def send(c, sid, raw, dry, name='TEST_levels.xlsx'):
    return await c.post(SHEET.format(sid) + ('?dry=true' if dry else ''), files={'file': (name, raw, 'application/octet-stream')})


async def listing(c):
    SP.forget()
    await structure.visibility(force=True)
    return await c.get(LIST)


async def snap(ids, aids):
    keep = {'_id': 0, 'id': 1, 'questions': 1, 'answers': 1, 'summary': 1, 'status': 1, 'rules': 1, 'deadline': 1, 'submitted_at': 1}
    return sha([await T.tejas_sets.find_one({'id': i}, {'_id': 0, 'questions': 1, 'version': 1, 'status': 1, 'rules': 1}) for i in ids]
               + [a async for a in T.tejas_attempts.find({'id': {'$in': aids}}, keep).sort('id', 1)])


async def main():
    await structure.seed()
    t = time.time()
    # S1: 6 questions (C M P C M P), memory 21 Jan s1; S2: 75 questions NTA 22 Jan s2; S3 memory 22 Jan s2 (NTA hides it); PYQ: an ordinary PYQ paper
    s1, s2, s3 = (uuids(paper('TEST_S1', '2027-01-21', 1, 'memory', n=6)), uuids(paper('TEST_S2', '2027-01-22', 2, 'nta', n=75)),
                  uuids(paper('TEST_S3', '2027-01-22', 2, 'memory', n=4)))
    pyq = uuids(paper('TEST_PYQ9', '2026-01-22', 1, 'memory', n=3, catalog_section_id='jee-main:pyq'))
    s1['published_at'] = t - 100
    await T.tejas_sets.insert_many([s1, s2, s3, pyq])

    # A: time by the ratio
    qs = s1['questions']
    check('A time: a part paper by the ratio (C M P C M P = 2x1.6 + 2x3.2 + 2x2.4 = 14.4 -> 15 min)', SP.minutes_of(qs) == 15, SP.minutes_of(qs))
    check('A time: a whole paper (75) 180; 74 Maths capped at 180; no subject known -> None (left as it is)',
          SP.minutes_of(s2['questions']) == 180 and SP.minutes_of([{'subject': 'Mathematics'}] * 74) == 180 and SP.minutes_of([{'subject': 'Biology'}]) is None)
    n = await SP.apply_time_once()
    got = {s['id']: s async for s in T.tejas_sets.find({'id': {'$in': ['TEST_S1', 'TEST_S2', 'TEST_S3', 'TEST_PYQ9']}}, {'_id': 0, 'id': 1, 'rules': 1, 'minutes_rule': 1, 'minutes_before_rule': 1})}
    check('A start-up rule: the attempt papers take the ratio once (old time kept), a PYQ paper is not touched', n == 3 and got['TEST_S1']['rules']['minutes'] == 15
          and got['TEST_S1']['minutes_before_rule'] == 180 and got['TEST_S1']['minutes_rule'] == SP.RULE and got['TEST_S2']['rules']['minutes'] == 180
          and got['TEST_S3']['rules']['minutes'] == SP.minutes_of(s3['questions']) and 'minutes_rule' not in got['TEST_PYQ9'] and got['TEST_PYQ9']['rules']['minutes'] == 180, got)
    await T.tejas_sets.update_one({'id': 'TEST_S1'}, {'$set': {'rules.minutes': 99}})
    check('A start-up rule: runs once only (a later time is never replaced)', await SP.apply_time_once() == 0
          and (await T.tejas_sets.find_one({'id': 'TEST_S1'}))['rules']['minutes'] == 99)
    await T.tejas_sets.update_one({'id': 'TEST_S1'}, {'$set': {'rules.minutes': 15}})

    # B: the list door
    anon = client()
    r = await listing(anon)
    v = r.json()
    rows = {p['shift']: p for p in v['papers']} if r.status_code == 200 else {}
    check('B anon: 200, tile on, one row a shift (NTA over memory-based on 22 Jan s2), in date order',
          r.status_code == 200 and v['tile'] == 'on' and [p['shift'] for p in v['papers']] == ['2027-01-21-s1', '2027-01-22-s2']
          and rows['2027-01-22-s2']['set_id'] == 'TEST_S2', r.text[:400])
    p1, p2 = rows.get('2027-01-21-s1', {}), rows.get('2027-01-22-s2', {})
    check('B anon row: set_id, source memory / official, count, of 75, minutes, maximum, title, updated_at (unix seconds)',
          p1.get('set_id') == 'TEST_S1' and p1['source'] == 'memory' and p2['source'] == 'official' and p1['count'] == 6 and p1['of'] == 75 and p1['minutes'] == 15
          and p2['minutes'] == 180 and p1['maximum'] == 24 and p2['maximum'] == 300 and p1['title'] == s1['display_title'] and isinstance(p1['updated_at'], int)
          and p1['updated_at'] == int(t - 100), (p1, p2))
    check('B anon: no student state and no levels (switch Off, no sheet)', not any(k in p1 for k in ('attempt', 'first', 'levels', 'attempt_count')), p1)
    check('B anon: a PYQ Papers paper is never in it', 'TEST_PYQ9' not in json.dumps(v))
    own = await staff('owner')
    riya, nori = await student('9' + str(uuid.uuid4().int)[:9]), await student('8' + str(uuid.uuid4().int)[:9])
    r = await riya.get(LIST)
    p = {x['set_id']: x for x in r.json()['papers']}.get('TEST_S1', {})
    check('B signed in, nothing taken: attempt null, attempt_count 0, latest_result_id null, first null; private',
          r.status_code == 200 and p.get('attempt') is None and p.get('attempt_count') == 0 and p.get('latest_result_id') is None and p.get('first') is None
          and 'no-store' in r.headers.get('cache-control', ''), (p, r.headers.get('cache-control')))

    # C: the kind 'shift'
    d = (await riya.get('/api/sets/TEST_S1')).json()
    check('C paper page: test_kind "shift", its minutes', d.get('test_kind') == 'shift' and d.get('rules', {}).get('minutes') == 15, {k: d.get(k) for k in ('test_kind', 'rules')})
    correct = {i: 'B' for i in range(6)}
    aid1, res1 = await sit(riya, 'TEST_S1', correct)
    a1 = await T.tejas_attempts.find_one({'id': aid1})
    check('C attempt and result: test_kind "shift"; +4 each (6 right = 24)', a1.get('test_kind') == 'shift' and res1.get('test_kind') == 'shift'
          and (res1.get('summary') or res1.get('ledger_summary') or {}).get('score') == 24, (a1.get('test_kind'), res1.get('test_kind'), res1.get('summary')))
    r = await riya.get('/api/my/tests', params={'kind': 'shift', 'tab': 'completed'})
    items = r.json().get('items') or []
    check('C My Tests: the row says test_kind "shift" and kind=shift finds it', r.status_code == 200 and [i['id'] for i in items] == [aid1] and items[0]['test_kind'] == 'shift', r.text[:300])
    aid_n, _ = await sit(nori, 'TEST_S1', {0: 'A'})
    aid2, _ = await sit(riya, 'TEST_S1', {0: 'A'})
    await analysis(riya, aid1)
    r = await riya.get(LIST)
    p = {x['set_id']: x for x in r.json()['papers']}.get('TEST_S1', {})
    first = p.get('first') or {}
    check('C signed in after two attempts: newest attempt (completed, result), count 2, latest result the newest',
          (p.get('attempt') or {}).get('id') == aid2 and p['attempt']['status'] == 'completed' and p['attempt']['result_available'] is True and p['attempt']['resumable'] is False
          and p.get('attempt_count') == 2 and p.get('latest_result_id') == aid2, p)
    check('C first: the FIRST finished attempt is the ranked one (24 / 24), rank 1 of 2 once the class is counted',
          first.get('score') == 24 and first.get('maximum') == 24 and first.get('rank') == 1 and first.get('n') == 2, first)
    r = await nori.get(LIST)
    f2 = ({x['set_id']: x for x in r.json()['papers']}.get('TEST_S1') or {}).get('first') or {}
    check('C first (another student): his own first attempt only, rank 2 of 2', f2.get('score') == -1 and f2.get('rank') == 2 and f2.get('n') == 2, f2)
    lb1, lb2 = (await riya.get(f'/api/attempts/{aid1}/leaderboard')).json(), (await riya.get(f'/api/attempts/{aid2}/leaderboard')).json()
    check('C rank door: the first attempt "ready", n 2, you.rank 1 (24); the re-attempt shows the same board, you = the first attempt (24, not -1)',
          lb1.get('state') == 'ready' and lb1.get('n') == 2 and (lb1.get('you') or {}).get('rank') == 1 and lb1['you']['score'] == 24
          and lb2.get('n') == 2 and (lb2.get('you') or {}).get('score') == 24 and lb2['you']['rank'] == 1,
          (lb1.get('state'), lb1.get('n'), lb1.get('you'), lb2.get('state'), lb2.get('you')))
    r = await nori.post('/api/sets/TEST_S3/start', json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('C a paper that left the list (NTA came): no new start, one sentence for the student', r.status_code == 404 and 'naya paper' in (err(r) or ''), r.text[:200])
    check('C an older attempt with kind "pyq" on this paper still has its home', await LV.homes_of({'exam': 'JEE Main', 'test_kind': 'pyq', 'set_id': 'TEST_S1'}) == ('shift',)
          and await LV.homes_of({'exam': 'JEE Main', 'test_kind': 'pyq', 'set_id': 'TEST_PYQ9'}) == ())

    # D: the level sheet
    held = ['TEST_S1', 'TEST_S2'], [aid1, aid2, aid_n]
    before = await snap(*held)
    rows6 = [{'Question': 1, 'Subject': 'Chemistry', **six(20)}, {'Question': 2, 'Subject': 'Mathematics', **six(45)}, {'Question': 3, 'Subject': 'Physics', **six(55)},
             {'Question': 4, 'Subject': 'Chemistry', **six(80)}, {'Question': 5, 'Difficulty /100': 30}]
    good = book(rows6)
    aud = await T.tejas_audits.count_documents({})
    r = await send(own, 'TEST_S1', good, True)
    dd = r.json() if r.status_code == 200 else {}
    check('D dry run: 200, levels from the six scores (else "Difficulty /100"), Q6 without a row counts Medium; nothing written',
          r.status_code == 200 and dd.get('dry_run') is True and dd['rows'] == 5 and dd['without_row'] == 1
          and dd['levels'] == {'easy': 2, 'medium': 2, 'hard': 1, 'extreme': 1} and 'Lagao' in dd['message']
          and not await T.tejas_shift_levels.count_documents({}) and await T.tejas_audits.count_documents({}) == aud, r.text[:400])
    bads = {'score 150': book([{**rows6[0], SIX[0]: 150}]), 'Q99': book([{'Question': 99, **six(20)}]), 'Q twice': book([rows6[0], rows6[0]]),
            'five of six': book([{'Question': 1, **{h: 20 for h in SIX[:5]}}]), 'no score': book([{'Question': 1, 'Subject': 'Chemistry'}]),
            'no number': book([{'Question': None, **six(20)}]), 'Question text': book([{'Question': 'abc', **six(20)}]),
            'no Question column': book([{'Subject': 'Chemistry', **six(20)}], heads=['Subject', *SIX]), 'subject Biology': book([{**rows6[0], 'Subject': 'Biology'}])}
    res = {k: (await send(own, 'TEST_S1', raw, True)).status_code for k, raw in bads.items()}
    res['not xlsx'] = (await send(own, 'TEST_S1', b'PK' + b'0' * 50, True, 'x.xlsx')).status_code
    res['csv name'] = (await send(own, 'TEST_S1', good, True, 'x.csv')).status_code
    res['real one bad row'] = (await send(own, 'TEST_S1', book([*rows6, {'Question': 6, SIX[0]: 101, **{h: 20 for h in SIX[1:]}}]), False)).status_code
    check('D one bad row or a bad file: 422, nothing applied (dry and real)', all(c == 422 for c in res.values()) and not await T.tejas_shift_levels.count_documents({}), res)
    r = await send(own, 'TEST_S1', bads['score 150'], True)
    check('D the refusal names the row and says nothing changed', 'row 2' in (err(r) or '') and 'kuch nahi badla' in (err(r) or ''), err(r))
    gate = {'student': (await send(riya, 'TEST_S1', good, True)).status_code, 'anon': (await send(anon, 'TEST_S1', good, True)).status_code,
            'unknown paper': (await send(own, 'TEST_NOPE', good, True)).status_code, 'PYQ paper': (await send(own, 'TEST_PYQ9', good, True)).status_code}
    check('D only the owner, only a 2027 Jan Attempt paper', gate == {'student': 403, 'anon': 401, 'unknown paper': 404, 'PYQ paper': 404}, gate)
    v0 = (await listing(anon)).json()
    u0 = {x['set_id']: x for x in v0['papers']}['TEST_S1']['updated_at']
    r = await send(own, 'TEST_S1', good, False)
    doc = await T.tejas_shift_levels.find_one({'_id': 'TEST_S1'}) or {}
    check('D "Lagao": the sheet is on the paper (5 rows), audited, a level mark moved', r.status_code == 200 and len(doc.get('rows') or []) == 5 and doc.get('filename') == 'TEST_levels.xlsx'
          and await T.tejas_audits.count_documents({'action': '2027 Jan Attempt: level sheet'}) == 1 and (r.json().get('level_sheet') or {}).get('rows') == 5, r.text[:300])
    r = await own.get(f'/api/admin/master/types/{SID}/mocks')
    row = {i['id']: i for i in r.json()['items']}.get('TEST_S1', {})
    check('D Master row: the paper\'s level sheet in one line; a paper without one has none', (row.get('level_sheet') or {}).get('levels') == dd['levels']
          and {i['id']: i for i in r.json()['items']}.get('TEST_S2', {}).get('level_sheet') is None, row.get('level_sheet'))
    r = await listing(anon)
    p1 = {x['set_id']: x for x in r.json()['papers']}['TEST_S1']
    check('D switch Off: the sheet is on, but the list still has no levels', 'levels' not in p1, p1)
    an = (await analysis(riya, aid1))[1]
    check('D switch Off: the analysis is the students\' results, as today (no card level)', not any(q.get('difficulty_source') == 'card' for q in an['questions']),
          [q.get('difficulty_source') for q in an['questions']])

    # E: the switch
    v = (await own.get(LEVELS)).json()
    h = {x['key']: x for x in v['homes']}.get('shift', {})
    check('E Level aur Tags: a "2027 Jan Attempt" row with its switch (Off), 2 Live papers, 1 without a sheet, 5 by the sheet, 1 Medium (no row)',
          h.get('switch') is True and h.get('on') is False and h.get('papers') == 2 and h.get('no_sheet') == 1 and h.get('card') == 5 and h.get('medium') == 1
          and h.get('reasons') == [{'code': 'no_row', 'say': 'Sheet mein row nahi', 'n': 1}], h)
    r = await own.get(LEVELS + '/medium', params={'home': 'shift'})
    check('E the owner\'s Medium list: Q6 of the paper, "no row"', r.status_code == 200 and r.json()['total'] == 1 and r.json()['items'][0]['code'] == 'no_row'
          and r.json()['items'][0]['where'].endswith('· Q6'), r.text[:300])
    check('E a student cannot press the switch', (await flip(riya, 'shift', True, owner=own)).status_code == 403)
    r = await flip(own, 'shift', True)
    check('E switch On (audited)', r.status_code == 200 and {x['key']: x for x in r.json()['homes']}['shift']['on'] is True
          and await T.tejas_audits.count_documents({'action': 'Level switch: 2027 Jan Attempt ON'}) == 1, r.text[:200])
    r = await listing(anon)
    ps = {x['set_id']: x for x in r.json()['papers']}
    check('E list: the paper with a sheet carries its 4 levels (sum = count), updated_at moved; the NTA paper without a sheet has none',
          ps['TEST_S1'].get('levels') == {'easy': 2, 'medium': 2, 'hard': 1, 'extreme': 1} and sum(ps['TEST_S1']['levels'].values()) == ps['TEST_S1']['count']
          and ps['TEST_S1']['updated_at'] > u0 and 'levels' not in ps['TEST_S2'], ps)
    an = (await analysis(riya, aid1))[1]
    band = {q['id']: q.get('band') for q in an['questions']}
    want = {QID(f'TEST_S1-q{i}'): b for i, b in enumerate(('easy', 'medium', 'hard', 'extremely_hard', 'easy', 'medium'), 1)}
    check('E analysis: every question from the sheet (Q6 without a row: Medium), the same 4 counts as the list',
          band == want and all(q.get('difficulty_source') == 'card' for q in an['questions']), band)
    aid_s2, _ = await sit(riya, 'TEST_S2', {0: 'B'})
    an_s2 = (await analysis(riya, aid_s2, ready=False))[1]
    check('E a paper without a sheet, switch On: its students\' results as today', not any(q.get('difficulty_source') == 'card' for q in an_s2['questions']))
    lock = book([{**rows6[0], 'Subject': 'Physics'}, *rows6[1:]])
    r = await send(own, 'TEST_S1', lock, True)
    check('E a row whose subject is not the question\'s: that question Medium (lock shut), said in the dry run', r.status_code == 200 and r.json()['locked'] == 1
          and r.json()['levels'] == {'easy': 1, 'medium': 3, 'hard': 1, 'extreme': 1}, r.text[:300])
    r = await send(own, 'TEST_S1', book(rows6[:2]), False)
    r2 = await listing(anon)
    check('E a new sheet replaces the old one (2 rows: the rest Medium)', r.status_code == 200
          and {x['set_id']: x for x in r2.json()['papers']}['TEST_S1']['levels'] == {'easy': 1, 'medium': 5, 'hard': 0, 'extreme': 0}, r2.text[:300])
    r = await send(own, 'TEST_S1', good, False)
    check('F nothing a student holds changed: questions, paper version and time, and every attempt (answers, score, clock) the same', await snap(*held) == before)
    await flip(own, 'shift', False)
    r = await listing(anon)
    check('F switch Off again: no levels on the list', 'levels' not in {x['set_id']: x for x in r.json()['papers']}['TEST_S1'])

    # G: hidden type
    await own.patch('/api/admin/catalog/sections/' + SID, json={'hidden': True})
    r = await listing(anon)
    check('G type hidden by the owner: tile off, no papers', r.json() == {'tile': 'off', 'papers': []}, r.text[:200])
    await own.patch('/api/admin/catalog/sections/' + SID, json={'hidden': False})
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} shift_iso279 {int(time.time())}\n')
    print('TEST DB KEPT:', H.TEST_DB)


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        check('harness completed without exception', False, repr(e))
    finally:
        keep_db()
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
