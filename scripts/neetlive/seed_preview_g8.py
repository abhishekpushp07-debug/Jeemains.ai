"""TEST-ONLY (NeetLive Phase 81, REQ-...): the preview's owner-side G8 fixtures for root's independent G8 check. TEST data only; idempotent.
- Four TEST Matched cards of series mock 1 (M01-Q001..Q004, P / C / B / Z) and one TEST real NEET paper "TEST G8 NEET paper (fixture)"
  (10 questions, NTA, kept **Off** on the website so no student sees it), run once through the Matched pipeline **in this process with a
  scripted AI** (no paid call, no real model): read -> shortlist -> check -> the server's grades. 8 pairs, 2 questions with no card.
- Nothing is published; Students tak stays Off; the preview's own AI switch stays Off (this process alone sees it On, in memory).
- Student lane declined: Students tak and the Matched list are site-wide (no TEST-account mode), so nothing is published or switched On.
Run:    cd /app/backend && set -a && . ./.env && set +a && EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND python ../scripts/neetlive/seed_preview_g8.py
Remove: ... seed_preview_g8.py --remove
"""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, '/app/backend')
from tejas import astra  # noqa: E402
from tejas import matched_ai as A  # noqa: E402
from tejas import matched_engine as E  # noqa: E402
from tejas import matched_grade as G  # noqa: E402
from tejas import matched_intake as I  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import matched_store as S  # noqa: E402
from tejas.db import db  # noqa: E402

PID, TITLE = 'TEST-g8-neet-paper', 'TEST G8 NEET paper (fixture)'
SUBJ = ('Physics', 'Chemistry', 'Botany', 'Zoology')
KEYS = [R.card_key(1, q) for q in range(1, 5)]
SAME = dict.fromkeys(G.WEIGHTS, 'SAME')
FP = {'F1': 'TEST lens', 'F2': 'TEST object', 'F3': 'NUMBERS', 'F4': 'TEST image', 'F5': 'VALUE', 'F6': 'TEST formula', 'F7': 'TEST apply', 'F8': 'TEST', 'F9': 'none', 'F10': 'STANDARD'}
META = {'model': 'TEST-script', 'prompt_hash': 'TEST'}
PICK = {f'TEST G8 question {i}': R.aits_id(1, (i - 1) % 4 + 1) for i in range(1, 9)}
REAL = []
STUB = []
DISAGREE = {R.aits_id(1, q) for q in (1, 2, 3)}   # the second stub model disagrees on these: real Issues, the honest way
astra._call = lambda *a, **k: REAL.append(1) or (_ for _ in ()).throw(RuntimeError('TEST fixture: no real model call'))


def fake(system, text, images):
    d = json.loads(text)
    if system == A.READ_REAL:
        return {'stem': d['question_text'], 'options': ['1', '2', '3', '4'], 'visual': {'type': 'None'}, 'solution': {'concept': 'x', 'steps': [], 'answer': 'B'}, 'key_agrees': True,
                'paths': [{'family': 'TEST family ' + d['subject'], 'topic': 'TEST topic', 'subtopic_family': 'TEST subtopic', 'is_new': False}], 'alt_families': [], 'fingerprint': FP, 'problems': []}, META
    if system == A.SHORTLIST:
        want = PICK.get(d['real']['stem'])
        return {'picks': [{'aits_id': want, 'why': 'TEST'}] if want else [], 'none_reason': None if want else 'TEST no card'}, META
    if system == A.READ_AITS:
        return {'visual': {'type': 'None', 'description': ''}, 'fingerprint': FP, 'key_agrees': True, 'problems': []}, META
    return {'pairs': [{'aits_id': c['aits_id'], 'verdicts': {f: {'v': x, 'why': 't'} for f, x in SAME.items()}, 'same_data': True, 'transfer': {'answer': 'DIRECT', 'why': 't'},
                       'visual_checked': True, 'differences': []} for c in d['AITS']]}, META


def fake_second(system, text):
    d = json.loads(text)
    v = lambda c: 'DIFFERENT' if c['aits_id'] in DISAGREE else 'SAME'
    return {'pairs': [{'aits_id': c['aits_id'], 'verdicts': {f: {'v': v(c), 'why': 't'} for f in SAME}, 'same_data': c['aits_id'] not in DISAGREE,
                       'transfer': {'answer': 'NO' if c['aits_id'] in DISAGREE else 'DIRECT', 'why': 't'}, 'visual_checked': True, 'differences': []} for c in d['AITS']]}, META


async def no_count():
    STUB.append(1)   # a stub call never counts on the owner's real daily AI counter


async def fix_counter():
    """One time: the first G8 seed (2026-12-11) counted its 28 stub calls on the real daily counter. Nothing else can have called (every
    switch Off, no trial ever run), so that day goes back to 0, with an audit entry."""
    from tejas import db as TDB
    d = await S.col('ai_daily').find_one({'_id': '2026-12-11'})
    done = await TDB.audits.find_one({'action': 'matched_ai_daily_reset', 'resource': 'tejas_matched_ai_daily:2026-12-11'})
    if d and not done and d.get('used') in (0, 28) and not await S.col('settings').find_one({'_id': 'trial'}):
        await TDB.audit('TEST_seed_g8', 'matched_ai_daily_reset', 'tejas_matched_ai_daily:2026-12-11',
                        '28 stub calls of the G8 TEST seed (scripted model, 0 spend) taken off the real daily counter; 0 real calls')
        await S.col('ai_daily').update_one({'_id': '2026-12-11', 'used': 28}, {'$set': {'used': 0}})
        print('daily counter 2026-12-11: 28 stub calls taken off, audited')


def card(q):
    s = SUBJ[q - 1]
    return {'_id': R.card_key(1, q), 'mock': 1, 'q': q, 'aits_id': R.aits_id(1, q), 'revision': 0, 'flags': ['TEST'], 'link': {'state': 'waiting'}, 'test_fixture': 'g8',
            'brief': {'subject': s, 'format': 'mcq', 'printed_answer': 'B', 'concept_gist': f'TEST G8 card {q}'}, 'family': {'family': 'TEST family ' + s, 'subject': s},
            'paths': [['TEST family ' + s, 'TEST topic', 'TEST subtopic']], 'words': ['TEST', 'lens', 'image'], 'fingerprint': FP}


def paper():
    t = time.time()
    qs = [{'id': f'{PID}-q{i}', 'number': i, 'type': 'mcq', 'subject': SUBJ[(i - 1) % 4], 'section': 'A', 'text': f'TEST G8 question {i}', 'options': {'A': '1', 'B': '2', 'C': '3', 'D': '4'},
           'answer': 'B', 'solution': 'TEST', 'approved': True, 'disposition': 'standard'} for i in range(1, 11)]
    return {'id': PID, 'title': TITLE, 'display_title': TITLE, 'exam': 'NEET UG', 'status': 'published', 'test_kind': 'pyq', 'catalog_section_id': 'neet-ug:neet-2027',
            'pyq_date': '2027-05-02', 'pyq_shift': 1, 'pyq_year': 2027, 'attempt_origin': 'nta', 'master_pyq': True, 'full_length': True, 'catalog_order': 99, 'version': 1,
            'revision': 1, 'audience': 'all', 'allowed_emails': [], 'allowed_phones': [], 'expires': '', 'source': 'TEST', 'live_enabled': False, 'owner_unlive': True, 'created_at': t, 'published_at': t, 'questions': qs}


async def remove():
    keys = [k for k in KEYS]
    print('issues', (await S.col('issues').delete_many({'card': {'$in': keys}, 'kind': 'ai'})).deleted_count,
          'pairs', (await S.col('pairs').delete_many({'paper': PID})).deleted_count, 'reals', (await S.col('reals').delete_many({'paper': PID})).deleted_count,
          'papers', (await S.col('papers').delete_many({'_id': PID})).deleted_count, 'cards', (await S.col('cards').delete_many({'test_fixture': 'g8'})).deleted_count,
          'set', (await db.tejas_sets.delete_one({'id': PID})).deleted_count)


async def main():
    st0 = await S.settings()
    assert not st0['ai_on'] and not st0['extra_on'] and not st0['second_on'], 'an automatic AI switch is On on the preview; refusing'
    if '--remove' in sys.argv:
        return await remove()
    for q in range(1, 5):
        if not await S.col('cards').find_one({'_id': R.card_key(1, q)}):
            await S.col('cards').insert_one(card(q))
        else:
            assert (await S.col('cards').find_one({'_id': R.card_key(1, q)})).get('test_fixture') == 'g8', 'a real card holds this key; refusing'
    if not await db.tejas_sets.find_one({'id': PID}):
        await db.tejas_sets.insert_one(paper())
    real_settings = S.settings
    S.settings = lambda: real_settings() if False else _on(real_settings)   # this process only: AI On in memory
    A.call_model, A.call_second, A._reserve = fake, fake_second, no_count
    # re-runnable: the second check runs again from fresh, so the fixture again has its 6 open Issues (a tester may have moved some)
    await S.col('issues').delete_many({'card': {'$in': KEYS}, 'kind': 'ai'})
    await S.col('pairs').update_many({'paper': PID}, {'$unset': {'second_tried': '', 'model2': '', 'agree': ''}})
    await fix_counter()
    await I.routine()
    await A.drain()
    for _ in range(240):   # a drain the routine started by itself
        if not A._state['running'] and not await S.col('reals').count_documents({'paper': PID, 'stage': {'$ne': 'done'}}):
            break
        if not A._state['running']:
            await A.drain()
        await asyncio.sleep(0.5)
    S.settings = real_settings
    st = {x['_id']: x['n'] async for x in S.col('reals').aggregate([{'$match': {'paper': PID}}, {'$group': {'_id': '$stage', 'n': {'$sum': 1}}}])}
    pairs = [x async for x in S.col('pairs').find({'paper': PID}, {'card': 1, 'machine_grade': 1})]
    issues = [(x['card'], x['state']) async for x in S.col('issues').find({'card': {'$in': KEYS}, 'kind': 'ai'})]
    print('issues', issues, 'stub calls', len(STUB), 'daily counter', await S.col('ai_daily').find_one({'_id': {'$exists': True}}, sort=[('_id', -1)]))
    print('paper', PID, 'reals', st, 'pairs', [(p['card'], p['machine_grade']) for p in pairs], 'real calls', len(REAL))
    st1 = await S.settings()
    print('preview switches', {k: st1[k] for k in ('ai_on', 'extra_on', 'second_on')}, 'students card', (await S.col('students').find_one({'_id': 'card'}) or {}).get('value', 'off (default)'))
    assert not REAL


async def _on(real):
    st = dict(await real())
    st['ai_on'] = st['second_on'] = True
    return st


if __name__ == '__main__':
    os.environ.setdefault('EMERGENT_LLM_KEY', 'TEST_STUB_NO_SPEND')
    asyncio.run(main())
