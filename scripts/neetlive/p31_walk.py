"""TEST-ONLY (NeetLive Phase 31, JRN-253 / 254 / 256 / 258 / 259): word walk on the NEET bridge at 390 / 1440. Every page's visible text is
scanned for the word map's banned words and for "AI" (the .ai of NeetLive.ai is the brand). Guest: landing, header, footer, SEO pages,
guides, an old JEE address. TEST student: Home, exam hub, sections, a paper's instructions and the player, Rank, Mission, My Tests,
Profile, series. No sideways scroll, no page errors."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BANNED = re.compile(r"JeeLive|\bJEE\b|\bMaths\b|Mathematics|\bnumerical\b|\bshifts?\b|\bIITs?\b|\bNITs?\b|JoSAA|BITSAT|COMEDK|percentile|"
                    r"teeno?n? subjects?|three subjects|(?<![.\w])AI\b", re.I)
KEEP = re.compile(r"not an official percentile|official percentile", re.I)   # NTA's term in disclaimers (ledger)
GUEST = ['/', '/neet-ug/free-mock-tests', '/neet-ug/pyq', '/neet-ug/chapter-wise/botany', '/neet-ug/2027', '/guides', '/about', '/how-we-check', '/accessibility', '/jee-main/pyq']
STUDENT = ['/home', '/exams/neet-ug', '/exams/neet-ug/mocks', '/exams/neet-ug/chapters', '/rank', '/mission', '/my-tests', '/profile', '/series/all-india-neet', '/score-200', '/high-chance']


async def scan(pg, path, row, errs):
    await pg.goto(BASE + path, wait_until='networkidle')
    await pg.wait_for_timeout(700)
    t = KEEP.sub('', await pg.inner_text('body'))
    row[path] = {'url': pg.url.replace(BASE, ''), 'bad': sorted(set(m.group(0) for m in BANNED.finditer(t))), 'sideways': await pg.evaluate(SIDE)}
    if errs:
        row[path]['errors'] = list(errs); errs.clear()


async def main():
    out = {}
    async with async_playwright() as pw:
        for w in (390, 1440):
            row, errs = {}, []
            br, ctx, pg = await context(pw, w, False)
            pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
            for p in GUEST:
                await scan(pg, p, row, errs)
            await pg.goto(BASE + '/', wait_until='networkidle')
            row['/']['tagline'] = 'Crack NEET with Live Power.' in await pg.inner_text('body')
            row['footer_guides'] = await pg.locator('[data-testid=footer-guides]').first.inner_text() if await pg.locator('[data-testid=footer-guides]').count() else None
            await br.close()
            br, ctx, pg = await context(pw, w, False)
            pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
            row['login'] = await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
            for p in STUDENT:
                await scan(pg, p, row, errs)
            await pg.goto(BASE + '/exams/neet-ug/mocks', wait_until='networkidle')
            link = pg.locator('a[href^="/sets/"]').first
            if await link.count():
                await link.click(); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(700)
                t = await pg.inner_text('body')
                row['instructions'] = {'url': pg.url.replace(BASE, ''), 'bad': sorted(set(m.group(0) for m in BANNED.finditer(KEEP.sub('', t)))), 'sideways': await pg.evaluate(SIDE)}
                start = pg.locator('[data-testid=set-start-button], [data-testid=start-test-button], button:has-text("Start")').first
                if await start.count():
                    await start.click(); await pg.wait_for_timeout(2500)
                    t = await pg.inner_text('body')
                    row['player'] = {'url': pg.url.replace(BASE, ''), 'bad': sorted(set(m.group(0) for m in BANNED.finditer(KEEP.sub('', t)))), 'sideways': await pg.evaluate(SIDE)}
            row['errors'] = errs
            await br.close()
            out[str(w)] = row
    bad = {w: {p: v['bad'] for p, v in r.items() if isinstance(v, dict) and v.get('bad')} for w, r in out.items()}
    side = {w: [p for p, v in r.items() if isinstance(v, dict) and v.get('sideways')] for w, r in out.items()}
    print(json.dumps(out, indent=1, ensure_ascii=False)[:9000])
    print('SUMMARY', json.dumps({'bad': bad, 'sideways': side, 'tagline': {w: bool(r['/'].get('tagline')) for w, r in out.items()},
                                 'player': {w: bool(r.get('player')) for w, r in out.items()}}, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
