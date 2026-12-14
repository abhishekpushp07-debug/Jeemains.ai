"""TEST-ONLY iteration 245 (testing agent): edge checks for JEE Main chapter-wise time by ratio (tejas/chapter_time.py) and the
chapter-book organiser path (tejas/chapter_books.process_book), on a throw-away isolated DB (dropped at the end).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/chapter_time_edge_245.py
Lines starting INFO are behaviour notes (not counted as checks).
"""
import asyncio, sys, time, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice_iso229 import H, T, check, RESULTS, qset, staff, RULES  # noqa: E402
from tejas import chapter_time as CT, chapter_books, live_window  # noqa: E402

SETS = T.tejas_sets
BOOKS = T.tejas_chapter_books


async def doc(sid):
    return await SETS.find_one({'id': sid}, {'_id': 0, 'questions': 0})


def fake_result(exam, subject, counts, minutes=60):
    chapters = []
    for n, k in enumerate(counts, 1):
        qs = [{'number': i, 'q_refs': [{'page': 1, 'rect': [0, 0, 10, 10]}], 's_refs': [], 'type': 'mcq', 'options': {'A': 'a', 'B': 'b', 'C': 'c', 'D': 'd'},
               'answer': 'A', 'text': f'TEST cq{i}', 'subject': subject} for i in range(1, k + 1)]
        chapters.append({'number': n, 'title': f'TEST_245 {subject} ch{n}', 'questions': qs, 'verification': {'key_checks_agree': True},
                         'start_page': 1, 'end_page': 2, 'key_page': 3})
    return {'exam': exam, 'subject': subject, 'pages': 3, 'minutes': minutes, 'solution_kind': 'answer_key_only', 'chapters': chapters}


async def upload(c, result, section_id=None):
    async def fake(*a, **k):
        return result
    real = chapter_books.organise_pdfs
    chapter_books.organise_pdfs = fake
    try:
        raw = b'%PDF-1.4\n' + uuid.uuid4().hex.encode() + b'\n%%EOF'
        data = {'request_id': str(uuid.uuid4()), **({'section_id': section_id} if section_id else {})}
        r = await c.post('/api/studio/chapter-books', data=data, files={'file': ('TEST_245.pdf', raw, 'application/pdf')})
        assert r.status_code == 202, r.text[:300]
        bid = r.json()['id']
        for _ in range(40):
            b = await BOOKS.find_one({'id': bid})
            if b and b.get('status') in ('ready', 'failed'):
                break
            await asyncio.sleep(0.25)
        return b, await SETS.find({'chapter_book_id': bid}, {'_id': 0, 'questions': 0}).sort('chapter_number', 1).to_list(20)
    finally:
        chapter_books.organise_pdfs = real


async def main():
    assert not H.leftover_real_handles()
    from tejas import structure
    await structure.seed()
    owner = await staff('owner')

    # --- 1. organiser path: JEE Main book -> per-chapter ratio minutes + mark; BITSAT book -> book-level minutes, no mark
    b, ss = await upload(owner, fake_result('JEE Main', 'Physics', [50, 16, 75]))
    check('organiser JEE Main Physics book ready', b and b.get('status') == 'ready', (b or {}).get('message'))
    check('organiser JEE Main chapters get own ratio minutes 50->120, 16->39, 75->180 (cap)',
          [s['rules']['minutes'] for s in ss] == [120, 39, 180], [s['rules']['minutes'] for s in ss])
    check('organiser JEE Main sets carry minutes_rule=ratio-v1 and no minutes_before_rule',
          ss and all(s.get('minutes_rule') == 'ratio-v1' and 'minutes_before_rule' not in s for s in ss), [(s.get('minutes_rule'), s.get('minutes_before_rule')) for s in ss])
    print(f"INFO book-level minutes stored on JEE Main book = {b.get('minutes')} (UI ChapterBookStudio shows this as '{b.get('minutes')} min')")
    bm, ms = await upload(owner, fake_result('JEE Main', 'Mathematics', [10, 50]))
    check('organiser JEE Main Maths 10->32, 50->160', [s['rules']['minutes'] for s in ms] == [32, 160], [s['rules']['minutes'] for s in ms])
    bb, bs = await upload(owner, fake_result('BITSAT', 'Physics', [50, 16], minutes=60))
    check('organiser BITSAT chapters keep book-level 60 and have no minutes_rule',
          bs and all(s['rules']['minutes'] == 60 and 'minutes_rule' not in s for s in bs), [(s['rules']['minutes'], s.get('minutes_rule')) for s in bs])
    revs = {s['id']: s['revision'] for s in ss + ms + bs}
    n = await CT.apply_ratio()
    after = {s['id']: (await doc(s['id']))['revision'] for s in ss + ms + bs}
    check('startup step does not re-touch organiser-made sets (0 changed, revisions same)', n == 0 and after == revs, (n, revs, after))

    # --- 2. concurrency: two runs at once never double-increment revision
    rows = [qset(f'TEST_CC{i}', 'Chemistry', 40 + i, 20, 5) for i in range(30)]
    await SETS.insert_many(rows)
    a, b2 = await asyncio.gather(CT.apply_ratio(), CT.apply_ratio())
    docs = [await doc(f'TEST_CC{i}') for i in range(30)]
    check('two concurrent runs: total changed == 30 (no double count)', a + b2 == 30, (a, b2))
    check('two concurrent runs: every revision exactly 2, minutes 40, before 60',
          all(d['revision'] == 2 and d['rules']['minutes'] == 40 and d['minutes_before_rule'] == 60 for d in docs),
          [(d['revision'], d['rules']['minutes'], d.get('minutes_before_rule')) for d in docs[:3]])

    # --- 3. scope: other exams / non-chapter JEE tests untouched; subject inference
    t = time.time()
    others = [qset('TEST_X_CUSTOM', 'Physics', 1, 50, 0, exam='CUSTOMX'),
              qset('TEST_X_BIT', 'Mathematics', 1, 50, 0, exam='BITSAT'),
              {**qset('TEST_X_MOCK', 'Physics', 1, 50, 0), 'test_kind': 'mock'}]
    others[2].pop('chapter_book_id')
    gen = qset('TEST_X_GEN', 'Chemistry', 2, 10, 0)
    gen['chapter_subject'] = 'General'
    gen['questions'] += [{**q, 'id': q['id'] + 'p', 'subject': 'Physics'} for q in qset('TEST_tmp', 'Physics', 3, 4, 0)['questions']]
    await SETS.insert_many(others + [gen])
    await CT.apply_ratio()
    got = {s: (await doc(s))['rules']['minutes'] for s in ('TEST_X_CUSTOM', 'TEST_X_BIT', 'TEST_X_MOCK')}
    check('custom exam / BITSAT chapter / JEE Main mock untouched (60)', got == {'TEST_X_CUSTOM': 60, 'TEST_X_BIT': 60, 'TEST_X_MOCK': 60}, got)
    g = await doc('TEST_X_GEN')
    check("chapter_subject 'General' -> majority question subject Chemistry: 14 q x 1.6 = 22.4 -> 23", g['rules']['minutes'] == 23, g['rules']['minutes'])

    # --- 4. a JEE Main mock with chapter_book_id: None (structure.py treats it as a MOCK) must not be retimed
    nm = {**qset('TEST_X_NULLBOOK', 'Physics', 1, 50, 0), 'test_kind': 'mock', 'chapter_book_id': None}
    await SETS.insert_one(nm)
    await CT.apply_ratio()
    d = await doc('TEST_X_NULLBOOK')
    check('JEE Main mock with chapter_book_id=None not retimed (structure.CHAPTER_FILTER excludes None)', d['rules']['minutes'] == 60,
          (d['rules']['minutes'], d.get('minutes_rule')))

    # --- 5. robustness: one malformed set (no rules) must not stop the others
    bad = qset('TEST_X_BAD', 'Physics', 5, 10, 0)
    bad.pop('rules')
    good = qset('TEST_X_GOOD', 'Physics', 6, 10, 0)
    await SETS.insert_many([bad, good])
    err = None
    try:
        await CT.apply_ratio()
    except Exception as e:  # noqa: BLE001
        err = repr(e)
    gd = await doc('TEST_X_GOOD')
    check('malformed set (no rules) does not raise / block the rest', err is None and gd['rules']['minutes'] == 24, (err, gd['rules']['minutes']))
    await SETS.delete_one({'id': 'TEST_X_BAD'})
    await CT.apply_ratio()

    # --- 6. owner edits a ruled set by hand via the real route -> never overwritten
    # (chapter-book sets are frozen by import_guard: 409 immutable_import, so a hand-written chapter test without chapter_book_id is used)
    hand = qset('TEST_CC_HAND', 'Chemistry', 99, 20, 5, status='draft')
    hand.pop('chapter_book_id')
    await SETS.insert_one(hand)
    await CT.apply_ratio()
    r = await owner.put('/api/studio/sets/TEST_CC0', json={'title': 'x' * 5})
    check('chapter-book set is frozen for hand edits (409 immutable_import)', r.status_code == 409, (r.status_code, r.text[:120]))
    p = await doc('TEST_CC_HAND')
    body = {'title': p['title'], 'exam': 'JEE Main', 'audience': 'all', 'rights_upload': True, 'rights_publish': True, 'rights_report': True,
            'rules': {**RULES, 'minutes': 70}, 'expected_revision': p['revision'], 'change_reason': 'TEST_245 owner sets time by hand'}
    r = await owner.put('/api/studio/sets/TEST_CC_HAND', json=body)
    check('owner PUT /api/studio/sets/{id} 200', r.status_code == 200, (r.status_code, r.text[:300]))
    n = await CT.apply_ratio()
    d = await doc('TEST_CC_HAND')
    check('hand-set 70 survives the startup step; minutes_rule kept', d['rules']['minutes'] == 70 and d.get('minutes_rule') == 'ratio-v1' and n == 0, (d['rules']['minutes'], d.get('minutes_rule'), n))

    # --- 7. server start runs it once per DB; a chapter test made later by another path (book_publish / smart_imports) keeps its time
    first = await CT.apply_ratio_once()
    later = {**qset('TEST_X_LATER', 'Physics', 9, 50, 0, rules={**RULES, 'minutes': 45}), 'auto_import_id': 'TEST_imp'}
    later.pop('chapter_book_id')
    await SETS.insert_one(later)
    again = await CT.apply_ratio_once()
    mark = await T.tejas_migrations.find_one({'_id': CT.DONE, 'state': 'done'})
    check('server start: once per DB (mark written), the later 45-min test kept at the next start',
          mark is not None and again == 0 and (await doc('TEST_X_LATER'))['rules']['minutes'] == 45, (first, again, mark, (await doc('TEST_X_LATER'))['rules']['minutes']))
    # --- 8. competition JEE Main chapter test keeps its published minutes and window
    comp = qset('TEST_X_COMP', 'Physics', 10, 50, 0, competition=True, start_at=t + 86400, end_at=t + 86400 + 3600)
    await SETS.insert_one(comp)
    await live_window.apply_to_upcoming()
    await CT.apply_ratio()
    c = await doc('TEST_X_COMP')
    check('competition chapter test left alone (minutes 60, window = 60, no mark)',
          c['rules']['minutes'] == 60 and 'minutes_rule' not in c and round((c['end_at'] - c['last_start_at']) / 60) == 60,
          (c['rules']['minutes'], c.get('minutes_rule'), (c['end_at'] - c['last_start_at']) / 60))
    check('no real DB handle touched', not H.leftover_real_handles())


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('harness completed without exception', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)  # the throw-away test DB only
        f = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(run())
