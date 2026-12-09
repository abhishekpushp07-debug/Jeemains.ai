"""TEST-ONLY (NeetLive Phase 10, JRN-104/105/106): the G1 proof walk with the network log. Needs a running tests/signin_bridge.py
(BRIDGE_OUT, BRIDGE_PORT, BRIDGE_DB; started with BRIDGE_NET_LOG for the backend outbound recorder). Preview frontend, /api/** routed to the bridge.
Students at 390 (way in → profile, player, result, analysis on the TEST paper), Super Admin every top-bar tab + 12 Matched tabs at 1440,
then one maintenance and one IndexNow cron call on the bridge. JeeLive requests are recorded and aborted. Prints counts only; writes /root/p2/p10_walk.json."""
import asyncio, collections, json, os, re, secrets, time
import httpx
from dotenv import dotenv_values
from pymongo import MongoClient
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
assert os.environ['BRIDGE_DB'].startswith('tejas_isolated_')
DB = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']]
SET = (DB.tejas_sets.find_one({}, {'id': 1}) or {}).get('id', 'none')
JEELIVE = re.compile(r'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro|jeelive-jeelive|a32d1aaef965f4a45233cd0c11928cf1', re.I)
QUIET = ['https://us.i.posthog.com/**', 'https://us-assets.i.posthog.com/**', 'https://play.google.com/**']
hosts, bad, errs, screens = collections.Counter(), [], collections.defaultdict(list), []


async def context(pw, width):
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': width, 'height': 900 if width > 500 else 800})
    ctx.on('request', lambda r: (hosts.update([r.url.split('/')[2] if '://' in r.url else r.url[:5]]), JEELIVE.search(r.url) and bad.append(r.url[:120])))
    await ctx.route(JEELIVE, lambda r: r.abort())
    for s in QUIET:
        await ctx.route(s, lambda r: r.fulfill(status=200, body='{}', content_type='application/json'))

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.fallback()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            resp = await route.fetch(url=req.url.replace(BASE, API), headers=hd)
            for h in resp.headers_array:
                if h['name'].lower() == 'set-cookie':
                    n, _, rest = h['value'].partition('='); v = rest.split(';', 1)[0]
                    if v and 'max-age=0' not in h['value'].lower():
                        await ctx.add_cookies([{'name': n.strip(), 'value': v, 'url': BASE}])
            await route.fulfill(response=resp)
        except Exception:  # noqa: BLE001
            await route.abort()
    await ctx.route('**/api/**', to_bridge)
    page = await ctx.new_page(); page.cur = 'start'
    page.on('console', lambda m: errs[page.cur].append(m.text[:140]) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs[page.cur].append('PAGEERROR ' + str(e)[:140]))
    return br, page


async def go(page, name, path):
    page.cur = name; screens.append(name)
    await page.goto(BASE + path, wait_until='domcontentloaded')
    try:
        await page.wait_for_load_state('networkidle', timeout=12000)
    except Exception:  # noqa: BLE001
        pass
    await page.wait_for_timeout(800)


async def signin(page, body, path):
    await go(page, 'signin_door', '/privacy')
    return await page.evaluate("async ([p,b]) => (await fetch(p, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(b), credentials:'include'})).status", [path, body])


OUT_ = [('landing', '/'), ('signup', '/signup'), ('signin', '/login'), ('guides', '/guides')]
IN_ = [('home', '/home'), ('exam_hub', '/exams/jee-main'), ('mock_tests', '/exams/jee-main/mocks'), ('chapter_wise', '/exams/jee-main/chapters'),
       ('pyq_papers', '/exams/jee-main/pyq'), ('instructions', f'/sets/{SET}'), ('series_hub', '/series/all-india-jee'),
       ('series_analysis', '/series/all-india-jee/analysis'), ('practice_choice', '/choice'), ('practice_high_chance', '/high-chance'),
       ('practice_score200', '/score-200'), ('practice_test_pass', '/test-pass'), ('practice_misfire', '/misfire'), ('practice_book_series', '/book-series'),
       ('practice_competitions', '/competitions'), ('rank', '/rank'), ('mission', '/mission'), ('my_tests', '/my-tests'), ('profile', '/profile')]
MT = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']


async def student(pw):
    br, page = await context(pw, 390)
    for n, p in OUT_:
        await go(page, n, p)
    print('student signin', await signin(page, {'phone': B['phones'][0], 'pin': B['pin']}, '/api/auth/phone'))
    for n, p in IN_:
        await go(page, n, p)
        if n == 'instructions':
            for label in ('get_ready', 'player'):
                page.cur = label; screens.append(label)
                try:
                    await page.get_by_role('button', name=re.compile(r'start|begin|shuru|continue|aage|ready|i am ready', re.I)).first.click(timeout=6000)
                    await page.wait_for_timeout(2500)
                except Exception:  # noqa: BLE001
                    errs[label].append('NOTE button not found')
            aid = (DB.tejas_attempts.find_one({'status': {'$in': ['completed', 'submitted']}}, {'id': 1}) or {}).get('id')
            for label in ('result', 'analysis'):
                await go(page, label, f'/results/{aid}' if aid else '/my-tests')
    await br.close()


async def owner(pw):
    br, page = await context(pw, 1440)
    print('owner signin', await signin(page, {'email': B['owner']['email'], 'password': B['owner']['password']}, '/api/auth/login'))
    await go(page, 'sa_master', '/super-admin')
    tabs = sorted(set(await page.eval_on_selector_all('[data-testid="super-admin-topbar"] a[href^="/super-admin/"]', 'es => es.map(e => e.getAttribute("href"))')))
    print('super admin tabs', len(tabs))
    for t in tabs:
        await go(page, 'sa' + t.replace('/super-admin', '').replace('/', '_'), t)
    for k, t in enumerate(MT, start=1):
        await go(page, f'matched_{k:02d}_{t}', f'/super-admin/matched?tab={t}')
    await br.close()
    return tabs


async def main():
    t0 = time.time()
    async with async_playwright() as pw:
        await student(pw)
        tabs = await owner(pw)
    sec = dotenv_values('/app/backend/.env')['WEBHOOK_CRON_SECRET']
    cron = {}
    with httpx.Client(timeout=30) as c:
        for p in ('maintenance', 'indexnow'):
            r = c.post(f'{API}/api/cron/{p}', json={'event': 'schedule.triggered', 'run_id': f'p10-{p}-{secrets.token_hex(4)}'}, headers={'Authorization': 'Bearer ' + sec})
            cron[p] = r.status_code
    time.sleep(8)
    rec = {d: DB.tejas_cron_receipts.find_one({'_id': {'$regex': f'^(indexnow:)?p10-{d}-'}}, {'_id': 0, 'result': 1}) for d in ('maintenance', 'indexnow')}
    expected_503 = re.compile(r'503|Service Unavailable', re.I)
    other = {k: [e for e in v if not expected_503.search(e)] for k, v in errs.items()}
    out = {'screens': len(screens), 'super_admin_tabs': tabs, 'requests': sum(hosts.values()), 'hosts': dict(hosts), 'jeelive': len(bad), 'jeelive_urls': bad[:10],
           'console_503': sum(len(v) for v in errs.values()) - sum(len(v) for v in other.values()), 'console_other': {k: v for k, v in other.items() if v},
           'cron': cron, 'receipts': rec, 'secs': round(time.time() - t0)}
    json.dump(out, open('/root/p2/p10_walk.json', 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('screens', 'requests', 'hosts', 'jeelive', 'console_503', 'cron', 'receipts', 'secs')}))
    print('console_other', {k: v[:2] for k, v in out['console_other'].items()})


asyncio.run(main())
