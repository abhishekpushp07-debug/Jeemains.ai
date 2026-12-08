"""TEST-ONLY 8 Dec 2026, Matched engine pocket 2: the database cards' fields with no AI and no money (Yaad › "Card banao").
Throw-away isolated DB (dropped at the end); no model call (any call fails the run). Proves: per-section counts follow the sources, the
same question in two sections is one card, a second run changes nothing, no source record changes, owner edit > owner sheet > AI reading >
website chapter, the level is the pack formula, a PYQ reading already paid for is reused, and only the owner can open or press it.
Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/yaad_fill_iso1208.py
"""
import asyncio
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, staff, student  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import exam_pack as EP  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402

CALLS = []
astra._call = lambda *a, **k: CALLS.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no model call allowed'))
FP = {'F1': 'thin lens image distance', 'F2': 'object before a convex lens', 'F3': 'NUMBERS', 'F4': 'image position', 'F5': 'VALUE',
      'F6': 'lens formula', 'F7': 'apply the lens formula', 'F8': 'one over f', 'F9': 'none', 'F10': 'STANDARD'}
FP2 = {**FP, 'F1': 'first law work done', 'F7': 'sum the work'}
SOURCES = ('tejas_sets', 'tejas_hc_items', 'tejas_hc_settings', 'tejas_choice_papers', 'tejas_matched_cards', 'tejas_matched_rows', 'tejas_matched_reals')
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}


def q(qid, n, subject, text, topic='', kind='mcq'):
    return {'id': qid, 'number': n, 'subject': subject, 'type': kind, 'text': text, 'options': OPTS if kind == 'mcq' else {}, 'answer': 'B' if kind == 'mcq' else '5',
            'topic': topic, 'disposition': 'standard'}


def tset(sid, title, kind, qs):
    t = time.time() - 3600
    return {'id': sid, 'title': title, 'display_title': title, 'exam': 'JEE Main', 'status': 'published', 'test_kind': kind, 'published_at': t, 'created_at': t,
            'questions': qs}


async def seed():
    shared = 'QA a convex lens of focal length 20 cm, object at 30 cm: image distance?'
    await T.tejas_sets.insert_many([
        tset('TEST_A1', 'QA AITS Mock 1', 'mock', [q('TEST_A1-q1', 1, 'Physics', 'QA AITS lens question'), q('TEST_A1-q2', 2, 'Physics', 'QA AITS second question')]),
        tset('TEST_PYQ1', 'QA 2025 Jan 22 Shift 1', 'pyq', [q('TEST_PYQ1-q1', 1, 'Physics', shared), q('TEST_PYQ1-q2', 2, 'Chemistry', 'QA work done in expansion')]),
        tset('TEST_CH1', 'QA Ray Optics chapter', 'chapter', [q('TEST_CH1-q1', 1, 'Physics', shared), q('TEST_CH1-q3', 2, 'Physics', 'QA projectile range', 'TEST Kinematics')]),
        tset('TEST_HID', 'TEST draft paper', 'pyq', [q('TEST_HID-q1', 1, 'Physics', 'QA hidden question')])])
    await T.tejas_matched_rows.insert_many([
        {'_id': 'TEST_rowA', 'values': {'concept_depth': 40, 'reasoning_load': 50, 'execution_load': 30, 'recall_demand': 20, 'interpretation': 60, 'trap_risk': 10,
                                        'subject': 'Physics', 'path1_chapter': 'TEST Ray Optics', 'path1_topic': 'Lenses', 'path1_subtopic': 'Thin lens formula'}},
        {'_id': 'TEST_rowB', 'values': {'b_level': 70, 'path1_chapter': 'TEST Something else'}},
        {'_id': 'TEST_rowB2', 'values': {'b_level': 55, 'path1_chapter': 'TEST Waves', 'path1_topic': 'Sound', 'path1_subtopic': 'Beats'}}])
    await T.tejas_matched_cards.insert_many([
        {'_id': 'TEST-M01-Q01', 'link': {'state': 'attached', 'set_id': 'TEST_A1', 'qid': 'TEST_A1-q1'}, 'sources': {'A': {'row': 'TEST_rowA'}, 'B': {'row': 'TEST_rowB'}},
         'read': {'state': 'done', 'fingerprint': FP, 'paths': [{'family': 'TEST AI chapter', 'topic': 'AI topic', 'subtopic_family': 'AI sub'}]}},
        {'_id': 'TEST-M01-Q02', 'link': {'state': 'attached', 'set_id': 'TEST_A1', 'qid': 'TEST_A1-q2'}, 'sources': {'B': {'row': 'TEST_rowB2'}}}])
    await T.tejas_matched_reals.insert_one({'_id': 'TEST_real1', 'set_id': 'TEST_PYQ1', 'qid': 'TEST_PYQ1-q2', 'stage': 'done', 'read': {
        'fingerprint': FP2, 'paths': [{'family': 'TEST Thermodynamics', 'topic': 'First law', 'subtopic_family': 'Work done'}], 'words': ['work'], 'at': 1.0, 'model': 'm'}})
    await T.tejas_hc_settings.update_one({'_id': 'jee-main'}, {'$set': {'open': {'Physics': True, 'Chemistry': False, 'Mathematics': False}}}, upsert=True)
    await T.tejas_hc_items.insert_one({'_id': 'TEST_hc1', 'id': 'TEST_hc1', 'subject': 'Physics', 'removed': False, 'chapter': 'TEST Optics', 'score': 55, 'level': 'hard',
                                       'source_number': 1, 'added_at': time.time(), 'question': q('x1', 1, 'Physics', 'QA high chance mirror question')})
    await T.tejas_choice_papers.insert_one({'id': 'TEST_s200', 'test_kind': 'score200', 'user_id': None, 'open': True, 'title': 'Bloodline 1', 'created_at': time.time(),
                                            'score200': {'kind': 'original', 'series': 'bloodline'}, 'questions': [{
                                                **q('TEST_s200-q1', 1, 'Chemistry', 'QA limiting reagent', kind='integer'), 'source_evidence': {'score200': {
                                                    'primary': {'chapter': 'TEST Mole Concept', 'topic': 'Stoichiometry', 'subtopic': 'Limiting reagent'}, 'level': 'Easy'}}}]})


async def snapshot():
    h = hashlib.sha256()
    for name in SOURCES:
        rows = [d async for d in T[name].find({}).sort('_id', 1)]
        h.update(json.dumps(rows, default=str, sort_keys=True).encode())
    return h.hexdigest()


async def card_of(qid):
    return await T.tejas_yaad_cards.find_one({'locations.question_id': qid}) or {}


async def main():
    await seed()
    own, riya, anon = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:]), client()
    check('door: anonymous 401', (await anon.get('/api/admin/matched/yaad/cards')).status_code == 401)
    check('door: student 403 (view)', (await riya.get('/api/admin/matched/yaad/cards')).status_code == 403)
    check('door: student 403 (Card banao)', (await riya.post('/api/admin/matched/yaad/cards/build', json={})).status_code == 403)
    r = await own.get('/api/admin/matched/yaad/cards')
    check('before: the screen opens with nothing built', r.status_code == 200 and r.json()['total']['cards'] == 0 and r.json()['pack']['id'] == 'jee-main', r.text[:300])
    before = await snapshot()
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    d = r.json()
    rows = {x['section']: x for x in d.get('sections') or []}
    check('build: 200 with the message', r.status_code == 200 and 'bina paisa' in d.get('message', ''), r.text[:300])
    want = {'AITS': 2, 'PYQ': 2, 'Chapter-wise': 2, 'High Chance': 1, 'Bloodline': 1, 'Wing Fire': 0, 'Mocks': 0}
    check('counts: each section has as many cards as its source questions', {k: rows.get(k, {}).get('cards') for k in want} == want, rows)
    check('counts: 7 cards in all (the shared question once), the TEST-titled paper none', d['total']['cards'] == 7 and not await card_of('TEST_HID-q1'), d['total'])
    shared = await card_of('TEST_PYQ1-q1')
    check('one card: the same question in PYQ and Chapter-wise is one card with both places',
          sorted(x['section'] for x in shared.get('locations') or []) == ['Chapter-wise', 'PYQ'] and
          await T.tejas_yaad_cards.count_documents({'locations.question_id': {'$in': ['TEST_PYQ1-q1', 'TEST_CH1-q1']}}) == 1, shared.get('locations'))
    check('no money: no model call at all', not CALLS, len(CALLS))
    check('sources: no source record changed', await snapshot() == before)

    a1 = (await card_of('TEST_A1-q1')).get('card') or {}
    pack = EP.load('jee-main')
    check('AITS sheet: path from the AITS sheet (the AI reading does not replace it)', a1.get('path') == {
        'value': {'chapter': 'TEST Ray Optics', 'topic': 'Lenses', 'subtopic': 'Thin lens formula'},
        'from': {'chapter': 'sheet:AITS', 'topic': 'sheet:AITS', 'subtopic': 'sheet:AITS'}}, a1.get('path'))
    check('AITS level: the pack formula on the sheet scores (37 = Easy, as today)', a1.get('difficulty', {}).get('value') == 37 and a1.get('level') == {'value': 'easy', 'from': 'formula'}
          and R.level(37) == pack.level(37) == 'easy', (a1.get('difficulty'), a1.get('level')))
    check('AITS scores: each of the six inputs kept with where it came from', a1.get('scores', {}).get('value', {}).get('concept_depth') == 40
          and a1['scores']['from'].get('trap_risk') == 'sheet:AITS' and len(a1['scores']['value']) == 6, a1.get('scores'))
    check('AITS tags: the reading already paid for, from the AITS reading; card full', a1.get('tags', {}).get('from') == 'ai:AITS' and a1['tags']['value']['F1'] == FP['F1']
          and a1.get('state') == 'full' and a1.get('missing') == [] and a1.get('exam') == 'jee-main', a1)
    a2 = (await card_of('TEST_A1-q2')).get('card') or {}
    check('AITS Source B only: its own Difficulty 55 gives Hard; no reading -> tags still empty', a2.get('level') == {'value': 'hard', 'from': 'sheet:AITS'}
          and a2.get('missing') == ['tags'] and a2.get('state') == 'needs_ai', a2)
    p2 = await card_of('TEST_PYQ1-q2')
    check('PYQ: the asli-paper reading already paid for fills tags and path (no level anywhere -> level still empty)', (p2.get('card') or {}).get('tags', {}).get('from') == 'ai:PYQ'
          and p2['card']['path']['value'] == {'chapter': 'TEST Thermodynamics', 'topic': 'First law', 'subtopic': 'Work done'} and p2['card']['missing'] == ['level'], p2.get('card'))
    check('PYQ: that reading becomes the card reading (never paid again)', (p2.get('read') or {}).get('state') == 'done' and p2['read'].get('reused') == 'pyq'
          and p2['read']['fingerprint'] == FP2 and d['got']['reused'] == 1, p2.get('read'))
    hc = (await card_of('TEST_hc1')).get('card') or {}
    check('High Chance: chapter and level (score 55 -> Hard) from the High Chance sheet; topic and tags still empty', hc.get('level') == {'value': 'hard', 'from': 'sheet:High Chance'}
          and hc.get('path', {}).get('value', {}).get('chapter') == 'TEST Optics' and hc.get('missing') == ['path', 'tags'], hc)
    s2 = (await card_of('TEST_s200-q1')).get('card') or {}
    check('Score 200: path and level (Easy) from the DNA', s2.get('level') == {'value': 'easy', 'from': 'sheet:Score 200 DNA'}
          and s2.get('path', {}).get('from', {}).get('subtopic') == 'sheet:Score 200 DNA' and s2.get('missing') == ['tags'], s2)
    ch3 = (await card_of('TEST_CH1-q3')).get('card') or {}
    check('website: only the chapter label the website shows; the rest left empty', ch3.get('path') == {'value': {'chapter': 'TEST Kinematics', 'topic': '', 'subtopic': ''},
          'from': {'chapter': 'website'}} and ch3.get('missing') == ['path', 'tags', 'level'], ch3)
    check('screen: per-field sources counted', d['sources']['tags'].get('ai:AITS') == 1 and d['sources']['tags'].get('ai:PYQ') == 1 and d['sources']['level'].get('formula') == 1
          and d['sources']['chapter'].get('khaali') == 1 and d['total']['full'] == 1, (d['sources'], d['total']))

    first = {c['_id']: c['card'] async for c in T.tejas_yaad_cards.find({}, {'card': 1})}
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    again = {c['_id']: c['card'] async for c in T.tejas_yaad_cards.find({}, {'card': 1})}
    check('again: a second press changes nothing (same cards, nothing reused twice)', r.json()['got'] == {'cards': 7, 'changed': 0, 'reused': 0} and again == first, r.json().get('got'))

    await T.tejas_yaad_cards.update_one({'locations.question_id': 'TEST_A1-q1'}, {'$set': {'owner_fields': {'level': 'Hard', 'path': {
        'chapter': 'TEST Owner chapter', 'topic': 'Owner topic', 'subtopic': 'Owner sub'}}}})
    await T.tejas_yaad_cards.update_one({'locations.question_id': 'TEST_hc1'}, {'$set': {'ai_fields': {'level': 'extremely_hard', 'tags': FP,
                                                                                                        'path': {'chapter': 'TEST Different', 'topic': 'Wrong'}}}})
    await T.tejas_yaad_cards.update_one({'locations.question_id': 'TEST_CH1-q3'}, {'$set': {'ai_fields': {'path': {'chapter': 'TEST Kinematics', 'topic': 'Projectile',
                                                                                                                  'subtopic': 'Range'}}}})
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    a1 = (await card_of('TEST_A1-q1')).get('card') or {}
    check('owner first: the owner level and path beat the sheet and the formula', a1.get('level') == {'value': 'hard', 'from': 'owner'}
          and a1['path']['value']['chapter'] == 'TEST Owner chapter' and a1['path']['from']['topic'] == 'owner' and r.json()['got']['changed'] == 3, (a1, r.json().get('got')))
    hc = (await card_of('TEST_hc1')).get('card') or {}
    check('AI fills only the empty: tags filled; the sheet level and chapter stay; a topic of another chapter is not taken',
          hc.get('tags', {}).get('from') == 'ai:Yaad' and hc.get('level') == {'value': 'hard', 'from': 'sheet:High Chance'}
          and hc['path']['value'] == {'chapter': 'TEST Optics', 'topic': '', 'subtopic': ''} and hc.get('missing') == ['path'], hc)
    ch3 = (await card_of('TEST_CH1-q3')).get('card') or {}
    check('AI over the website label: same chapter, topic and subtopic filled', ch3.get('path', {}).get('value') == {'chapter': 'TEST Kinematics', 'topic': 'Projectile',
          'subtopic': 'Range'}, ch3.get('path'))
    check('sources: still unchanged after three presses', await snapshot() == before)
    check('no money: still no model call', not CALLS, len(CALLS))
    au = await T.tejas_audits.count_documents({'action': 'Matched Yaad cards filled'})
    check('audit: each press written', au == 3, au)
    r = await own.get('/api/admin/matched/yaad')
    check('Yaad screen as before: opens, its own counts unchanged', r.status_code == 200 and {x['section']: x['cards'] for x in r.json()['sections']} ==
          {k: v for k, v in want.items()}, r.text[:300])
    # pocket 3: the owner opens a card
    r = await own.get('/api/admin/matched/yaad/cards/list')
    check('list: all 7 cards, one page', r.status_code == 200 and r.json()['total'] == 7 and len(r.json()['items']) == 7 and r.json()['pages'] == 1, r.text[:300])
    r = await own.get('/api/admin/matched/yaad/cards/list', params={'section': 'Chapter-wise'})
    check('list: by section', r.json()['total'] == 2, r.json())
    r = await own.get('/api/admin/matched/yaad/cards/list', params={'state': 'full'})
    check('list: only the full ones', r.json()['total'] == 1 and all(x['state'] == 'full' for x in r.json()['items']), r.json())
    r = await own.get('/api/admin/matched/yaad/cards/list', params={'q': 'convex LENS'})
    sid = (await card_of('TEST_PYQ1-q1'))['_id']
    check('list: by words (any case) finds the shared card', [x['id'] for x in r.json()['items']] == [sid], r.json())
    r = await own.get('/api/admin/matched/yaad/cards/list', params={'q': sid})
    check('list: by Yaad id', [x['id'] for x in r.json()['items']] == [sid], r.json())
    check('list: a wrong state is refused', (await own.get('/api/admin/matched/yaad/cards/list', params={'state': 'x'})).status_code == 422)
    aid = (await card_of('TEST_A1-q1'))['_id']
    r = await own.get('/api/admin/matched/yaad/cards/' + aid)
    v = r.json()
    check('card: facts, every field with its source, names from the pack', r.status_code == 200 and v['facts'] == {'subject': 'Physics', 'type': 'mcq', 'answer': ['B'], 'pictures': False}
          and v['card']['level']['from'] == 'owner' and v['names']['tags']['F1'] == 'Concept' and v['names']['levels']['easy'] == 'Easy' and len(v['names']['scores']) == 22, r.text[:400])
    r = await own.get('/api/admin/matched/yaad/cards/' + sid)
    check('card: every place it sits', sorted(x['section'] for x in r.json()['locations']) == ['Chapter-wise', 'PYQ'], r.text[:300])
    check('card: unknown id 404, bad id 422', (await own.get('/api/admin/matched/yaad/cards/Y' + '0' * 20)).status_code == 404
          and (await own.get('/api/admin/matched/yaad/cards/abc')).status_code == 422)
    check('card: student 403', (await riya.get('/api/admin/matched/yaad/cards/' + aid)).status_code == 403
          and (await riya.get('/api/admin/matched/yaad/cards/list')).status_code == 403)
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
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
