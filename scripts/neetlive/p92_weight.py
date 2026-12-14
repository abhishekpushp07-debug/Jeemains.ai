"""TEST-ONLY Phase 92 (REQ-477–479, JRN-431/432): the page weight and first load of the PRODUCTION build at 390 px, slow 4G
(150 ms RTT, 1.6 Mbit/s down, 750 kbit/s up) and CPU 4× slow, through Chromium's own throttling (CDP).
The build is made with REACT_APP_BACKEND_URL=http://127.0.0.1:8790 into /tmp/p92_build (same code; only the API address differs) and served
same-origin by a small proxy: static files from the build (the host's rule: file, else index.html), /api/* forwarded to this pod's backend
(this tool's own worker on its own disposable DB; Origin rewritten to the preview's address, cookie Domain stripped). Signed out: /, /login, /guides, /neet-ug/pyq.
The API is this tool's OWN worker on its OWN disposable DB (never the preview's data). Signed in as a made-up student in that DB: /home, /exams/neet-ug,
/series/all-india-neet, the player on the tool's own 180-question TEST mock, and its result.
Per route: JS / CSS bytes (transferred), the JS chunks loaded, FCP, LCP, the time the screen's own element shows, long-task time, CLS, and
whether any Super Admin / Studio code was loaded. Writes memory/neetlive/WEIGHT_P92_<tag>.json.
Run: cd /app/backend && python ../scripts/neetlive/p92_weight.py --build --tag before   (or without --build to reuse /tmp/p92_build)"""
import asyncio, json, os, secrets, subprocess, sys, threading, time, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# CTO 12 Dec: never the preview's data. The API is this tool's OWN backend worker on its OWN disposable DB (dropped at the end), with its own TEST mock.
BUILD, PORT, APORT = (sys.argv[sys.argv.index('--build-dir') + 1] if '--build-dir' in sys.argv else '/tmp/p92_build'), 8790, 8912
API = f'http://127.0.0.1:{APORT}'
PREVIEW = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
STUDENT = {'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8291'}   # made up, inside the disposable DB only
MOCK = None
os.environ['TEJAS_SUITE_SITE'] = 'neet'
os.environ.setdefault('ISO_TEST_DB_NAME', 'tejas_isolated_book170_p92' + secrets.token_hex(3))
sys.path.insert(0, '/app/backend/tests'); sys.path.insert(0, '/app/backend')
ATTEMPT = '{attempt}'
RUNS = int(sys.argv[sys.argv.index('--runs') + 1]) if '--runs' in sys.argv else 3   # cold loads per route; the median is kept
ADMIN_MARKS = ('admin-workspace', 'AdminWorkspace', 'studio-', 'super-admin-nav', 'master-home')
ROUTES = [('home_signed_out', '/', '[data-testid]', False), ('login', '/login', 'input', False), ('guides', '/guides', '[data-testid="guides-index"]', False),
          ('pyq_hub', '/neet-ug/pyq', 'h1', False), ('student_home', '/home', '[data-testid]', True), ('exam_hub', '/exams/neet-ug', '[data-testid]', True),
          ('series', '/series/all-india-neet', '[data-testid]', True),
          ('player', f'/attempts/{ATTEMPT}', '[data-testid="player-question-stem"]', True), ('result', '/results/{attempt}', '[data-testid]', True)]
TYPES = {'.js': 'application/javascript', '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml',
         '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.webp': 'image/webp', '.txt': 'text/plain', '.xml': 'application/xml', '.map': 'application/json'}


class Proxy(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _api(self):
        n = int(self.headers.get('Content-Length') or 0)
        body = self.rfile.read(n) if n else None
        h = {k: v for k, v in self.headers.items() if k.lower() not in ('host', 'origin', 'referer', 'content-length', 'accept-encoding')}
        h.update({'Origin': PREVIEW, 'Referer': PREVIEW + '/'})
        req = urllib.request.Request(API + self.path, data=body, headers=h, method=self.command)
        try:
            r = urllib.request.urlopen(req, timeout=60)
        except urllib.error.HTTPError as e:
            r = e
        data = r.read()
        self.send_response(r.status if hasattr(r, 'status') else r.code)
        for k, v in r.headers.items():
            if k.lower() in ('transfer-encoding', 'connection', 'content-length', 'content-encoding'):
                continue
            if k.lower() == 'set-cookie':
                v = ';'.join(p for p in v.split(';') if not p.strip().lower().startswith('domain='))
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _static(self):
        import gzip
        p = self.path.split('?', 1)[0]
        f = os.path.join(BUILD, p.lstrip('/'))
        if not os.path.isfile(f):
            f = os.path.join(BUILD, 'index.html')
        data = open(f, 'rb').read()
        ext = os.path.splitext(f)[1]
        if 'gzip' in (self.headers.get('Accept-Encoding') or '') and ext in ('.js', '.css', '.html', '.json', '.svg'):
            data = gzip.compress(data, 6); enc = True   # the platform serves gzip (measured on production)
        else:
            enc = False
        self.send_response(200)
        self.send_header('Content-Type', TYPES.get(ext, 'application/octet-stream'))
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')   # what the platform sends today (measured)
        if enc:
            self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._api() if self.path.startswith('/api/') else self._static()

    do_POST = do_PUT = do_DELETE = do_PATCH = _api


SRC = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else '/app/frontend'   # --src: a snapshot of the frontend (the 'before' side)


def build():
    env = dict(os.environ, BUILD_PATH=BUILD, REACT_APP_BACKEND_URL=f'http://127.0.0.1:{PORT}', GENERATE_SOURCEMAP='false', CI='false')
    r = subprocess.run(['yarn', 'craco', 'build'], cwd=SRC, env=env, capture_output=True, text=True, timeout=900)
    print('build', r.returncode, r.stdout[-300:] if r.returncode else 'ok')
    if r.returncode:
        sys.exit(1)
    # the same head scripts `yarn build` adds through prerender.js (the route preload map + the early reads), so the HTML is production's
    js = ("const fs=require('fs');const {withRoutePreload}=require('./scripts/route-preload');const {withEarlyReads}=require('./scripts/early-reads');"
          f"const p='{BUILD}/index.html';fs.writeFileSync(p,withEarlyReads(withRoutePreload(fs.readFileSync(p,'utf8'),'{BUILD}')))")
    r = subprocess.run(['node', '-e', js], cwd=SRC, env=env, capture_output=True, text=True, timeout=120)
    print('head scripts', r.returncode, (r.stdout + r.stderr)[-200:])


async def own_backend():
    """The disposable NEET DB + one real worker of the app on it (the same worker entry as capacity_iso91)."""
    global MOCK
    os.chdir('/app/backend')
    import book_publishing_iso170 as T  # noqa: F401
    from book_publishing_iso170 import H, mkstaff
    from structure_iso173 import mkset
    from neet180_iso23 import paper, RULES
    from tejas import structure
    assert H.TEST_DB == os.environ['ISO_TEST_DB_NAME'] and H.TEST_DB.startswith('tejas_isolated_')
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    await mkstaff('owner', 'own92')
    MOCK = await mkset('P92 TEST mock', exam='NEET UG', catalog_section_id='neet-ug:neet-2027', test_kind='mock', full_length=True, questions=paper(),
                       rules=dict(RULES), live_enabled=True, catalog_order=1)
    wlog = open(os.environ['P92_WORKER_LOG'], 'ab') if os.environ.get('P92_WORKER_LOG') else subprocess.DEVNULL   # Phase 103e J: keep the worker log for the log scan
    proc = subprocess.Popen([sys.executable, '-u', 'tests/capacity_iso91.py', '--worker', str(APORT)], env=dict(os.environ), cwd='/app/backend',
                            stdout=wlog, stderr=subprocess.STDOUT if wlog is not subprocess.DEVNULL else subprocess.DEVNULL)
    for _ in range(200):
        try:
            if urllib.request.urlopen(f'{API}/api/health', timeout=2).status == 200:
                break
        except Exception:  # noqa: BLE001
            await asyncio.sleep(0.25)
    return H, proc


async def measure(tag):
    from playwright.async_api import async_playwright
    H, proc = await own_backend()
    try:
        await _measure(tag)
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
        print('disposable DB dropped', H.TEST_DB)


async def _measure(tag):
    from playwright.async_api import async_playwright
    out = {'profile': '390x844 mobile, slow 4G (150 ms RTT, 1.6 Mbit/s down, 750 kbit/s up), CPU 4x slow (Chromium CDP)', 'routes': {}}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        signed = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, base_url=f'http://127.0.0.1:{PORT}')
        r = await signed.request.post('/api/auth/phone/signup', data={**STUDENT, 'confirm_pin': STUDENT['pin']})
        print('student signup (disposable DB)', r.status)
        await signed.request.post(f'/api/sets/{MOCK}/preflight', data={})
        st = await signed.request.post(f'/api/sets/{MOCK}/start', data={'start_key': 'p92-' + str(int(time.time())), 'device_checked': True})
        j = await st.json()
        aid = (j.get('data') or j).get('id') or (j.get('data') or j).get('attempt_id')
        print('TEST attempt', st.status, aid)
        only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
        for name, path, ready, needs in ROUTES:
            if only and name not in only:
                continue
            if name == 'result':   # the tool's own TEST attempt, submitted after the player was measured
                sub = await signed.request.post(f'/api/attempts/{aid}/submit', data={'manual': True})
                print('TEST submit', sub.status)
                for _ in range(60):
                    if (await signed.request.get(f'/api/attempts/{aid}/results')).status == 200:
                        break
                    await asyncio.sleep(1)
            path = path.replace('{attempt}', str(aid))
            for visit in [f'cold{i}' for i in range(RUNS)] + ['repeat']:
                ctx = signed if needs else await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
                pg = await ctx.new_page()
                cdp = await ctx.new_cdp_session(pg)
                await cdp.send('Network.enable')
                await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6 / 8, 'uploadThroughput': 750e3 / 8})
                await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
                if visit.startswith('cold'):
                    await cdp.send('Network.clearBrowserCache')
                res, urls = {}, {}
                cdp.on('Network.responseReceived', lambda e: urls.__setitem__(e['requestId'], (e['response']['url'], e['type'])))
                cdp.on('Network.loadingFinished', lambda e: res.__setitem__(e['requestId'], e['encodedDataLength']))
                await pg.add_init_script("""window.__lcp=0;window.__cls=0;window.__lt=0;
                  window.__lcpEl='';new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__lcp=e.startTime;const n=e.element;window.__lcpEl=n?(n.tagName.toLowerCase()+(n.dataset&&n.dataset.testid?'[data-testid='+n.dataset.testid+']':'')+(typeof n.className==='string'&&n.className?'.'+n.className.trim().split(' ').slice(0,2).join('.'):'')+' '+e.size):''}}).observe({type:'largest-contentful-paint',buffered:true});
                  window.__clsSrc=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput){window.__cls+=e.value;for(const s of (e.sources||[])){const n=s.node;if(n&&n.nodeType===1)window.__clsSrc.push([Math.round(e.startTime),+e.value.toFixed(4),n.tagName.toLowerCase()+(n.id?'#'+n.id:'')+(n.className&&typeof n.className==='string'?'.'+n.className.trim().split(/\\s+/).slice(0,3).join('.'):'')+(n.dataset&&n.dataset.testid?'[data-testid='+n.dataset.testid+']':''),JSON.stringify([Math.round(s.previousRect.y),Math.round(s.currentRect.y),Math.round(s.previousRect.height),Math.round(s.currentRect.height)])])}}}).observe({type:'layout-shift',buffered:true});
                  new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt+=Math.max(0,e.duration-50)}).observe({type:'longtask',buffered:true});""")
                t0 = time.perf_counter()
                await pg.goto(f'http://127.0.0.1:{PORT}{path}', wait_until='domcontentloaded', timeout=120000)
                try:
                    await pg.wait_for_selector(ready, timeout=90000)
                    shown = round((time.perf_counter() - t0) * 1000)
                except Exception:  # noqa: BLE001
                    shown = None
                await pg.wait_for_timeout(1500)
                m = await pg.evaluate("({fcp:(performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||0,lcp:window.__lcp,cls:window.__cls,lt:window.__lt,lcpEl:window.__lcpEl,clsSrc:window.__clsSrc.slice(0,8),"
                                      "url:location.pathname,admin:[...document.scripts].length})")
                js = {u: res.get(i, 0) for i, (u, t) in urls.items() if t == 'Script' and '127.0.0.1' in u}
                css = sum(res.get(i, 0) for i, (u, t) in urls.items() if t == 'Stylesheet' and '127.0.0.1' in u)
                font = sum(res.get(i, 0) for i, (u, t) in urls.items() if t == 'Font' and '127.0.0.1' in u)
                other_js = sorted({u.split('/')[2] for i, (u, t) in urls.items() if t == 'Script' and '127.0.0.1' not in u})
                imgs = {u.split(f':{PORT}', 1)[-1]: res.get(i, 0) for i, (u, t) in urls.items() if t == 'Image' and '127.0.0.1' in u}
                tp_kb = round(sum(res.get(i, 0) for i, (u, t) in urls.items() if '127.0.0.1' not in u and u.startswith('http')) / 1024, 1)
                ph = await pg.evaluate("(performance.getEntriesByType('resource').find(e=>e.name.includes('posthog'))||{}).startTime||null")
                admin = []
                for u in js:
                    body = open(os.path.join(BUILD, u.split(f':{PORT}/', 1)[1].split('?')[0]), errors='replace').read()
                    if any(mk in body for mk in ADMIN_MARKS):
                        admin.append(u.rsplit('/', 1)[1])
                out['routes'].setdefault(name, {})[visit] = {'path': path, 'landed': m['url'], 'js_kb': round(sum(js.values()) / 1024, 1), 'css_kb': round(css / 1024, 1), 'font_kb': round(font / 1024, 1), 'third_party_script_hosts': other_js, 'third_party_kb': tp_kb, 'img_kb': round(sum(imgs.values()) / 1024, 1), 'images': imgs, 'posthog_at_ms': ph and round(ph),
                    'js_files': len(js), 'chunks': sorted(u.rsplit('/', 1)[1] for u in js), 'fcp_ms': round(m['fcp']), 'lcp_ms': round(m['lcp']), 'screen_ms': shown,
                    'long_task_ms': round(m['lt']), 'cls': round(m['cls'], 3), 'lcp_element': m['lcpEl'], 'cls_sources': m['clsSrc'], 'admin_code_chunks': admin}
                print(tag, name, visit, {k: v for k, v in out['routes'][name][visit].items() if k not in ('chunks', 'images')})
                await pg.close()
                if not needs:
                    await ctx.close()
        await br.close()
    for name, v in out['routes'].items():   # 'cold' = the median of the cold runs (each number on its own)
        runs = [v.pop(f'cold{i}') for i in range(RUNS)]
        med = dict(runs[0])
        for k, x in runs[0].items():
            if isinstance(x, (int, float)) and not isinstance(x, bool) and all(isinstance(r.get(k), (int, float)) for r in runs):
                med[k] = sorted(r[k] for r in runs)[len(runs) // 2]
        med['runs'] = RUNS
        v['cold'] = med
    json.dump(out, open(f'/app/memory/neetlive/WEIGHT_P92_{tag}.json', 'w'), indent=1)


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), Proxy)
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    asyncio.run(measure(sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'run'))
