"""TEST-ONLY: JLive Command feed (jeelive.ceo.execution.v1) end to end in an isolated disposable DB (storage + AI mocked).
Run: cd /app/backend && python tests/ceo_feed_iso.py   (MONGO_URL/DB_NAME untouched; only this run's own test DB is dropped at the end)."""
import asyncio, hashlib, json, os, re, sys, time, uuid
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_fixture195 as FX  # noqa: E402  (imports the harness first: rebinds DB + mocks storage)
from book_publishing_iso170 import H, RESULTS, check, client, mkstaff  # noqa: E402
import httpx  # noqa: E402
from tejas import ceo as C, ceo_feed as F, test_accounts  # noqa: E402
from tejas.ceo import day_of  # noqa: E402
from tejas.live_series import FIRST, SERIES_ID, TOTAL  # noqa: E402

KEY, APP = 'TEST-ceo-key-' + uuid.uuid4().hex, 'TEST-app-server-' + uuid.uuid4().hex
os.environ['CEO_DASHBOARD_KEY'], os.environ['APP_SERVER_KEY'] = KEY, APP
BASE = 'https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com'
DB = H.TDB
V = '/api/ceo/v1'
SAMPLES = os.environ.get('CEO_SAMPLES')   # a folder: keep the first answer of every route and status for the handoff pack
KEPT = {}


def template(url):
    path = re.sub(r'/attempts/[^/?]+', '/attempts/{attempt_id}', url.path)
    path = re.sub(r'/runs/\d{4}-\d{2}-\d{2}', '/runs/{date}', path)
    q = re.sub(r'as_of=[0-9.]+', 'as_of={as_of}', url.query.decode() if isinstance(url.query, bytes) else str(url.query))
    return path + ('?' + q if q else '')


async def record(resp):
    await resp.aread()
    key = f'{resp.request.method} {template(resp.request.url)} -> {resp.status_code}'
    if key in KEPT:
        return
    kind = resp.headers.get('content-type', '')
    body = json.loads(resp.content) if 'json' in kind else {'binary': kind, 'bytes': len(resp.content),
                                                         'headers': {k: v for k, v in resp.headers.items() if k.startswith(('x-report', 'x-contract', 'content-disposition', 'cache-control'))}}
    sent = json.loads(resp.request.content) if resp.request.content else None
    KEPT[key] = {'request': {'method': resp.request.method, 'path': template(resp.request.url), 'body': sent}, 'status': resp.status_code, 'body': body}


def trim(x):
    if isinstance(x, list):
        return [trim(v) for v in x[:2]]
    return {k: trim(v) for k, v in x.items()} if isinstance(x, dict) else x


def dump():
    if not SAMPLES:
        return
    Path(SAMPLES).mkdir(parents=True, exist_ok=True)
    text = json.dumps(trim(KEPT), indent=1, sort_keys=True)
    text = re.sub(r'"\+91\d{10}"', '"+910000000000"', text)
    text = re.sub(r'"(q|phone)": "[^"]*\d{7,}[^"]*"', lambda m: f'"{m.group(1)}": "9000000000"', text)
    json.loads(text)
    (Path(SAMPLES) / 'samples.json').write_text(text)
    print('samples', len(KEPT), flush=True)


def server(key=KEY, **headers):
    hooks = {'response': [record]} if SAMPLES and key is not None and 'user-agent' not in headers else {}
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=BASE, timeout=120, event_hooks=hooks,
                             headers={**({'X-CEO-Key': key} if key else {}), **headers})


def fresh():
    C._cache.clear(); test_accounts.forget(); F._settings.update(at=0.0)


def data(r):
    return r.json() if r.status_code == 200 else None   # the harness already unwraps the site's {data, meta}; this is the feed's envelope


async def kid(c=None, name=None):
    c = c or client()
    phone = '95' + str(uuid.uuid4().int)[:8]
    r = await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})
    assert r.status_code == 200, r.text
    p = await DB.tejas_phone_profiles.find_one({'phone': '+91' + phone}, {'_id': 0, 'id': 1, 'signup_channel': 1})
    if name:
        await DB.tejas_phone_profiles.update_one({'id': p['id']}, {'$set': {'display_name': name}})
    return c, p['id'], '+91' + phone, p.get('signup_channel')


def summ(score, right, wrong):
    return {'score': score, 'maximum': 300, 'attempted': right + wrong, 'correct': right, 'incorrect': wrong, 'skipped': 75 - right - wrong,
            'subjects': {'Physics': {'count': 25, 'correct': right // 3, 'attempted': (right + wrong) // 3, 'score': 40},
                         'Chemistry': {'count': 25, 'correct': 0, 'attempted': 0, 'score': 0}}}


async def main():
    check('no customer DB handles remain', not H.leftover_real_handles(), H.leftover_real_handles())
    assert not H.leftover_real_handles(), 'refusing to run: a handle still points at the real database'
    f = await FX.build(others=2)
    hero, haid = f['hero'], f['hero_attempt']
    (c1, c1aid) = f['class'][0]
    own, own_id = await mkstaff('owner', 'ceo')
    dash, anon, wrong = server(), server(key=None), server(key='x' * 30)
    # ---- key, envelope, switch
    check('no key: 401', (await anon.get(V + '/feed/health')).status_code == 401)
    check('wrong key: 401', (await wrong.get(V + '/feed/health')).status_code == 401)
    r = await dash.get(V + '/feed/health')
    h = data(r)
    check('health: envelope of the shared contract', h and h['contract_version'] == 'jeelive.ceo.execution.v1' and h['source'] == 'jeelive_website'
          and h['evidence_state'] == 'live' and h['data']['page_size'] == 100 and set(h['data']['parts']) >= {'aits', 'reports', 'registrations', 'finished_papers'}, r.text[:300])
    check('no-store on feed answers', 'no-store' in (r.headers.get('cache-control') or ''), r.headers.get('cache-control'))
    p = data(await dash.get(V + '/practice'))
    check('practice examples: 130 marks, ranks 1 1 3, steady newest 1,000 (website code)', p and p['data']['all_match'],
          [(e['example'], e['matches']) for e in (p or {}).get('data', {}).get('examples', [])])
    check('practice row reads 130 / 300, 50 attempted, 36 right, 14 wrong, 25 left',
          p and {k: p['data']['examples'][0]['website_row'][k] for k in ('score', 'maximum', 'attempted', 'correct', 'wrong', 'left')} ==
          {'score': 130, 'maximum': 300, 'attempted': 50, 'correct': 36, 'wrong': 14, 'left': 25})
    st = await own.put('/api/admin/ceo-feed', json={'on': False}); fresh()
    check('owner switches the feed off: 503; the old CEO routes still answer', st.status_code == 200 and (await dash.get(V + '/feed/health')).status_code == 503
          and (await dash.get(V + '/summary')).status_code == 200)
    await own.put('/api/admin/ceo-feed', json={'on': True}); fresh()
    check('back on', (await dash.get(V + '/feed/health')).status_code == 200)
    check('a student cannot open Dashboard access; the dashboard key cannot either',
          (await hero.get('/api/admin/ceo-feed')).status_code in (401, 403) and (await dash.get('/api/admin/ceo-feed')).status_code in (401, 403))

    # ---- AITS day: paper closed an hour ago, five ranked live attempts as students count them
    t = time.time()
    today = day_of(t)
    days = [(FIRST + timedelta(days=i)).isoformat() for i in range(TOTAL)]
    d0 = today.isoformat() if today.isoformat() in days else days[0]
    nxt = next((d for d in days if d > today.isoformat()), None)
    w = {'opens_at': t - 4 * 3600, 'last_start_at': t - 3 * 3600, 'closes_at': t - 3600, 'archive_at': t + 3600}
    sid0 = 'TEST-aits-' + uuid.uuid4().hex[:8]
    await DB.tejas_sets.insert_one({'id': sid0, 'series_id': SERIES_ID, 'series_date': d0, 'status': 'published', 'title': 'TEST_AITS Day', 'version': 1,
                                    'revision': 3, 'series_window': w, 'exam': 'JEE Main', 'questions': []})
    a1c, a1, a1ph, _ = await kid(name='Asha Verma')
    a2c, a2, a2ph, _ = await kid()
    a3c, a3, a3ph, _ = await kid(name='Rohit Sen')
    a4c, a4, _, _ = await kid(name='Zoya Khan')
    _, tx, _, _ = await kid(name='Tester Account')
    _, tn, _, _ = await kid(name='TEST_Fixture')
    await DB.tejas_phone_profiles.update_one({'id': tx}, {'$set': {'test_account': True}})
    ids = {}

    async def live(who, score=None, right=0, bad=0, n=0, **kw):
        aid = 'TEST-att-' + uuid.uuid4().hex[:10]
        doc = {'id': aid, 'start_key': aid, 'user_id': who, 'set_id': sid0, 'series_id': SERIES_ID, 'series_date': d0, 'mode': 'series_live', 'parent_attempt': None,
               'status': 'completed', 'grading_status': 'ready', 'title': 'TEST_AITS Day', 'exam': 'JEE Main', 'test_kind': 'mock',
               'started_at': t - 3.5 * 3600 + n, 'submitted_at': t - 2 * 3600 + n, 'sealed_at': t - 2 * 3600 + n, 'competition_end': w['closes_at'],
               'summary': summ(score, right, bad) if score is not None else None, 'start_source': 'web', 'rules': {'minutes': 180}, **kw}
        await DB.tejas_attempts.insert_one(dict(doc))
        return aid
    ids['a1'] = await live(a1, 130, 36, 14, 1)
    ids['a2'] = await live(a2, 130, 36, 14, 2)
    ids['a3'] = await live(a3, 125, 35, 15, 3)
    ids['a4'] = await live(a4, status='active', grading_status=None, n=4)
    ids['tx'] = await live(tx, 200, 50, 0, 5)
    ids['tn'] = await live(tn, 140, 36, 4, 6)
    ids['own'] = await live(own_id, 250, 63, 2, 7)
    ids['retake'] = await live(a1, 290, 73, 2, 8, parent_attempt=ids['a1'], mode='series_practice')
    ids['practice'] = await live(a3, 100, 25, 0, 9, mode='series_practice')
    plain = {'series_id': None, 'series_date': None, 'set_id': 'TEST-other', 'mode': 'practice'}
    for kind, extra in (('preview', {'mode': 'preview'}), ('institute', {**plain, 'institute_id': 'TEST-inst'}), ('pass', {**plain, 'test_pass': True})):
        ids[kind] = await live(a1, 300, 75, 0, 10, **extra)
    fresh()
    runs = data(await dash.get(V + '/aits/runs'))
    dv = {x['date']: x for x in (runs or {}).get('data', {}).get('days', [])}
    check('runs: every day of the series', runs and len(dv) == TOTAL and runs['data']['series_id'] == SERIES_ID, len(dv))
    check('the day: paper, version, closed, India and UTC times', dv.get(d0, {}).get('state') == 'closed' and dv[d0]['paper']['set_id'] == sid0
          and dv[d0]['paper']['revision'] == 3 and dv[d0]['opens_at_ist'].endswith('+05:30') and dv[d0]['closes_at_utc'].endswith('Z'), dv.get(d0))
    if nxt:
        check('a later day is future and has no paper yet', dv[nxt]['future'] and dv[nxt]['state'] == 'paper_not_ready', dv[nxt])
    s = data(await dash.get(f'{V}/aits/runs/{d0}/summary'))
    sd = (s or {}).get('data', {})
    check('summary: 4 students started, 3 submitted, 1 in progress (staff, test, TEST_, retake, practice left out)',
          (sd.get('started'), sd.get('submitted'), sd.get('in_progress')) == (4, 3, 1), {k: sd.get(k) for k in ('started', 'submitted', 'in_progress', 'evidence')})
    check('summary: ranked = the students\' own count (owner and TEST_ name count, test account does not); provisional while one is open',
          sd.get('ranked') == 5 and sd.get('rank_state') == 'provisional' and sd['grading'] == {'pending': 0, 'failed': 0, 'ready': 3}, sd)
    check('absent is not guessed', sd.get('absent') is None and 'expected' in sd.get('absent_reason', ''))
    pr = data(await dash.get(f'{V}/aits/runs/{d0}/participants'))
    items = (pr or {}).get('data', {}).get('items', [])
    check('participants: 4 rows, 100 a page', pr and pr['data']['total'] == 4 and pr['data']['page_size'] == 100 and len(items) == 4, (pr or {}).get('data', {}).get('total'))
    check('rank order: 130, 130, 125, then the open one', [x['score'] for x in items] == [130, 130, 125, None], [x['score'] for x in items])
    me = await a1c.get(f"/api/attempts/{ids['a1']}/series-rank")
    mine = me.json() if me.status_code == 200 else {}
    check('ranks equal what the student sees (3, 3, 5 of 5)', [x['rank']['value'] for x in items[:3]] == [3, 3, 5] and items[0]['rank']['ranked_total'] == 5
          and mine.get('rank') == 3 and mine.get('total') == 5, (mine, [x['rank'] for x in items]))
    row = next((x for x in items if x['attempt_id'] == ids['a3']), {})
    check('row: name, full own phone, counts, splits, source, state', row.get('student', {}).get('name') == 'Rohit Sen' and row['student']['phone'] == a3ph
          and (row['attempted'], row['correct'], row['wrong'], row['left']) == (50, 35, 15, 25) and row['subjects'][0]['wrong'] == 5
          and row['start_source'] == 'web' and row['submit_source'] == 'unknown' and row['status'] == 'graded' and row['report_state'] == 'not_prepared'
          and row['rank']['state'] == 'provisional', row)
    nameless = next((x for x in items if x['attempt_id'] == ids['a2']), {})
    check('no name given: "Name not provided"', nameless.get('student', {}).get('name') == 'Name not provided' and not nameless['student']['name_provided'])
    check('the open attempt: in progress, not released, not ranked', items[3]['status'] == 'in_progress' and items[3]['report_state'] == 'not_released'
          and items[3]['rank']['state'] == 'not_ranked')
    byname = data(await dash.get(f'{V}/aits/runs/{d0}/participants?sort=name'))
    named = [x['student']['name'] for x in byname['data']['items'] if x['student']['name_provided']]
    check('sort by name', named == sorted(named, key=str.lower), named)
    open_only = data(await dash.get(f'{V}/aits/runs/{d0}/participants?status=in_progress'))
    check('filter by status', open_only and [x['attempt_id'] for x in open_only['data']['items']] == [ids['a4']])
    srch = lambda q: dash.post(f'{V}/aits/runs/{d0}/participants/search', json={'q': q})  # noqa: E731
    r1, r2, r3, r4, r5 = [data(await srch(q)) for q in ('asha', a3ph[-10:], '3', '#5', 'rank 4')]
    check('search by name', r1 and [x['attempt_id'] for x in r1['data']['items']] == [ids['a1']], r1)
    check('search by phone', r2 and [x['attempt_id'] for x in r2['data']['items']] == [ids['a3']] and r2['data']['searched_by'] == 'name_or_phone')
    check('search rank 3 finds both tied students', r3 and sorted(x['attempt_id'] for x in r3['data']['items']) == sorted([ids['a1'], ids['a2']]) and r3['data']['searched_by'] == 'rank')
    check('search #5 finds rank 5', r4 and [x['attempt_id'] for x in r4['data']['items']] == [ids['a3']], r4)
    check('rank 4 finds no one, with the reason', r5 and r5['data']['items'] == [] and 'No one holds rank 4' in (r5['data']['note'] or ''), r5)
    check('search terms never go in the address (GET search is refused)', (await dash.get(f'{V}/aits/runs/{d0}/participants/search?q=asha')).status_code in (404, 405))
    check('a date outside the series: 404', (await dash.get(V + '/aits/runs/2025-01-01/summary')).status_code == 404)
    await DB.tejas_attempts.update_one({'id': ids['a4']}, {'$set': {'status': 'completed', 'grading_status': 'ready', 'summary': summ(100, 25, 0),
                                                                    'submitted_at': t - 7000, 'sealed_at': t - 7000}})
    fresh()
    sd = data(await dash.get(f'{V}/aits/runs/{d0}/summary'))['data']
    check('every attempt graded and the day closed: final', sd['rank_state'] == 'final' and sd['ranked'] == 6, sd)

    # ---- one attempt in full (the hero's real graded mock)
    sm = data(await dash.get(f'{V}/attempts/{haid}'))
    o = (sm or {}).get('data', {})
    check('attempt summary from the frozen ledger: 61 / 120, 17 right, 7 wrong, 6 left',
          o.get('official') and (o['official']['score'], o['official']['maximum'], o['official']['correct'], o['official']['incorrect'], o['official']['skipped']) == (61, 120, 17, 7, 6)
          and o['official_source'] == 'frozen grading ledger' and o['grading_versions'][0]['version'] == 'original', o.get('official'))
    ch = data(await dash.get(f'{V}/attempts/{haid}?part=chapters'))['data']
    check('chapters and subjects', len(ch['subjects']) == 3 and len(ch['chapters']) == 9 and sum(x['questions'] for x in ch['chapters']) == 30, [x['name'] for x in ch['subjects']])
    rv = data(await dash.get(f'{V}/attempts/{haid}?part=review'))['data']
    check('review: 30 questions with answers and solutions', len(rv['questions']) == 30 and rv['questions'][0]['solution'].startswith('TEST solution')
          and sum(q['outcome'] == 'correct' for q in rv['questions']) == 17, rv['questions'][0])
    an = data(await dash.get(f'{V}/attempts/{haid}?part=analysis'))['data']
    check('analysis: the student\'s own, no private notes field', an['analysis']['overview']['score'] == 61 and 'learnings' not in an, list(an)[:6])
    check('unknown / test account / preview attempt: 404', all([(await dash.get(f'{V}/attempts/{x}')).status_code == 404 for x in ('nope', ids['tx'], ids['preview'], ids['institute'])]))
    rs = data(await dash.get(f"{V}/attempts/{ids['a1']}?part=review"))['data']
    check('a graded row without its ledger is "being prepared", never guessed', rs['state'] == 'being_prepared', rs)

    # ---- the student's exact Analysis PDF
    st0 = data(await dash.get(f'{V}/attempts/{haid}/report-state'))['data']
    check('report state before anyone made it: not prepared', st0['state'] == 'not_prepared', st0)
    mine = await hero.get(f'/api/attempts/{haid}/analysis/report.pdf')
    got = await dash.get(f'{V}/attempts/{haid}/report-content')
    check('the dashboard gets the student\'s file byte for byte', mine.status_code == 200 and got.status_code == 200 and got.content == mine.content
          and got.headers.get('x-report-sha256') == hashlib.sha256(mine.content).hexdigest() and got.headers['content-type'] == 'application/pdf', (mine.status_code, got.status_code))
    check('same file name as the student\'s download', got.headers.get('content-disposition') == mine.headers.get('content-disposition'), got.headers.get('content-disposition'))
    st1 = data(await dash.get(f'{V}/attempts/{haid}/report-state'))['data']
    check('report state: ready, fingerprint kept, served to both', st1['state'] == 'ready' and st1['sha256'] == hashlib.sha256(mine.content).hexdigest()
          and st1['history'][0]['served_to_student'] >= 1 and st1['history'][0]['served_to_dashboard'] >= 1, st1)
    await hero.put(f'/api/attempts/{haid}/learnings', json={'items': ['TEST note: read the question twice']})
    got2 = await dash.get(f'{V}/attempts/{haid}/report-content')
    mine2 = await hero.get(f'/api/attempts/{haid}/analysis/report.pdf')
    st2 = data(await dash.get(f'{V}/attempts/{haid}/report-state'))['data']
    check('notes change: a new file, the same for both; the old one kept as old', got2.content == mine2.content and got2.content != mine.content
          and len(st2['history']) == 2 and sum(x['current'] for x in st2['history']) == 1, [(x['current'], x['served_to_student']) for x in st2['history']])
    pp = data(await dash.post(f'{V}/attempts/{c1aid}/report-prepare'))['data']
    for _ in range(40):
        sx = data(await dash.get(f'{V}/attempts/{c1aid}/report-state'))['data']
        if sx['state'] != 'being_prepared':
            break
        await asyncio.sleep(0.5)
    theirs = await c1.get(f'/api/attempts/{c1aid}/analysis/report.pdf')
    check('prepare on request: queued, then ready with the student\'s own bytes', pp['state'] == 'being_prepared' and pp['queued'] and sx['state'] == 'ready'
          and sx['sha256'] == hashlib.sha256(theirs.content).hexdigest(), (pp, sx.get('state')))
    check('a version that does not exist: not available', data(await dash.get(f'{V}/attempts/{haid}/report-state?version=nope'))['data']['state'] == 'not_available')
    await DB.tejas_attempts.update_one({'id': ids['a4']}, {'$set': {'status': 'active'}})
    check('not released while open: state and 409', data(await dash.get(f"{V}/attempts/{ids['a4']}/report-state"))['data']['state'] == 'not_released'
          and (await dash.get(f"{V}/attempts/{ids['a4']}/report-content")).status_code == 409)
    await DB.tejas_attempts.update_one({'id': ids['a4']}, {'$set': {'status': 'completed'}})

    # ---- registrations, signup source, contacts
    wc, w_id, _, w_ch = await kid(server(key=None, **{'sec-fetch-site': 'same-origin'}))
    rc, r_id, _, r_ch = await kid(server(key=None, **{'X-JL-Relay': APP}))
    _, d_id, _, d_ch = await kid(server(key=None, **{'user-agent': 'Dalvik/2.1.0 (Linux; U; Android 14)'}))
    _, u_id, _, u_ch = await kid(server(key=None, **{'user-agent': 'curl/8'}))
    check('signup source: browser web, app server android, app client android, other unknown', (w_ch, r_ch, d_ch, u_ch) == ('web', 'app', 'app', 'other'), (w_ch, r_ch, d_ch, u_ch))
    await hero.post('/api/mission/contacts', json={'contacts': [{'name': 'TEST Friend', 'tel': ['98123 45678']}]})
    hero_id = (await DB.tejas_attempts.find_one({'id': haid}, {'user_id': 1}))['user_id']
    await DB.tejas_invite_contacts.insert_one({'id': str(uuid.uuid4()), 'user_id': hero_id, 'phone': 'removed:x', 'name': '', 'at': t, 'removed_at': t})
    fresh()
    rg = data(await dash.get(V + '/registrations'))['data']
    regs = {x['id']: x for x in rg['items']}
    check('registrations: every account except test account and TEST_ name', rg['total'] == 12 and tx not in regs and tn not in regs, rg['total'])
    check('signup source shown: web / android / unknown', (regs[w_id]['signup_source'], regs[r_id]['signup_source'], regs[d_id]['signup_source'], regs[u_id]['signup_source'])
          == ('web', 'android', 'android', 'unknown'))
    hc = regs[hero_id]['contacts_shared']
    check('the student\'s shared contact numbers, in full; a removed one left out', hc['total'] == 1 and hc['items'][0]['phone'] == '+919812345678', hc)
    old = data(await dash.get(V + '/contacts'))
    check('old CEO /contacts serves the same shared contacts, removed ones left out', old and old['total'] == 1 and old['items'][0]['phone'] == '+919812345678', old)
    sr = data(await dash.post(V + '/registrations/search', json={'q': a3ph[-10:]}))['data']
    check('registrations search by phone', [x['id'] for x in sr['items']] == [a3], sr['total'])
    dl = data(await dash.get(V + '/registrations/daily'))['data']
    today_row = next(x for x in dl['rows'] if x['date'] == today.isoformat())
    check('daily counts in India time with the source split', (today_row['signups'], today_row['web'], today_row['android'], today_row['unknown']) == (12, 9, 2, 1), today_row)

    # ---- finished papers
    for name in ('tie-a', 'tie-b', 'tie-c'):
        await DB.tejas_attempts.insert_one({'id': 'TEST-' + name, 'start_key': name, 'user_id': a2, 'set_id': 'TEST-mock', 'mode': 'practice', 'test_kind': 'mock', 'status': 'completed',
                                            'grading_status': 'ready', 'title': 'TEST_Mock', 'started_at': t - 900, 'submitted_at': t - 100, 'sealed_at': t - 100, 'summary': summ(80, 20, 0)})
    await DB.tejas_attempts.insert_many([{'id': f'TEST-ch-{i:04d}', 'start_key': f'ch-{i}', 'user_id': a2, 'set_id': 'TEST-chapter', 'mode': 'practice', 'test_kind': 'chapter', 'status': 'completed',
                                          'grading_status': 'ready', 'title': 'TEST_Chapter', 'started_at': t - 5000, 'submitted_at': t - 4000 + i // 7, 'sealed_at': t - 4000 + i // 7,
                                          'summary': summ(10, 3, 2)} for i in range(1001)])
    fresh()
    mk = data(await dash.get(V + '/mocks/recent?kinds=mock'))['data']
    check('full mocks: 4 sat by the class + 3 tied', mk['total'] == 7 and mk['list_size'] == 7, mk['total'])
    order = [x['attempt_id'] for x in mk['items']]
    tie = [i for i, x in enumerate(order) if x.startswith('TEST-tie')]
    check('equal finish times keep one order (by id)', [order[i] for i in tie] == ['TEST-tie-c', 'TEST-tie-b', 'TEST-tie-a'] and tie == list(range(tie[0], tie[0] + 3)), order)
    check('a mock row: no rank, with the reason', mk['items'][0]['rank']['state'] == 'no_rank' and mk['items'][0]['paper']['kind'] == 'mock')
    ai = data(await dash.get(V + '/mocks/recent?kinds=aits'))['data']
    check('AITS papers: live, practice and retake rows; staff, test, previews, coaching tests and TEST copies out', ai['total'] == 6, [x['attempt_id'] for x in ai['items']])
    live_row = next(x for x in ai['items'] if x['attempt_id'] == ids['a3'])
    check('an AITS live row carries its rank', live_row['rank']['value'] == 5 and live_row['rank']['state'] == 'final', live_row['rank'])
    both = data(await dash.get(V + '/mocks/recent?kinds=mock,aits'))['data']
    every = data(await dash.get(V + '/mocks/recent'))['data']
    check('multi-select and All', both['total'] == 13 and every['total'] == 13 + 1001 and every['kinds'] == ['all'], (both['total'], every['total']))
    cp = [data(await dash.get(f"{V}/mocks/recent?kinds=chapter&page={n}&as_of={every['as_of']}"))['data'] for n in range(1, 11)]
    seen = [x['attempt_id'] for c in cp for x in c['items']]
    check('1,001 papers: total 1,001, the newest 1,000 in 10 pages, no repeat, the oldest left out',
          cp[0]['total'] == 1001 and cp[0]['list_size'] == 1000 and cp[0]['pages'] == 10 and len(seen) == 1000 and len(set(seen)) == 1000 and 'TEST-ch-0000' not in seen, (cp[0]['total'], len(seen)))
    check('page 11 is empty', data(await dash.get(f"{V}/mocks/recent?kinds=chapter&page=11&as_of={every['as_of']}"))['data']['items'] == [])
    await DB.tejas_attempts.insert_one({'id': 'TEST-late', 'start_key': 'late', 'user_id': a2, 'set_id': 'TEST-mock', 'mode': 'practice', 'test_kind': 'mock', 'status': 'completed', 'grading_status': 'ready',
                                        'title': 'TEST_Mock', 'started_at': time.time() - 60, 'submitted_at': time.time() + 1, 'sealed_at': time.time() + 1, 'summary': summ(80, 20, 0)})
    fresh()
    frozen = data(await dash.get(f"{V}/mocks/recent?kinds=mock&as_of={mk['as_of']}"))['data']
    await asyncio.sleep(1.2)
    now_ = data(await dash.get(V + '/mocks/recent?kinds=mock'))['data']
    check('frozen while paging: a later paper never shifts the list', frozen['total'] == 7 and [x['attempt_id'] for x in frozen['items']] == order and now_['total'] == 8, (frozen['total'], now_['total']))
    check('limit 1,000 to 10,000 and known kinds only', [(await dash.get(V + q)).status_code for q in ('/mocks/recent?limit=999', '/mocks/recent?limit=10001', '/mocks/recent?kinds=foo')] == [422, 422, 422])
    kd = data(await dash.get(V + '/mocks/kinds'))['data']
    check('kinds list with labels', {k['kind'] for k in kd['kinds']} >= {'aits', 'mock', 'pyq', 'chapter', 'misfire', 'choice', 'high_chance'})

    # ---- where a test was started and submitted
    async def sit(c, headers):
        await c.post(f"/api/sets/{f['set']}/preflight", json={}, headers=headers)
        r = await c.post(f"/api/sets/{f['set']}/start", json={'start_key': 'kceo-' + uuid.uuid4().hex[:12], 'device_checked': True}, headers=headers)
        aid = (r.json() or {}).get('id') or (r.json() or {}).get('attempt', {}).get('id')
        s = await c.post(f'/api/attempts/{aid}/submit', json={'manual': True}, headers=headers) if aid else None
        return aid, r.status_code, s.status_code if s else None
    wa = await sit(wc, {})
    ra = await sit(rc, {})
    srcs = {x['id']: (x.get('start_source'), x.get('submit_source')) async for x in DB.tejas_attempts.find({'id': {'$in': [wa[0], ra[0]]}}, {'id': 1, 'start_source': 1, 'submit_source': 1})}
    check('start and submit source: web from a browser, android from the app\'s server', srcs.get(wa[0]) == ('web', 'web') and srcs.get(ra[0]) == ('android', 'android'), (wa, ra, srcs))
    fresh()
    hh = data(await dash.get(V + '/feed/health'))['data']
    check('coverage of the attempt source starts now', hh['parts']['attempt_source']['coverage_start'] is not None, hh['parts']['attempt_source'])

    # ---- the access log in Super Admin
    av = (await own.get('/api/admin/ceo-feed')).json()
    paths = ' '.join(x['path'] for x in av['log'])
    check('Dashboard access: on, key set, calls logged, refusals logged', av['on'] and av['key_set'] and av['calls_24h'] > 20 and av['refused_24h'] >= 2
          and any(not x['allowed'] and x['code'] == 401 for x in av['log']), {k: av[k] for k in ('on', 'key_set', 'calls_24h', 'refused_24h')})
    check('the log keeps no phone, name or search term', a3ph[-10:] not in paths and 'asha' not in paths.lower() and 'Rohit' not in paths)
    check('the class paper, started from a browser, is recorded as web', (await DB.tejas_attempts.find_one({'id': haid}, {'start_source': 1})).get('start_source') == 'web')
    bad = [x for x in RESULTS if not x[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)
    dump()


async def run():
    try:
        await main()
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('dropped', H.TEST_DB, flush=True)

asyncio.run(run())
