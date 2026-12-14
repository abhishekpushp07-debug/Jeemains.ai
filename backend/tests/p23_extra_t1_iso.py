"""TEST-ONLY T1 independent Phase 23 checks on a disposable DB (storage + AI mocked): misfire subject order, Score 650 home fields,
High Chance 422 via the API (200 ask, missing home subject in owner settings), timeline 200-batch, per-subject maxima, PDF Performance columns.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/p23_extra_t1_iso.py"""
import asyncio, json, os, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from analysis_fixture195 import student, analysis  # noqa: E402
from tejas import structure  # noqa: E402
import neet180_iso23 as N  # noqa: E402

DB = H.TDB
SUBJ = N.SUBJ
OUT = {}


def J(r):
    return N.J(r)


async def main():
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    qs = N.paper()
    sid = await mkset('T1X', exam='NEET UG', catalog_section_id='neet-ug:mocks', test_kind='mock', full_length=True, title='TEST T1 NEET Mock',
                      questions=qs, rules=dict(N.RULES), live_enabled=True)
    await structure.visibility(force=True)
    hero = await student()
    a, aid, codes = await N.sit(hero, sid, qs)
    # timeline: a full 200-event batch while active
    from tejas.timeline_models import MAX_BATCH
    t0 = (await DB.tejas_attempts.find_one({'id': aid}))['started_at'] + 10
    ev = [{'n': i + 1, 'k': 'v', 'q': qs[i % 180]['id'], 'a': round(t0 + i * 3.1, 1), 'b': round(t0 + i * 3.1 + 2.5, 1)} for i in range(MAX_BATCH)]
    r = await hero.post(f'/api/attempts/{aid}/timeline', json={'sid': 'dev-' + uuid.uuid4().hex[:12], 'events': ev})
    check('T1 timeline: a 200-event batch on a 180-question attempt accepted', r.status_code == 200, r.text[:200])
    r = await hero.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    check('T1 submit accepted', r.status_code in (200, 202), r.text[:200])
    for _ in range(60):
        res = (await hero.get(f'/api/attempts/{aid}/results')).json() or {}
        if res.get('summary'):
            break
        await asyncio.sleep(0.25)
    subs = (res.get('summary') or {}).get('subjects') or []
    OUT['subjects'] = subs if isinstance(subs, dict) else [{k: x.get(k) for k in ('name', 'score', 'maximum', 'correct', 'incorrect', 'skipped')} for x in subs]
    mx = {(x.get('name') or x.get('subject')): x.get('maximum') for x in subs} if isinstance(subs, list) else {k: v.get('maximum') for k, v in subs.items()}
    check('T1 per-subject score 45 each (15×4 − 15)', {k: v.get('score') for k, v in subs.items()} == {s: 45 for s in SUBJ} if isinstance(subs, dict) else False, subs)
    # PDF Performance table: no Numerical column for an MCQ-only paper
    await analysis(hero, aid)
    r = await hero.get(f'/api/attempts/{aid}/analysis/report.pdf')
    if r.status_code == 200:
        import fitz
        doc = fitz.open(stream=r.content, filetype='pdf')
        perf = next((p for p in doc if 'Dekha nahi' in p.get_text()), None)
        txt = perf.get_text() if perf else ''
        check('T1 PDF Performance page found with all four subject rows', perf is not None and all(s in txt for s in SUBJ), txt[:300])
        check('T1 PDF Performance: no Numerical column on an MCQ-only paper', 'Numerical' not in txt, txt[:400])
        check('T1 PDF Performance: Score cells show / 180', txt.count('/ 180') >= 4, txt[:400])
        right = max((w[2] for p in doc for w in p.get_text('words')), default=0)
        OUT['pdf_rightmost'] = (right, doc[0].rect.width)
    else:
        check('T1 PDF', False, r.status_code)
    # misfire summary order
    r = await hero.get('/api/my/misfire/summary')
    names = [x['name'] for x in (J(r) or {}).get('subjects') or []]
    OUT['misfire'] = (J(r) or {}).get('subjects')
    check('T1 misfire summary lists all four subjects', sorted(names) == sorted(SUBJ), names)
    check('T1 misfire summary in order P → C → B → Z (all tied at 30 open)', names == SUBJ, names)
    r = await hero.get('/api/my/chapters')
    OUT['chapters'] = (r.status_code, [x.get('subject') for x in (J(r) or {}).get('subjects') or []])
    # Score 650 home
    r = await hero.get('/api/score200/home'); d = J(r) or {}
    OUT['score_home'] = {k: d.get(k) for k in ('name', 'target', 'maximum', 'subjects', 'paper')}
    OUT['score_tags'] = [x.get('tag') for x in d.get('series') or []]
    check('T1 Score 650 home: name/target/maximum/subjects/paper', OUT['score_home'] == {'name': 'Score 650', 'target': 650, 'maximum': 720, 'subjects': SUBJ, 'paper': 180}, OUT['score_home'])
    check('T1 Score 650 home: series taglines not JEE scale (no "160"/"200")', not any(('160' in (t or '') or '200' in (t or '')) for t in OUT['score_tags']), OUT['score_tags'])
    # High Chance via API
    for ex in ('neet-ug', 'NEET UG'):
        r = await hero.post('/api/high-chance/papers', json={'exam': ex, 'request_key': 'hc' + uuid.uuid4().hex[:16], 'mode': 'random', 'counts': {s: 50 for s in SUBJ}})
        OUT[f'hc_{ex}'] = (r.status_code, r.text[:200])
    check('T1 High Chance API: 200 ask (50 a subject) refused 422', any(OUT[f'hc_{ex}'][0] == 422 and 'zyada' in OUT[f'hc_{ex}'][1] for ex in ('neet-ug', 'NEET UG')), OUT)
    own, _ = await mkstaff('owner', 'own23x')
    try:
        pg = await own.get('/api/admin/high-chance/neet-ug'); OUT['hc_owner_page'] = (pg.status_code, pg.text[:200]); ok = pg.status_code == 200
    except Exception as e:  # noqa: BLE001
        OUT['hc_owner_page'] = repr(e); ok = False; pg = None
    check('T1 High Chance owner page GET /api/admin/high-chance/neet-ug answers 200', ok, OUT['hc_owner_page'])
    for path in ('/api/high-chance/bank', '/api/high-chance/subjects/Botany/questions', '/api/high-chance/subjects/Zoology/questions'):
        try:
            r = await hero.get(path); OUT[path] = (r.status_code, r.text[:160])
        except Exception as e:  # noqa: BLE001
            OUT[path] = repr(e)
        check(f'T1 student {path} answers (no 500)', isinstance(OUT[path], tuple) and OUT[path][0] < 500, OUT[path])
    for subj in ('Botany', 'Physics'):
        try:
            r = await own.get(f'/api/admin/high-chance/neet-ug/gaps?subject={subj}'); OUT[f'gaps_{subj}'] = (r.status_code, r.text[:160])
        except Exception as e:  # noqa: BLE001
            OUT[f'gaps_{subj}'] = repr(e)
        check(f'T1 owner High Chance gaps for {subj} answers (no 500)', isinstance(OUT[f'gaps_{subj}'], tuple) and OUT[f'gaps_{subj}'][0] < 500, OUT[f'gaps_{subj}'])
    rev = (J(pg) or {}).get('revision', 0) if ok else 0
    r = await own.put('/api/admin/high-chance/neet-ug/settings', json={'open': {'Physics': False, 'Chemistry': False, 'Botany': False}, 'expected_revision': rev})
    OUT['hc_missing'] = (r.status_code, r.text[:200])
    check('T1 High Chance owner settings missing Zoology → 422', r.status_code == 422, OUT['hc_missing'])
    try:
        r = await own.put('/api/admin/high-chance/neet-ug/settings', json={'open': {s: False for s in SUBJ}, 'expected_revision': rev}); OUT['hc_all'] = (r.status_code, r.text[:200])
    except Exception as e:  # noqa: BLE001
        OUT['hc_all'] = (500, repr(e)); r = type('R', (), {'status_code': 500})()
    check('T1 High Chance owner settings with all four subjects accepted', r.status_code == 200, OUT['hc_all'])


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:3500], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
