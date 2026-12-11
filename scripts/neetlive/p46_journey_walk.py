"""TEST-ONLY (NeetLive Phase 46c, JRN-332 / JRN-334): the whole student journey on the NEET bridge (disposable DB, TEST fixtures),
at 340, 390, iPad (820) and laptop (1440), light and dark. Steps: 1 Home · 2 the NEET UG hub (Results last) · 3 instructions + get-ready ·
4 the player (4 subject tabs, palette, mark for review, keys after Next, timer) · 5 submit + result (out of 720, 4 subject rows, Biology total) ·
6 solutions + analysis · 7 A4 PDF + share picture · 8 Misfire, Compare, My Tests in Profile, Profile, Students and Team (owner).
Every screen: no JEE word, no sideways scroll, no console error. Then JRN-334 on the result page: the owner corrects the key (bonus Q2,
drop Q50) and the result shows the corrected score by default with "Original score" one tap away; Chemistry shows / 176.
Run: bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p46_journey_walk.py"""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p46_eye/'; os.makedirs(EYE, exist_ok=True)
JEE = re.compile(r'\b(JEE|BITSAT|COMEDK|JoSAA|AITS)\b')
BAD, OUT = [], {}
SID = B['n180']


def flag(where, what, info=None):
    BAD.append((where, what, info)); print('BAD', where, what, str(info)[:300], flush=True)


async def look(pg, where, shot=None):
    await pg.wait_for_timeout(600)
    body = await pg.inner_text('body')
    if JEE.findall(body):
        flag(where, 'JEE word', JEE.findall(body)[:3])
    if await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
        flag(where, 'sideways scroll', await pg.evaluate('document.documentElement.scrollWidth'))
    errs = [e for e in pg.errs if 'favicon' not in e]
    if errs:
        flag(where, 'console error', errs[:3])
    pg.errs.clear()
    if shot:
        await pg.screenshot(path=f'{EYE}{shot}.jpeg', quality=30)
    return body


async def journey(pw, width, theme, who, dev=None):
    tag = f'{dev.replace(" ", "_") if dev else width}-{theme}'
    br, ctx, pg = await context(pw, width, theme == 'dark', dev)
    pg.errs = []
    pg.on('console', lambda m: pg.errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: pg.errs.append('pageerror ' + str(e)[:160]))
    pg.on('response', lambda r: OUT.setdefault('http_errors', {}).setdefault(f'{r.status} {r.url.split("?")[0][-70:]}', 0) if r.status >= 400 else None)
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})
    o = {}
    await pg.goto(BASE + '/home', wait_until='networkidle'); await look(pg, f'1 home {tag}', f'1_home_{tag}')
    await pg.goto(BASE + '/exams/neet-ug', wait_until='networkidle'); hub = await look(pg, f'2 hub {tag}', f'2_hub_{tag}')
    heads = await pg.eval_on_selector_all('main h2, main h3', 'es => es.filter(e => e.offsetWidth).map(e => e.innerText.trim()).filter(Boolean)')
    o['hub'] = heads[:12]
    if 'NEET' not in hub:
        flag(f'2 hub {tag}', 'no NEET word')
    res_i = [i for i, h in enumerate(heads) if h.lower().startswith('result')]
    others = [i for i, h in enumerate(heads) if any(w in h.lower() for w in ('mock', 'pyq', 'chapter', 'series'))]
    if res_i and others and res_i[-1] < max(others):
        flag(f'2 hub {tag}', 'Results is not the last section', heads)
    await pg.goto(BASE + f'/sets/{SID}', wait_until='networkidle'); ins = await look(pg, f'3 instructions {tag}', f'3_instructions_{tag}')
    if '180' not in ins:
        flag(f'3 instructions {tag}', 'no 180 on the instructions')
    await api(pg, f'/api/sets/{SID}/preflight', {}, 'POST')
    aid = unwrap(await api(pg, f'/api/sets/{SID}/start', {'start_key': 'p46j-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await look(pg, f'3 get-ready {tag}', f'3_getready_{tag}')
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-next]', timeout=30000)
    parts = await pg.eval_on_selector_all('[data-testid^=player-nav-part-], [data-testid^=player-subject-tab-]', 'es => es.filter(e => e.offsetWidth).map(e => e.innerText.trim())')
    o['tabs'] = parts
    if not all(any(s in p for p in parts) for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')):
        flag(f'4 player {tag}', '4 subject tabs', parts)
    await pg.click('[data-testid=player-next]'); await pg.keyboard.press('b'); await pg.wait_for_timeout(400)
    if not await pg.locator('[data-testid=player-option-B]').is_checked():
        flag(f'4 player {tag}', 'B after Next')
    await pg.click('[data-testid=player-mark-review-toggle]')
    timer = (await pg.locator('[data-testid=player-timer]').first.inner_text()) if await pg.locator('[data-testid=player-timer]').count() else ''
    if not re.search(r'\d+:\d\d', timer):
        flag(f'4 player {tag}', 'timer', timer)
    await look(pg, f'4 player {tag}', f'4_player_{tag}')
    await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
    for _ in range(30):
        if (await api(pg, f'/api/attempts/{aid}/results'))['s'] == 200:
            break
        await pg.wait_for_timeout(1000)
    await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle'); res = await look(pg, f'5 result {tag}', f'5_result_{tag}')
    if '720' not in res:
        flag(f'5 result {tag}', 'out of 720')
    if not await pg.locator('[data-testid=results-subject-biology-total]').count():
        flag(f'5 result {tag}', 'Biology total row')
    if not all(s in res for s in ('Physics', 'Chemistry', 'Botany', 'Zoology')):
        flag(f'5 result {tag}', '4 subject rows')
    if await pg.locator('[data-testid=a2-view-solutions]').count():
        await pg.click('[data-testid=a2-view-solutions]'); await look(pg, f'6 solutions {tag}', f'6_solutions_{tag}')
    await pg.goto(BASE + f'/results/{aid}?view=analysis', wait_until='networkidle'); await look(pg, f'6 analysis {tag}')
    pdf = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(async r => [r.status, (await r.arrayBuffer()).byteLength])", f'{BASE}/api/attempts/{aid}/analysis/report.pdf')
    png = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(async r => [r.status, (await r.arrayBuffer()).byteLength])", f'{BASE}/api/attempts/{aid}/analysis/share.png')
    o['pdf'], o['png'] = pdf, png
    if pdf[0] != 200 or png[0] != 200:
        flag(f'7 pdf/share {tag}', 'not 200', (pdf, png))
    for name, path in (('misfire', '/misfire'), ('profile + My Tests', '/profile')):
        await pg.goto(BASE + path, wait_until='networkidle'); await look(pg, f'8 {name} {tag}', f'8_{name.split()[0]}_{tag}')
    await pg.goto(BASE + f'/results/{aid}?view=compare', wait_until='networkidle'); await look(pg, f'8 compare {tag}')
    OUT[tag] = o
    await br.close()
    return aid


async def owner_pages(pw, width, theme):
    tag = f'{width}-{theme}'
    br, ctx, pg = await context(pw, width, theme == 'dark')
    pg.errs = []
    pg.on('console', lambda m: pg.errs.append(m.text[:160]) if m.type == 'error' else None)
    await signin(pg, '/api/auth/login', B['owner'])
    for name, path in (('students', '/super-admin/students'), ('team', '/super-admin/team')):
        await pg.goto(BASE + path, wait_until='domcontentloaded', timeout=60000)   # iteration 403: the owner pages keep a poll open, so not networkidle
        await pg.wait_for_selector('main h1, main h2', timeout=30000); await look(pg, f'8 {name} {tag}', f'8_{name}_{tag}')
    return br, pg


async def corrected(pw, aid):
    br, pg = await owner_pages(pw, 1440, 'light')
    qs = (await api(pg, f'/api/admin/key-corrections/{SID}'))
    items = (unwrap(qs) or {}).get('questions') or []
    q2 = next((q for q in items if q.get('number') == 2), None); q50 = next((q for q in items if q.get('number') == 50), None)
    r = await api(pg, f'/api/admin/key-corrections/{SID}', {'changes': [{'question_id': q2['id'], 'disposition': 'bonus_all'}, {'question_id': q50['id'], 'disposition': 'dropped'}],
                                                             'note': 'TEST: NTA final key — Q2 bonus, Q50 dropped.'}, 'POST')
    OUT['correction'] = r['s']
    await br.close()
    br, ctx, pg = await context(pw, 390, False)
    pg.errs = []
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
    for _ in range(40):
        j = unwrap(await api(pg, f'/api/attempts/{aid}/results'))
        if (j.get('summary') or {}).get('maximum') == 716:
            break
        await pg.wait_for_timeout(1500)
    await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle'); body = await look(pg, 'JRN-334 corrected result 390', 'jrn334_result_390')
    o = {'max716': '716' in body, 'original_button': await pg.get_by_text('Original score').count() > 0, 'chem176': bool(re.search(r'/\s*176', body)),
         'note': 'Q2' in body or 'bonus' in body.lower() or 'NTA' in body}
    await pg.get_by_text('Original score').first.click(); await pg.wait_for_timeout(1500)
    o['original_720'] = '720' in await pg.inner_text('body')
    asked = []
    pg.on('request', lambda r: asked.append(r.url.split('/api')[-1]) if '/analysis/report.pdf' in r.url or '/analysis/share.png' in r.url else None)
    for t in ('a2-share-scorecard', 'a2-download-report'):
        if await pg.locator(f'[data-testid={t}]').count():
            await pg.locator(f'[data-testid={t}]').first.evaluate('e => e.click()'); await pg.wait_for_timeout(6000)
    o['original_files'] = asked
    o['original_files_named'] = len(asked) >= 2 and all('score_version=original' in u for u in asked)
    await pg.goto(BASE + '/profile?tab=completed', wait_until='networkidle'); await pg.wait_for_timeout(1200)
    card = pg.locator(f'[data-testid*="{aid}"]')
    my = (await card.first.inner_text()) if await card.count() else await pg.inner_text('main')
    o['my_tests_card'] = re.sub(r'\s+', ' ', my)[:200]
    o['my_tests_716'] = '716' in my and str((j.get('summary') or {}).get('score')) in my
    OUT['JRN-334'] = o; print('JRN-334', o, flush=True)
    for k, v in o.items():
        if not v:
            flag('JRN-334', k, o)
    await br.close()


async def main():
    async with async_playwright() as pw:
        first = None
        i = 0
        if os.environ.get('P54_IOS'):   # Phase 54 C3: iPhone 15, iPhone SE, iPad and desktop Safari, light and dark, the same 8 steps
            for theme in ('light', 'dark'):
                for dev in ('iPhone 15', 'iPhone SE', 'iPad (gen 7)', 'Desktop Safari'):
                    await journey(pw, pw.devices[dev]['viewport']['width'], theme, i % 3, dev); i += 1
            json.dump({'out': OUT, 'bad': BAD}, open(EYE + 'walk_ios.json', 'w'), indent=1, default=str)
            print('P54 IOS JOURNEY', 'OK' if not BAD else 'FAIL', len(BAD), flush=True)
            return
        for theme in (('light', 'dark') if not os.environ.get('P46_QUICK') else ('light',)):
            for w in ((340, 390, 820, 1440) if not os.environ.get('P46_QUICK') else (390,)):
                aid = await journey(pw, w, theme, i % 3); i += 1
                first = first or aid
            br, pg = await owner_pages(pw, 390, theme); await br.close()
        await corrected(pw, first)
    json.dump({'out': OUT, 'bad': BAD}, open(EYE + 'walk.json', 'w'), indent=1, default=str)
    print('HTTP', OUT.get('http_errors'), flush=True)
    print('P46 JOURNEY', 'OK' if not BAD else 'FAIL', len(BAD), flush=True)


asyncio.run(main())
