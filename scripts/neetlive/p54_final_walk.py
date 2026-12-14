"""TEST-ONLY (NeetLive Phase 54, JRN-338..341): the final G5 walk on the PREVIEW — 340 px, 390 px, iPad and laptop, light and dark.
Signed out: landing, login, sign-up, free mock tests. Signed in with the Phase 54 G5 fixtures (seed_preview_g5.py):
- "TEST G5 Student" (in progress + a corrected result): home, My Tests opens on In progress; the result shows the latest key
  (e.g. 364 / 716) by default and "Original score" (e.g. 356) one tap away — the numbers are read from the API
- "TEST G5 Student Done" (nothing in progress): My Tests opens on Completed (C2); the tab order stays Completed · In progress · Saved
Phase 54 follow-up: the open tab is the only filled one (royal blue), no In progress flash for the done student, the key note once + the plain helper line.
Each screen: no JEE word, no sideways scroll, no page error. Reads only; nothing is written.
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/p54_final_walk.py"""
import asyncio, os, re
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
    r = c.post('/api/auth/phone', json={'phone': WHO[who][0], 'pin': WHO[who][1]}); assert r.status_code == 200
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
    return ctx, pg


async def screen(pg, where, path, wait, shot):
    await pg.goto(BASE + path); await pg.locator(wait).first.wait_for(timeout=60000); await pg.wait_for_timeout(700)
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


SUM_JS = """() => { const el = document.querySelector('[data-testid=results-subject-split]'); const t = el ? el.innerText : '';
  const m = [...t.matchAll(/(Physics|Chemistry|Botany|Zoology)\\s+(-?\\d+)\\s*\\/\\s*(\\d+)/g)];
  return [m.reduce((a, x) => a + +x[2], 0), m.reduce((a, x) => a + +x[3], 0)]; }"""


FLASH = """window.__flash = []; new MutationObserver(() => {
  if (document.querySelector('[data-testid=my-tests-tab-progress][data-state=active]')) window.__flash.push('progress tab shown open');
  const e = document.querySelector('[data-testid=my-tests-empty]'); if (e && !location.search.includes('tab=completed')) window.__flash.push('empty list: ' + e.innerText.slice(0, 40));
}).observe(document, {subtree: true, childList: true, attributes: true, attributeFilter: ['data-state']});"""
PILLS = """() => [...document.querySelectorAll('[data-testid^=my-tests-tab-]')].map(t => [t.dataset.testid.replace('my-tests-tab-', ''), t.dataset.state, getComputedStyle(t).backgroundColor])"""
BLUE, ORANGE = 'rgb(35, 80, 217)', 'rgb(250, 119, 30)'


async def pills(pg, where):
    got = await pg.evaluate(PILLS)
    for name, state, bg in got:
        if state == 'active' and bg != BLUE:
            flag(where, 'the open tab is not filled royal blue', (name, bg))
        if state != 'active' and (bg == BLUE or bg == ORANGE):
            flag(where, 'a closed tab is filled', (name, bg))


async def active_tab(pg):
    await pg.locator('[data-testid^=my-tests-tab-][data-state=active]').first.wait_for(timeout=30000)
    await pg.wait_for_timeout(1500)
    return (await pg.locator('[data-testid^=my-tests-tab-][data-state=active]').first.get_attribute('data-testid')).replace('my-tests-tab-', '')


async def walk(br, w, h, tag, theme):
    k = f'{tag} {theme}'
    ctx, pg = await ctx_for(br, w, h, theme)
    for path, wait, name in (('/', '[data-testid=public-header-logo]', 'landing'), ('/login', '[data-testid=student-login-phone-input]', 'login'),
                             ('/signup', '[data-testid=student-confirm-pin-input]', 'signup'), ('/neet-ug/free-mock-tests', 'h1', 'free'),
                             ('/contact', 'h1', 'contact'), ('/accessibility', 'h1', 'accessibility')):
        await screen(pg, f'{name} {k}', path, wait, f'{name}_{tag}_{theme}')
    await ctx.close()
    ctx, pg = await ctx_for(br, w, h, theme, 'busy')
    await screen(pg, f'home {k}', '/home', '[data-testid=home-greeting]', f'home_{tag}_{theme}')
    await screen(pg, f'my tests busy {k}', '/profile', '[data-testid^=my-tests-tab-]', f'mytests_busy_{tag}_{theme}')
    order = [await t.get_attribute('data-testid') for t in await pg.locator('[data-testid^=my-tests-tab-]').all()]
    if order != ['my-tests-tab-completed', 'my-tests-tab-progress', 'my-tests-tab-saved']:
        flag(f'my tests {k}', 'tab order changed', order)
    if (t := await active_tab(pg)) != 'progress':
        flag(f'my tests busy {k}', 'with a paper in progress it should open on In progress', t)
    await pills(pg, f'my tests busy {k}')
    s = DB.tejas_sets.find_one({'title': 'TEST NEET G5 corrected mock (fixture)', 'archived': {'$ne': True}})
    a = DB.tejas_attempts.find_one({'set_id': s['id'], 'status': 'completed', 'user_id': UID['busy'], 'original_summary.attempted': {'$gt': 0}})
    if not a:
        flag(f'result {k}', 'G5 fixture attempt not found (run seed_preview_g5.py)')
    else:
        await screen(pg, f'result {k}', f'/results/{a["id"]}', '[data-testid=results-subject-split]', f'result_{tag}_{theme}')
        split = SUM_JS
        want = [(CL['busy'].get(f'/api/attempts/{a["id"]}/results', params=p).json().get('data') or {}).get('summary', {}) for p in ({}, {'score_version': 'original'})]
        lat = await pg.evaluate(split)
        box = await pg.locator('.grade-history').inner_text()
        note = await pg.get_by_test_id('key-change-note').inner_text()
        if box.count(note.strip()) != 1 or 'Select a version explicitly' in box:
            flag(f'result {k}', 'the key note is not shown once / old helper words', box[:300])
        if 'The score shown uses the latest answer key' not in await pg.get_by_test_id('score-version-help').inner_text():
            flag(f'result {k}', 'helper line does not say the latest answer key', await pg.get_by_test_id('score-version-help').inner_text())
        if lat != [want[0]['score'], want[0]['maximum']] or want[0]['score'] == want[1]['score']:
            flag(f'result {k}', 'default is not the latest key', (lat, want[0].get('score'), want[1].get('score')))
        await pg.get_by_test_id('score-version-original').click()
        try:
            await pg.wait_for_function(f"() => {{ const v = ({split})(); return v[0] === {want[1]['score']}; }}", timeout=30000)
        except Exception:  # noqa: BLE001
            flag(f'result {k}', '"Original score" does not show the original', (await pg.evaluate(split), want[1]['score']))
        if 'original score, as submitted' not in await pg.get_by_test_id('score-version-help').inner_text():
            flag(f'result {k}', 'helper line on the original view', await pg.get_by_test_id('score-version-help').inner_text())
        await pg.screenshot(path=f'{EYE}result_original_{tag}_{theme}.jpeg', quality=30)
    await ctx.close()
    ctx, pg = await ctx_for(br, w, h, theme, 'done')
    await ctx.add_init_script(FLASH)
    await screen(pg, f'my tests done {k}', '/profile', '[data-testid^=my-tests-tab-]', f'mytests_done_{tag}_{theme}')
    if (t := await active_tab(pg)) != 'completed':
        flag(f'my tests done {k}', 'with nothing in progress it should open on Completed (C2)', t)
    await pills(pg, f'my tests done {k}')
    if fl := await pg.evaluate('window.__flash'):
        flag(f'my tests done {k}', 'In progress flashed before Completed', fl[:3])
    if 'tab=completed' not in pg.url:
        flag(f'my tests done {k}', 'url does not carry tab=completed', pg.url)
    await ctx.close()


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for w, h, tag in SIZES:
            for theme in ('light', 'dark'):
                try:
                    await walk(br, w, h, tag, theme)
                except Exception as e:  # noqa: BLE001
                    flag(f'{tag} {theme}', 'walk broke', repr(e)[:300])
        await br.close()
    print(f'P54 FINAL WALK screens {N[0]}', 'OK' if not BAD else 'FAIL', len(BAD))


asyncio.run(main())
