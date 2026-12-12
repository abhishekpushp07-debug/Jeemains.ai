"""TEST-ONLY (NeetLive Phase 63, JRN-356): the practice-engine student pages on the PREVIEW (reads only, TEST student 9000054055).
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
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|AITS|Rapid Fire|High Chance|JeeLive|Jee[ -]Live|J[ -]?Live|JEE[ -]?Live)\b', re.I)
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
EYE = '/app/memory/neetlive/p63_eye/'; os.makedirs(EYE, exist_ok=True)


def guide():
    c = W.httpx.Client(base_url=W.BASE, timeout=60)
    d = c.get('/api/guides').json(); d = d.get('data', d)
    items = d.get('items', d) if isinstance(d, dict) else d
    return (items[0].get('slug') if items else None) or 'no-such-guide'


async def walk(br, w, h, tag, theme, slug, aid):
    k = f'{tag} {theme}'
    ctx, pg = await W.ctx_for(br, w, h, theme, 'done')
    for name, path, wait in (('competitions', '/competitions', '[data-testid=competitions-page]'), ('book-series', '/book-series', 'h1'),
                             ('guides', '/guides', '[data-testid=guides-h1]'), ('guide', f'/guides/{slug}', 'h1'),
                             ('misfire', '/misfire', 'main'), ('choice', '/choice', 'main'), ('chapter-wise', '/exams/neet-ug/chapters', 'main')):
        try:
            await W.screen(pg, f'{name} {k}', path, wait, f'{name}_{tag}_{theme}')
        except Exception as e:   # noqa: BLE001
            W.flag(f'{name} {k}', 'did not open', (pg.seen[-6:], (await pg.inner_text('body'))[:80], repr(e)[:60]))
    if aid:
        pg.seen.clear()
        edge = []   # a 429 with no app "server-timing" header is the preview edge (Cloudflare) throttling the walk, not the app
        pg.on('response', lambda r: edge.append(r.url[-70:]) if r.status == 429 and 'server-timing' not in r.headers else None)
        seen = []
        pg.on('console', lambda m: seen.append('CONSOLE ' + m.text[:400]) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: seen.append(f'FAILED {r.url[-80:]} {r.failure}') if 'ERR_ABORTED' not in str(r.failure) else None)
        pg.on('response', lambda r: seen.append(f'{r.status} {r.url[-80:]} st={"server-timing" in r.headers}') if r.status >= 400 else None)
        try:
            try:
                await W.screen(pg, f'result levels {k}', f'/results/{aid}', '[data-testid=results-subject-split]', f'result_{tag}_{theme}')
            except Exception:   # noqa: BLE001
                if not edge:
                    raise
                EDGE.append((k, edge[:2]))
                await pg.get_by_role('button', name='Try again').first.click()   # the page's own retry, as a student would
                await pg.locator('[data-testid=results-subject-split]').first.wait_for(timeout=60000)
                print('EDGE 429 on', k, '-> Try again opened the result', flush=True)
        except Exception as e:   # noqa: BLE001
            await pg.screenshot(path=f'{EYE}FAILED_result_{tag}_{theme}.jpeg', quality=30)
            print('RESULT FAIL DETAIL', k, pg.seen, (await pg.inner_text('body'))[:200].replace(chr(10), ' | '), flush=True)
            W.flag(f'result levels {k}', 'did not open', repr(e)[:80])
    await ctx.close()


async def main():
    W.jar('done')
    a = W.DB.tejas_attempts.find_one({'user_id': W.UID['done'], 'status': 'completed'}, {'id': 1})
    slug = guide()
    print('guide', slug, 'result', a and a['id'], flush=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for w, h, tag in SIZES:
            for theme in ('light', 'dark'):
                await walk(br, w, h, tag, theme, slug, a and a['id'])
        await br.close()
    print(f'P63 ENGINES WALK screens {W.N[0]} BAD {len(W.BAD)} Cloudflare checks waited out {len(CHALLENGE)}', flush=True)


asyncio.run(main())
