"""TEST-ONLY Phase 95 V / L / E: the NeetLive result screen while grading runs ("Result taiyar ho raha hai…"), then the SCORE card from the small
summary, then the full result, at 340 / 390 / 1440 light + dark. Own disposable DB + own worker on 127.0.0.1:8912, behind its own proxy on :8790.
Self-sufficient: it builds its own bundle (REACT_APP_BACKEND_URL=http://127.0.0.1:8790, i.e. this script's disposable server) into
/root/p2/p95_calm_build whenever that build is missing or older than the frontend sources, and checks the bundle before using it.
The grading reply is held for the first 3 s by the browser (route), then real; the full result is held 2.5 s so the summary card shows first.
Run (a clean pod is fine): cd /app/backend && python ../scripts/neetlive/p95_calm.py
      --no-build: never build; fail loudly if the build is missing / older than the sources.  Screens: /root/p2/p95_calm_out/"""
import asyncio, json, os, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402

OUT = '/root/p2/p95_calm_out'
W.BUILD = '/root/p2/p95_calm_build'
STAMP = os.path.join(W.BUILD, '.p95_sources_mtime')
SOURCES = [os.path.join(W.SRC, d) for d in ('src', 'public', 'package.json', 'craco.config.js', 'tailwind.config.js')]


def newest_source():
    t = 0.0
    for top in SOURCES:
        if os.path.isfile(top):
            t = max(t, os.path.getmtime(top)); continue
        for root, _, files in os.walk(top):
            for f in files:
                t = max(t, os.path.getmtime(os.path.join(root, f)))
    return t


def bundle_problems():
    """Why the build cannot be used ([] = fine): it must be newer than every source and point at this script's own server."""
    if not os.path.exists(os.path.join(W.BUILD, 'index.html')):
        return [f'no build in {W.BUILD}']
    out = []
    built = float(open(STAMP).read()) if os.path.exists(STAMP) else 0.0
    if built < newest_source():
        out.append(f'build older than the frontend sources (built from {time.ctime(built) if built else "unknown"}, newest source {time.ctime(newest_source())})')
    js = ''
    for root, _, files in os.walk(os.path.join(W.BUILD, 'static', 'js')):
        js += ''.join(open(os.path.join(root, f), errors='replace').read() for f in files if f.endswith('.js'))
    for need in (f'127.0.0.1:{W.PORT}', 'results-quick-score', 'Result taiyar ho raha hai'):
        if need not in js:
            out.append(f'bundle lacks {need!r} (wrong backend URL or old code)')
    return out


def ensure_build():
    bad = bundle_problems()
    if bad and '--no-build' in sys.argv:
        print('BUILD NOT USABLE:', '; '.join(bad)); sys.exit(2)
    if bad:
        print('building own bundle:', '; '.join(bad), flush=True)
        src_t = newest_source()
        W.build()
        open(STAMP, 'w').write(str(src_t))
        bad = bundle_problems()
        if bad:
            print('BUILD NOT USABLE after building:', '; '.join(bad)); sys.exit(2)
    print('bundle OK', W.BUILD, flush=True)


async def main():
    from playwright.async_api import async_playwright
    ensure_build()
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(OUT, exist_ok=True)
    base = f'http://127.0.0.1:{W.PORT}'
    rows = []
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            st = {'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8291'}
            first = True
            for w, scheme in ((340, 'light'),) if '--one' in sys.argv else ((340, 'light'), (390, 'dark'), (1440, 'light'), (340, 'dark'), (390, 'light'), (1440, 'dark')):
                api = await br.new_context(base_url=base)
                # one student for every mode (signups are limited per device)
                if first:
                    assert (await api.request.post('/api/auth/phone/signup', data={**st, 'confirm_pin': st['pin']})).status == 200
                    first = False
                else:
                    assert (await api.request.post('/api/auth/phone', data=st)).status == 200
                r = await api.request.post(f'/api/sets/{W.MOCK}/start', data={'start_key': 'p95-' + uuid.uuid4().hex[:8], 'device_checked': True})
                a = (await r.json()).get('data') or await r.json()
                await api.request.post(f"/api/attempts/{a['id']}/submit", data={'manual': True})
                state = await api.storage_state(); await api.close()
                ctx = await br.new_context(viewport={'width': w, 'height': 900}, color_scheme=scheme, storage_state=state, base_url=base)
                pg = await ctx.new_page(); errs = []
                bad_urls = []
                pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                pg.on('response', lambda r: bad_urls.append((r.status, r.url.split('/api')[-1][:90])) if r.status >= 400 else None)
                until = time.time() + 3
                sizes = []

                async def hold(route):
                    if time.time() < until and '/results' in route.request.url and 'analysis' not in route.request.url:
                        real = await route.fetch(); j = await real.json(); d = j.get('data') or {}
                        body = {'id': a['id'], 'receipt': d.get('receipt'), 'status': 'grading', 'grading_status': 'running', 'job_id': 'grade-' + a['id'], 'retry_after_ms': 2000}
                        await route.fulfill(status=202, headers={'Content-Type': 'application/json', 'Retry-After': '2'}, body=json.dumps({**j, 'data': body}))
                    elif 'view=summary' in route.request.url:
                        real = await route.fetch(); body = await real.body()
                        sizes.append((len(body), route.request.headers.get('x-nl-result')))
                        await route.fulfill(response=real)
                    elif '/results' in route.request.url and 'analysis' not in route.request.url:
                        await asyncio.sleep(2.5)   # E: the full result a little late, so the summary card shows first
                        await route.continue_()
                    else:
                        await route.continue_()
                await pg.route('**/api/attempts/*/results*', hold)
                await pg.goto(f"/results/{a['id']}", wait_until='domcontentloaded')
                calm = pg.get_by_text('Result taiyar ho raha hai…')
                seen = False
                try:
                    await calm.wait_for(timeout=4000); seen = True
                except Exception:  # noqa: BLE001
                    pass
                await pg.screenshot(path=f'{OUT}/grading_{w}_{scheme}.png')
                await calm.wait_for(state='detached', timeout=40000)
                qc = pg.get_by_test_id('results-quick-score-total'); quick = ''
                try:
                    await qc.wait_for(timeout=4000); quick = (await qc.inner_text()).strip()
                    await pg.screenshot(path=f'{OUT}/quick_{w}_{scheme}.png')
                except Exception:  # noqa: BLE001
                    pass
                await pg.get_by_test_id('results-home').wait_for(timeout=20000); await pg.wait_for_timeout(1500)
                ready = not await calm.count() and bool(await pg.get_by_text(re.compile(r'/\s*720')).count())
                await pg.screenshot(path=f'{OUT}/ready_{w}_{scheme}.png')
                rows.append({'mode': f'{w} {scheme}', 'calm_line_seen': seen, 'quick_score': quick, 'summary_reads': sizes[:3], 'ready_after': ready, 'console_errors': errs[:2], 'http_4xx': bad_urls[:3]})
                print(json.dumps(rows[-1]), flush=True)
                await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
    # the own_backend fixture's set id has a space, so the results screen's soft question-tags call answers 422 (fixture, every build)
    known = lambda r: all('question-tags/' in u for _, u in r['http_4xx']) and len(r['console_errors']) <= len(r['http_4xx'])  # noqa: E731
    bad = [r for r in rows if not (r['calm_line_seen'] and r['ready_after'] and re.fullmatch(r'-?[0-9.]+ / 720', r['quick_score'])
                                   and r['summary_reads'] and all(n <= 60 * 1024 and h == '1' for n, h in r['summary_reads']) and (not r['console_errors'] or known(r)))]
    print(f'CALM P95 screens {len(rows)} problems {len(bad)} · {"PASS" if not bad else "FAIL"}')


if __name__ == '__main__':
    asyncio.run(main())
