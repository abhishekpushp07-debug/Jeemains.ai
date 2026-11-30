"""TEST-ONLY iteration 277 (Phase 3, charan 7): High chance questions (JEE Main). Owner uploads (Excel and PDF through the unified
importer, marked high_chance), "List mein jodo", order, take off / put back, tags sheet (chapter, tag, score -> 4 levels), the "open"
switch per subject and the daily limit; door 1 (bank), door 2 (list without options or answers), door 3 (random / one subject / pick),
the paper (+4/-1/0, 180-minute cut, P C M order, new first), start, marks, no rank, Misfire, Level aur Tags row and switch.
The real app in an isolated test DB (kept after the run, its name written to /root/p2/kept_test_dbs.txt; removed only on the owner's word);
storage in memory; no AI. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/high_chance_iso277.py
"""
import asyncio
import hashlib
import io
import json
import math
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, BASE, check, RESULTS, client, drain, err, results, save, staff, student  # noqa: E402
from misfire_iso240 import sit, synced  # noqa: E402
from levels_iso271 import analysis, flip, no_ai, API as LEVELS  # noqa: E402

import fitz  # noqa: E402
import httpx  # noqa: E402
import tejas_storage  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402

from tejas import choice, dreams, structure  # noqa: E402
from tejas import high_chance as HC  # noqa: E402
from tejas import imports as IM  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas.live_series import IST  # noqa: E402

ADMIN, S3 = '/api/admin/high-chance/jee-main', ('Physics', 'Chemistry', 'Mathematics')
MIN = {'Physics': 2.4, 'Chemistry': 1.6, 'Mathematics': 3.2}
SECRET = 'TEST_HC_SECRET_SOLUTION'
SCORES = [20, 37, 38, 50, 51, 59, 60, 100]
LEVEL = ['easy', 'easy', 'medium', 'medium', 'hard', 'hard', 'extremely_hard', 'extremely_hard']
CTX = {}


# ------------------------------------------------------------------ helpers

async def me(c):
    d = (await c.get('/api/auth/me')).json()
    return (d.get('user') or d)['id']


async def page(own):
    return (await own.get(ADMIN)).json()


async def subj(own, name):
    return next(s for s in (await page(own))['subjects'] if s['name'] == name)


async def opened(own, P=False, C=False, M=False, limit=None, rev=None):
    if rev is None:
        rev = (await page(own))['revision']
    return await own.put(ADMIN + '/settings', json={'open': {'Physics': P, 'Chemistry': C, 'Mathematics': M}, 'daily_limit': limit, 'expected_revision': rev})


def mk(c, key=None, **body):
    return c.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': key or str(uuid.uuid4()), **body})


def rnd(c, p, ch, m, key=None):
    return mk(c, key, mode='random', counts={'Physics': p, 'Chemistry': ch, 'Mathematics': m})


def pick(c, subject, ids, key=None):
    return mk(c, key, mode='pick', subject=subject, question_ids=ids)


async def paper(r):
    assert r.status_code == 200, (r.status_code, r.text[:300])
    return await T.tejas_choice_papers.find_one({'id': r.json()['set_id']})


def hcs(p):
    return [i['hc_id'] for i in p['items']]


async def listing(c, subject):
    return await c.get(f'/api/high-chance/subjects/{subject}/questions', params={'page': 1})


def minutes(p, c, m):
    return min(180, math.ceil(round(p * 2.4 + c * 1.6 + m * 3.2, 4)))


def title_day():
    d = datetime.now(IST)
    return f'{d.day} {d:%b}'


async def template(own):
    r = await own.get('/api/studio/imports/template?variant=combined')
    assert r.status_code == 200 and r.content[:2] == b'PK', r.status_code
    return r.content


async def excel(own, subject, n, integers, tag):
    wb = load_workbook(io.BytesIO(await template(own)))
    ws = wb['Questions']
    head = [c.value for c in ws[1]]
    ws.delete_rows(2, ws.max_row)
    for i in range(1, n + 1):
        integer = i > n - integers
        row = dict.fromkeys(head)
        row.update(question_id=f'TEST-hc-{tag}-{i}', question_no=i, subject=subject, question_text=f'TEST HC {subject} {tag} q{i}: what is {i} plus one?',
                   correct_option='5' if integer else 'A', type='integer' if integer else 'mcq', topic=f'TEST {subject} import topic {1 + (i - 1) // 4}',
                   difficulty='Medium', exam='JEE Main', duration_minutes=180, solution_text=SECRET)
        if not integer:
            row.update(option_a='One', option_b='Two', option_c='Three', option_d='Four')
        ws.append([row.get(h) for h in head])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def pdfs(subject, tag, n):
    q, s = fitz.open(), fitz.open()
    pq, y = q.new_page(), 60
    for line in ['JEE Main Paper', 'Duration: 180 minutes', subject]:
        pq.insert_text((50, y), line, fontsize=11)
        y += 20
    for i in range(1, n + 1):
        for line in [f'Q{i}. {tag} question number {i} about the mole?', '(A) One', '(B) Two', '(C) Three', '(D) Four']:
            pq.insert_text((50, y), line, fontsize=11)
            y += 18
        y += 14
    ps, y = s.new_page(), 60
    ps.insert_text((50, y), subject, fontsize=11)
    y += 20
    for i in range(1, n + 1):
        for line in [f'Q{i}. Answer: A', f'{tag} solution {i}: one mole.']:
            ps.insert_text((50, y), line, fontsize=11)
            y += 18
        y += 14
    return q.tobytes(), s.tobytes()


async def upload(own, subject, files, fmt):
    return await own.post('/api/studio/imports', data={'request_id': str(uuid.uuid4()), 'format': fmt, 'high_chance': subject}, files=files)


async def ready(own, iid):
    v = {}
    for _ in range(160):
        v = (await own.get(f'/api/studio/imports/{iid}')).json()
        if v.get('status') not in ('queued', 'organising'):
            return v
        await asyncio.sleep(0.5)
    return v


def sheet(rows, head=('number', 'id', 'chapter', 'tag', 'score')):
    wb = Workbook()
    ws = wb.active
    ws.append(list(head))
    for r in rows:
        ws.append(list(r))
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


async def tags(own, subject, raw, name='TEST_tags.xlsx', rev=None, dry=False):
    if rev is None:
        rev = (await page(own))['revision']
    return await own.post(f'{ADMIN}/{subject}/tags', params={'revision': rev, **({'dry': 'true'} if dry else {})}, files={'file': (name, raw, 'application/octet-stream')})


async def items_state(subject):
    return [(d['id'], d.get('chapter'), d.get('tag'), d.get('score'), d.get('level'), d.get('position'), d.get('removed'))
            async for d in T.tejas_hc_items.find({'subject': subject}).sort('id', 1)]


# ------------------------------------------------------------------ pockets

async def closed_start(own, riya):
    anon = client()
    r = await riya.get('/api/high-chance/bank', params={'exam': 'jee-main'})
    check('door 1 as it starts: every subject closed, count 0, 75 top, the minutes', r.status_code == 200 and r.json() == {
        'subjects': {s: {'open': False, 'count': 0} for s in S3}, 'max_questions': 75, 'minutes_per_question': MIN}, r.text[:300])
    check('door 1: no session 401; another exam 404', (await anon.get('/api/high-chance/bank', params={'exam': 'jee-main'})).status_code == 401
          and (await riya.get('/api/high-chance/bank', params={'exam': 'bitsat'})).status_code == 404)
    r = await listing(riya, 'Physics')
    check('door 2 as it starts: 404 with its sentence; a made-up subject 404', r.status_code == 404 and err(r) == HC.NO_LIST
          and (await listing(riya, 'Biology')).status_code == 404, (r.status_code, err(r)))
    r = await rnd(riya, 5, 0, 0)
    check('door 3 as it starts: 422 "Physics ke high chance sawaal abhi nahi khule hain."', r.status_code == 422 and err(r) == HC.SHUT.format(s='Physics'), (r.status_code, err(r)))
    v = await page(own)
    check('owner page as it starts: revision 0, all closed and empty, no daily limit (owner, 30 Nov), level switch Off, no mock',
          v['revision'] == 0 and 'daily_limit' not in v and 'choice_daily_limit' not in v and v['levels_on'] is False and v['max_questions'] == 75
          and [(s['name'], s['open'], s['count'], s['items'], s['uploads']) for s in v['subjects']] == [(s, False, 0, [], []) for s in S3]
          and v['stats'] == {'today': 0, 'total': 0, 'makers': 0}, {k: v.get(k) for k in ('revision', 'daily_limit', 'stats')})
    check('owner page: a student 403, no session 401', (await riya.get(ADMIN)).status_code == 403 and (await anon.get(ADMIN)).status_code == 401)
    r = await opened(own, P=True)
    check('open switch: an empty list cannot be opened (409, its sentence)', r.status_code == 409 and 'khaali' in (err(r) or ''), (r.status_code, err(r)))
    bad = [(await own.put(ADMIN + '/settings', json=b)).status_code for b in (
        {'open': {'Physics': False, 'Chemistry': False, 'Mathematics': False}, 'daily_limit': -1001, 'expected_revision': 0},
        {'open': {'Physics': False, 'Chemistry': False, 'Mathematics': False}, 'daily_limit': 1001, 'expected_revision': 0},
        {'open': {'Physics': 'true', 'Chemistry': False, 'Mathematics': False}, 'daily_limit': None, 'expected_revision': 0},
        {'open': {'Physics': 1, 'Chemistry': False, 'Mathematics': False}, 'daily_limit': None, 'expected_revision': 0},
        {'open': {'Physics': False, 'Chemistry': False}, 'daily_limit': None, 'expected_revision': 0})]
    check('settings: an unused limit far outside any number (an old client\'s 0..50 is accepted and ignored), "true" or 1 for open, a subject missing: all 422', bad == [422] * 5, bad)
    check('settings: a student 403', (await riya.put(ADMIN + '/settings', json={'open': {s: False for s in S3}, 'daily_limit': None, 'expected_revision': 0})).status_code == 403)
    lv = (await own.get(LEVELS)).json()
    row = next((h for h in lv['homes'] if h['key'] == 'high_chance'), None)
    check('Level aur Tags: its own High chance row with a switch, Off as it starts, 0 questions', row and row['switch'] is True and row['on'] is False and row['questions'] == 0, row)


async def uploads(own, rev):
    r = await own.post('/api/studio/imports', data={'request_id': str(uuid.uuid4()), 'format': 'xlsx', 'high_chance': 'Biology'},
                       files={'questions': ('TEST_hc_bad.xlsx', await excel(own, 'Physics', 2, 0, 'bad'), 'application/octet-stream')})
    check('upload: high_chance must be Physics, Chemistry or Mathematics (422)', r.status_code == 422, (r.status_code, r.text[:200]))
    r = await upload(rev, 'Physics', {'questions': ('TEST_hc_rev.xlsx', await excel(own, 'Physics', 2, 0, 'rev'), 'application/octet-stream')}, 'xlsx')
    check('upload: a reviewer is refused (403)', r.status_code == 403, r.status_code)
    ids = {}
    r = await upload(own, 'Physics', {'questions': ('TEST_hc_phy.xlsx', await excel(own, 'Physics', 12, 2, 'phy'), 'application/octet-stream')}, 'xlsx')
    check('Physics Excel upload accepted (202)', r.status_code == 202, (r.status_code, r.text[:200]))
    ids['Physics'] = r.json().get('id')
    qb, sb = pdfs('Chemistry', 'TESTCHEM', 6)
    r = await upload(own, 'Chemistry', {'questions': ('TEST_hc_chem_q.pdf', qb, 'application/pdf'), 'solutions': ('TEST_hc_chem_s.pdf', sb, 'application/pdf')}, 'pdf')
    check('Chemistry PDF upload (questions + solutions with answer key) accepted (202)', r.status_code == 202, (r.status_code, r.text[:200]))
    ids['Chemistry'] = r.json().get('id')
    r = await upload(own, 'Mathematics', {'questions': ('TEST_hc_maths.xlsx', await excel(own, 'Mathematics', 60, 10, 'maths'), 'application/octet-stream')}, 'xlsx')
    ids['Mathematics'] = r.json().get('id')
    got = {s: await ready(own, i) for s, i in ids.items()}
    for s, n in (('Physics', 12), ('Chemistry', 6), ('Mathematics', 60)):
        v = got[s]
        check(f'{s} upload read by the real organiser: ready, {n} questions, no issues', v.get('status') == 'ready' and v.get('count') == n and not v.get('issues'),
              (v.get('status'), v.get('count'), v.get('issues'), v.get('message')))
    rec = await T.tejas_imports.find_one({'id': ids['Physics']})
    check('the upload is marked high_chance Physics and made no test', rec.get('high_chance') == 'Physics' and not await T.tejas_sets.find_one({'id': ids['Physics']}))
    lst = [x['id'] for x in (await own.get('/api/studio/imports')).json().get('items', [])]
    check('High chance uploads are not in the Studio imports list', not set(ids.values()) & set(lst), lst)
    start = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    r1 = await own.post(f"/api/studio/imports/{ids['Physics']}/schedule", json={'start_at': start, 'revision': 0})
    r2 = await own.post(f"/api/studio/imports/{ids['Physics']}/live", json={'live': True, 'revision': 0})
    check('a High chance upload cannot be scheduled or put live as a test (409, its sentence)', r1.status_code == r2.status_code == 409 and err(r1) == err(r2) == IM.HIGH_CHANCE,
          (r1.status_code, err(r1), r2.status_code, err(r2)))
    s = await subj(own, 'Physics')
    up = s['uploads'][0] if s['uploads'] else {}
    check('owner page: the upload shows ready, 12 questions, 0 in the list', len(s['uploads']) == 1 and up['status'] == 'ready' and up['count'] == 12 and up['added'] == 0, s['uploads'])
    v = await page(own)
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': ids['Mathematics'], 'expected_revision': v['revision']})
    check('add: another subject\'s upload is refused (404)', r.status_code == 404, (r.status_code, err(r)))
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': ids['Physics'], 'expected_revision': v['revision'] + 5})
    check('add: an old page (stale revision) 409, nothing added', r.status_code == 409 and await T.tejas_hc_items.count_documents({}) == 0, (r.status_code, err(r)))
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': ids['Physics'], 'expected_revision': v['revision']})
    check('add: "12 sawaal Physics ki list mein jude."', r.status_code == 200 and r.json()['message'] == '12 sawaal Physics ki list mein jude.', (r.status_code, r.text[:200]))
    r = await own.post(f'{ADMIN}/Physics/add', json={'import_id': ids['Physics'], 'expected_revision': r.json()['revision']})
    check('add again: nothing twice ("0 sawaal ...")', r.status_code == 200 and r.json()['message'].startswith('0 sawaal') and await T.tejas_hc_items.count_documents({'subject': 'Physics'}) == 12,
          (r.status_code, r.text[:200]))
    for sname in ('Chemistry', 'Mathematics'):
        r = await own.post(f'{ADMIN}/{sname}/add', json={'import_id': ids[sname], 'expected_revision': (await page(own))['revision']})
        check(f'add {sname}: its questions join its list', r.status_code == 200 and await T.tejas_hc_items.count_documents({'subject': sname}) == got[sname].get('count'), (r.status_code, r.text[:200]))
    s = await subj(own, 'Physics')
    check('owner list: Q 1..12 in upload order, key shown to the owner only (A / 5), source "upload · Qn"',
          [x['number'] for x in s['items']] == list(range(1, 13)) and [x['answer'] for x in s['items']] == ['A'] * 10 + ['5'] * 2
          and all(x['source'].endswith(f"Q{n}") for n, x in enumerate(s['items'], 1)) and all(x['text'] for x in s['items']), [(x['number'], x['answer'], x['source']) for x in s['items']][:3])
    check('audit: each add written', await T.tejas_audits.count_documents({'action': 'High chance list: upload added'}) >= 4)
    CTX['imports'] = ids


async def order_and_tags(own):
    s = await subj(own, 'Physics')
    ids = [x['id'] for x in s['items']]
    rev = (await page(own))['revision']
    r = await own.put(f'{ADMIN}/Physics/order', json={'ids': ids[:-1], 'expected_revision': rev})
    r2 = await own.put(f'{ADMIN}/Physics/order', json={'ids': ids[:-1] + [ids[0]], 'expected_revision': rev})
    check('order: a list missing one or with one twice is refused (409)', r.status_code == r2.status_code == 409, (r.status_code, r2.status_code))
    new = [ids[-1]] + ids[:-1]
    r = await own.put(f'{ADMIN}/Physics/order', json={'ids': new, 'expected_revision': rev})
    s = await subj(own, 'Physics')
    check('order: the last question moved to the top (Q 1)', r.status_code == 200 and [x['id'] for x in s['items']] == new, (r.status_code, err(r)))
    CTX['order'] = new
    before = await items_state('Physics')
    bads = [('a number not in the list', sheet([(99, None, 'TEST X', '', 40)])),
            ('a question twice', sheet([(1, None, 'TEST X', '', 40), (1, None, 'TEST X', '', 41)])),
            ('score 101', sheet([(1, None, 'TEST X', '', 101)])),
            ('score in words', sheet([(1, None, 'TEST X', '', 'hard')])),
            ('no chapter', sheet([(1, None, '', '', 40)])),
            ('no chapter column', sheet([(1, 40)], head=('number', 'score')))]
    for name, raw in bads:
        r = await tags(own, 'Physics', raw)
        check(f'tags sheet refused (422), nothing changed: {name}', r.status_code == 422 and await items_state('Physics') == before, (r.status_code, err(r)))
    r = await tags(own, 'Physics', b'number,chapter\n1,x', name='TEST_tags.csv')
    r2 = await tags(own, 'Physics', b'not a workbook', name='TEST_tags.xlsx')
    check('tags sheet: a .csv or a file that is not a workbook is refused (422)', r.status_code == r2.status_code == 422, (r.status_code, r2.status_code))
    good = [(n, None, 'TEST Kinematics' if n <= 4 else 'TEST Optics', f'TEST tag {n}', SCORES[n - 1]) for n in range(1, 9)]
    good.append((None, new[8], 'TEST Optics', 'TEST tag 9', None))
    r = await tags(own, 'Physics', sheet(good), rev=(await page(own))['revision'] + 3)
    check('tags sheet: an old page (stale revision) 409, nothing changed', r.status_code == 409 and await items_state('Physics') == before, (r.status_code, err(r)))
    rev0 = (await page(own))['revision']
    r = await tags(own, 'Physics', sheet(good), dry=True)
    d = r.json()
    check('tags sheet dry run: 9 rows, 9 would change, the levels counted (Easy 2, Medium 2, Hard 2, Extremely hard 2, no score 1); nothing written, no new revision',
          r.status_code == 200 and d.get('dry_run') is True and d['rows'] == 9 and d['changed'] == 9
          and d['levels'] == {'easy': 2, 'medium': 2, 'hard': 2, 'extremely_hard': 2, 'none': 1} and 'Lagao' in d['message']
          and await items_state('Physics') == before and (await page(own))['revision'] == rev0, (r.status_code, d))
    r = await tags(own, 'Physics', sheet([(99, None, 'TEST X', '', 40)]), dry=True)
    check('tags sheet dry run: a bad sheet says what is wrong (422), as the real one would', r.status_code == 422 and 'row 2' in (err(r) or ''), (r.status_code, err(r)))
    r = await tags(own, 'Physics', sheet(good))
    check('tags sheet: "9 sawaal ke chapter, tag aur score lag gaye."', r.status_code == 200 and r.json()['message'] == '9 sawaal ke chapter, tag aur score lag gaye.', (r.status_code, err(r)))
    docs = {d['id']: d async for d in T.tejas_hc_items.find({'subject': 'Physics'})}
    got = [(docs[i]['chapter'], docs[i]['score'], docs[i]['level']) for i in new[:9]]
    want = [('TEST Kinematics' if n <= 4 else 'TEST Optics', SCORES[n - 1], LEVEL[n - 1]) for n in range(1, 9)] + [('TEST Optics', None, None)]
    check('tags sheet: score 20 37 38 50 51 59 60 100 -> Easy Easy Medium Medium Hard Hard Extremely hard Extremely hard; no score = no level (Medium)', got == want, got)
    check('tags sheet: a question left out keeps what it had (its upload\'s chapter, no level)', all(docs[i]['chapter'].startswith('TEST Physics import topic') and docs[i]['level'] is None for i in new[9:]),
          [docs[i]['chapter'] for i in new[9:]])
    r = await tags(own, 'Physics', sheet(good), dry=True)
    check('tags sheet dry run of the same sheet again: 0 would change', r.status_code == 200 and r.json()['changed'] == 0, r.text[:200])
    lv = (await own.get(LEVELS)).json()
    row = next(h for h in lv['homes'] if h['key'] == 'high_chance')
    total = await T.tejas_hc_items.count_documents({'removed': False})
    check(f'Level aur Tags row: {total} questions, 8 with a level from the sheet, the rest "Medium" with the reason "Score nahi diya"',
          row['questions'] == total and row['card'] == 8 and row['medium'] == total - 8 and row['reasons'] == [{'code': 'no_score', 'say': 'Score nahi diya', 'n': total - 8}], row)
    r = await own.get(LEVELS + '/medium', params={'home': 'high_chance'})
    check('Level aur Tags: the owner\'s list of the "Medium" ones', r.status_code == 200 and r.json()['total'] == total - 8
          and all(x['code'] == 'no_score' and x['where'].startswith('High chance · ') for x in r.json()['items']), r.text[:300])


async def doors(own, riya):
    anon = client()
    r = await opened(own, P=True)
    b = (await riya.get('/api/high-chance/bank', params={'exam': 'jee-main'})).json()
    check('Physics opened: door 1 says Physics open 12; Chemistry and Maths closed with their counts', r.status_code == 200 and r.json()['message'] == HC.SAVED
          and b['subjects'] == {'Physics': {'open': True, 'count': 12}, 'Chemistry': {'open': False, 'count': 6}, 'Mathematics': {'open': False, 'count': 60}}, b)
    r = await listing(riya, 'Physics')
    d, raw = r.json(), r.text
    items = d.get('items') or []
    check('door 2: 12 questions on 1 page, Q 1..12 in the owner\'s order', r.status_code == 200 and d['pages'] == 1 and d['total'] == 12 and [x['number'] for x in items] == list(range(1, 13))
          and [x['id'] for x in items] == CTX['order'], (r.status_code, d.get('pages'), [x.get('id') for x in items][:3]))
    check('door 2: never options, answer or solution', all(k not in raw for k in ('"options"', '"answer"', SECRET, '"solution"', 'One', 'Two')) and
          all(set(x) == {'id', 'number', 'type', 'chapter', 'text', 'stem'} for x in items), raw[:300])
    check('door 2: chapter from the tags sheet, else the upload\'s; type mcq / integer; words shown', items[0]['chapter'] == 'TEST Kinematics' and items[8]['chapter'] == 'TEST Optics'
          and items[11]['chapter'].startswith('TEST Physics import topic') and items[0]['type'] == 'integer' and items[1]['type'] == 'mcq' and all(x['text'] for x in items),
          [(x['chapter'], x['type']) for x in items][:3])
    check('door 2: ids hc-phy-…, the same on a second read', all(HC.ITEM.fullmatch(x['id']) and x['id'].startswith('hc-phy-') for x in items)
          and [x['id'] for x in (await listing(riya, 'Physics')).json()['items']] == [x['id'] for x in items])
    check('door 2: page 2 404; no session 401', (await riya.get('/api/high-chance/subjects/Physics/questions', params={'page': 2})).status_code == 404
          and (await listing(anon, 'Physics')).status_code == 401)
    r, o = await listing(riya, 'Chemistry'), await listing(own, 'Chemistry')
    check('door 2: a closed subject 404 for a student; the owner still sees its list', r.status_code == 404 and o.status_code == 200 and o.json()['total'] == 6, (r.status_code, o.status_code))
    CTX['list'] = items


async def papers(own, riya, arjun):
    items = CTX['list']
    uid, day = await me(riya), datetime.now(IST).date().isoformat()
    sets_before = await T.tejas_sets.count_documents({})
    key = str(uuid.uuid4())
    one, two = await rnd(riya, 5, 0, 0, key), await rnd(riya, 5, 0, 0, key)
    p = await paper(one)
    check('random Physics 5: the same request_key twice = the same paper, one slot', two.status_code == 200 and two.json()['set_id'] == p['id']
          and (await T.tejas_choice_days.find_one({'_id': f'{uid}:{day}:hc'}))['count'] == 1)
    check('the mock: test_kind high_chance, 5 Q, +4/-1/0, 12 minutes, 20 marks, title "High chance · Physics · 5 Q · <day>"',
          p['test_kind'] == 'high_chance' and p['count'] == 5 and p['counts'] == {'Physics': 5, 'Chemistry': 0, 'Mathematics': 0} and p['maximum'] == 20
          and {k: p['rules'][k] for k in ('correct', 'wrong', 'skipped', 'minutes')} == {'correct': 4, 'wrong': -1, 'skipped': 0, 'minutes': 12}
          and p['title'] == f'High chance · Physics · 5 Q · {title_day()}' and p['exam'] == 'JEE Main', {k: p.get(k) for k in ('title', 'rules', 'counts')})
    qs = p['questions']
    check('the mock holds copies: own UUID ids, numbered 1..5, its chapter as topic, no per-question scoring or AI solution, the list id kept',
          [q['number'] for q in qs] == [1, 2, 3, 4, 5] and all(q['id'] == HC.token_of(q['source_hc_id']) and q['source_hc_id'] in CTX['order'] and 'scoring' not in q
                                                              and 'ai_solution' not in q and q['subject'] == 'Physics' and q['topic'] for q in qs), qs[0].keys())
    check('the mock: single-correct first, then numerical; not in the tests catalogue', [q['type'] for q in qs] == sorted((q['type'] for q in qs), key=lambda t: t != 'mcq')
          and await T.tejas_sets.count_documents({}) == sets_before)
    cases = [('counts missing a subject', {'mode': 'random', 'counts': {'Physics': 3, 'Chemistry': 0}}, 422, HC.NONE_ASKED),
             ('all 0', {'mode': 'random', 'counts': dict.fromkeys(S3, 0)}, 422, HC.NONE_ASKED),
             ('a count in words', {'mode': 'random', 'counts': {'Physics': '3', 'Chemistry': 0, 'Mathematics': 0}}, 422, HC.NONE_ASKED),
             ('true as a count', {'mode': 'random', 'counts': {'Physics': True, 'Chemistry': 0, 'Mathematics': 0}}, 422, HC.NONE_ASKED),
             ('a negative count', {'mode': 'random', 'counts': {'Physics': 5, 'Chemistry': -1, 'Mathematics': 0}}, 422, HC.NONE_ASKED),
             ('3.5', {'mode': 'random', 'counts': {'Physics': 3.5, 'Chemistry': 0, 'Mathematics': 0}}, 422, HC.NONE_ASKED),
             ('sum 76', {'mode': 'random', 'counts': {'Physics': 12, 'Chemistry': 6, 'Mathematics': 58}}, 422, HC.TOO_MANY),
             ('a closed subject', {'mode': 'random', 'counts': {'Physics': 2, 'Chemistry': 1, 'Mathematics': 0}}, 422, HC.SHUT.format(s='Chemistry')),
             ('more than the list has', {'mode': 'random', 'counts': {'Physics': 13, 'Chemistry': 0, 'Mathematics': 0}}, 422, HC.FEW.format(s='Physics')),
             ('pick: no id', {'mode': 'pick', 'subject': 'Physics', 'question_ids': []}, 422, HC.GONE),
             ('pick: an id twice', {'mode': 'pick', 'subject': 'Physics', 'question_ids': [items[0]['id']] * 2}, 422, HC.GONE),
             ('pick: an id not in the list', {'mode': 'pick', 'subject': 'Physics', 'question_ids': ['hc-phy-000000000000']}, 422, HC.GONE),
             ('pick: 76 ids', {'mode': 'pick', 'subject': 'Physics', 'question_ids': [items[0]['id']] * 76}, 422, None),
             ('pick: a closed subject', {'mode': 'pick', 'subject': 'Chemistry', 'question_ids': ['hc-chem-000000000000']}, 422, HC.SHUT.format(s='Chemistry')),
             ('pick: another subject', {'mode': 'pick', 'subject': 'Biology', 'question_ids': [items[0]['id']]}, 422, HC.GONE),
             ('a mode it does not know', {'mode': 'shuffle', 'counts': {'Physics': 3, 'Chemistry': 0, 'Mathematics': 0}}, 422, HC.NONE_ASKED)]
    for name, body, code, say in cases:
        r = await mk(riya, **body)
        check(f'door 3 refused: {name} ({code}{", its sentence" if say else ""})', r.status_code == code and (say is None or err(r) == say), (r.status_code, err(r)))
    r1 = await riya.post('/api/high-chance/papers', json={'exam': 'bitsat', 'request_key': str(uuid.uuid4()), 'mode': 'random', 'counts': {'Physics': 3, 'Chemistry': 0, 'Mathematics': 0}})
    r2 = await riya.post('/api/high-chance/papers', json={'exam': 'jee-main', 'request_key': 'short', 'mode': 'random', 'counts': {'Physics': 3, 'Chemistry': 0, 'Mathematics': 0}})
    r3 = await rnd(client(), 3, 0, 0)
    check('door 3: another exam 422, a bad request_key 422, no session 401', (r1.status_code, r2.status_code, r3.status_code) == (422, 422, 401), (r1.status_code, r2.status_code, r3.status_code))
    check('refused asks used no slot', (await T.tejas_choice_days.find_one({'_id': f'{uid}:{day}:hc'}))['count'] == 1)
    mcq = [x['id'] for x in items if x['type'] == 'mcq']
    want = [items[0]['id'], mcq[2], mcq[0]]
    q = await paper(await pick(riya, 'Physics', want))
    check('pick 3 (one numerical, two MCQ): exactly those, MCQ first in list order, ceil(7.2) = 8 minutes, mode pick',
          set(hcs(q)) == set(want) and hcs(q) == [mcq[0], mcq[2], items[0]['id']] and q['rules']['minutes'] == 8 and q['mode'] == 'pick' and q['count'] == 3, (hcs(q), q['rules']))
    r = await riya.get(f"/api/my/sets/{q['id']}")
    ms = r.json()
    check('GET /api/my/sets: test_kind high_chance, "JEE Main · High chance mock", +4/-1/0', r.status_code == 200 and ms['test_kind'] == 'high_chance'
          and ms['source'] == 'JEE Main · High chance mock' and ms['count'] == 3 and ms['maximum'] == 12, ms)
    check('another student: my/sets 404, start 404', (await arjun.get(f"/api/my/sets/{q['id']}")).status_code == 404
          and (await arjun.post(f"/api/sets/{q['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})).status_code == 404)
    check('the catalogue never lists a High chance mock', q['id'] not in json.dumps((await riya.get('/api/my/sets')).json()))
    CTX['riya_pick'] = q['id']
    # no daily limit (owner, 30 Nov): its own day count still counts each request_key once
    dev = await student('9811127750')
    dev_id, keys = await me(dev), []
    for _ in range(5):
        keys.append(str(uuid.uuid4()))
        r = await rnd(dev, 1, 0, 0, keys[-1])
        assert r.status_code == 200, r.text[:300]
    r = await rnd(dev, 1, 0, 0)
    check('no daily limit: the 6th High chance mock of the day is made', r.status_code == 200, (r.status_code, err(r)))
    old = await rnd(dev, 1, 0, 0, keys[0])
    check('an old key still gives its own mock (no new one)', old.status_code == 200 and await T.tejas_choice_papers.count_documents({'user_id': dev_id}) == 6, old.text[:200])
    days = [d['_id'] async for d in T.tejas_choice_days.find({'user_id': dev_id})]
    check('High chance keeps its own day count (Student Choice\'s untouched)', days == [f'{dev_id}:{day}:hc'], days)


async def minute_rule(own, riya):
    r = await opened(own, P=True, C=True, M=True, limit=50)
    b = (await riya.get('/api/high-chance/bank', params={'exam': 'jee-main'})).json()
    check('all three open: door 1 says so; no daily limit on the owner page', r.status_code == 200 and all(b['subjects'][s]['open'] for s in S3) and 'daily_limit' not in await page(own), b)
    for counts in ((1, 1, 1), (4, 3, 3), (10, 0, 0), (0, 6, 0), (0, 0, 56), (0, 0, 57), (12, 6, 57), (1, 0, 0)):
        p = await paper(await rnd(riya, *counts))
        order = [q['subject'] for q in p['questions']]
        ok = p['count'] == sum(counts) and p['rules']['minutes'] == minutes(*counts) and order == sorted(order, key=S3.index)
        check(f'minutes P/C/M {"/".join(map(str, counts))}: {minutes(*counts)} ({"cut at 180, " if minutes(*counts) == 180 else ""}the count never lowered), P then C then M',
              ok and p['counts'] == dict(zip(S3, counts)), (p['count'], p['rules']['minutes']))
        if counts == (1, 1, 1):
            check('title with three subjects: "High chance · 3 Q · <day>"', p['title'] == f'High chance · 3 Q · {title_day()}', p['title'])
    r = await rnd(riya, 0, 7, 0)
    check('Chemistry 7 of 6: "Chemistry ke high chance sawaal itne nahi hain. Ginti kam karo."', r.status_code == 422 and err(r) == HC.FEW.format(s='Chemistry'), (r.status_code, err(r)))


async def fresh_first(own):
    tara, neel = await student('9811127751'), await student('9811127752')
    await paper(await rnd(neel, 6, 0, 0))
    check('a mock made and never started counts nothing as seen', await HC.seen_by(await me(neel)) == {})
    p1 = await paper(await rnd(tara, 6, 0, 0))
    await sit(tara, p1['id'])
    p2 = await paper(await rnd(tara, 6, 0, 0))
    check('new first: the second Physics 6 has none of the first 6', not set(hcs(p1)) & set(hcs(p2)) and len(set(hcs(p2))) == 6, set(hcs(p1)) & set(hcs(p2)))
    await sit(tara, p2['id'])
    p3 = await paper(await rnd(tara, 6, 0, 0))
    check('all 12 had: never refused; the 6 had longest ago come first (the first mock\'s)', set(hcs(p3)) == set(hcs(p1)), (sorted(hcs(p3)), sorted(hcs(p1))))
    p4 = await paper(await rnd(tara, 12, 0, 0))
    check('Physics 12 when all are had: all 12 once', sorted(hcs(p4)) == sorted(CTX['order']))
    seen = await HC.seen_by(await me(tara))
    check('seen: the started mocks\' 12 questions', set(seen) == set(CTX['order']), len(seen))


async def sitting(own, riya):
    sid, rid = CTX['riya_pick'], await me(riya)
    q = await paper(await pick(riya, 'Physics', [x['id'] for x in CTX['list'] if x['type'] == 'mcq'][3:6] + [x['id'] for x in CTX['list'] if x['type'] == 'integer']))
    check('preflight: 200', (await riya.post(f"/api/sets/{q['id']}/preflight", json={'test_response': 'ok'})).status_code == 200)
    r = await riya.post(f"/api/sets/{q['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    st = r.json()
    check('start: test_kind high_chance, 5 questions, no key or solution sent', r.status_code == 200 and st['test_kind'] == 'high_chance' and st['count'] == 5
          and SECRET not in r.text and '"answer"' not in r.text, r.text[:300])
    types = [x['type'] for x in st['questions']]
    plan = {0: 'A', 1: 'A', 2: 'B', 3: '5'}
    for i, v in plan.items():
        rr = await save(riya, st['id'], st['questions'][i]['id'], v)
        assert rr.status_code == 200, rr.text[:300]
    r = await riya.post(f"/api/attempts/{st['id']}/submit")
    res = (await results(riya, st['id'])).json()
    s = res.get('summary') or {}
    check('marks at once: 3 right, 1 wrong, 1 left = 11 / 20; test_kind high_chance on the result', r.status_code in (200, 202) and types == ['mcq'] * 3 + ['integer'] * 2
          and res.get('test_kind') == 'high_chance' and s.get('score') == 11 and s.get('maximum') == 20, (types, res.get('test_kind'), s))
    aid = st['id']
    r = await riya.get(f'/api/attempts/{aid}/cohort')
    check('no rank: "Is test par Rank nahi banta."', r.status_code == 200 and r.json().get('reason') == 'Is test par Rank nahi banta.', r.text[:200])
    r = await riya.get(f'/api/attempts/{aid}/leaderboard')
    check('no leaderboard: no rows', r.status_code == 200 and r.json()['rows'] == [] and r.json()['n'] == 0, r.text[:200])
    check('no class or cohort entry for a High chance mock', await T.tejas_class_entries.count_documents({'user_id': rid}) == 0 and await T.tejas_cohort_entries.count_documents({'user_id': rid}) == 0)
    d = (await riya.get('/api/my/tests', params={'tab': 'completed', 'kind': 'high_chance'})).json()
    row = next((x for x in d['items'] if x['id'] == aid), {})
    check('My Tests kind=high_chance: its row, test_kind high_chance, never comparable', row.get('test_kind') == 'high_chance' and row.get('compare_eligible') is False
          and all(x['test_kind'] == 'high_chance' for x in d['items']), row)
    full = await T.tejas_attempts.find_one({'id': aid}, {'_id': 0, 'questions': 0})
    check('Dream College meter: never a full mock, even at 75 Q / 300', not dreams.is_full('jee', {**full, 'count': 75, 'summary': {'maximum': 300}})
          and all(m.get('id') != aid for m in await dreams.website_mocks(rid)))
    r, an = await analysis(riya, aid, ready=False)
    check('analysis opens; level switch Off: no question carries a card level', r.status_code == 200 and an and an['questions'] and all('band' not in x for x in an['questions']),
          (r.status_code, an and an['questions'][:1]))
    await flip(own, 'high_chance', True)
    check('owner page says the level switch is On', (await page(own))['levels_on'] is True)
    _, an = await analysis(riya, aid, ready=False)
    lv = {d['id']: d.get('level') async for d in T.tejas_hc_items.find({}, {'id': 1, 'level': 1})}
    want = {HC.token_of(h): lv[h] or 'medium' for h in hcs(q)}
    got = {x['id']: x.get('band') for x in an['questions']}
    check('level switch On: each question shows its tags-sheet level; no score = Medium', got == want, (got, want))
    await flip(own, 'high_chance', False)
    _, an = await analysis(riya, aid, ready=False)
    check('level switch Off again: as before', all('band' not in x for x in an['questions']))
    d = await synced(riya)
    m = (await riya.get('/api/my/misfire', params={'status': 'open'})).json()
    mine = [x for x in m['items'] if x['attempt_id'] == aid]
    check('Misfire: the wrong and the left question of the mock come in, under their chapters', len(mine) == 2 and {x['outcome'] for x in mine} == {'incorrect', 'skipped'}
          and all(x['chapter'] for x in mine), [(x.get('outcome'), x.get('chapter')) for x in mine])
    r = await riya.post(f"/api/attempts/{aid}/questions/{st['questions'][2]['id']}/report-wrong", json={'category': 'key', 'context': 'results', 'note': 'TEST'})
    check('report a wrong question: accepted', r.status_code == 200, (r.status_code, r.text[:200]))
    check('AI solutions door answers for a High chance mock', (await riya.get(f'/api/attempts/{aid}/ai-solutions')).status_code == 200)
    CTX['riya_pick_started'] = sid


async def take_off(own, riya):
    x = CTX['list'][4]['id']
    held = await paper(await pick(riya, 'Physics', [x]))
    rev = (await page(own))['revision']
    r = await own.post(f'{ADMIN}/items/{x}/remove', json={'removed': True, 'expected_revision': rev + 2})
    check('take off: an old page 409', r.status_code == 409)
    r = await own.post(f'{ADMIN}/items/{x}/remove', json={'removed': True, 'expected_revision': rev})
    b = (await riya.get('/api/high-chance/bank', params={'exam': 'jee-main'})).json()
    lst = (await listing(riya, 'Physics')).json()['items']
    row = next(i for i in (await subj(own, 'Physics'))['items'] if i['id'] == x)
    check('taken off: door 1 count 11, door 2 without it, the owner still sees it (no number, "Wapas lao")', r.status_code == 200 and b['subjects']['Physics']['count'] == 11
          and x not in [i['id'] for i in lst] and len(lst) == 11 and row['removed'] is True and row['number'] is None, (b['subjects']['Physics'], len(lst)))
    r1, r2 = await pick(riya, 'Physics', [x]), await rnd(riya, 12, 0, 0)
    check('taken off: a pick with it is refused (GONE); Physics 12 is now too many', r1.status_code == 422 and err(r1) == HC.GONE and r2.status_code == 422 and err(r2) == HC.FEW.format(s='Physics'),
          (err(r1), err(r2)))
    r = await riya.post(f"/api/sets/{held['id']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('a mock made before it was taken off keeps it and starts', r.status_code == 200 and r.json()['count'] == 1 and r.json()['questions'][0]['id'] == HC.token_of(x), r.text[:200])
    rev = (await page(own))['revision']
    r = await own.post(f'{ADMIN}/items/{x}/remove', json={'removed': True, 'expected_revision': rev})
    check('take off again: nothing changes, no new revision', r.status_code == 200 and (await page(own))['revision'] == rev)
    r = await own.post(f'{ADMIN}/items/{x}/remove', json={'removed': False, 'expected_revision': rev})
    lst = (await listing(riya, 'Physics')).json()['items']
    check('put back: at the end of the list (Q 12), count 12 again', r.status_code == 200 and lst[-1]['id'] == x and len(lst) == 12, [i['id'] for i in lst][-2:])
    check('take off: an id that is not a list question 404', (await own.post(f'{ADMIN}/items/hc-phy-zz/remove', json={'removed': True, 'expected_revision': rev + 1})).status_code == 404)
    check('take off: a student 403', (await riya.post(f'{ADMIN}/items/{x}/remove', json={'removed': True, 'expected_revision': rev + 1})).status_code == 403)
    check('audit: taken off and put back written', await T.tejas_audits.count_documents({'action': {'$in': ['High chance list: taken off', 'High chance list: put back']}}) == 2)


async def pictures(own, riya):
    lst = (await listing(riya, 'Chemistry')).json()['items']
    stems = [(x, s) for x in lst for s in x['stem']]
    injected = False
    if not stems:   # the PDF gave words only: one question gets a picture piece (a TEST file) so the picture door is checked
        doc = fitz.open()
        pg = doc.new_page(width=400, height=400)
        pg.insert_text((40, 60), 'Q1. TEST picture: value of the mole?', fontsize=11)
        raw = doc.tobytes()
        doc.close()
        ref = tejas_storage.put_object('TEST/hc277/source.pdf', raw)
        await T.tejas_files.insert_one({'id': 'TEST_file277', 'path': ref, 'sha256': hashlib.sha256(raw).hexdigest(), 'filename': 'TEST.pdf', 'size': len(raw)})
        hc = lst[0]['id']
        await T.tejas_hc_items.update_one({'id': hc}, {'$set': {'question.type': 'integer', 'question.render_mode': 'source', 'question.c_refs': [],
                                                                'question.q_refs': [{'file_id': 'TEST_file277', 'page': 1, 'rect': [30, 40, 380, 80]}]}})
        HC.forget()
        lst = (await listing(riya, 'Chemistry')).json()['items']
        stems, injected = [(x, s) for x in lst for s in x['stem']], True
    check(f'door 2 Chemistry lists {len(lst)} questions with {len(stems)} picture link(s){" (one TEST picture added)" if injected else " from the PDF"}', len(lst) == 6 and stems, len(stems))
    x, s = stems[0]
    bare = httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=BASE, timeout=60)
    pr = await bare.get(s['url'].replace(BASE, ''))
    check('picture: https, opens with no cookie, an image, public cache, any origin', s['url'].startswith('https://') and pr.status_code == 200
          and pr.headers['content-type'] in ('image/webp', 'image/png') and 'public' in pr.headers.get('cache-control', '') and pr.headers.get('access-control-allow-origin') == '*'
          and len(pr.content) > 100, (pr.status_code, dict(pr.headers)))
    check('picture: a changed link 404; a made-up name 404', (await bare.get(s['url'].replace(BASE, '')[:-3] + 'AAA')).status_code == 404
          and (await bare.get(f"/api/media/high-chance/{x['id']}/nope")).status_code == 404)
    rev = (await page(own))['revision']
    await own.post(f"{ADMIN}/items/{x['id']}/remove", json={'removed': True, 'expected_revision': rev})
    check('picture of a question taken off: 404', (await bare.get(s['url'].replace(BASE, ''))).status_code == 404)
    await own.post(f"{ADMIN}/items/{x['id']}/remove", json={'removed': False, 'expected_revision': rev + 1})


async def owner_numbers(own, riya):
    v = await page(own)
    total = await T.tejas_choice_papers.count_documents({'test_kind': 'high_chance'})
    makers = len(await T.tejas_choice_papers.distinct('user_id', {'test_kind': 'high_chance'}))
    check(f'owner page numbers: {total} mocks today, {total} in all, {makers} students', v['stats'] == {'today': total, 'total': total, 'makers': makers}, v['stats'])
    c = (await own.get('/api/admin/choice/jee-main')).json()['stats']
    check('Student Choice\'s numbers leave High chance mocks out', c['total'] == 0 and c['creators'] == 0, c)
    check('Student Choice untouched: its door A still closed (404)', (await riya.get('/api/choice/bank', params={'exam': 'jee-main'})).status_code == 404)
    check('audit: settings saves written', await T.tejas_audits.count_documents({'action': 'High chance settings saved'}) >= 2)


async def race(own):
    await opened(own, P=True, C=True, M=True, limit=3)
    s = await student('9811127753')
    keys = [str(uuid.uuid4()) for _ in range(4)]
    rs = await asyncio.gather(*[rnd(s, 2, 0, 0, keys[i % 4]) for i in range(6)])
    made = {x.json().get('set_id') for x in rs if x.status_code == 200}
    sid = await me(s)
    doc = await T.tejas_choice_days.find_one({'_id': f"{sid}:{datetime.now(IST).date().isoformat()}:hc"})
    check('no daily limit: 6 racing asks with 4 keys: exactly 4 mocks, one per key, counted 4', len(made) == 4 and all(x.status_code == 200 for x in rs)
          and doc['count'] == 4 and await T.tejas_choice_papers.count_documents({'user_id': sid}) == 4, [x.status_code for x in rs])


async def closing(own, riya):
    r = await opened(own, limit=50)
    b = (await riya.get('/api/high-chance/bank', params={'exam': 'jee-main'})).json()
    check('all closed again: door 1 closed, door 2 404, door 3 refused', r.status_code == 200 and not any(b['subjects'][s]['open'] for s in S3)
          and (await listing(riya, 'Physics')).status_code == 404 and (await rnd(riya, 3, 0, 0)).status_code == 422)
    r = await riya.post(f"/api/sets/{CTX['riya_pick']}/start", json={'start_key': 'TEST' + uuid.uuid4().hex})
    check('a mock made earlier still opens when the subject is closed', r.status_code == 200 and r.json()['test_kind'] == 'high_chance', r.text[:200])


async def main():
    assert not H.leftover_real_handles()
    A.call_model = no_ai
    choice.reset()
    HC.forget()
    await structure.seed()
    own, rev, riya, arjun = await staff('owner'), await staff('reviewer'), await student('9811127701'), await student('9811127702')
    await closed_start(own, riya)
    await uploads(own, rev)
    await order_and_tags(own)
    await doors(own, riya)
    await papers(own, riya, arjun)
    await minute_rule(own, riya)
    await fresh_first(own)
    await sitting(own, riya)
    await take_off(own, riya)
    await pictures(own, riya)
    await owner_numbers(own, riya)
    await race(own)
    await closing(own, riya)
    check('no real DB handle touched', not H.leftover_real_handles())


def keep_db():
    with open('/root/p2/kept_test_dbs.txt', 'a') as kept:
        kept.write(f'{H.TEST_DB} high_chance_iso277 {int(time.time())}\n')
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
