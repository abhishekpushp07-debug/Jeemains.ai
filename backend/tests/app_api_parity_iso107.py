"""TEST-ONLY Phase 107 A + B (JRN-588 / 589 / 590, REQ-677…682, 688, Q-98 / Q-100): the app-server API mirror.
Every path in the Witcircle app team's brief is called the way the app's server calls it (relay key, student IP, X-JL-Surface, no Origin, cookies),
once under the JeeLive profile and once under the NeetLive profile, each on its own disposable DB (dropped). The shapes are compared: envelope,
field names, types and status; values are excluded (null matches any type). Relay facts (student-IP limits, cookie rotation, 5 submits, PDF
bytes, surface) are proven on both. Run: cd /app/backend && python tests/app_api_parity_iso107.py
Child mode (used by the run above): --collect <out.json> (JeeLive via tests/jee_site_run.py)."""
import asyncio, hashlib, json, os, secrets, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_MD = Path('/app/memory/neetlive/APP_API_PARITY_P107.md')
STUDENT_IP, OTHER_IP = '49.36.107.11', '49.36.107.12'


import re as _re
_IDKEY = _re.compile(r'^([0-9a-f]{8}-[0-9a-f-]{27}|.+-q\d+|\d+)$')


def shape(x):
    if isinstance(x, dict):
        if x and all(_IDKEY.match(str(k)) for k in x):   # a map keyed by question / attempt ids: its keys are values
            return {'<id>': shape(next(iter(x.values())))}
        return {k: shape(v) for k, v in sorted(x.items())}
    if isinstance(x, list):
        return [shape(x[0])] if x else []
    if x is None:
        return None
    return {bool: 'bool', int: 'num', float: 'num', str: 'str'}.get(type(x), type(x).__name__)


RAWJSON = None   # the real httpx json (the iso harness unwraps the envelope for older suites)


def data_of(r):
    b = RAWJSON(r)
    return (b.get('data') or {}) if isinstance(b, dict) and 'meta' in b and 'data' in b else (b if isinstance(b, dict) else {})


def trim(x, depth=0):
    if isinstance(x, dict):
        items = list(x.items())
        return {k: trim(v, depth + 1) for k, v in items[:25]} | ({'…': f'{len(items) - 25} more fields'} if len(items) > 25 else {})
    if isinstance(x, list):
        return [trim(v, depth + 1) for v in x[:1]] + ([f'… {len(x) - 1} more'] if len(x) > 1 else [])
    if isinstance(x, str) and len(x) > 80:
        return x[:77] + '…'
    return x


def diff(a, b, path=''):
    """Field-name / type differences; null matches anything, an empty list matches any list, B-only keys are 'additive'."""
    if a is None or b is None or a == b:
        return []
    if isinstance(a, list) and isinstance(b, list):
        return [] if not a or not b else diff(a[0], b[0], path + '[]')
    if isinstance(a, dict) and isinstance(b, dict):
        out = [f'{path}.{k}: only on JeeLive' for k in a if k not in b]
        out += [f'{path}.{k}: additive on NeetLive' for k in b if k not in a]
        for k in a:
            if k in b:
                out += diff(a[k], b[k], f'{path}.{k}')
        return out
    return [f'{path}: {a} vs {b}']


# ----------------------------------------------------------------------------------------------------------------- child: one profile
async def collect(out):
    neet = os.environ.get('TEJAS_SUITE_SITE') == 'neet'
    os.environ['APP_SERVER_KEY'] = 'TEST-relay-' + secrets.token_urlsafe(24)
    os.environ['WEBSITE_CEO_TOKEN'] = 'TEST-ceo-' + secrets.token_urlsafe(24)
    sys.path.insert(0, str(HERE))
    from book_publishing_iso170 import H, check, RESULTS, client, mkstaff, _oj  # noqa: F401
    global RAWJSON; RAWJSON = _oj
    from structure_iso173 import mkset
    from tejas import structure
    import httpx
    if neet:
        H.use_neet()
    await H.tdbmod.indexes(); await structure.seed()
    exam, series = ('NEET UG', 'all-india-neet') if neet else ('JEE Main', 'all-india-jee')
    sid = await mkset('p107', exam=exam)
    base = 'https://neet-live-ai--0nm0jzod.preview.emergentagent.com'
    relay = {'X-JL-Relay': os.environ['APP_SERVER_KEY'], 'X-JeeLive-Student-IP': STUDENT_IP, 'X-JL-Surface': 'android', 'User-Agent': 'okhttp/4.12'}
    app = httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=base, timeout=120, headers=relay)
    rec, facts, raw = {}, {}, {}

    async def call(name, method, path, **kw):
        r = await app.request(method, path, **kw)
        ct = r.headers.get('content-type', '')
        if 'json' in ct:
            body = RAWJSON(r)
            env = isinstance(body, dict) and 'meta' in body and 'data' in body
            rec[name] = {'path': path.replace(sid, '{id}'), 'method': method, 'status': r.status_code, 'envelope': sorted(body) if env else 'raw (no envelope)',
                         'api_version': ((body.get('meta') or {}).get('api_version') if env else None), 'shape': shape(body.get('data') if env else body),
                         'error_code': ((body.get('error') or {}).get('code') if env else None)}
            raw[name] = body
        else:
            rec[name] = {'path': path, 'method': method, 'status': r.status_code, 'content_type': ct.split(';')[0], 'bytes_sha': hashlib.sha256(r.content).hexdigest()[:16]}
        return r

    phone = '9' + f'{secrets.randbelow(10 ** 9):09d}'
    r = await call('auth.phone.signup', 'POST', '/api/auth/phone/signup', json={'phone': phone, 'pin': '4826', 'confirm_pin': '4826'})
    facts['signup_cookies'] = sorted({c.split('=')[0] for c in r.headers.get_list('set-cookie')})
    await call('auth.session', 'GET', '/api/auth/session')
    await call('auth.me', 'GET', '/api/auth/me')
    await call('auth.logout', 'POST', '/api/auth/logout', json={})
    r = await call('auth.phone.signin', 'POST', '/api/auth/phone', json={'phone': phone, 'pin': '4826'})
    facts['signin_cookies'] = sorted({c.split('=')[0] for c in r.headers.get_list('set-cookie')})
    before = dict(app.cookies)
    await asyncio.sleep(1.2)   # a token minted in the same second as sign-in would look identical
    r = await call('auth.refresh', 'POST', '/api/auth/refresh', json={})
    facts['refresh_cookies'] = sorted({c.split('=')[0] for c in r.headers.get_list('set-cookie')})
    facts['refresh_rotates_access'] = any(before.get(k) != v for k, v in dict(app.cookies).items())
    await call('profile.display_name', 'PUT', '/api/profile/display-name', json={'name': 'TEST Aarav'})
    await call('profile.rank_details', 'GET', '/api/profile/rank-details')
    await call('catalog.exams', 'GET', '/api/catalog/exams')
    items = (raw['catalog.exams'].get('data') or {}).get('items') if isinstance(raw['catalog.exams'].get('data'), dict) else raw['catalog.exams'].get('data')
    slug = (items[0].get('slug') if isinstance(items, list) and items and isinstance(items[0], dict) and items[0].get('slug') else ('neet-ug' if neet else 'jee-main'))
    facts['site_flag_app_keys'] = __import__('tejas.exam_site', fromlist=['SITE']).SITE.get('app_keys')
    await call('catalog.exam', 'GET', f'/api/catalog/exams/{slug}')
    await call('sets.get', 'GET', f'/api/sets/{sid}')
    await call('sets.preflight', 'POST', f'/api/sets/{sid}/preflight', json={})
    r = await call('sets.start', 'POST', f'/api/sets/{sid}/start', json={'start_key': 'k107-' + secrets.token_hex(6), 'device_checked': True})
    d = data_of(r)
    aid = (d.get('attempt') or d).get('id')
    await app.post(f'/api/attempts/{aid}/begin', json={})
    rec['sets.start']['path'] = '/api/sets/{id}/start'
    r = await call('attempts.get', 'GET', f'/api/attempts/{aid}')
    qids = [q['id'] for q in data_of(r).get('questions') or []]
    await call('attempts.list', 'GET', '/api/attempts')
    await call('attempts.status', 'GET', f'/api/attempts/{aid}/status')
    await call('attempts.answer', 'PUT', f'/api/attempts/{aid}/answers/{qids[0]}', json={'value': 'A', 'revision': 1, 'request_id': 'r107-' + secrets.token_hex(6)})
    await call('attempts.answers_batch', 'POST', f'/api/attempts/{aid}/answers/batch', json={'batch_id': 'b107-' + secrets.token_hex(6), 'answers': [{'question_id': qids[1], 'value': 'B', 'revision': 1, 'request_id': 'r107b-' + secrets.token_hex(6)}]})
    subs = []
    for i in range(5):
        r = await call('attempts.submit' if i == 0 else f'attempts.submit#{i}', 'POST', f'/api/attempts/{aid}/submit', json={'manual': True})
        subs.append((r.status_code, data_of(r).get('id') or aid))
    for i in range(1, 5):
        rec.pop(f'attempts.submit#{i}', None)
    from tejas.db import attempts as A
    facts['submit_codes'] = [c for c, _ in subs]
    facts['submits_same'] = len({i for _, i in subs}) == 1 and all(c in (200, 202) for c, _ in subs)
    from tejas.db import db as _db
    facts['grade_jobs'] = {n: await _db[n].count_documents({'attempt_id': aid}) for n in await _db.list_collection_names() if 'grade' in n}
    facts['attempts_for_student'] = await A.count_documents({'user_id': (raw['auth.me'].get('data') or {}).get('id'), 'set_id': sid})
    att = await A.find_one({'id': aid}, {'_id': 0, 'surface_start': 1, 'surface_submit': 1, 'summary': 1})
    facts['grade_once'] = bool(att.get('summary')) and all(v <= 1 for v in facts['grade_jobs'].values())
    facts['surface'] = [att.get('surface_start'), att.get('surface_submit')]
    from tejas.db import users
    from tejas.db import db as _db2
    me_id = (raw['auth.me'].get('data') or {}).get('id')
    facts['signup_surface'] = ((await users.find_one({'id': me_id}, {'_id': 0, 'surface': 1}) or {}).get('surface')
                               or (await _db2.tejas_phone_profiles.find_one({'id': me_id}, {'_id': 0, 'surface': 1}) or {}).get('surface'))
    for name, path in (('attempts.results', f'/api/attempts/{aid}/results'), ('attempts.analysis', f'/api/attempts/{aid}/analysis'),
                       ('attempts.analysis_questions', f'/api/attempts/{aid}/analysis/questions'), ('attempts.solution', f'/api/attempts/{aid}/solution'),
                       ('attempts.solution_q', f'/api/attempts/{aid}/solution/{qids[0]}'), ('attempts.leaderboard', f'/api/attempts/{aid}/leaderboard'),
                       ('attempts.series_rank', f'/api/attempts/{aid}/series-rank')):
        await call(name, 'GET', path)
    await call('attempts.learnings', 'PUT', f'/api/attempts/{aid}/learnings', json={'items': ['Easy sawaal pehle']})
    r1 = await call('attempts.report_pdf', 'GET', f'/api/attempts/{aid}/analysis/report.pdf')
    r2 = await app.get(f'/api/attempts/{aid}/analysis/report.pdf')
    facts['pdf_same_bytes'] = r1.status_code == 200 and r1.content == r2.content
    await call('attempts.share_png', 'GET', f'/api/attempts/{aid}/analysis/share.png')
    for name, path in (('my.tests', '/api/my/tests'), ('my.chapters', '/api/my/chapters'), ('my.misfire', '/api/my/misfire'), ('my.misfire_summary', '/api/my/misfire/summary'),
                       ('my.misfire_mocks', '/api/my/misfire/mocks'), ('series.list', '/api/series'), ('series.alias', f'/api/series/{series}'),
                       ('series.history', f'/api/series/{series}/history'), ('series.streak', f'/api/series/{series}/streak'), ('series.leaderboard', f'/api/series/{series}/leaderboard'),
                       ('brief./meta', '/api/meta'), ('brief./catalogue', '/api/catalogue')):
        await call(name, 'GET', path)
    for k in rec:
        rec[k]['path'] = rec[k]['path'].replace(aid, '{id}').replace(qids[0], '{qid}').replace(series, 'all-india-{exam}').replace(f'/catalog/exams/{slug}', '/catalog/exams/{slug}')
    ceo = httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=base, timeout=60, headers={'Authorization': 'Bearer ' + os.environ['WEBSITE_CEO_TOKEN']})
    r = await ceo.get('/api/ceo/signups'); b = RAWJSON(r)
    rec['ceo.signups'] = {'path': '/api/ceo/signups', 'method': 'GET', 'status': r.status_code, 'envelope': sorted(b), 'api_version': (b.get('meta') or {}).get('api_version'), 'shape': shape(b.get('data'))}
    # student-IP rate limits: the limit row carries the student's address, never the server's
    from tejas.db import db
    window = int(time.time() // 900)
    key = lambda ip: hashlib.sha256(f'pin:ip:{ip}:{window}'.encode()).hexdigest()
    have = {d['_id'] async for d in db.tejas_phone_limits.find({}, {'_id': 1})} | {d.get('key') async for d in db.tejas_phone_limits.find({}, {'key': 1})}
    facts['limit_counts_student_ip'] = key(STUDENT_IP) in have and key('127.0.0.1') not in have
    plain = httpx.AsyncClient(transport=httpx.ASGITransport(app=H.app), base_url=base, timeout=60, headers={'X-JL-Relay': 'wrong-' + secrets.token_hex(16), 'X-JeeLive-Student-IP': OTHER_IP})
    await plain.post('/api/auth/phone/signup', json={'phone': '9' + f'{secrets.randbelow(10 ** 9):09d}', 'pin': '4826', 'confirm_pin': '4826'})
    have = {d['_id'] async for d in db.tejas_phone_limits.find({}, {'_id': 1})}
    facts['wrong_key_ip_ignored'] = key(OTHER_IP) not in have
    await H.tdbmod.client.drop_database(H.TEST_DB)
    examples = {k: trim(v) for k, v in raw.items()}
    Path(out).write_text(json.dumps({'profile': 'neet' if neet else 'jee', 'rec': rec, 'facts': facts, 'db': H.TEST_DB, 'examples': examples}, indent=1, default=str))


# ------------------------------------------------------------------------------------------------------------------ parent: compare
def run():
    tmp = Path('/tmp/p107'); tmp.mkdir(exist_ok=True)
    jee_o, neet_o = tmp / 'jee.json', tmp / 'neet.json'
    for f in (jee_o, neet_o):
        f.unlink(missing_ok=True)
    env = dict(os.environ); env.pop('TEJAS_SUITE_SITE', None)
    subprocess.run([sys.executable, str(HERE / 'jee_site_run.py'), str(Path(__file__)), '--collect', str(jee_o)], cwd=str(HERE.parent), env=env, timeout=900)
    subprocess.run([sys.executable, str(Path(__file__)), '--collect', str(neet_o)], cwd=str(HERE.parent), env={**env, 'TEJAS_SUITE_SITE': 'neet'}, timeout=900)
    R = []
    chk = lambda n, ok, d='': (R.append((n, bool(ok), d)), print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else f' :: {str(d)[:400]}'), flush=True))
    chk('both profiles collected', jee_o.exists() and neet_o.exists())
    if not (jee_o.exists() and neet_o.exists()):
        return R
    J, N = json.loads(jee_o.read_text()), json.loads(neet_o.read_text())
    rows = []
    for name in J['rec']:
        a, b = J['rec'][name], N['rec'].get(name)
        if b is None:
            chk(f'{name} answered on NeetLive', False); continue
        d = [x for x in diff(a.get('shape'), b.get('shape')) if 'additive' not in x]
        add = [x for x in diff(a.get('shape'), b.get('shape')) if 'additive' in x]
        same = a['status'] == b['status'] and a.get('envelope') == b.get('envelope') and a.get('api_version') == b.get('api_version') and a.get('content_type') == b.get('content_type') and not d
        absent = name.startswith('brief.')
        rows.append((name, a['method'], a['path'], a['status'], b['status'], 'not on jeelive.ai either (404 on both)' if absent and a['status'] == b['status'] == 404 else 'same' if same and not add else 'same + additive' if same else 'DIFFERENT', '; '.join(d + add)[:160]))
        chk(f'Q-98 {a["method"]} {a["path"]}: same envelope / fields / types / status', same, (a['status'], b['status'], d[:4]))
    for side in (J, N):
        f, p = side['facts'], side['profile']
        chk(f'{p}: 5 submits → one attempt, one grade, the same answer each time (Q-100)', f['submits_same'] and f['attempts_for_student'] == 1 and f['grade_once'], f)
        chk(f'{p}: report PDF bytes identical on repeat', f['pdf_same_bytes'])
        chk(f'{p}: rate limits count the student IP from a valid relay; a wrong key is a plain request', f['limit_counts_student_ip'] and f['wrong_key_ip_ignored'], f)
        chk(f'{p}: refresh rotates the session cookie', f['refresh_rotates_access'])
    chk('cookies: same names on sign-up / sign-in / refresh', [J['facts'][k] for k in ('signup_cookies', 'signin_cookies', 'refresh_cookies')] == [N['facts'][k] for k in ('signup_cookies', 'signin_cookies', 'refresh_cookies')],
        (J['facts'].get('signin_cookies'), N['facts'].get('signin_cookies')))
    chk('REQ-682 NeetLive records X-JL-Surface=android on sign-up, start and submit', N['facts']['signup_surface'] == 'android' and N['facts']['surface'] == ['android', 'android'], N['facts'])
    chk('REQ-695 JeeLive records no surface (unchanged)', J['facts']['signup_surface'] is None and J['facts']['surface'] == [None, None], J['facts'])
    lines = ['# App-server API parity (Phase 107 A · REQ-677 / 678 / 679)', '',
             f'Generated by `backend/tests/app_api_parity_iso107.py` on {time.strftime("%d %b %Y")}: every request made as the app\'s server makes it (relay key, `X-JeeLive-Student-IP`, `X-JL-Surface`, cookies, no Origin), JeeLive profile vs NeetLive profile, each on its own disposable DB. Compared: HTTP status, envelope keys, `meta.api_version`, field names and types (values excluded; null matches any type).', '',
             '| Brief door | Method | Path (same on both) | JeeLive | NeetLive | Status | Field notes |', '|---|---|---|---|---|---|---|']
    lines += [f'| {n} | {m} | `{p}` | {s1} | {s2} | {st} | {note or ""} |' for n, m, p, s1, s2, st, note in rows]
    lines += ['', '**Relay facts (both profiles):** ' + json.dumps({p: s['facts'] for p, s in (('jeelive', J), ('neetlive', N))}, default=str)]
    OUT_MD.write_text('\n'.join(lines) + '\n')
    return R


if __name__ == '__main__':
    if '--collect' in sys.argv:
        asyncio.run(collect(sys.argv[sys.argv.index('--collect') + 1]))
    else:
        res = run()
        bad = [r for r in res if not r[1]]
        print(f'TOTAL {len(res)} PASS {len(res) - len(bad)} FAIL {len(bad)}', flush=True)
