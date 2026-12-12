"""TEST-ONLY Phase 30 (REQ-269..276, JRN-246..252): the All India series constant on NeetLive, on a disposable DB with a fixed clock
(31 Jan 2027 while the owner gives day 1, then 1 Feb 2027 10:00 IST = day 1 of the LOCAL placeholder dates live). One per-exam constant front and back (/series/all-india-neet, id
all-india-neet-2026-27, API /api/series/all-india-neet/*); old JEE routes kept; hidden series = calm coming soon; owner opens it; a TEST
180-question NEET paper takes day 1, a TEST student sits it and reads history / streak / my-days / insights / leaderboard on the NEET path;
no "JEE Main" tag on the series paper; student code paths free of all-india-jee.
Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/series_neet_iso30.py   (drops only its own disposable database)
"""
import asyncio, json, os, re, sys, uuid
os.environ['TEJAS_SUITE_SITE'] = 'neet'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa: E402,F401
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from structure_iso173 import mkset  # noqa: E402
from neet180_iso23 import J, paper, sit, RULES  # noqa: E402
from tejas import structure, live_series, series_const as SC  # noqa: E402
from datetime import datetime  # noqa: E402

DB, M = H.TDB, '/api/admin/master'
DAY1 = datetime(2027, 2, 1, 10, 0, tzinfo=live_series.IST).timestamp()
CLOCK = [DAY1 - 86400]   # 31 Jan 2027 10:00 IST while the owner gives the day; then day 1 is live
OUT = {}
FE = Path('/app/frontend/src')


async def _fixed_now():
    return CLOCK[0]


for _m in list(sys.modules.values()):
    if getattr(_m, '__name__', '').startswith('tejas') and hasattr(_m, 'database_now'):
        _m.database_now = _fixed_now


def student_paths():
    """Student code: everything in frontend/src except the admin / studio screens and the JEE SEO copy; the constant file itself is the one place."""
    skip = ('features/admin/', 'components/admin/', 'components/master/', 'seo/', 'features/Studio', '.test.js')
    hits = []
    for f in FE.rglob('*.js'):
        rel = str(f.relative_to(FE))
        if any(s in rel for s in skip):
            continue
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if 'all-india-jee' in line and not (rel == 'lib/exams.js' and 'JEE_SERIES_CFG' in line):
                hits.append(f'{rel}:{i}')
    return hits


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    site = json.loads((FE / 'exam-site.json').read_text()).get('series') or {}
    check('JRN-252 one constant, back: series_const = /series/all-india-neet, id all-india-neet-2026-27, used by live_series',
          (SC.SLUG, SC.ID, SC.PATH, live_series.SERIES_ID) == ('all-india-neet', 'all-india-neet-2026-27', '/series/all-india-neet', 'all-india-neet-2026-27'), (SC.SLUG, SC.ID))
    ex = (FE / 'lib/exams.js').read_text()
    check('JRN-252 one constant, front: lib/exams SERIES from exam-site.json (same slug / id), SERIES_PATH built from it',
          site.get('slug') == SC.SLUG and site.get('id') == SC.ID and "export const SERIES_PATH = '/series/' + SERIES.slug" in ex, site)
    check('JRN-252 LOCAL placeholder dates marked as such (backend and frontend)', SC.PLACEHOLDER and site.get('placeholder') is True and 'PLACEHOLDER' in SC.HOME.get('placeholder_note', ''), SC.HOME)
    hits = student_paths()
    check('JRN-251 rg "all-india-jee" on student code paths: 0', not hits, hits[:10])
    paths = set(H.app.openapi()['paths'])
    new = sorted(p for p in paths if p.startswith('/api/series/all-india-neet'))
    old = sorted(p for p in paths if p.startswith('/api/series/all-india-jee'))
    OUT['routes'] = {'paths': len(paths), 'new': new, 'old': len(old)}
    check('JRN-252 the new API under /api/series/all-india-neet (catalogue, history, streak, my-days, compare, insights, leaderboard)',
          new == ['/api/series/all-india-neet', '/api/series/all-india-neet/compare', '/api/series/all-india-neet/days', '/api/series/all-india-neet/history', '/api/series/all-india-neet/insights',
                  '/api/series/all-india-neet/leaderboard', '/api/series/all-india-neet/my-days', '/api/series/all-india-neet/streak'], new)   # Phase 55: + /days (the one date source)
    check('JRN-252 the old /api/series/all-india-jee routes stay in code (none removed), routes ≥ 485', len(old) == 8 and len(paths) >= 485, OUT['routes'])
    anon = client()
    r = await anon.get('/api/series/all-india-neet'); d = J(r)
    OUT['hidden'] = {k: d.get(k) for k in ('id', 'title', 'total', 'first_date', 'coming_soon', 'placeholder_dates', 'shown')}
    check('JRN-247 hidden: 200, "All India NEET Test Series", coming soon, placeholder dates, no paper reachable',
          r.status_code == 200 and d.get('title') == 'All India NEET Test Series' and d.get('coming_soon') is True and d.get('placeholder_dates') is True
          and not any(x['set_id'] or x['can_start'] for x in d.get('slots', [])), OUT['hidden'])
    cfg = await DB.tejas_series.find_one({'_id': SC.ID})
    check('JRN-247 the series record: hidden, LOCAL placeholder dates (1 Feb 2027, 50 days), NEET exam', cfg and cfg['shown'] is False and cfg['first_date'] == '2027-02-01'
          and cfg['days'] == 50 and cfg.get('placeholder_dates') is True and cfg['exam_slug'] == 'neet-ug', cfg and {k: cfg.get(k) for k in ('shown', 'first_date', 'days', 'placeholder_dates')})
    own, _ = await mkstaff('owner', 'own30')
    qs = paper()
    sid = await mkset('AITS30', exam='NEET UG', catalog_section_id='neet-ug:aits', test_kind='mock', full_length=True, series_import=True,
                      title='TEST All India NEET · Test 01', questions=qs, rules=dict(RULES), live_enabled=True)
    v = J(await own.get(f'{M}/series/{SC.ID}'))
    cand = [c for c in v.get('candidates', []) if c['id'] == sid]
    check('JRN-250 Master › NEET UG › All India Test Series: the owner view lists the TEST 180-question paper without a problem; placeholder flag shown',
          cand and cand[0]['problem'] is None and cand[0]['count'] == 180 and v.get('placeholder_dates') is True and v.get('section_id') == 'neet-ug:aits', (cand, v.get('placeholder_dates')))
    r = await own.post(f'{M}/series/{SC.ID}/assign', json={'kind': 'set', 'id': sid, 'date': '2027-02-01'})
    check('JRN-247 the TEST paper takes day 1 (1 Feb 2027)', r.status_code == 200, r.text[:300])
    s = await DB.tejas_sets.find_one({'id': sid}, {'_id': 0})
    blob = json.dumps(s, default=str)
    OUT['paper'] = {'exam': s.get('exam'), 'series_id': s.get('series_id'), 'count': len(s['questions']), 'minutes': s['rules']['minutes'], 'jee_tags': re.findall(r'JEE[^"]{0,12}|jee-main', blob)[:5]}
    check('JRN-251 data search: the NeetLive series paper carries NEET UG and no "JEE Main" / jee-main anywhere', s['exam'] == 'NEET UG' and s['series_id'] == SC.ID and not OUT['paper']['jee_tags'], OUT['paper'])
    check('JRN-247 the paper is 180 questions / 180 minutes', OUT['paper']['count'] == 180 and OUT['paper']['minutes'] == 180, OUT['paper'])
    d = J(await anon.get('/api/series/all-india-neet'))
    check('JRN-247 still hidden: a student sees coming soon, the day 1 paper is not reachable', d.get('coming_soon') is True and not d['slots'][0]['set_id'], d['slots'][0])
    r = await own.put(f'{M}/series/{SC.ID}', json={'first_date': '2027-03-01'})
    check('JRN-250 the dates are not edited here (Phase 55: one place, the date editor) — 409 with the reason', r.status_code == 409 and 'date editor' in r.text, r.text[:200])
    CLOCK[0] = DAY1
    r = await own.put(f'{M}/series/{SC.ID}', json={'shown': True})
    check('JRN-247 the owner sets the series Live (shown)', r.status_code == 200, r.text[:200])
    from tejas import shared_cache
    getattr(shared_cache, 'clear', lambda: None)()
    await asyncio.sleep(0.05)
    stu = client(); await stu.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    for _ in range(25):
        d = J(await stu.get('/api/series/all-india-neet'))
        if d.get('today_slot', {}).get('set_id'):
            break
        await asyncio.sleep(0.5)   # the public read shares one copy for up to 10 s
    t = d.get('today_slot') or {}
    OUT['live'] = {k: t.get(k) for k in ('day', 'date', 'state', 'set_id', 'can_start', 'title')} | {'coming_soon': d.get('coming_soon')}
    check('JRN-247 once Live: the hub shows day 1 with its paper, startable', d.get('coming_soon') is False and t.get('set_id') == sid and t.get('can_start') is True, OUT['live'])
    import time as _time   # the start reads the database's own clock ($$NOW): give the day's window around the real now (TEST paper only)
    rn = _time.time()
    w = {'opens_at': rn - 3600, 'last_start_at': rn + 3600, 'closes_at': rn + 7200, 'archive_at': rn + 86400}
    await DB.tejas_sets.update_one({'id': sid}, {'$set': {'series_window': w, 'start_at': w['opens_at'], 'end_at': w['closes_at']}})
    a, aid, codes = await sit(stu, sid, qs)
    check('JRN-248 the student starts the series paper (series_live, the NEET id) and saves', a.get('mode') == 'series_live' and a.get('series_id', SC.ID) == SC.ID and codes and all(c == 200 for c in codes.values()),
          (a.get('mode'), a.get('series_id')))
    r = await stu.post(f'/api/attempts/{aid}/submit', json={'manual': True})
    check('JRN-248 submit accepted', r.status_code in (200, 202), r.text[:200])
    for _ in range(60):
        res = J(await stu.get(f'/api/attempts/{aid}/results')) or {}
        if res.get('summary'):
            break
        await asyncio.sleep(0.25)
    sub = (res.get('summary') or {}).get('subjects') or {}
    subj = list(sub) if isinstance(sub, dict) else [x if isinstance(x, str) else x.get('subject') for x in sub]
    OUT['result'] = {'score': (res.get('summary') or {}).get('score'), 'maximum': (res.get('summary') or {}).get('maximum'), 'subjects': subj}
    check('JRN-248 the result: out of 720, the 4 NEET subjects', (res.get('summary') or {}).get('maximum') == 720 and subj == ['Physics', 'Chemistry', 'Botany', 'Zoology'], OUT['result'])
    for path in ('history', 'streak', 'my-days', 'insights', 'leaderboard'):
        r = await stu.get(f'/api/series/all-india-neet/{path}'); body = r.text
        OUT['p_' + path] = (r.status_code, len(body))
        check(f'JRN-248 /api/series/all-india-neet/{path}: 200, the NEET series, no JEE / Mathematics words', r.status_code == 200 and not re.search(r'JEE|Mathematics|all-india-jee', body), (r.status_code, re.findall(r'.{20}(?:JEE|Mathematics|all-india-jee).{20}', body)[:3]))
    h = J(await stu.get('/api/series/all-india-neet/history'))
    check('JRN-248 history lists the attempt on the NEET series', any(x.get('set_id') == sid for x in h.get('items', [])), h.get('total'))
    r = await stu.get('/api/series/all-india-jee')
    check('JRN-246 the old API stays in code and answers the same home series (kept, unused by NeetLive screens)', r.status_code == 200 and J(r).get('id') == SC.ID, r.status_code)
    app = (FE / 'App.js').read_text()
    check('JRN-246 old /series/all-india-jee addresses (and deeper ones) redirect students to the same NEET page; the id address too',
          "path={'/series/' + OLD_SERIES_SLUG + '/*'}" in app and 'SERIES_PATH + loc.pathname.slice(from.length) + loc.search' in app and "path={'/series/' + SERIES.id}" in app)
    share = (FE / 'components/series/SeriesShare.js').read_text()
    check('JRN-249 share links open SERIES_PATH (keeping ?ref)', 'u.origin+SERIES_PATH+u.search' in share)
    tp = await stu.get('/api/test-pass/aits')
    check('JRN-249 the test pass reads the NEET series (not a test-pass holder: refused, never the JEE series)', tp.status_code in (200, 403, 404) and 'JEE' not in tp.text, (tp.status_code, tp.text[:120]))
    mt = (FE / 'features/admin/master/MasterType.js').read_text()
    check('JRN-250 the series type page shows its path line (Website aur App: Home › NEET UG › …)', '  <StudentPath exam={exam.name} section={section.name}/>' in mt and '!series&&<StudentPath' not in mt)
    es = (FE / 'features/ExamSection.js').read_text()
    check("JRN-247 direct /exams/neet-ug/aits opens the series hub; an empty year's-paper page waits calmly (no 'not live yet' dead end)",
          "kind==='aits'&&examSlug===HOME_EXAM)return <Navigate to={SERIES_PATH}" in es and 'attempt-coming-soon' in es)
    ex2, ls2, hp = (FE / 'components/SeriesExplainer.js').read_text(), (FE / 'features/LiveSeries.js').read_text(), (FE / 'components/home/HomeParts.js').read_text()
    check('JRN-248 series screens use the profile paper size (no hard-coded 75 questions / 300 marks in the explainer, slot cards, day cards, StartSheet, Home card)',
          not re.search(r'\b75 (questions|Q)\b|300 marks', ex2 + ls2 + hp + (FE / 'components/series/DayCards.js').read_text() + (FE / 'components/series/StartSheet.js').read_text()))
    check('JRN-247 placeholder dates are marked to students once Live (hub note, Home card TBC, explainer) and hidden while coming soon',
          'series-placeholder-dates' in ls2 and "placeholder_dates?' (TBC)'" in hp and "soon?' · dates jald'" in ex2)
    check('no AI calls in whole run', H.AI_CALLS == {'ask': 0, 'solve': 0}, H.AI_CALLS)


async def run():
    try:
        await main()
    except Exception as e:   # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_') and H.TEST_DB != H.REAL_DB, H.TEST_DB
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)
        print('MEASURED', json.dumps(OUT, default=str)[:3000], flush=True)
        bad = [r for r in RESULTS if not r[1]]
        print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
