"""TEST-ONLY (NeetLive Phase 66c, JRN-363): High Chance and Score 650 pages on the PREVIEW (reads only, TEST student 9000054055).
Competitions, Book series, Guides (list + a guide, or the calm missing page), Level aur Tags on a result (G5 fixture), Misfire, Student
Choice and the Chapter-wise address (switch Off on the preview: calm). 340 / 390 / laptop × light + dark: no JEE word, no sideways
scroll, no page error, no API 5xx. Refresh the G5 fixtures first (seed_preview_g5.py).
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/p63_engines_walk.py"""
import sys, types
import asyncio, os, re, time
import httpx
from pymongo import MongoClient
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
EYE = '/app/memory/neetlive/p54_eye/'; os.makedirs(EYE, exist_ok=True)
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|Rapid Fire|JeeLive|Jee[ -]Live|J[ -]?Live|JEE[ -]?Live)\b', re.I)   # High Chance is NeetLive's own product name (Phase 66)
SIZES = [(340, 760, 'p340'), (390, 844, 'p390'), (768, 1024, 'ipad'), (1440, 900, 'laptop')]
WHO = {'busy': ('9000054054', '5454'), 'done': ('9000054055', '5455')}
BAD, N, UID, CL = [], [0], {}, {}


def flag(where, what, info=None):
    BAD.append((where, what, info)); print('BAD', where, what, str(info)[:300], flush=True)


def jar(who):
    c = httpx.Client(base_url=BASE, timeout=60)
    for wait in (0, 5, 15, 30):   # the preview edge (no app server-timing header) may throttle a burst of sign-ins: wait and retry
        time.sleep(wait)
        r = c.post('/api/auth/phone', json={'phone': WHO[who][0], 'pin': WHO[who][1]})
        if r.status_code == 200 or 'server-timing' in r.headers:
            break
        print('EDGE sign-in', r.status_code, flush=True)
    assert r.status_code == 200, (r.status_code, r.text[:120])
    d = r.json().get('data', r.json()); UID[who] = (d.get('user') or d)['id']; CL[who] = c
    return [{'name': k, 'value': v, 'url': BASE} for k, v in c.cookies.items()]


async def ctx_for(br, w, h, theme, who=None):
    mobile = w < 500
    ctx = await br.new_context(viewport={'width': w, 'height': h}, has_touch=w < 1000, is_mobile=mobile,
                               user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148' if mobile else None)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    if who:
        await ctx.add_cookies(jar(who))
    pg = await ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:160]))
    pg.on('response', lambda r: pg.errs.append(f'{r.status} {r.url[-60:]}') if r.status >= 500 and '/api/' in r.url else None)   # e.g. a 503 read = a console error
    pg.seen, pg.edge = [], []
    pg.on('response', lambda r: pg.edge.append(r.url[-60:]) if r.status == 429 and 'app;dur' not in r.headers.get('server-timing', '') else None)
    pg.on('console', lambda m: pg.seen.append('CONSOLE ' + m.text[:300]) if m.type == 'error' and 'posthog' not in m.text else None)
    pg.on('requestfailed', lambda r: pg.seen.append(f'FAILED {r.url[-80:]} {r.failure}') if 'ERR_ABORTED' not in str(r.failure) and 'posthog' not in r.url else None)
    pg.on('response', lambda r: pg.seen.append(f'{r.status} {r.url[-80:]} app={"server-timing" in r.headers}') if r.status >= 400 and 'posthog' not in r.url else None)
    return ctx, pg


CHALLENGE = []   # the preview's Cloudflare bot check ("Performing security verification", an HTML 429) sometimes stops the headless browser


async def screen(pg, where, path, wait, shot):
    for tries in range(4):
        pg.edge.clear()
        await pg.goto(BASE + path)
        try:
            await pg.locator(wait).first.wait_for(timeout=60000 if tries == 3 else 20000)
            break
        except Exception:   # noqa: BLE001
            # only the edge's own 429 (no app "server-timing: app;dur") or its bot check page is waited out; an app error still fails
            if tries == 3 or not (pg.edge or 'Performing security verification' in await pg.inner_text('body')):
                raise
            CHALLENGE.append(where); print('EDGE Cloudflare 429 / check on', where, pg.edge[:2], '- wait and open again', flush=True)
            await pg.wait_for_timeout(15000)
    await pg.wait_for_timeout(700)
    N[0] += 1
    body = await pg.inner_text('body')
    if JEE.findall(body):
        flag(where, 'JeeLive word', JEE.findall(body)[:3])
    if await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
        flag(where, 'sideways scroll')
    if pg.errs:
        flag(where, 'page error', pg.errs[:2]); pg.errs.clear()
    await pg.screenshot(path=f'{EYE}{shot}.jpeg', quality=30)
    return body
W = types.SimpleNamespace(**{k: globals()[k] for k in ('BASE', 'DB', 'flag', 'jar', 'ctx_for', 'screen', 'N', 'BAD', 'UID', 'httpx')})

SIZES = [(340, 760, 'p340'), (390, 844, 'p390'), (1440, 900, 'laptop')]
EDGE = []
OWNER = []
EYE = '/app/memory/neetlive/p78_eye/'; os.makedirs(EYE, exist_ok=True)


def guide():
    c = W.httpx.Client(base_url=W.BASE, timeout=60)
    d = c.get('/api/guides').json(); d = d.get('data', d)
    items = d.get('items', d) if isinstance(d, dict) else d
    return (items[0].get('slug') if items else None) or 'no-such-guide'


async def walk(br, w, h, tag, theme, slug, aid):
    k = f'{tag} {theme}'
    ctx, pg = await W.ctx_for(br, w, h, theme, 'done')
    try:
        await W.screen(pg, f'home {k}', '/', '[data-testid=exam-home-exam-card-grid]', f'home_{tag}_{theme}')
        await pg.wait_for_timeout(1500)
        tile = pg.locator('[data-testid=exam-home-exam-card-student-choice]')   # owner 12 Dec: always shown; closed reads "jaldi khulega"
        if not await tile.count() or 'jaldi khulega' not in (await tile.inner_text()):
            W.flag(f'home {k}', 'the Student Choice tile is missing, or does not say "jaldi khulega" while Choice is closed')
    except Exception as e:   # noqa: BLE001
        W.flag(f'home {k}', 'did not open', repr(e)[:80])
    r = await pg.request.get(BASE + '/api/admin/matched/exams')
    if r.status != 403:
        W.flag(f'student {k}', 'a student reached Matched', r.status)
    await ctx.close()
    ctx = await br.new_context(viewport={'width': w, 'height': h}, color_scheme=theme); await ctx.add_cookies(OWNER)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page(); pg.errs = []; pg.seen = []; pg.edge = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200]))
    pg.on('response', lambda r: pg.edge.append(r.url[-60:]) if r.status == 429 and 'app;dur' not in r.headers.get('server-timing', '') else None)
    try:
        await W.screen(pg, f'matched {k}', '/super-admin/matched', '[data-testid=matched-page]', f'matched_{tag}_{theme}')
        for tab, wait in [(t, '[data-testid=matched-page]') for t in ('upload', 'mocks', 'review', 'cards', 'papers', 'students', 'yaad', 'bank', 'january', 'exams', 'issues', 'settings')]:
            await pg.locator(f'[data-testid=matched-tab-{tab}]').first.click()
            await (pg.get_by_text(wait).first if not wait.startswith('[') else pg.locator(wait).first).wait_for(timeout=20000)
            await pg.wait_for_timeout(1200)
            W.N[0] += 1
            body = await pg.inner_text('body')   # ids too: NeetLive shows AITS-Mxx-Qyyy as Series-Mxx-Qyyy (Phase 81 fix)
            if JEE.findall(body) or re.search(r'Mathematics|\b[Ss]hifts?\b|JEE|January|\bAITS\b', body):
                W.flag(f'matched-{tab} {k}', 'JeeLive word', (JEE.findall(body) + re.findall(r'Mathematics|\b[Ss]hifts?\b|JEE|January|\bAITS\b', body))[:3])
            if await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
                W.flag(f'matched-{tab} {k}', 'sideways scroll')
            if pg.errs:
                W.flag(f'matched-{tab} {k}', 'page error', pg.errs[:2]); pg.errs.clear()
            await pg.screenshot(path=f'{EYE}matched-{tab}_{tag}_{theme}.jpeg', quality=30)
    except Exception as e:   # noqa: BLE001
        W.flag(f'matched {k}', 'did not open', ((await pg.inner_text('body'))[:120], repr(e)[:80]))
    await ctx.close()


async def main():
    W.jar('done')
    c = W.httpx.Client(base_url=BASE, timeout=60)
    r = c.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}); assert r.status_code == 200, r.text[:160]
    OWNER[:] = [{'name': k, 'value': v, 'url': BASE} for k, v in c.cookies.items()]
    a = W.DB.tejas_attempts.find_one({'user_id': W.UID['done'], 'status': 'completed'}, {'id': 1})
    slug = guide()
    print('guide', slug, 'result', a and a['id'], flush=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for w, h, tag in SIZES:
            for theme in ('light', 'dark'):
                await walk(br, w, h, tag, theme, slug, a and a['id'])
        await br.close()
    print(f'P78 MATCHED WALK screens {W.N[0]} BAD {len(W.BAD)} Cloudflare checks waited out {len(CHALLENGE)}', flush=True)


asyncio.run(main())
