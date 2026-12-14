"""TEST-ONLY NeetLive Phase 75a: the NEET UG pack as Matched's home pack, and its cards (Matched › Exams, Yaad › "Card banao") with no AI
and no money. Throw-away isolated DB (dropped at the end); any model call fails the run. Proves: the home pack comes from the profile and no
other exam's pack loads; the Exams tab shows NEET UG pack v1 (P · C · B · Z, MCQ, single shift, 82 chapters, 10 tags, 21 scores, four
levels); one card per question across the series, PYQ, Chapter-wise, Mocks, High Chance and Score 650; MCQ only (a numerical or a
Mathematics question never makes a card); the levels summary; no NEET fact written in the engine's code; the build time per 1,000 cards.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/exam_neet_iso75.py
"""
import ast
import asyncio
import os
import re
import sys
import time
from pathlib import Path

os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import RESULTS, H, T, check, client, staff, student  # noqa: E402

from tejas import astra  # noqa: E402
from tejas import exam_pack as EP  # noqa: E402
from tejas import matched_rubric as R  # noqa: E402
from tejas import yaad_cards as Y  # noqa: E402

CALLS = []
astra._call = lambda *a, **k: CALLS.append(1) or (_ for _ in ()).throw(RuntimeError('TEST: no model call allowed'))
OPTS = {'A': '1', 'B': '2', 'C': '3', 'D': '4'}
ENGINE = ['exam_pack.py', 'exam_cards.py', 'card_fields.py', 'card_join.py', 'card_student.py', 'card_api.py', *[f'yaad_{x}.py' for x in
          ('cards', 'edit', 'fill', 'padhai', 'read', 'sheet', 'sync')], 'matched_rubric.py', 'matched_sources.py', 'matched_pack.py', 'matched_store.py']
NEET_WORDS = re.compile(r"Botany|Zoology|neet-ug|NEET")


def q(qid, n, subject, text, kind='mcq', topic=''):
    return {'id': qid, 'number': n, 'subject': subject, 'type': kind, 'text': text, 'options': OPTS if kind == 'mcq' else {}, 'answer': 'B' if kind == 'mcq' else '5',
            'topic': topic, 'disposition': 'standard'}


def tset(sid, title, kind, qs, **extra):
    t = time.time() - 3600
    return {'id': sid, 'title': title, 'display_title': title, 'exam': 'NEET UG', 'status': 'published', 'test_kind': kind, 'published_at': t, 'created_at': t,
            'questions': qs, **extra}


async def seed():
    shared = 'QA NEET a plant cell wall is made mainly of which substance?'
    await T.tejas_sets.insert_many([
        tset('TEST_SER1', 'QA All India NEET day 1', 'mock', [q('TEST_SER1-q1', 1, 'Physics', 'QA NEET series lens question'),
                                                             q('TEST_SER1-q2', 2, 'Zoology', 'QA NEET series frog heart')], series_id='all-india-neet-2026-27'),
        tset('TEST_PYQ1', 'QA NEET 2025', 'pyq', [q('TEST_PYQ1-q1', 1, 'Botany', shared), q('TEST_PYQ1-q2', 2, 'Chemistry', 'QA NEET mole concept')]),
        tset('TEST_CH1', 'QA Cell chapter', 'chapter', [q('TEST_CH1-q1', 1, 'Botany', shared), q('TEST_CH1-q3', 2, 'Botany', 'QA NEET mitochondria', topic='Cell organelles')]),
        tset('TEST_MK1', 'QA NEET mock 1', 'mock', [q('TEST_MK1-q1', 1, 'Zoology', 'QA NEET mock kidney'), q('TEST_MK1-q2', 2, 'Physics', 'QA NEET numerical row', kind='integer'),
                                                    q('TEST_MK1-q3', 3, 'Mathematics', 'QA a Mathematics question on a NEET paper')]),
        tset('TEST_HID', 'TEST draft paper', 'pyq', [q('TEST_HID-q1', 1, 'Physics', 'QA hidden question')]),
        {**tset('TEST_JEE', 'QA JEE paper', 'pyq', [q('TEST_JEE-q1', 1, 'Physics', 'QA a JEE Main paper question')]), 'exam': 'JEE Main'}])
    await T.tejas_hc_settings.update_one({'_id': 'neet-ug'}, {'$set': {'open': {'Botany': True}}}, upsert=True)
    await T.tejas_hc_items.insert_many([
        {'_id': 'TEST_hc1', 'id': 'TEST_hc1', 'subject': 'Botany', 'removed': False, 'chapter': 'Plant Kingdom', 'source_number': 1, 'added_at': time.time(),
         'question': q('x1', 1, 'Botany', 'QA NEET high chance algae question')},
        {'_id': 'TEST_hc2', 'id': 'TEST_hc2', 'subject': 'Zoology', 'removed': False, 'chapter': 'Animal Kingdom', 'source_number': 1, 'added_at': time.time(),
         'question': q('x2', 1, 'Zoology', 'QA NEET closed subject question')}])
    await T.tejas_choice_papers.insert_one({'id': 'TEST_s650', 'test_kind': 'score200', 'user_id': None, 'open': True, 'title': 'Score 650 Bloodline 1', 'created_at': time.time(),
                                            'score200': {'kind': 'original', 'series': 'bloodline'}, 'questions': [q('TEST_s650-q1', 1, 'Chemistry', 'QA NEET limiting reagent')]})


async def main():
    check('home pack from the profile: neet-ug', EP.home() == 'neet-ug' and R.EXAM == 'neet-ug', EP.home())
    check('only the home pack is listed (no JEE Main, no BITSAT)', EP.ids() == ['neet-ug'], EP.ids())
    refused = []
    for other in ('jee-main', 'bitsat'):
        try:
            EP.load(other)
        except EP.PackError:
            refused.append(other)
    check('no JEE pack loads on NeetLive (jee-main and bitsat refused)', refused == ['jee-main', 'bitsat'], refused)
    from tejas import matched_sources as MS
    check('MCQ only: the AITS rubric knows only MCQ; a numerical row in an owner workbook is a format problem (plain words)',
          R.FORMATS == ('mcq',) and MS.typed('format', 'Numerical entry') == (None, 'format') and MS.typed('format', 'Single-correct MCQ') == ('mcq', None)
          and 'MCQ' in MS.SAY['format'] and 'Mathematics' not in MS.SAY['subject'], (R.FORMATS, MS.SAY['format'], MS.SAY['subject']))
    check('AITS ids from the profile: 50 mocks x 180, Q in three digits', (R.MOCKS, R.PER_MOCK, R.aits_id(1, 1), R.parse_id('AITS-M50-Q180'), R.parse_id('AITS-M01-Q01'))
          == (50, 180, 'AITS-M01-Q001', (50, 180), None))
    found = []
    for name in ENGINE:
        text = (Path(H.__file__).resolve().parent.parent / 'tejas' / name).read_text(encoding='utf-8')
        docs = {n for node in ast.walk(ast.parse(text)) if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and ast.get_docstring(node)
                for n in range(node.body[0].lineno, node.body[0].end_lineno + 1)}   # what a docstring says is not a fact the code uses
        for n, line in enumerate(text.splitlines(), 1):
            if n not in docs and NEET_WORDS.search(line.split('#')[0]) and 'SITE_NAMES = {' not in line:
                found.append(f'{name}:{n}')
    check('no NEET fact written in the engine code (pack and profile only; the website-name map is the one listed line)', not found, found[:8])
    await seed()
    own, riya, anon = await staff('owner'), await student('9' + str(int(time.time() * 1000))[-9:]), client()
    check('door: anonymous 401, student 403 on Exams', (await anon.get('/api/admin/matched/exams')).status_code == 401
          and (await riya.get('/api/admin/matched/exams')).status_code == 403)
    r = await own.get('/api/admin/matched/exams')
    ex = r.json().get('exams') or []
    e = ex[0] if ex else {}
    check('Exams tab: one exam, NEET UG pack v1', r.status_code == 200 and len(ex) == 1 and e.get('id') == 'neet-ug' and e.get('name') == 'NEET UG' and e.get('version') == 1, ex)
    check('pack: P / C / B / Z, MCQ only, Single paper (NEET has no shifts; the field stays "shifts")', e.get('subjects') == ['Physics', 'Chemistry', 'Botany', 'Zoology'] and e.get('formats') == ['mcq']
          and e.get('shifts') == ['Single paper'], e)
    ch = e.get('chapters') or {}
    check('pack: 82 chapters (P 29 · C 21 · B 17 · Z 15) from the pack', sum(map(len, ch.values())) == 82 and [len(ch.get(s, [])) for s in e.get('subjects', [])] == [29, 21, 17, 15],
          {k: len(v) for k, v in ch.items()})
    check('pack: 10 tags, 21 scores, four levels Easy / Medium / Hard / Extremely hard', e.get('tags') == 10 and e.get('scores') == 21
          and [x['name'] for x in e.get('levels') or []] == ['Easy', 'Medium', 'Hard', 'Extremely hard'], (e.get('tags'), e.get('scores'), e.get('levels')))
    check("home exam: its cards are Yaad's (not a side store); reading is the owner's (Yaad › Padhai)", e.get('own_store') is False and e.get('reader') == 'on', e)
    r = await own.post('/api/admin/matched/exams/jee-main/cards')
    check('a JEE Main build is refused (no such pack here)', r.status_code == 404, r.status_code)
    r = await own.post('/api/admin/matched/exams/neet-ug/cards')
    check("the home exam's Exams build points to Yaad (409, plain words)", r.status_code == 409 and 'NEET UG ke card Matched › Yaad' in r.text, r.text[:200])
    r = await own.get('/api/admin/matched/yaad/cards')
    check('Yaad cards: the screen opens on the NEET pack with nothing built', r.status_code == 200 and r.json()['total']['cards'] == 0 and r.json()['pack']['id'] == 'neet-ug', r.text[:300])
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    d = r.json()
    rows = {x['section']: x for x in d.get('sections') or []}
    check('Card banao: 200, bina AI, bina paisa', r.status_code == 200 and 'bina paisa' in d.get('message', ''), r.text[:300])
    want = {'Series': 2, 'PYQ': 2, 'Chapter-wise': 2, 'Mocks': 1, 'High Chance': 1, 'Bloodline': 1, 'Wing Fire': 0}
    check('one card per question in every section (Series, PYQ, Chapter-wise, Mocks, High Chance, Score 650)', {k: rows.get(k, {}).get('cards') for k in want} == want, rows)
    check('8 cards in all: the shared question once; no TEST paper, closed subject, JEE paper, numerical or Mathematics card', d['total']['cards'] == 8, d['total'])
    shared = await T.tejas_yaad_cards.find_one({'locations.question_id': 'TEST_PYQ1-q1'}) or {}
    check('the same question in PYQ and Chapter-wise is one card with both places', sorted(x['section'] for x in shared.get('locations') or []) == ['Chapter-wise', 'PYQ'])
    bad = await T.tejas_yaad_cards.count_documents({'$or': [{'type': {'$ne': 'mcq'}}, {'subject': {'$nin': list(Y.SUBJECTS)}}, {'exam': {'$ne': 'neet-ug'}}]})
    check('every card: MCQ, a NEET subject, exam neet-ug (no numerical field to fill)', bad == 0 and set(Y.SUBJECTS) == {'Physics', 'Chemistry', 'Botany', 'Zoology'}, bad)
    check('no money: no model call at all', not CALLS, len(CALLS))
    s = (await own.get('/api/admin/matched/yaad/cards')).json()
    check('top summary: cards per section, the pack and its levels', s['total']['cards'] == 8 and s['pack']['id'] == 'neet-ug' and isinstance(s.get('sections'), list), list(s))
    again = (await own.post('/api/admin/matched/yaad/cards/build', json={})).json()
    check('a second Card banao changes nothing', again['total']['cards'] == 8 and again['got']['changed'] == 0, again['got'])
    big = [tset(f'TEST_BIG{m}', f'QA NEET big mock {m}', 'mock', [q(f'TEST_BIG{m}-q{n}', n, R.SUBJECTS[(n - 1) // 45], f'QA NEET timing m{m} q{n} words {m * 1000 + n}')
                                                               for n in range(1, 181)]) for m in range(1, 7)]
    await T.tejas_sets.insert_many(big)
    t0 = time.perf_counter()
    r = await own.post('/api/admin/matched/yaad/cards/build', json={})
    took = time.perf_counter() - t0
    made = r.json()['total']['cards'] - 8
    per = took / made * 1000 if made else None
    print(f'  BUILD {made} new cards in {took:.2f} s = {per:.2f} s per 1,000 cards')
    check('build time per 1,000 cards measured (1,080 new cards)', made == 1080 and per is not None, (made, per))
    check('still no model call', not CALLS)


async def run():
    try:
        await main()
    except Exception as e:
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
