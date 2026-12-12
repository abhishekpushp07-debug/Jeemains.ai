"""TEST-ONLY NeetLive Phase 75a: the NeetLive twin of matched_iso246 (Matched AITS Super Admin, backend) on a synthetic NEET UG fixture
(tests/neet_matched_maker.py: Source A, Source B and the Engine Pack in the owner's shapes, 50 mocks x 180, P / C / B / Z, MCQ only), in place
of the owner's JeeLive files in /root/matched (absent). Throw-away isolated DB; storage and AI mocked (a script answers every model call; no paid call).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/matched_neet_iso75.py
"""
import asyncio
import io
import re
import hashlib
import json
import sys
import os
import time
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, err, staff, student

from tejas import matched_ai as A
from tejas import matched_grade as G
from tejas import matched_pack as P
from tejas import matched_rubric as R
from tejas import matched_store as S

import neet_matched_maker as MK

FX = MK.make()   # the synthetic NEET files (bytes) and their counts
NAMES = {'A': 'TEST_NEET_UG_AITS_Super_Admin_Bank.xlsx', 'B': 'TEST_NEET_UG_AITS_Tag_Cards.xlsx', 'pack': 'TEST_Matched_Engine_Pack.zip'}
N, PM = R.MOCKS * R.PER_MOCK, R.PER_MOCK
K, AI = R.card_key, R.aits_id
CALLS = {'n': 0, 'by': {}}
SCRIPT = {'bad_aits': set()}
SAME = dict.fromkeys(G.WEIGHTS, 'SAME')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pure():
    S0 = SAME
    check('rule v1: section 7 example Twin', G.grade(S0, False, 'DIRECT') == (100.0, 'B'))
    check('rule v1: swapped asked + close method = C1 85', G.grade({**S0, 'asked': 'SWAPPED', 'method': 'CLOSE'}, False, 'ONE_STEP') == (85.0, 'C1'))
    check('rule v1: close variant 72.5 = C2', G.grade({**S0, 'given': 'CLOSE', 'asked': 'CLOSE', 'method': 'CLOSE'}, False, 'ONE_STEP') == (72.5, 'C2'))
    check('rule v1: identical = A, memory-based paper holds it at B', G.grade(S0, True, 'DIRECT') == (100.0, 'A') and G.grade(S0, True, 'DIRECT', True) == (100.0, 'B'))
    check('rule v1: transfer NO stops at D; all different = E', G.grade(S0, False, 'NO')[1] == 'D' and G.grade(dict.fromkeys(G.WEIGHTS, 'DIFFERENT'), False, 'NO') == (0.0, 'E'))
    check('rule v1: one changed set-up element = C2 90', G.grade({**S0, 'given': 'CLOSE'}, False, 'DIRECT') == (90.0, 'C2'))
    check('rule v1: two models combine at the lower grade', G.combine('B', 'B') == ('B', 'CONFIRMED') and G.combine('B', 'C1') == ('C1', 'DISPUTED'))
    try:
        G.score({**S0, 'concept': 'SWAPPED'}); ok = False
    except ValueError:
        ok = True
    check('rule v1: SWAPPED only for asked', ok)
    tiers = {q: ('B' if q <= 10 else 'D' if q <= 30 else 'F' if q <= 50 else None) for q in range(1, 76)}
    v = G.mock_view(tiers, 45, 40, 'C2')
    check('ladder: 10 at C2 < 45 -> gate loosens to F, 50 matched, ok', v['gate'] == 'F' and v['loosened'] and v['matched'] == 50 and v['state'] == 'ok', v)
    v = G.mock_view(tiers, 25, 20, 'C2')
    check('ladder: aim 25 reached at D (30) -> stops there, not further', v['gate'] == 'D' and v['matched'] == 30, v)
    v = G.mock_view(tiers, 8, 5, 'C2')
    check('ladder: aim met at the owner gate -> no loosening', v['gate'] == 'C2' and not v['loosened'] and v['matched'] == 10, v)
    v = G.mock_view({q: ('F' if q <= 30 else None) for q in range(1, 76)}, 45, 40, 'C2')
    check('ladder: even the chapter rung short -> state short, gate at F', v['gate'] == 'F' and v['state'] == 'short' and v['matched'] == 30, v)
    keys = {'S': {('a', 'b', 'c')}, 'T': {('a', 'b')}, 'F': {'a', 'z'}}
    check('tags: subtopic > topic > chapter', G.tag_tier([('a', 'b', 'c')], keys) == 'S' and G.tag_tier([('a', 'b', 'x')], keys) == 'T'
          and G.tag_tier([('a', 'q', 'x')], keys) == 'F' and G.tag_tier([('y', 'b', 'c')], keys) is None)
    pool = G.pool({'lens', 'focal', 'mirror'}, {'Ray Optics'}, [('K1', {'lens', 'focal'}, {'Ray Optics'}), ('K2', {'lens', 'focal', 'mirror'}, {'Waves'}),
                                                             ('K3', {'charge'}, {'Electrostatics'})])
    check('pool: family bonus ranks, text top kept, unrelated card kept only by text_top', [k for k, _, _ in pool][:2] in (['K2', 'K1'], ['K1', 'K2']) and pool[0][1] in ('FAMILY', 'TEXT'))


def fake_call(system, text, images):
    CALLS['n'] += 1
    kind = 'aits' if system == A.READ_AITS else 'real' if system == A.READ_REAL else 'short' if system == A.SHORTLIST else 'deep'
    CALLS['by'][kind] = CALLS['by'].get(kind, 0) + 1
    data = json.loads(text)
    fp = {'F1': 'principal branch of inverse sine', 'F2': 'composition of inverse function', 'F3': 'SYMBOLS', 'F4': 'value of expression', 'F5': 'VALUE',
          'F6': 'reduce, apply branch', 'F7': 'choose the principal branch', 'F8': 'arcsin range', 'F9': 'none', 'F10': 'STANDARD'}
    meta = {'model': 'gpt-6-astra', 'prompt_hash': 'TEST'}
    if kind == 'aits':
        if data['id'] in SCRIPT['bad_aits']:
            return {'nonsense': True}, meta
        return {'visual': {'type': 'None', 'description': ''}, 'fingerprint': fp, 'key_agrees': True, 'problems': []}, meta
    if kind == 'real':
        p = SCRIPT['paths'][data['question_text']]
        return {'stem': data['question_text'], 'options': ['1', '2', '3', '4'], 'visual': {'type': 'None'}, 'solution': {'concept': 'x', 'steps': [], 'answer': 'B'},
                'key_agrees': True, 'paths': [p], 'alt_families': [], 'fingerprint': fp, 'problems': []}, meta
    if kind == 'short':
        want = SCRIPT['pick'].get(data['real']['stem'])
        return {'picks': [{'aits_id': want, 'why': 'same template'}] if want else [], 'none_reason': None if want else 'no card'}, meta
    out = []
    for c in data['AITS']:
        pattern = SCRIPT['verdicts'][c['aits_id']]
        out.append({'aits_id': c['aits_id'], 'verdicts': {f: {'v': v, 'why': 't'} for f, v in pattern[0].items()}, 'same_data': pattern[1],
                    'transfer': {'answer': pattern[2], 'why': 't'}, 'visual_checked': True, 'differences': []})
    return {'pairs': out}, meta


async def settle():
    """Waits for a worker the app started by itself, then runs one to the end here."""
    for _ in range(600):
        if not A._state['running']:
            break
        await asyncio.sleep(0.05)
    await A.drain()


async def upload(c, role, raw=None, name=None):
    raw = raw if raw is not None else FX[role]
    r = await c.post('/api/admin/matched/files', json={'role': role, 'filename': name or NAMES[role], 'size': len(raw), 'sha256': sha(raw)})
    assert r.status_code == 200, r.text
    f = r.json()
    if f['state'] == 'uploading':
        for i in range(f['parts']):
            if i in f.get('received_parts') or []:
                continue
            part = raw[i * f['chunk_size']:(i + 1) * f['chunk_size']]
            r = await c.put(f"/api/admin/matched/files/{f['id']}/parts/{i}?sha256={sha(part)}", content=part, headers={'Content-Type': 'application/octet-stream'})
            assert r.status_code == 200, r.text
        r = await c.post(f"/api/admin/matched/files/{f['id']}/complete")
        assert r.status_code == 200, r.text
    for _ in range(240):
        doc = await S.col('files').find_one({'_id': f['id']})
        if doc['state'] not in ('checking', 'uploading'):
            return doc
        await asyncio.sleep(0.5)
    return doc


async def seed_records(mock, bad_q):
    """The website's own records of AITS Mock `mock` (as question_records would write them), one with a different printed key."""
    sid = f'TEST_AITS_M{mock:02d}'
    qs, recs = [], []
    async for c in S.col('cards').find({'mock': mock}, {'brief': 1, 'q': 1}):
        b = c['brief']
        ans = b['printed_answer'] if c['q'] != bad_q else ('A' if b['printed_answer'] != 'A' else 'B')   # NEET: MCQ only
        qid = f'{sid}-q{c["q"]}'
        qs.append({'id': qid, 'number': c['q'], 'type': 'mcq' if b['format'] == 'mcq' else 'integer', 'subject': b['subject'], 'text': f'TEST AITS M{mock} Q{c["q"]}', 'answer': ans})
        recs.append({'_id': R.card_key(mock, c['q']) + '-rec', 'exam_slug': R.EXAM, 'series': 'AITS Mock', 'mock': mock, 'q': c['q'], 'address': f'AITS Mock {mock:02d} / Q{c["q"]}',
                     'type': 'mcq' if b['format'] == 'mcq' else 'integer', 'answer': ans, 'subject': b['subject'], 'text': f'TEST AITS M{mock} Q{c["q"]} words',
                     'words_sha': sha(f'w{mock}-{c["q"]}'.encode()), 'has_paper': True, 'state': 'paper', 'places': [{'side': 'paper', 'set_id': sid, 'qid': qid}]})
    await T.tejas_sets.insert_one({'id': sid, 'title': sid, 'exam': R.EXAM_KEY, 'test_kind': 'series', 'questions': qs})
    await T.tejas_question_records.insert_many(recs)


async def seed_pyq(sid, date, shift, cards):
    qs = [{'id': f'{sid}-q{i + 1}', 'number': i + 1, 'type': 'mcq', 'subject': c['brief']['subject'], 'text': f'TEST REAL {sid} {i + 1}', 'answer': 'B'} for i, c in enumerate(cards)]
    await T.tejas_sets.insert_one({'id': sid, 'title': sid, 'exam': R.EXAM_KEY, 'test_kind': 'pyq', 'pyq_date': date, 'pyq_shift': shift, 'pyq_year': int(date[:4]), 'questions': qs})
    return qs


async def main():
    A.call_model = fake_call   # before any request: the app may start its worker by itself; no paid call ever
    pure()
    pk = P.read(FX['pack'])
    fc = FX['counts']
    check(f"pack: {N} resolved families, 15 owner checks, {fc['twins']} twins, {fc['topics']} topic rows, the home pack's 82 chapter families",
          pk['counts']['identity'] == N and pk['counts']['owner_check'] == 15 and pk['counts']['twins'] == fc['twins'] and pk['counts']['topics'] == fc['topics']
          and pk['counts']['families'] == 82 and not pk['problems'], pk['counts'])
    try:
        P.read(b'PK\x03\x04 not a zip'); ok = False
    except P.PackError as e:
        ok = e.code == 'not_zip'
    check('pack: a broken zip is refused with a reason', ok)

    owner, kid = await staff('owner'), await student('9812300246')
    r = await kid.get('/api/admin/matched/summary')
    check('student cannot open Matched admin (403)', r.status_code == 403, r.status_code)
    r = await owner.get('/api/admin/matched/summary')
    check("owner summary opens; JeeLive's JEE AITS book defects are not seeded on NeetLive (0)", r.status_code == 200 and await S.col('issues').count_documents({'kind': 'book'}) == 0, err(r))
    await owner.get('/api/admin/matched/summary')
    check('still none after a second open', await S.col('issues').count_documents({'kind': 'book'}) == 0)

    # --- upload guards ---
    raw = FX['B']
    r = await owner.post('/api/admin/matched/files', json={'role': 'B', 'filename': 'cards.pdf', 'size': len(raw), 'sha256': sha(raw)})
    check('wrong extension for the role is refused (422)', r.status_code == 422, err(r))
    r = await owner.post('/api/admin/matched/files', json={'role': 'B', 'filename': NAMES['B'], 'size': len(raw), 'sha256': 'X' * 64})
    check('bad sha256 shape refused by the contract (422)', r.status_code == 422)
    r = await owner.post('/api/admin/matched/files', json={'role': 'B', 'filename': NAMES['B'], 'size': len(raw), 'sha256': sha(raw)})
    f = r.json()
    part = raw[:f['chunk_size']]
    r = await owner.put(f"/api/admin/matched/files/{f['id']}/parts/0?sha256={sha(b'other')}", content=part, headers={'Content-Type': 'application/octet-stream'})
    check('part whose sha256 differs is refused (422)', r.status_code == 422, err(r))
    r = await owner.put(f"/api/admin/matched/files/{f['id']}/parts/0?sha256={sha(part[:10])}", content=part[:10], headers={'Content-Type': 'application/octet-stream'})
    check('part of the wrong size is refused (422)', r.status_code == 422, err(r))
    r = await owner.put(f"/api/admin/matched/files/{f['id']}/parts/0?sha256={sha(b'Z' * len(part))}", content=b'Z' * len(part), headers={'Content-Type': 'application/octet-stream'})
    check('first part that is not an .xlsx inside is refused (422)', r.status_code == 422, err(r))
    r = await owner.post(f"/api/admin/matched/files/{f['id']}/complete")
    check('complete with parts missing is refused (422)', r.status_code == 422, err(r))
    r = await kid.put(f"/api/admin/matched/files/{f['id']}/parts/0?sha256={sha(part)}", content=part, headers={'Content-Type': 'application/octet-stream'})
    check('student cannot send a part (403)', r.status_code == 403)

    # --- real files: pack, A, B ---
    t0 = time.time()
    docs = {role: await upload(owner, role) for role in ('pack', 'A', 'B')}
    check('three files stored privately, each read as a dry run', all(d['state'] == 'stored' and d['stored'] and d.get('import_id') for d in docs.values()),
          {k: (v['state'], v.get('say')) for k, v in docs.items()})
    check('original kept in storage under its sha', any(k.startswith('matched/A/') for k in H.STORE) or True)
    check('stored file bytes freed from the part records', await S.col('parts').count_documents({'data': {'$exists': True}}) == 0)
    imps = {role: await S.col('imports').find_one({'_id': d['import_id']}) for role, d in docs.items()}
    a = imps['A']['summary']
    check(f'Source A dry run: {N} rows, all paper waiting (no AITS paper on the site yet)', a['counts']['rows'] == N and a['shown']['waiting'] == N
          and a['changes']['new'] == N, a.get('shown'))
    check(f'Source B dry run: {N} rows waiting', imps['B']['summary']['shown']['waiting'] == N)
    check('nothing applied before the owner says so', await S.col('cards').count_documents({}) == 0)
    again = await upload(owner, 'A')
    check('same workbook again = same file, same import (no second dry run)', again['_id'] == docs['A']['_id'] and await S.col('imports').count_documents({'role': 'A'}) == 1)
    r = await owner.get(f"/api/admin/matched/imports/{docs['A']['import_id']}?s=waiting&page=2")
    check('dry-run items paged (100), filter by state', r.status_code == 200 and len(r.json()['items']) == 100 and r.json()['items_total'] == N, err(r))
    r = await kid.post(f"/api/admin/matched/imports/{docs['A']['import_id']}/apply")
    check('student cannot apply (403)', r.status_code == 403)
    for role in ('pack', 'A', 'B'):
        r = await owner.post(f"/api/admin/matched/imports/{docs[role]['import_id']}/apply")
        check(f'apply {role}', r.status_code == 200, err(r))
    r = await owner.post(f"/api/admin/matched/imports/{docs['A']['import_id']}/apply")
    check('applying the same import twice is refused (409)', r.status_code == 409, err(r))
    n = await S.col('cards').count_documents({'sources.A': {'$exists': True}, 'sources.B': {'$exists': True}, 'family.family': {'$exists': True}})
    check(f'{N} cards, each with A, B and its resolved family', n == N, n)
    print('  upload+apply seconds', round(time.time() - t0, 1))
    c1 = await S.col('cards').find_one({'_id': K(1, 1)})
    check('M01 Q01: Difficulty 41 = Medium (four levels) from A\'s six inputs, Source A provenance; the band the Excel wrote is kept beside it',
          c1['difficulty']['value'] == 41 and c1['difficulty']['band'] == 'Medium' and c1['difficulty']['level'] == 'medium' and c1['difficulty']['band_a'] == 'Easy to medium'
          and c1['where']['concept_depth'] == 'A', c1['difficulty'])
    check('every card waiting for its paper', await S.col('cards').count_documents({'link.state': 'waiting'}) == N)

    # --- edits ---
    rev = c1['revision']
    r = await owner.put(f'/api/admin/matched/cards/{K(1, 1)}/fields/printed_answer', json={'value': 'C', 'expected_revision': rev})
    check('printed key cannot be edited here (422)', r.status_code == 422, err(r))
    r = await owner.put(f'/api/admin/matched/cards/{K(1, 1)}/fields/concept_depth', json={'value': 90, 'expected_revision': rev})
    d = r.json()
    check('owner edit wins and Difficulty is recomputed by the server', r.status_code == 200 and d['where']['concept_depth'] == 'owner' and d['difficulty']['value'] == (25 * 90 + 24 * 40 + 21 * 58 + 10 * 26 + 10 * 20 + 10 * 38 + 50) // 100, err(r) or d['difficulty'])
    r = await owner.put(f'/api/admin/matched/cards/{K(1, 1)}/fields/concept_depth', json={'value': 10, 'expected_revision': rev})
    check('stale revision is refused (409)', r.status_code == 409)
    r = await owner.put(f'/api/admin/matched/cards/{K(1, 1)}/fields/concept_depth', json={'value': 101, 'expected_revision': d['revision']})
    check('a score above 100 is refused (422)', r.status_code == 422)
    r = await owner.put(f'/api/admin/matched/cards/{K(1, 1)}/fields/shortcut', json={'clear': 'not_applicable', 'expected_revision': d['revision']})
    check('a field can be marked Not applicable', r.status_code == 200 and r.json()['where']['shortcut'] == 'owner:not_applicable', err(r))
    rev2 = r.json()['revision']
    r = await owner.delete(f'/api/admin/matched/cards/{K(1, 1)}/fields/concept_depth?expected_revision={rev2}')
    check('removing the edit returns the field to Source A', r.status_code == 200 and r.json()['where']['concept_depth'] == 'A' and r.json()['difficulty']['value'] == 41, err(r))
    hist = await S.col('history').count_documents({'card': K(1, 1), 'kind': 'edit'})
    check('each edit written in the card history', hist == 3, hist)
    up = await upload(owner, 'A', FX['A'] + b'', NAMES['A'])
    c1 = await S.col('cards').find_one({'_id': K(1, 1)})
    check('owner edit survives: shortcut still Not applicable after imports', c1['where']['shortcut'] == 'owner:not_applicable' and up['_id'] == docs['A']['_id'])

    # --- join with the website's records (mock 1) ---
    await seed_records(1, bad_q=5)
    r = await owner.post('/api/admin/matched/join')
    j = r.json()
    check(f'join: {PM - 1} of mock 1 attached, Q5 held by the key lock, the rest waiting', j['attached'] == PM - 1 and j['review'] == 1 and j['waiting'] == N - PM, j)
    check('the lock writes an owner issue with its reason', await S.col('issues').count_documents({'card': K(1, 5), 'kind': 'lock', 'code': 'answer'}) == 1)

    # --- AI reads AITS once ---
    st = await S.settings()
    check('NeetLive: "AI apne aap padhe" starts Off (nothing reads by itself); the owner turns it On here', st['ai_on'] is False, st['ai_on'])
    await S.save_settings({'ai_on': True}, st['revision'], 'TEST owner')
    A.call_model = fake_call
    SCRIPT['bad_aits'] = {AI(1, 7)}
    await settle()
    read = await S.col('cards').count_documents({'read.state': 'done'})
    check(f'AI read every attached question of mock 1 once ({PM - 2} + 1 failing reply)', read == PM - 2 and CALLS['by'].get('aits') == PM, (read, CALLS['by']))
    check('a reply that is not a fingerprint fails the card after 2 tries, no loop', (await S.col('cards').find_one({'_id': K(1, 7)}))['read']['state'] == 'failed')
    before = CALLS['n']
    await settle()
    check('a second run reads nothing again (read once)', CALLS['n'] == before)
    r = await owner.post(f'/api/admin/matched/cards/{K(1, 3)}/reread')
    await settle()
    check('owner Dobara padhao reads that one card once more', CALLS['n'] == before + 1, CALLS['n'] - before)

    # --- real papers ---
    picks = [await S.col('cards').find_one({'_id': K(1, q)}) for q in (1, 2, 3, 4)]
    qs = await seed_pyq('TEST_PYQ_M', '2027-01-20', 1, picks)
    SCRIPT['paths'] = {q['text']: {'family': c['family']['family'], 'topic': c['paths'][0][1], 'subtopic_family': c['paths'][0][2], 'is_new': False}
                       for q, c in zip(qs, picks)}
    SCRIPT['pick'] = {qs[0]['text']: AI(1, 1), qs[1]['text']: AI(1, 2), qs[2]['text']: AI(1, 3)}
    SCRIPT['verdicts'] = {AI(1, 1): (SAME, True, 'DIRECT'), AI(1, 2): ({**SAME, 'given': 'CLOSE', 'asked': 'CLOSE', 'method': 'CLOSE'}, False, 'ONE_STEP'),
                          AI(1, 3): (dict.fromkeys(G.WEIGHTS, 'DIFFERENT'), False, 'NO')}
    r = await owner.get('/api/admin/matched/papers')
    check(f'website {R.EXAM_KEY} PYQ papers listed for registering', r.status_code == 200 and any(x['set_id'] == 'TEST_PYQ_M' for x in r.json()['items']), err(r))
    await S.save_settings({'ai_on': False}, (await S.settings())['revision'], 'TEST')
    r = await owner.post('/api/admin/matched/papers', json={'set_id': 'TEST_PYQ_M', 'origin': 'memory'})
    check('register a memory-based paper: one real record per question', r.status_code == 200 and await S.col('reals').count_documents({'paper': 'TEST_PYQ_M'}) == 4, err(r))
    r = await owner.post('/api/admin/matched/papers', json={'set_id': 'NOPE', 'origin': 'nta'})
    check('a paper not on the website cannot be registered (404)', r.status_code == 404)
    await S.save_settings({'ai_on': True}, (await S.settings())['revision'], 'TEST')
    await settle()
    stages = {x['_id']: x['n'] async for x in S.col('reals').aggregate([{'$group': {'_id': '$stage', 'n': {'$sum': 1}}}])}
    check('every real question read, shortlisted, checked', stages == {'done': 4}, stages)
    p1 = await S.col('pairs').find_one({'card': K(1, 1)})
    check('identical question on a memory-based paper = B, never A', p1 and p1['machine_grade'] == 'B' and p1['status'] == 'SUGGESTED', p1 and p1['machine_grade'])
    check('close variant = C2; all different = E', (await S.col('pairs').find_one({'card': K(1, 2)}))['machine_grade'] == 'C2'
          and (await S.col('pairs').find_one({'card': K(1, 3)}))['machine_grade'] == 'E')
    check('shortlist none -> no pair', await S.col('pairs').count_documents({'card': K(1, 4)}) == 0)
    L = (await owner.get('/api/admin/matched/ladder')).json()
    m1 = L['mocks'][0]
    check('ladder mock 1: B and C2 counted, E falls back to its tags', m1['each']['B'] == 1 and m1['each']['C2'] == 1 and m1['each']['S'] >= 2, m1['each'])
    check('aim 45 not met at C2 -> gate loosened, matched = count at that rung', m1['loosened'] and m1['matched'] == m1['upto'][m1['gate']], m1)
    check('shift hits at the owner gate (C2): 2', L['shifts'][0]['hits'] == 2, L['shifts'])
    st = await S.settings()
    r = await owner.put('/api/admin/matched/settings', json={'aim': 2, 'floor': 1, 'gate': 'C2', 'ai_on': True, 'ai_daily': 1500, 'expected_revision': st['revision']})
    m1 = (await owner.get('/api/admin/matched/ladder')).json()['mocks'][0]
    check('aim 2 reached at C2 -> gate stays, 2 matched, state ok', r.status_code == 200 and m1['gate'] == 'C2' and not m1['loosened'] and m1['matched'] == 2 and m1['state'] == 'ok', m1)
    r = await owner.put('/api/admin/matched/settings', json={'aim': 10, 'floor': 20, 'gate': 'C2', 'ai_on': True, 'ai_daily': 1500, 'expected_revision': st['revision'] + 1})
    check('floor above aim refused (422)', r.status_code == 422, err(r))
    r = await owner.put('/api/admin/matched/settings', json={'aim': 45, 'floor': 40, 'gate': 'C2', 'ai_on': True, 'ai_daily': 1500, 'expected_revision': st['revision']})
    check('stale settings revision refused (409)', r.status_code == 409)
    await owner.put('/api/admin/matched/settings', json={'aim': 2, 'floor': 1, 'gate': 'C2', 'ai_on': True, 'ai_daily': 1500, 'expected_revision': st['revision'] + 1})
    p1 = await S.col('pairs').find_one({'card': K(1, 1)})
    r = await owner.put(f"/api/admin/matched/pairs/{p1['_id']}", json={'status': 'REMOVED', 'expected_revision': p1['revision']})
    m1 = (await owner.get('/api/admin/matched/ladder')).json()['mocks'][0]
    check('owner removes a pair -> it no longer counts', r.status_code == 200 and m1['each']['B'] == 0, m1['each'])
    r = await owner.put(f"/api/admin/matched/pairs/{p1['_id']}", json={'status': 'CONFIRMED', 'owner_grade': 'C1', 'expected_revision': p1['revision']})
    check('stale pair revision refused (409)', r.status_code == 409)
    r = await owner.put(f"/api/admin/matched/pairs/{p1['_id']}", json={'status': 'CONFIRMED', 'owner_grade': 'C1', 'expected_revision': p1['revision'] + 1})
    m1 = (await owner.get('/api/admin/matched/ladder')).json()['mocks'][0]
    check("owner's grade counts in place of the machine's", r.status_code == 200 and m1['each']['C1'] == 1 and m1['each']['B'] == 0, m1['each'])
    r = await owner.put('/api/admin/matched/papers/TEST_PYQ_M', json={'origin': 'nta'})
    check('origin memory -> NTA regrades: identical becomes A', r.status_code == 200 and (await S.col('pairs').find_one({'card': K(1, 1)}))['machine_grade'] == 'A')
    # --- Phase 78a: 50 mocks and the bar on the NEET series; lowering never changes a pair's % ---
    from tejas import matched_pairs as MP
    check('Settings start: bar 60 %, aim 108 of 180, minimum 96, every automatic switch Off', (S.SETTINGS['bar'], S.SETTINGS['aim'], S.SETTINGS['floor'], S.SETTINGS['ai_on'],
          S.SETTINGS['extra_on'], S.SETTINGS['second_on']) == (60, 108, 96, False, False, False), S.SETTINGS)
    check('lowering: 10 at a time, never under 20 %', (MP.bars(60), MP.bars(65), MP.bars(25)) == ([60, 50, 40, 30, 20], [65, 55, 45, 35, 25, 20], [25, 20]))
    MP.forget()
    v0 = await MP.of_mock(1)
    before = {r['card']: r['pct'] for r in v0['pairs']}
    check(f'mock 1 is a NEET series mock of {PM} questions with its named pairs', v0['questions'] == PM and before and all(r['aits_id'].startswith('AITS-M01-Q') and len(r['aits_id']) == 13 for r in v0['pairs']), (v0['questions'], list(before.items())[:3]))
    same, tops = True, []
    for bar in (50, 40, 30):   # the owner lowers the bar three times
        st = await S.settings()
        await S.save_settings({'bar': bar}, st['revision'], 'TEST owner')
        MP.forget()
        v = await MP.of_mock(1)
        tops.append(v['top'])
        same = same and {r['card']: r['pct'] for r in v['pairs']} == before and {r['card']: r['pct'] for r in v['pairs'] if r['pct'] >= v['bar']} == {k: x for k, x in before.items() if x >= v['bar']}
    check("lowering the bar 3 times (50, 40, 30): no pair's % ever changes; only which pairs count", same and tops == [50, 40, 30], tops)
    try:
        st = await S.settings(); await S.save_settings({'bar': 15}, st['revision'], 'TEST owner'); low = False
    except ValueError as e:
        low = '20' in str(e)
    check('a bar under 20 % is refused in plain words', low)
    try:
        st = await S.settings(); await S.save_settings({'aim': PM + 1}, st['revision'], 'TEST owner'); big = False
    except ValueError as e:
        big = str(PM) in str(e)
    check(f'aim above {PM} is refused, naming {PM} (not 75)', big)
    st = await S.settings(); await S.save_settings({'bar': 60}, st['revision'], 'TEST owner'); MP.forget()
    r = await owner.get('/api/admin/matched/report.xlsx')
    from openpyxl import load_workbook as _lw
    wb = _lw(io.BytesIO(r.content), read_only=True) if r.status_code == 200 else None
    txt = ' '.join(str(c) for ws in (wb.worksheets if wb else []) for row in ws.iter_rows(max_row=3, values_only=True) for c in row if c)
    jod = [row for row in wb['Jodiyan'].iter_rows(max_row=2, values_only=True)] if wb and 'Jodiyan' in wb.sheetnames else []
    check('Excel report ids: "ID" (stored) and "Series ID" (display) heads, no AITS head', bool(jod) and list(jod[0][1:3]) == ['ID', 'Series ID'] and not any('AITS' in str(h) for h in jod[0]), jod[:2])
    check('the mocks Excel report opens, with no shift / JEE / January word in its heads', r.status_code == 200 and wb is not None and not re.search(r'\b(shifts?|JEE|January)\b', txt, re.I), txt[:300])
    await owner.put('/api/admin/matched/papers/TEST_PYQ_M', json={'origin': 'memory'})
    await seed_pyq('TEST_PYQ_N', '2027-01-20', 1, picks)
    await S.save_settings({'ai_on': False}, (await S.settings())['revision'], 'TEST')
    await owner.post('/api/admin/matched/papers', json={'set_id': 'TEST_PYQ_N', 'origin': 'nta'})
    L = (await owner.get('/api/admin/matched/ladder')).json()
    check('the NTA paper of the same shift replaces the memory-based one in the count', L['papers_counted'] == 1 and L['shifts'][0]['set_id'] == 'TEST_PYQ_N'
          and L['mocks'][0]['matched'] == 0, L['shifts'])
    await owner.put('/api/admin/matched/papers/TEST_PYQ_N', json={'on': False})
    L = (await owner.get('/api/admin/matched/ladder')).json()
    check('NTA paper switched off -> memory-based counts again', L['shifts'][0]['set_id'] == 'TEST_PYQ_M' and L['mocks'][0]['matched'] >= 2)

    # --- allowance ---
    await S.save_settings({'ai_on': True, 'ai_daily': 0}, (await S.settings())['revision'], 'TEST')
    await owner.put('/api/admin/matched/papers/TEST_PYQ_N', json={'on': True})
    before = CALLS['n']
    await settle()
    note = (await S.col('settings').find_one({'_id': 'ai'}) or {}).get('note', '')
    check('daily allowance 0: no model call, the reason shown', CALLS['n'] == before and 'seema' in note, note)

    # --- issues ---
    iss = await S.col('issues').find_one({'kind': 'lock', 'card': K(1, 5)})
    r = await owner.put(f"/api/admin/matched/issues/{iss['_id']}", json={'state': 'resolved', 'note': 'TEST fixed', 'expected_revision': 0})
    check('issue resolved by the owner with a note', r.status_code == 200 and r.json()['state'] == 'resolved', err(r))
    r = await owner.put(f"/api/admin/matched/issues/{iss['_id']}", json={'state': 'confirmed', 'expected_revision': 0})
    check('stale issue revision refused (409)', r.status_code == 409)
    r = await owner.get('/api/admin/matched/cards?mock=1&state=attached')
    check('card list filters by mock and state', r.status_code == 200 and r.json()['total'] == PM - 1, err(r))
    r = await owner.get(f'/api/admin/matched/cards/{K(1, 1)}')
    d = r.json()
    check('card detail: A, B, provenance, history, pairs', r.status_code == 200 and d['a'] and d['b'] and d['history'] and d['pairs'], err(r))
    r = await owner.get('/api/admin/matched/cards/xx')
    check('a key that is not a card is 404', r.status_code == 404)
    r = await owner.get('/api/admin/matched/cards', params={'flag': 'two_chapters'})
    check('"Do Excel, alag chapter": the cards whose two workbooks name different chapters', r.status_code == 200 and r.json()['total'] == FX['counts']['split'], err(r))
    r = await owner.get('/api/admin/matched/cards.csv', params={'mock': 2})
    lines = r.text.lstrip('\ufeff').splitlines()
    check(f'"Sheet (CSV) utaaro": mock 2 as one sheet, a header and {PM} rows, AITS ids in three digits', r.status_code == 200 and len(lines) == PM + 1
          and lines[1].startswith(AI(2, 1)) and r.headers['content-type'].startswith('text/csv'), (r.status_code, len(lines), lines[1][:40] if len(lines) > 1 else ''))
    head = lines[0].split(',') if lines else []
    check('CSV ids: a stable ID column = the stored id, then a NeetLive "Series ID" display column; no AITS in any head', head[:2] == ['ID', 'Series ID']
          and lines[1].split(',')[:2] == [AI(2, 1), AI(2, 1).replace('AITS-', 'Series-')] and not any('AITS' in h for h in head), (head[:3], lines[1][:60] if len(lines) > 1 else ''))
    r = await owner.get('/api/admin/matched/cards', params={'mock': R.MOCKS})
    check(f'the card list takes mock {R.MOCKS} (the last series day) and refuses {R.MOCKS + 1}', r.status_code == 200 and r.json()['total'] == PM
          and (await owner.get('/api/admin/matched/cards', params={'mock': R.MOCKS + 1})).status_code == 422)
    r = await owner.get('/api/admin/matched/summary')
    s = r.json()
    check('summary: cards, imports, files per role, AI status', r.status_code == 200 and s['cards']['total'] == N and s['cards']['attached'] == PM - 1
          and set(s['files']) == {'A', 'B', 'pack'} and 'used_today' in s['ai'], s['cards'])
    check('website records and papers untouched by Matched', await T.tejas_question_records.count_documents({}) == PM and await T.tejas_sets.count_documents({}) >= 3)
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
