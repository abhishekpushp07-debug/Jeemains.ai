"""TEST-ONLY Phase 46a (REQ-358/359, JRN-334; T1 + T2) on a disposable isolated NEET database.
A 180-question NEET TEST paper (45 per subject, +4 / −1), two TEST students submit, the owner's Key sudhaaro gives Physics Q2 `bonus_all`
and drops Chemistry Q50. Then on every surface the DEFAULT (no version asked) is the latest key and "Original score" stays reachable:
result, analysis, the A4 PDF, My Tests, leaderboard, class stats; subject maximums show the dropped question (Chemistry 176, total 716).
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/key_latest_iso46.py
"""
import asyncio, os, sys, time, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, check, RESULTS, mkstaff, drain  # noqa: E402
from publish_neet_iso35 import sit, student  # noqa: E402
from tejas import structure, exam_site  # noqa: E402
import fitz  # noqa: E402

SUBJ = ['Physics', 'Chemistry', 'Botany', 'Zoology']
OUT = {}


def unwrap(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def paper():
    sid = 'TEST_K46_' + uuid.uuid4().hex[:6]
    qs = [{'id': str(uuid.uuid4()), 'number': n, 'type': 'mcq', 'subject': SUBJ[(n - 1) // 45], 'section': SUBJ[(n - 1) // 45],
           'options': {k: f'{k} option' for k in 'ABCD'}, 'answer': 'ABCD'[n % 4], 'text': f'TEST NEET Q{n}', 'solution': 'TEST solution'} for n in range(1, 181)]
    rules = {'minutes': 180, 'correct': 4, 'wrong': -1, 'skipped': 0, 'navigation': 'free', 'numeric_policy': 'integer_exact', 'solution_release': 'after_submit'}
    await H.TDB.tejas_sets.insert_one({'id': sid, 'status': 'published', 'audience': 'all', 'title': 'TEST NEET K46 paper', 'version': 1, 'revision': 1, 'created_at': time.time(),
                                      'exam': 'NEET UG', 'catalog_section_id': 'neet-ug:mocks', 'test_kind': 'mock', 'questions': qs, 'rules': rules,
                                      'source': 'TEST', 'attribution': 'TEST', 'rights_confirmed': True})
    return sid, qs


def score(x):
    return (x.get('summary') or {}).get('score')


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'own46')
    sid, qs = await paper()
    a, b = await student('K46A'), await student('K46B')
    _, aid, _ = await sit(a, sid, qs, lambda q: ('ABCD'[(q['number'] + 1) % 4] if q['number'] == 50 else q['answer']) if q['number'] <= 90 and q['number'] != 2 else None)   # 88 right, Q2 blank, Q50 wrong = 351
    _, bid, _ = await sit(b, sid, qs, lambda q: q['answer'] if q['number'] <= 100 else None)                      # 100 right = 400
    await drain(300)
    ra, rb = score(unwrap(await a.get(f'/api/attempts/{aid}/results'))), score(unwrap(await b.get(f'/api/attempts/{bid}/results')))
    check('set-up: two TEST students scored 351 and 400', (ra, rb) == (351, 400), (ra, rb))
    exam_site.SITE['released_holds'] = ['publication', 'regrade']
    q2, q50 = qs[1], qs[49]
    r = await own.post(f'/api/admin/key-corrections/{sid}', json={'changes': [{'question_id': q2['id'], 'disposition': 'bonus_all'}, {'question_id': q50['id'], 'disposition': 'dropped'}],
                                                                  'note': 'TEST: NTA final key.'})
    await drain(400)
    check('set-up: the Key sudhaaro is saved (bonus Physics Q2, drop Chemistry Q50)', r.status_code == 200, r.text[:200])
    # A: Q2 blank → +4; Q50 wrong (−1) → dropped (0): 351 + 4 + 1 = 356 out of 716.  B: Q2 right +4 stays; Q50 right → dropped: 396 out of 716.
    want_a, want_b = 356, 396
    res = unwrap(await a.get(f'/api/attempts/{aid}/results'))
    OUT['result_default'] = {'score': score(res), 'maximum': (res.get('summary') or {}).get('maximum'), 'version': res.get('score_version')}
    check('T1 result: the default score is the latest key (A 356 / 716)', score(res) == want_a and (res.get('summary') or {}).get('maximum') == 716, OUT['result_default'])
    org = unwrap(await a.get(f'/api/attempts/{aid}/results', params={'score_version': 'original'}))
    check('T1 result: "Original score" stays reachable (360 / 720) and the versions are listed', score(org) == 351 and res.get('grade_versions'), (score(org), len(res.get('grade_versions') or [])))
    print('SUMMARY', {k: (v if not isinstance(v, (list, dict)) else str(v)[:300]) for k, v in (res.get('summary') or {}).items()}, flush=True)
    sj = (res.get('summary') or {}).get('subjects') or res.get('subjects') or []
    subj = {k: v for k, v in sj.items()} if isinstance(sj, dict) else {s.get('subject') or s.get('name'): s for s in sj}
    OUT['subjects'] = {k: (v.get('score'), v.get('maximum')) for k, v in subj.items()}
    check('T2 subject maximums show the dropped question (Chemistry 176, the others 180)', OUT['subjects'].get('Chemistry', (0, 0))[1] == 176
          and all(OUT['subjects'].get(s, (0, 0))[1] == 180 for s in ('Physics', 'Botany', 'Zoology')), OUT['subjects'])
    an = unwrap(await a.get(f'/api/attempts/{aid}/analysis'))
    s_an = (an.get('overview') or {}).get('score')
    OUT['analysis_default'] = {'score': s_an, 'version': an.get('score_version')}
    check('T1 analysis: the default is the latest key', s_an == want_a, OUT['analysis_default'])
    an_o = unwrap(await a.get(f'/api/attempts/{aid}/analysis', params={'score_version': 'original'}))
    check('T1 analysis: the original stays reachable', (an_o.get('overview') or {}).get('score') == 351, (an_o.get('overview') or {}).get('score'))
    an_subj = {x.get('name'): x.get('maximum') for x in ((an.get('performance') or {}).get('subjects') or [])}
    check('T2 analysis subject maximums show the dropped question', an_subj.get('Chemistry') == 176, an_subj)
    pdf = await a.get(f'/api/attempts/{aid}/analysis/report.pdf')
    text = ''
    if pdf.status_code == 200 and pdf.content[:4] == b'%PDF':
        d = fitz.open(stream=pdf.content, filetype='pdf'); text = ' '.join(p.get_text() for p in d)
    OUT['pdf'] = {'status': pdf.status_code, 'has_356': '356' in text, 'has_716': '716' in text}
    check('T1 A4 PDF: the default report carries the latest-key score (356 / 716)', OUT['pdf']['has_356'] and OUT['pdf']['has_716'], OUT['pdf'])
    mt = unwrap(await a.get('/api/attempts'))
    items = mt.get('items', mt) if isinstance(mt, dict) else mt
    mine = next((x for x in items if x.get('id') == aid), {})
    OUT['my_tests'] = (mine.get('summary') or {}).get('score', mine.get('score'))
    check('T1 My Tests: the card shows the latest-key score', OUT['my_tests'] == want_a, OUT['my_tests'])
    for _ in range(5):
        lb = unwrap(await b.get(f'/api/attempts/{bid}/leaderboard'))
        if lb.get('state') != 'preparing':
            break
        await drain(50); await asyncio.sleep(1)
    rows = [(x.get('rank'), x.get('score')) for x in (lb.get('rows') or lb.get('items') or [])]
    check('T1 leaderboard and rank follow the latest key (B 396 first, A 356 second)', rows[:2] == [(1, want_b), (2, want_a)], str(lb)[:240])
    ce = await H.TDB.tejas_class_entries.find_one({'attempt_id': aid}) or {}
    check('T1 class stats follow the latest key', ce.get('score') == want_a, ce.get('score'))
    # ---- Phase 54 C1: Compare with a friend (the paper's leaderboard) on the latest key
    hb = next((x.get('handle') or x.get('key') for x in (lb.get('rows') or lb.get('items') or []) if x.get('score') == want_b), None)
    await H.TDB.tejas_attempts.update_many({'id': {'$in': [aid, bid]}, 'competition_end': {'$exists': False}}, {'$set': {'competition_end': 1.0}})   # TEST: as if this paper had run live (closed long ago)
    fr = await a.get(f'/api/competitions/{sid}/compare/{hb}') if hb else None
    fc = (unwrap(fr) if fr is not None and fr.status_code == 200 else None) or {}
    print('friend compare', hb, fr.status_code if fr is not None else None, (fr.text[:300] if fr is not None and fr.status_code != 200 else ''))
    OUT['friend'] = {'handle': hb, 'you': (fc.get('you') or {}).get('score'), 'them': ((fc.get('compare') or {}).get('profile') or {}).get('score')}
    check('C1 Compare with a friend: you 356 (latest key), the friend 396 (latest key)', OUT['friend']['you'] == want_a and OUT['friend']['them'] == want_b, OUT['friend'])
    # ---- Phase 54 C1: Compare (cohort) on the latest key, the same basis as rank and the board
    ce2 = await H.TDB.tejas_cohort_entries.find_one({'attempt_id': aid}) or {}
    cd, co = unwrap(await a.get(f'/api/attempts/{aid}/cohort')), unwrap(await a.get(f'/api/attempts/{aid}/cohort', params={'score_version': 'original'}))
    OUT['cohort'] = {'entry': ce2.get('score'), 'default': cd.get('state'), 'original': co.get('state')}
    check('C1 Compare uses the latest key: the cohort row is 356 and the default view is not refused', ce2.get('score') == want_a and cd.get('state') != 'unavailable', OUT['cohort'])
    check('C1 asking Compare for the original says it uses the latest key', co.get('state') == 'unavailable' and 'latest key' in (co.get('reason') or ''), co.get('reason'))
    # ---- 46b: T5 untagged paper, T8 share picture address
    r404 = await a.get(f'/api/question-tags/{sid}'); rsoft = await a.get(f'/api/question-tags/{sid}', params={'soft': 1})
    check('T5 the tags lookup keeps its 404 for an untagged paper', r404.status_code == 404 and 'tags abhi nahi' in r404.text, r404.status_code)
    check('T5 the student screens ask softly: 200 "none" (no console error)', rsoft.status_code == 200 and unwrap(rsoft).get('none') is True and unwrap(rsoft).get('questions') == [], rsoft.text[:160])
    from tejas import analysis_pdf, site
    seen, real_line, real_host = [], analysis_pdf.address_line, site.host
    analysis_pdf.address_line = lambda d, font, lead, host, room, **k: (seen.append(host), real_line(d, font, lead, host, room, **k))[1]
    site.host = lambda: 'neet-mock-live--preview.preview.emergentagent.com'   # TEST: what the preview server's own address looks like
    try:
        png = await a.get(f'/api/attempts/{aid}/analysis/share.png')
    finally:
        analysis_pdf.address_line, site.host = real_line, real_host
    check('T8 the share picture prints the configured public address (neetlive.ai), never the preview host', png.status_code == 200 and png.content[:4] == b'\x89PNG'
          and seen and all(h == 'neetlive.ai' for h in seen), (png.status_code, seen))
    # iteration 402: the "Original score" view's files are the original ones when asked by name
    po = await a.get(f'/api/attempts/{aid}/analysis/report.pdf', params={'score_version': 'original'})
    to = ' '.join(p.get_text() for p in fitz.open(stream=po.content, filetype='pdf')) if po.content[:4] == b'%PDF' else ''
    check('T1 the A4 PDF asked for the original shows 351 / 720 (and not 716)', '351' in to and '720' in to and '716' not in to, (po.status_code, '351' in to, '720' in to, '716' in to))
    so, sl = await a.get(f'/api/attempts/{aid}/analysis/share.png', params={'score_version': 'original'}), await a.get(f'/api/attempts/{aid}/analysis/share.png')
    check('T1 the share picture follows the version asked (original ≠ latest picture)', so.status_code == 200 and sl.status_code == 200 and so.content != sl.content, (so.status_code, sl.status_code))
    check('no AI call', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)
    print('OUT', OUT, flush=True)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
