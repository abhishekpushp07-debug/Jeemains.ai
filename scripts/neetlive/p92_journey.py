"""TEST-ONLY Phase 92 JRN-434: the full student journey on the PRODUCTION builds, before vs after, on the tool's OWN disposable DB and TEST mock
(p92_weight.own_backend; never the preview's data).
Per build, at 390 light, 340 dark and 1440 dark: a TEST student signs in through the login screen, opens the NEET UG hub, opens the TEST mock,
starts it (the start button + preflight), answers 6 questions in the player (keys + Next, each answer saved by the server), submits through the
player's own submit dialog, opens the result, the analysis view and the analysis PDF (report.pdf) and the share picture.
Every step records the testids on screen and the visible words (ids and digits masked: receipts, timers and dates move), plus console errors.
PASS when every step works in both builds, the answers are saved and graded the same, the testids and words are identical before vs after,
the after build has no console error the before build did not have (existing ones are reported as inherited), and in the after build PostHog sends nothing while a player / result screen is open.
Run: cd /app/backend && python ../scripts/neetlive/p92_journey.py [--before DIR] [--after DIR] [--save-baseline]   → memory/neetlive/JOURNEY_P92.json\n(no arguments: builds its own AFTER, compares with the kept baseline, or stops loudly)"""
import asyncio, json, os, re, sys, time, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402

# Phase 98 carry-over: with no arguments it needs nothing from earlier runs. AFTER is built here from /app/frontend into /root/p2/p92_after_build
# whenever that build is missing or older than the sources (pointed at this script's own server). BEFORE is the kept baseline
# /root/p2/p92_baseline_build (the last accepted phase's frontend); missing → it stops loudly. `--save-baseline` keeps a PASSing AFTER as the new baseline.
BASELINE, OWN_AFTER = '/root/p2/p92_baseline_build', '/root/p2/p92_after_build'
BEFORE = sys.argv[sys.argv.index('--before') + 1] if '--before' in sys.argv else BASELINE
AFTER = sys.argv[sys.argv.index('--after') + 1] if '--after' in sys.argv else OWN_AFTER
MODES = [(390, 844, 'light'), (340, 760, 'dark'), (1440, 900, 'dark')]
BASE = f'http://127.0.0.1:{W.PORT}'
SNAP = """() => ({ids: [...new Set([...document.querySelectorAll('[data-testid]')].filter(e => e.offsetWidth || e.offsetHeight).map(e => e.dataset.testid))].sort(),
  words: (document.querySelector('main') || document.body).innerText.replace(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/gi, 'ID').replace(/\\d+/g, '#').replace(/\\s+/g, ' ').trim().slice(0, 6000)})"""


async def journey(br, side, w, h, theme, student):
    ctx = await br.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 800, has_touch=w < 800, color_scheme=theme, base_url=BASE)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page()
    errs, steps, ok = [], {}, {}
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)[:200]))
    http, packs = [], []
    pg.on('response', lambda r: packs.append(r.status) if '/api/packs/' in r.url else None)
    pg.on('response', lambda r: http.append(f'{r.status} {r.request.method} {r.url.split("?")[0][-90:]}') if r.status >= 400 else None)
    ph = {'private': [], 'public': 0}   # PostHog sends (ingest, recording) while a question / answer screen is open, by URL at that moment
    pg.on('request', lambda r: (ph['private'].append(r.url.split('?')[0][-60:]) if re.search(r'/(attempts|results)/', pg.url) else ph.__setitem__('public', ph['public'] + 1))
          if 'i.posthog.com' in r.url and 'assets' not in r.url else None)

    async def snap(name):
        await pg.wait_for_timeout(600)
        steps[name] = await pg.evaluate(SNAP)

    await pg.goto('/login', wait_until='networkidle')
    await pg.fill('[data-testid=student-login-phone-input]', student['phone'])
    pin = pg.locator('input[type=password], input[autocomplete=current-password], input[inputmode=numeric]:not([data-testid=student-login-phone-input])').first
    await pin.fill(student['pin']); await pin.press('Enter')
    await pg.wait_for_url(re.compile(r'/(home|exams|choice)'), timeout=30000)
    ok['signed_in'] = True
    await snap('1 signed in')
    await pg.goto('/exams/neet-ug', wait_until='networkidle'); await snap('2 hub')
    await pg.goto(f'/sets/{W.MOCK}', wait_until='networkidle'); await snap('3 set')
    await pg.click('[data-testid=set-preflight-start-button]')
    for _ in range(40):   # the start may first ask for the device check / instructions; each is clicked the way a student would
        if '/attempts/' in pg.url:
            break
        for t in ('preflight-start', 'device-check-continue', 'set-start-confirm', 'set-preflight-start-button'):
            loc = pg.locator(f'[data-testid={t}]:not([disabled])')
            if await loc.count() and await loc.first.is_visible():
                await loc.first.click(); break
        await pg.wait_for_timeout(500)
    await pg.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
    aid = pg.url.rstrip('/').split('/attempts/')[1].split('?')[0]
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-question-stem]', timeout=30000)
    await snap('4 player')
    saves = []
    def saw(r):   # Phase 94: a NeetLive batch acknowledges every answer it carries; the one-answer save one each
        if '/answers/' in r.url and r.request.method == 'PUT':
            saves.append(r.status)
        elif r.url.endswith('/answers/batch') and r.request.method == 'POST':
            saves.extend([r.status] * len(json.loads(r.request.post_data or '{}').get('answers', [])))
    pg.on('response', saw)
    for k in range(6):
        await pg.keyboard.press('abcd'[k % 4]); await pg.wait_for_timeout(350)
        await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(350)
    await pg.wait_for_timeout(1500)
    ok['answers_saved'] = saves.count(200) >= 6
    sub = pg.locator('[data-testid=player-submit-button]')
    if not await sub.is_visible():   # on a phone the submit sits in the question navigator (or the header's Finish)
        fin = pg.locator('[data-testid=player-finish]')
        if await fin.count() and await fin.first.is_visible():
            await fin.first.click()
        else:
            await pg.click('[data-testid=player-navigator-toggle]')
        await pg.wait_for_timeout(800)
    go = pg.get_by_role('button', name='Submit & see results')
    if not await go.is_visible():
        await sub.wait_for(state='visible', timeout=15000)
        await sub.click()
    await go.wait_for(state='visible', timeout=15000)
    await snap('5 submit dialog')
    await go.click()
    await pg.wait_for_url(re.compile(r'/results/'), timeout=60000)
    for _ in range(60):
        if await pg.locator('[data-testid=results-subject-biology-total]').count():
            break
        await pg.wait_for_timeout(1000)
    await snap('6 result')
    body = await pg.inner_text('body')
    ok['result_720'] = '720' in body
    res = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(r => r.json())", f'{BASE}/api/attempts/{aid}/results')
    summ = (res.get('data') or res).get('summary') or {}
    ok['graded'] = {k: summ.get(k) for k in ('score', 'maximum', 'correct', 'wrong', 'attempted')}
    await pg.goto(f'/results/{aid}?view=analysis', wait_until='networkidle'); await snap('7 analysis')
    pdf = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(async r => [r.status, r.headers.get('content-type'), (await r.arrayBuffer()).byteLength])", f'{BASE}/api/attempts/{aid}/analysis/report.pdf')
    png = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(async r => [r.status, (await r.arrayBuffer()).byteLength])", f'{BASE}/api/attempts/{aid}/analysis/share.png')
    ok['pdf'] = pdf[0] == 200 and 'pdf' in (pdf[1] or '') and pdf[2] > 1000
    ok['share_png'] = png[0] == 200 and png[1] > 1000
    await ctx.close()
    ok['posthog_sends_on_question_answer_screens'] = len(ph['private'])
    ok['pack_reads'] = packs   # Phase 93: the shared question pack (only when the site and the client use it)
    return {'attempt': aid, 'ok': ok, 'steps': steps, 'console_errors': errs, 'http_errors': http, 'posthog': ph}


def compare(out):
    bad = []
    for w, h, t in MODES:
        a, b = out['runs'].get(f'before {w} {t}', {}), out['runs'].get(f'after {w} {t}', {})
        if 'error' in a or 'error' in b:
            bad.append((w, t, 'error', a.get('error'), b.get('error'))); continue
        for k in ('signed_in', 'answers_saved', 'result_720', 'pdf', 'share_png'):
            if not b['ok'].get(k):
                bad.append((w, t, 'after step failed', k))
        if a['ok']['graded'] != b['ok']['graded']:
            bad.append((w, t, 'graded differs', a['ok']['graded'], b['ok']['graded']))
        for s_ in a['steps']:
            if a['steps'][s_]['ids'] != b['steps'].get(s_, {}).get('ids'):
                bad.append((w, t, s_, 'testids differ', sorted(set(a['steps'][s_]['ids']) ^ set(b['steps'].get(s_, {}).get('ids', [])))[:10]))
            if a['steps'][s_]['words'] != b['steps'].get(s_, {}).get('words'):
                bad.append((w, t, s_, 'words differ'))
        if b['ok'].get('posthog_sends_on_question_answer_screens'):
            bad.append((w, t, 'after: PostHog sent on a question / answer screen', b['posthog']['private'][:5]))
        new = [e for e in b['console_errors'] if e not in a['console_errors']]
        if new:
            bad.append((w, t, 'after: new console errors', new[:5]))
        if b['console_errors']:   # the same in the before build: an existing answer, reported, not new (e.g. 404 /api/choice/bank while chapter-wise is Off)
            out.setdefault('inherited_console', {})[f'{w} {t}'] = {'console': b['console_errors'][:5], 'http': b.get('http_errors', [])[:5]}
    return bad


def newest_source():
    t = 0.0
    for top in [os.path.join(W.SRC, d) for d in ('src', 'public', 'package.json', 'craco.config.js', 'tailwind.config.js')]:
        if os.path.isfile(top):
            t = max(t, os.path.getmtime(top)); continue
        for root, _, files in os.walk(top):
            for f in files:
                t = max(t, os.path.getmtime(os.path.join(root, f)))
    return t


def usable(build):
    """Why a build cannot be used ([] = fine): it must exist and call this script's own server."""
    if not os.path.exists(os.path.join(build, 'index.html')):
        return [f'no build in {build}']
    js = ''.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(os.path.join(build, 'static', 'js')) for f in fs if f.endswith('.js'))
    return [] if f'127.0.0.1:{W.PORT}' in js else [f'{build} does not call 127.0.0.1:{W.PORT} (built for another server)']


def ensure_builds():
    if AFTER == OWN_AFTER:
        stamp = os.path.join(OWN_AFTER, '.p92_sources_mtime')
        old = float(open(stamp).read()) if os.path.exists(stamp) else 0.0
        if usable(OWN_AFTER) or old < newest_source():
            print('building own AFTER bundle from', W.SRC, flush=True)
            src_t, W.BUILD = newest_source(), OWN_AFTER
            W.build()
            open(stamp, 'w').write(str(src_t))
    for side, b in (('BEFORE', BEFORE), ('AFTER', AFTER)):
        bad = usable(b)
        if bad:
            hint = ' Keep an accepted build as the baseline: run once with --before DIR, or --save-baseline after a PASS.' if b == BASELINE else ''
            print(f'{side} BUILD NOT USABLE:', '; '.join(bad) + hint, flush=True); sys.exit(2)
    print('bundles OK  before', BEFORE, ' after', AFTER, flush=True)


async def main():
    from playwright.async_api import async_playwright
    ensure_builds()
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy)
    srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    out, bad = {'runs': {}}, []
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for side, build in (('before', BEFORE), ('after', AFTER)):
                W.BUILD = build
                for w, h, t in MODES:
                    student = {'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8291'}   # made up, inside the disposable DB
                    api = await br.new_context(base_url=BASE)
                    r = await api.request.post('/api/auth/phone/signup', data={**student, 'confirm_pin': student['pin']}); assert r.status == 200
                    await api.close()
                    key = f'{side} {w} {t}'
                    try:
                        out['runs'][key] = await journey(br, side, w, h, t, student)
                    except Exception as e:  # noqa: BLE001
                        out['runs'][key] = {'error': str(e)[:400]}
                    print(key, json.dumps({k: v for k, v in out['runs'][key].items() if k != 'steps'})[:600], flush=True)
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('disposable DB dropped', H.TEST_DB)
    bad = compare(out)
    out['problems'] = bad
    json.dump(out, open('/app/memory/neetlive/JOURNEY_P92.json', 'w'), indent=1)
    for x in bad:
        print('PROBLEM', json.dumps(x)[:500])
    print(f"JOURNEY P92 modes {len(MODES)} × before/after · problems {len(bad)} · {'PASS' if not bad else 'FAIL'}")
    if not bad and '--save-baseline' in sys.argv and AFTER != BASELINE:
        import shutil
        shutil.rmtree(BASELINE, ignore_errors=True); shutil.copytree(AFTER, BASELINE)
        print('baseline kept:', BASELINE, flush=True)


if __name__ == '__main__':
    if '--recheck' in sys.argv:   # re-judge the saved runs (no browser)
        o = json.load(open('/app/memory/neetlive/JOURNEY_P92.json')); o['problems'] = compare(o)
        json.dump(o, open('/app/memory/neetlive/JOURNEY_P92.json', 'w'), indent=1)
        print('inherited', json.dumps(o.get('inherited_console', {}))[:400])
        print(f"JOURNEY P92 modes {len(MODES)} × before/after · problems {len(o['problems'])} · {'PASS' if not o['problems'] else 'FAIL'}", o['problems'][:3])
    else:
        asyncio.run(main())
