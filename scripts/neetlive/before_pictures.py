"""TEST-ONLY (NeetLive Phase 4): before-pictures of every guide 03/04 screen + per-screen console / a11y / sideways-scroll baseline.
Needs a running tests/signin_bridge.py (env BRIDGE_OUT, BRIDGE_PORT, BRIDGE_DB). Preview frontend, /api/** routed to the bridge, outside hosts stubbed.
Writes /app/memory/neetlive/before_pictures/{*.jpg,index.csv,a11y_baseline.csv}."""
import asyncio, csv, json, os, re, time
from pathlib import Path
from pymongo import MongoClient
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = f"http://127.0.0.1:{os.environ['BRIDGE_PORT']}"
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
OUT = Path(os.environ.get('P4_OUT', '/app/memory/neetlive/before_pictures')); OUT.mkdir(parents=True, exist_ok=True)  # Phase 19: P4_OUT re-runs the baseline elsewhere
DB = MongoClient('mongodb://localhost:27017')[os.environ['BRIDGE_DB']]
assert os.environ['BRIDGE_DB'].startswith('tejas_isolated_')
SET = (DB.tejas_sets.find_one({}, {'id': 1}) or {}).get('id', 'none')
STUBS = ['https://jeelive-mobile.emergent.host/**', 'https://tribeapp.pro/**', 'https://jeelive.ai/**', 'https://play.google.com/**',
         'https://us.i.posthog.com/**', 'https://us-assets.i.posthog.com/**']
METRICS = """() => { const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
  return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
 const ctl = [...document.querySelectorAll('a[href],button,[role=button],[role=tab],input:not([type=hidden]),select,textarea,[role=switch]')].filter(vis);
 const small = ctl.filter(e => { const r = e.getBoundingClientRect(); return r.width < 44 || r.height < 44; }).length;
 const name = e => (e.getAttribute('aria-label') || e.getAttribute('title') || e.getAttribute('placeholder') || (e.labels && e.labels[0] && e.labels[0].innerText) || e.innerText || e.value || '').trim();
 const unlabeled = ctl.filter(e => !name(e) && !e.querySelector('img[alt]:not([alt=""])')).length;
 return {controls: ctl.length, small, unlabeled, sideways: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
         h1: (document.querySelector('h1,h2') || {}).innerText || ''}; }"""
rows, a11y = [], []


async def context(pw, width, dark):
    br = await pw.chromium.launch()
    ctx = await br.new_context(viewport={'width': width, 'height': 900 if width > 500 else 800})
    if dark:
        await ctx.add_init_script("try{localStorage.setItem('jeelive-theme','dark')}catch(e){}")
    for s in STUBS:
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
    page = await ctx.new_page(); page.errs = []
    page.on('console', lambda m: page.errs.append(m.text[:120]) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page.errs.append('PAGEERROR ' + str(e)[:120]))
    return br, ctx, page


EMPTY = re.compile(r'(abhi koi [a-z ]{0,30}nahi[a-z]*|koi [a-z]{2,20} nahi (?:hai|mila|hua)|kuch nahi mila|no [a-z]{2,20} yet|nothing (?:here|yet)|abhi khaali)', re.I)


async def shot(page, screen, width, mode, empty=''):
    await page.wait_for_timeout(1800)
    f = OUT / f'{screen}__{width}__{mode}.jpg'
    await page.screenshot(path=str(f), type='jpeg', quality=55, full_page=False)
    m = await page.evaluate(METRICS)
    txt = (await page.inner_text('body'))[:20000]
    hits = sorted({h.lower() for h in EMPTY.findall(txt)})
    if hits:
        empty = '; '.join([e for e in [empty, 'EMPTY STATE: ' + ' | '.join(hits[:3])] if e])
    rows.append([screen, width, mode, str(f), f.stat().st_size, page.url.replace(BASE, '') or '/', empty])
    a11y.append([screen, width, mode, len(page.errs), m['small'], m['unlabeled'], m['controls'], int(m['sideways']), m['h1'][:50].replace('\n', ' ')])
    page.errs.clear()


async def go(page, path):
    await page.goto(BASE + path, wait_until='domcontentloaded')
    try:
        await page.wait_for_load_state('networkidle', timeout=12000)
    except Exception:  # noqa: BLE001
        pass


async def signin(page, body, path):
    await go(page, '/privacy')
    r = await page.evaluate("async ([p,b]) => (await fetch(p, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(b), credentials:'include'})).status", [path, body])
    return r


STUDENT = [('landing', '/', 0), ('signup', '/signup', 0), ('signin', '/login', 0), ('guides', '/guides', 0)]
STUDENT_IN = [('home', '/home'), ('exam_hub', '/exams/jee-main'), ('mock_tests', '/exams/jee-main/mocks'), ('chapter_wise', '/exams/jee-main/chapters'),
              ('pyq_papers', '/exams/jee-main/pyq'), ('real_paper_jan2027', '/exams/jee-main/jan-2027'), ('instructions', f'/sets/{SET}'),
              ('series_hub', '/series/all-india-jee'), ('series_analysis', '/series/all-india-jee/analysis'), ('practice_choice', '/choice'),
              ('practice_high_chance', '/high-chance'), ('practice_score200', '/score-200'), ('practice_test_pass', '/test-pass'),
              ('practice_misfire', '/misfire'), ('practice_book_series', '/book-series'), ('practice_competitions', '/competitions'),
              ('rank', '/rank'), ('mission', '/mission'), ('my_tests', '/my-tests'), ('profile', '/profile')]
SA = ['Library', 'Students', 'Team', 'Student Choice', 'High chance', 'Solution button', 'Score 200', 'Level aur Tags', 'Final check', 'Guides']


async def student(pw, width, mode):
    br, ctx, page = await context(pw, width, mode == 'dark')
    for name, path, _ in STUDENT:
        await go(page, path); await shot(page, name, width, mode)
    code = await signin(page, {'phone': B['phones'][0], 'pin': B['pin']}, '/api/auth/phone')
    print('student signin', width, mode, code)
    for name, path in STUDENT_IN:
        await go(page, path); await shot(page, name, width, mode)
        if name == 'instructions':
            for label in ('get_ready', 'player'):
                btn = page.get_by_role('button', name=re.compile(r'start|begin|shuru|continue|aage|ready|i am ready', re.I)).first
                try:
                    await btn.click(timeout=6000); await page.wait_for_timeout(2500); await shot(page, label, width, mode)
                except Exception:  # noqa: BLE001
                    await shot(page, label, width, mode, empty='button not found: state as shown')
            for label in ('result', 'analysis'):
                aid = (DB.tejas_attempts.find_one({'status': {'$in': ['completed', 'submitted']}}, {'id': 1}) or {}).get('id')
                await go(page, f'/results/{aid}' if aid else '/my-tests')
                await shot(page, label, width, mode, empty='' if aid else 'no finished attempt: My Tests shown')
    await br.close()


async def owner(pw, width, mode):
    br, ctx, page = await context(pw, width, False)
    code = await signin(page, {'email': B['owner']['email'], 'password': B['owner']['password']}, '/api/auth/login')
    print('owner signin', width, code)
    await go(page, '/super-admin'); await shot(page, 'sa_01_master', width, mode)
    for i, chip in enumerate(['mock fix karne hain', 'student report']):
        try:
            await page.get_by_text(re.compile(chip, re.I)).first.click(timeout=5000); await shot(page, ['sa_15_fix_mocks', 'sa_14_student_reports'][i], width, mode)
        except Exception:  # noqa: BLE001
            await shot(page, ['sa_15_fix_mocks', 'sa_14_student_reports'][i], width, mode, empty='chip not clickable (0 items)')
        await go(page, '/super-admin')
    try:
        await page.get_by_text(re.compile('JEE Main', re.I)).first.click(timeout=5000); await shot(page, 'sa_02_exam_types', width, mode)
        await page.get_by_text(re.compile('Mock', re.I)).first.click(timeout=5000); await shot(page, 'sa_03_type_mocks', width, mode)
    except Exception:  # noqa: BLE001
        await shot(page, 'sa_02_exam_types', width, mode, empty='exam row not clickable'); await shot(page, 'sa_03_type_mocks', width, mode, empty='exam row not clickable')
    for n, tab in enumerate(SA, start=4):
        await go(page, '/super-admin')
        try:
            await page.locator('[data-testid="super-admin-topbar"]').get_by_text(tab, exact=True).first.click(timeout=6000)
            await shot(page, f'sa_{n:02d}_{tab.lower().replace(" ", "_")}', width, mode)
        except Exception as e:  # noqa: BLE001
            await shot(page, f'sa_{n:02d}_{tab.lower().replace(" ", "_")}', width, mode, empty='tab not found ' + str(e)[:40])
    await matched(page, width, mode)
    await br.close()


MT = ['upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings']


async def matched(page, width, mode):
    for k, t in enumerate(MT, start=1):
        await go(page, f'/super-admin/matched?tab={t}'); await shot(page, f'matched_{k:02d}_{t}', width, mode)


async def only_matched(pw):
    for w in (390, 1440):
        br, ctx, page = await context(pw, w, False)
        await signin(page, {'email': B['owner']['email'], 'password': B['owner']['password']}, '/api/auth/login')
        await matched(page, w, 'light'); await br.close()


async def main():
    t0 = time.time()
    if os.environ.get('ONLY_MATCHED'):
        old = list(csv.reader(open(OUT / 'index.csv')))[1:]; olda = list(csv.reader(open(OUT / 'a11y_baseline.csv')))[1:]
        async with async_playwright() as pw:
            await only_matched(pw)
        rows[:0] = [r for r in old if not r[0].startswith('matched_')]; a11y[:0] = [r for r in olda if not r[0].startswith('matched_')]
    else:
      async with async_playwright() as pw:
        for w in (390, 1440):
            await owner(pw, w, 'light')
        for w, mode in ((390, 'light'), (1440, 'light'), (340, 'light'), (390, 'dark')):
            await student(pw, w, mode)
    with open(OUT / 'index.csv', 'w', newline='') as fh:
        csv.writer(fh).writerows([['screen', 'width', 'mode', 'path', 'bytes', 'url', 'empty_state_note']] + rows)
    with open(OUT / 'a11y_baseline.csv', 'w', newline='') as fh:
        csv.writer(fh).writerows([['screen', 'width', 'mode', 'console_errors', 'tap_targets_under_44px', 'unlabeled_controls', 'controls', 'sideways_scroll', 'heading']] + a11y)
    print('PICTURES', len(rows), 'secs', round(time.time() - t0))


asyncio.run(main())
