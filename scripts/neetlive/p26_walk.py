"""TEST-ONLY (NeetLive Phase 26, JRN-215 / 219 / 222): preview frontend with /api/** routed to tests/neet_bridge22.py (disposable NEET DB).
Student at 340 / 390 / 1440 × light / dark: player (no numerical box, digit keys do nothing), instructions, result, analysis,
Choice, High chance, Score 650 (calm empty state with no content). Owner: Write a mock form (no Numerical choice), Score 650 admin.
Words checked (outside the footer): numerical / integer / JEE / Maths. Pictures -> /root/p2/p26_*.jpg; numbers -> stdout (JSON)."""
import asyncio, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap, NOFOOT  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

BAD = re.compile(r'(?i)\b(numerical|integer)\b|\b(JEE|Maths|Mathematics)\b')


async def words(pg):
    return sorted({m.group(0) for m in BAD.finditer(await pg.evaluate(NOFOOT))})


async def student(pw, width, dark, out, who):
    br, ctx, pg = await context(pw, width, dark)
    tag = f"{width}_{'dark' if dark else 'light'}"
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    res = {'login': await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})}
    sid = B['n180']
    await pg.goto(BASE + f'/sets/{sid}', wait_until='networkidle'); await pg.wait_for_timeout(600)
    res['instructions_words'] = await words(pg)
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    r = await api(pg, f'/api/sets/{sid}/start', {'start_key': f'p26-{tag}-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')
    aid = unwrap(r).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        res['get_ready_words'] = await words(pg)
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-subject-tabs]', timeout=30000)
    res['numerical_box'] = await pg.locator('.numerical-input').count()
    res['player_words'] = await words(pg)
    res['sideways'] = await pg.evaluate(SIDE)
    await pg.click('[data-testid=player-question-heading]')
    for k in '1234':
        await pg.keyboard.press(k)
    await pg.wait_for_timeout(400)
    res['digits_answered'] = 'answered' in (await pg.get_attribute('[data-testid=player-question-nav-1]', 'class') or '')
    await pg.keyboard.press('b'); await pg.wait_for_timeout(400)
    res['letter_b_answered'] = 'answered' in (await pg.get_attribute('[data-testid=player-question-nav-1]', 'class') or '')
    await pg.screenshot(path=f'/root/p2/p26_player_{tag}.jpg', quality=45, type='jpeg')
    await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
    await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle')
    try:
        await pg.wait_for_selector('[data-testid=results-subject-split]', timeout=40000)
    except Exception:   # noqa: BLE001
        pass
    res['result_words'] = await words(pg)
    for name, path in (('solutions', f'/results/{aid}?view=solutions'), ('choice', '/choice'), ('high_chance', '/high-chance'), ('score650', '/score-200')):
        await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(900)
        res[name + '_words'] = await words(pg)
        if name == 'score650':
            res['score650'] = {'title': (await pg.locator('[data-testid=s2-hub-title]').inner_text()) if await pg.locator('[data-testid=s2-hub-title]').count() else None,
                               'empty': await pg.locator('[data-testid=s2-hub-empty]').count(), 'coming_soon': await pg.locator('[data-testid=score-coming-soon]').count(),
                               'sideways': await pg.evaluate(SIDE)}
            await pg.screenshot(path=f'/root/p2/p26_score650_{tag}.jpg', quality=45, type='jpeg')
    res['errors'] = errs
    out['student_' + tag] = res
    await br.close()


async def owner(pw, out):
    br, ctx, pg = await context(pw, 1440, False)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    res = {'login': await signin(pg, '/api/auth/login', B['owner'])}
    r = unwrap(await api(pg, '/api/admin/master/types/neet-ug:mocks/written', {'title': 'TEST P26 Written'}, 'POST'))
    wid = r.get('id')
    await pg.goto(BASE + f'/super-admin/write/{wid}', wait_until='networkidle'); await pg.wait_for_timeout(1200)
    res['write_numerical_choice'] = await pg.get_by_text('Numerical', exact=True).count()
    res['write_words'] = await words(pg)
    await pg.screenshot(path='/root/p2/p26_owner_write.jpg', quality=45, type='jpeg')
    await pg.goto(BASE + '/super-admin/score-200', wait_until='networkidle'); await pg.wait_for_timeout(1500)
    res['score650_admin'] = {'coming_soon': await pg.locator('[data-testid=score-coming-soon]').count(), 'text': (await pg.inner_text('main'))[:300] if await pg.locator('main').count() else ''}
    await pg.screenshot(path='/root/p2/p26_owner_score650.jpg', quality=45, type='jpeg')
    res['errors'] = errs
    out['owner'] = res
    await br.close()


async def s650(pw, out, who):
    res = {'bridge_live': B.get('s650')}
    for w, dark in ((390, False), (1440, True)):
        br, ctx, pg = await context(pw, w, dark)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})
        tag = f"{w}_{'dark' if dark else 'light'}"
        await pg.goto(BASE + '/score-200', wait_until='networkidle'); await pg.wait_for_timeout(900)
        hub = {'empty': await pg.locator('[data-testid=s2-hub-empty]').count(), 'words': await words(pg), 'sideways': await pg.evaluate(SIDE)}
        await pg.goto(BASE + '/score-200/bloodline', wait_until='networkidle'); await pg.wait_for_timeout(1200)
        body = await pg.evaluate(NOFOOT)
        res[tag] = {'hub': hub, 'series_words': await words(pg), 'series_has_180': '180 Qs' in body, 'series_has_720': '720' in body,
                    'open_mock_links': await pg.locator('a[href^="/sets/"]').count(), 'sideways': await pg.evaluate(SIDE), 'errors': errs}
        await pg.screenshot(path=f'/root/p2/p26_s650_live_{tag}.jpg', quality=45, type='jpeg')
        await br.close()
    out['score650_live'] = res


async def main():
    out = {}
    async with async_playwright() as pw:
        await owner(pw, out)
        if B.get('s650') == 200:
            await s650(pw, out, 6)
            print(json.dumps(out, indent=1, ensure_ascii=False))
            return
        for i, (w, dark) in enumerate(((340, False), (340, True), (390, False), (390, True), (1440, False), (1440, True))):
            await student(pw, w, dark, out, i % len(B['phones']))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    asyncio.run(main())
