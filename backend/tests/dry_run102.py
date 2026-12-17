"""TEST-ONLY Phase 102 K (REQ-634, Q-81, JRN-556): the first-real-paper dry run on a disposable NEET DB with a TEST copy of an owner-style PDF
(tests/neet_pdf_maker33 'base': 180 questions, 45 × P / C / B / Z, printed key). Storage mocked in memory, no AI.
upload → content check (pass) → a slip in the marking rule (−1 → 0): the check names it and Live is refused (the mock is held, nothing goes
live) → fix the rule → check passes → Live → two TEST students sit → the owner corrects 2 keys (Q2 bonus, Q3 new option) → regrade →
every score equals the hand-computed value, before and after, and the student sees the corrected result.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/dry_run102.py   → memory/neetlive/DRY_RUN_P102.json"""
import asyncio, json, os, sys, time
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, mkstaff, check, RESULTS, drain  # noqa: E402
from reader_neet_iso33 import read  # noqa: E402
from publish_neet_iso35 import student, sit, status, types  # noqa: E402
from tejas import structure, exam_site  # noqa: E402

OUT = {}


def J(r):
    d = r.json()
    return d.get('data', d) if isinstance(d, dict) and 'data' in d and 'error' in d else d


def hand(qs, answers, key, bonus=()):
    """+4 right, −1 wrong, 0 blank; a bonus question +4 to everyone."""
    total = 0
    for q in qs:
        if q['id'] in bonus:
            total += 4
        elif answers.get(q['id']):
            total += 4 if answers[q['id']] == key[q['id']] else -1
    return total


async def rules_put(own, bid, mid, **change):
    m = await H.TDB.tejas_book_mocks.find_one({'_id': mid})
    r = await own.put(f'/api/admin/books/{bid}/mocks/{mid}/rules', json={'revision': m['revision'], 'rules': {**m['rules'], **change}})
    await drain(400)
    return r


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own102k')
    t0 = time.perf_counter()
    base = await read(own, 'base', 'NEET Dry Run Mock 1'); bid, mid = base['b']['id'], base['mocks'][0]['_id']
    r1 = J(await own.get(f'/api/admin/content-check/sets/{mid}'))
    check('K upload: the owner-style PDF is read into one mock of 180 questions, and the content check passes every line', r1['ok'] and len(base['qs']) == 180,
          [(c['key'], c['line']) for c in r1['checks'] if not c['ok']])
    slip = await rules_put(own, bid, mid, wrong=0, note='TEST: marking typed wrong by mistake')
    r2 = J(await own.get(f'/api/admin/content-check/sets/{mid}'))
    bad = next(c for c in r2['checks'] if c['key'] == 'marking')
    for _ in range(3):
        if (await H.TDB.tejas_book_mocks.find_one({'_id': mid}))['state'] == 'ready':
            break
        await drain(300)
    live1 = await status(own, 'book_mock', mid, 'live')
    await drain(400)
    m = await H.TDB.tejas_book_mocks.find_one({'_id': mid})
    check('K check: a marking slip (−1 → 0) fails "marking" in Hinglish, and Live is refused: nothing published, the mock is held with the reason',
          slip.status_code == 200 and not r2['ok'] and not bad['ok'] and '+4 / -1' in bad['line'] and not m.get('set_id') and not await H.TDB.tejas_sets.find_one({'book_import_id': bid, 'status': 'published'})
          and m.get('state') == 'held' and any('Live nahi hua' in i and '+4 / -1' in i for i in m.get('issues') or []),
          (slip.status_code, bad['line'][:90], m.get('state'), (m.get('issues') or [])[:1], live1.text[:200]))
    fix = await rules_put(own, bid, mid, wrong=-1, note='TEST: marking fixed to +4 / -1')
    for _ in range(3):
        if (await H.TDB.tejas_book_mocks.find_one({'_id': mid}))['state'] == 'ready':
            break
        await drain(300)
    r3 = J(await own.get(f'/api/admin/content-check/sets/{mid}'))
    check('K fix: the rule is fixed through the upload\'s own rules door, and the check passes again', fix.status_code == 200 and r3['ok'], [(c['key'], c['line']) for c in r3['checks'] if not c['ok']])
    live = await status(own, 'book_mock', mid, 'live')
    m = await H.TDB.tejas_book_mocks.find_one({'_id': mid}); sid = m.get('set_id')
    s = await H.TDB.tejas_sets.find_one({'id': sid}) or {}
    check('K publish: Live, 180 questions, NEET UG +4 / −1, max 720', live.status_code == 200 and s.get('status') == 'published' and len(s.get('questions', [])) == 180
          and s['rules']['correct'] == 4 and s['rules']['wrong'] == -1, (live.text[:200], s.get('status')))
    qs = s['questions']
    key = {q['id']: q['answer'] for q in qs}
    stu, other = await student('DRY1'), await student('DRY2')
    cat = J(await stu.get('/api/exam-navigation/neet-ug/catalogue', params={'kind': 'mocks'}))
    check('K student: a TEST student sees the paper in Mock Tests', sid in json.dumps(cat))
    pick_a = lambda q: q['answer'] if q['number'] % 2 else None   # noqa: E731
    pick_b = lambda q: (q['answer'] if q['number'] <= 100 else 'ABCD'[('ABCD'.index(q['answer']) + 1) % 4]) if q['number'] <= 120 else None   # noqa: E731
    _, aid, _ = await sit(stu, sid, qs, pick_a)
    _, bid2, _ = await sit(other, sid, qs, pick_b)
    ans_a = {q['id']: pick_a(q) for q in qs}; ans_b = {q['id']: pick_b(q) for q in qs}
    A = (await H.TDB.tejas_attempts.find_one({'id': aid}))['summary']['score']; B = (await H.TDB.tejas_attempts.find_one({'id': bid2}))['summary']['score']
    ha, hb = hand(qs, ans_a, key), hand(qs, ans_b, key)
    check('K score: both scores equal the hand-computed value (A 90 right = 360; B 100 right + 20 wrong = 380)', (A, B) == (ha, hb) == (360, 380), (A, B, ha, hb))
    q2 = next(q for q in qs if q['number'] == 2); q3 = next(q for q in qs if q['number'] == 3)
    new3 = 'ABCD'[('ABCD'.index(q3['answer']) + 1) % 4]
    keep = list(exam_site.SITE.get('released_holds') or [])
    exam_site.SITE['released_holds'] = list(set(keep + ['publication', 'regrade']))
    try:
        r = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': q2['id'], 'disposition': 'bonus_all'}, {'question_id': q3['id'], 'disposition': 'standard', 'answer': new3}],
                                                                     'note': 'TEST: final key'})
        await drain(400)
    finally:
        exam_site.SITE['released_holds'] = keep
    key2 = {**key, q3['id']: new3}
    A2 = (await H.TDB.tejas_attempts.find_one({'id': aid}))['summary']['score']; B2 = (await H.TDB.tejas_attempts.find_one({'id': bid2}))['summary']['score']
    ha2, hb2 = hand(qs, ans_a, key2, {q2['id']}), hand(qs, ans_b, key2, {q2['id']})
    check('K regrade: after the key correction every score equals the hand-computed value exactly (0 differences)', r.status_code == 200 and (A2, B2) == (ha2, hb2), (r.status_code, A2, B2, ha2, hb2))
    res = J(await stu.get(f'/api/attempts/{aid}/results'))
    check('K student sees the corrected result (latest key) and the note naming the changed questions',
          (res.get('summary') or {}).get('score') == ha2 and any('Physics Q2' in (g.get('note') or '') for g in res.get('grade_versions', [])), ((res.get('summary') or {}).get('score'), str(res.get('grade_versions'))[:160]))
    OUT.update(scores_before={'A': [A, ha], 'B': [B, hb]}, scores_after={'A': [A2, ha2], 'B': [B2, hb2]}, differences=int((A, B) != (ha, hb)) + int((A2, B2) != (ha2, hb2)),
               seconds=round(time.perf_counter() - t0, 1))
    Path('/app/memory/neetlive/DRY_RUN_P102.json').write_text(json.dumps(OUT, indent=1))
    print('DRYRUN', json.dumps(OUT))
    print(f'TOTAL {len(RESULTS)} PASS {sum(1 for r in RESULTS if r[1])} FAIL {sum(1 for r in RESULTS if not r[1])}', flush=True)


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)


if __name__ == '__main__':
    asyncio.run(run())
