"""TEST-ONLY (NeetLive Phase 32, JRN-261..266): the G3 re-proof walk on the NEET bridge.
1) Word scan of every public and student path at 390 (banned words + "AI"), old exam addresses (BITSAT / COMEDK / JEE) land on NEET pages.
2) A full 180-question NEET paper at 340 px and on laptop (1440): 4 subject tabs, an answer in each subject from the keyboard, the rest of
   a third saved through the app's own answer call, submit from the UI, result = marks out of 720 + Physics / Chemistry / Botany / Zoology
   (+ Biology total), the analysis tab; no sideways scroll, no page errors, no banned words."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BANNED = re.compile(r"JeeLive|\bJEE\b|\bMaths\b|Mathematics|\bnumerical\b|\bshifts?\b|\bIITs?\b|\bNITs?\b|JoSAA|BITSAT|COMEDK|percentile|"
                    r"teeno?n? subjects?|three subjects|(?<![.\w])AI\b", re.I)
KEEP = re.compile(r"(not an |or )?official percentile", re.I)
GUEST = ['/', '/neet-ug/free-mock-tests', '/neet-ug/pyq', '/neet-ug/2027', '/neet-ug/chapter-wise/physics', '/neet-ug/chapter-wise/chemistry',
         '/neet-ug/chapter-wise/botany', '/neet-ug/chapter-wise/zoology', '/guides', '/about', '/how-we-check', '/privacy', '/accessibility', '/contact',
         '/series/all-india-neet', '/login', '/signup']
STUDENT = ['/home', '/exams', '/exams/neet-ug', '/exams/neet-ug/mocks', '/exams/neet-ug/pyq', '/exams/neet-ug/chapters', '/exams/neet-ug/neet-2027',
           '/rank', '/mission', '/profile', '/series/all-india-neet', '/score-200', '/high-chance', '/student-choice', '/matched', '/competitions']
OLD = ['/exams/bitsat', '/exams/comedk', '/exams/jee-main', '/bitsat/free-mock-tests', '/jee-main/2027', '/series/all-india-jee']


def words(t):
    return sorted(set(m.group(0) for m in BANNED.finditer(KEEP.sub('', t))))


async def scan(pg, path, errs):
    await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(600)
    r = {'url': pg.url.replace(BASE, ''), 'bad': words(await pg.inner_text('body')), 'sideways': await pg.evaluate(SIDE)}
    if errs:
        r['errors'] = list(errs); errs.clear()
    return r


async def api(pg, path, body=None, method='GET'):
    return await pg.evaluate("""async ([p,b,m])=>{const r=await fetch('/api'+p,{method:m,credentials:'include',headers:{'Content-Type':'application/json'},
      body:b?JSON.stringify(b):undefined});let j=null;try{j=await r.json()}catch(e){};return {s:r.status,j:j&&j.data!==undefined?j.data:j}}""", [path, body, method])


async def paper(pw, width, phone, out):
    br, ctx, pg = await context(pw, width, False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
    await signin(pg, '/api/auth/phone', {'phone': phone, 'pin': B['pin']})
    await pg.goto(BASE + '/sets/' + B['n180'], wait_until='networkidle')
    row = {'instructions_bad': words(await pg.inner_text('body'))}
    await api(pg, f"/sets/{B['n180']}/preflight", {}, 'POST')
    s = await api(pg, f"/sets/{B['n180']}/start", {'start_key': f'p32-{width}-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
    aid = (s['j'] or {}).get('id'); row['start'] = s['s']
    await pg.goto(BASE + '/attempts/' + aid, wait_until='networkidle'); await pg.wait_for_timeout(1200)
    tabs = pg.locator('[data-testid^=player-subject-tab-], [data-testid^=subject-tab-]')
    row['tabs'] = [(await tabs.nth(i).inner_text()).strip()[:20] for i in range(await tabs.count())]
    keyed = 0
    for i in range(await tabs.count()):
        await tabs.nth(i).click(); await pg.wait_for_timeout(400)
        await pg.keyboard.press('a'); await pg.wait_for_timeout(500)
        keyed += '1 / 45' in (await tabs.nth(i).inner_text())   # counted only when the tab counter shows the saved answer
    a = await api(pg, f'/attempts/{aid}')
    qs = (a['j'] or {}).get('questions') or []
    codes = []
    for i, q in enumerate([q for j, q in enumerate(qs) if j % 45 not in (0,)][:60]):   # a third of the paper, all four subjects
        codes.append((await api(pg, f"/attempts/{aid}/answers/{q['id']}", {'value': 'ABCD'[i % 4], 'revision': 1, 'request_id': os.urandom(8).hex()}, 'PUT'))['s'])
    row['save'] = sorted(set(codes))
    row['player_bad'], row['player_sideways'] = words(await pg.inner_text('body')), await pg.evaluate(SIDE)
    await pg.screenshot(path=f'/root/p2/p32_player_{width}.jpg', quality=45, type='jpeg')
    sub = pg.locator('[data-testid=player-submit-button]:visible, button:visible:has-text("Submit")')
    row['submit_buttons'] = await sub.count()
    if not await sub.count():   # small screens keep Submit in the question palette / menu
        more = pg.locator('text=Question navigator').first
        if await more.count():
            await more.click(); await pg.wait_for_timeout(500)
    await sub.first.click(timeout=10000); await pg.wait_for_timeout(600)
    dlg = pg.locator('[role=alertdialog] button:has-text("Submit"), [role=dialog] button:has-text("Submit")')
    if await dlg.count():
        await dlg.last.click()
    await pg.wait_for_timeout(4000)
    row['after_submit'] = pg.url.replace(BASE, '')
    if '/results' not in pg.url:
        await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle'); await pg.wait_for_timeout(2500)
    body = await pg.inner_text('body')
    row['result'] = {'720': '720' in body, 'subjects': [x for x in ('Physics', 'Chemistry', 'Botany', 'Zoology', 'Biology') if x in body],
                     'bad': words(body), 'sideways': await pg.evaluate(SIDE),
                     'ctx': [KEEP.sub('', body)[max(0, m.start() - 90):m.end() + 40] for m in BANNED.finditer(KEEP.sub('', body))][:4]}
    await pg.screenshot(path=f'/root/p2/p32_result_{width}.jpg', quality=45, type='jpeg')
    tab = pg.locator('[data-testid*=analysis-tab], [role=tab]:has-text("Analysis"), a:has-text("Analysis")').first
    if await tab.count():
        await tab.click(); await pg.wait_for_timeout(2500)
        row['analysis'] = {'bad': words(await pg.inner_text('body')), 'sideways': await pg.evaluate(SIDE)}
    row['keyed'], row['errors'] = keyed, errs
    await br.close()
    out[f'paper_{width}'] = row


async def main():
    out = {}
    async with async_playwright() as pw:
        br, ctx, pg = await context(pw, 390, False)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
        out['guest'] = {p: await scan(pg, p, errs) for p in GUEST}
        await br.close()
        br, ctx, pg = await context(pw, 390, False)
        pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
        out['student'] = {p: await scan(pg, p, errs) for p in STUDENT}
        out['old'] = {p: (await scan(pg, p, errs))['url'] for p in OLD}
        await br.close()
        await paper(pw, 340, B['phones'][1], out)
        await paper(pw, 1440, B['phones'][2], out)
    bad = {k: {p: v['bad'] for p, v in out[k].items() if v.get('bad')} for k in ('guest', 'student')}
    side = {k: [p for p, v in out[k].items() if v.get('sideways')] for k in ('guest', 'student')}
    errs = {k: {p: v['errors'] for p, v in out[k].items() if v.get('errors')} for k in ('guest', 'student')}
    print(json.dumps(out, indent=1, ensure_ascii=False)[:7000])
    print('SUMMARY', json.dumps({'paths': len(GUEST) + len(STUDENT), 'bad': bad, 'sideways': side, 'errors': errs, 'old': out['old'],
                                 'paper': {w: {k: out[f'paper_{w}'].get(k) for k in ('tabs', 'start', 'save', 'after_submit', 'result', 'analysis', 'player_bad', 'player_sideways', 'errors')} for w in (340, 1440)}},
                                ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
