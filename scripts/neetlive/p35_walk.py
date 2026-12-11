"""TEST-ONLY (NeetLive Phase 35, JRN-288..291 + K1/K3): on the NEET bridge (BRIDGE_BOOKS=1 BRIDGE_LIVE=1), laptop 1440 and 390 px.
MasterType for NEET UG › Mock Tests shows the Live TEST mock with "Key sudhaaro"; the picker (K1) saves Physics Q2 → Sabko +4 and Physics Q3 → a new
option by clicks; the student's result then names the changed questions (K3). Screens → memory/neetlive/p35_eye/. No sideways scroll, no page errors."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p35_eye/'; os.makedirs(EYE, exist_ok=True)
LV = B['books']['live']; BAD = ('JEE', 'BITSAT', 'percentile', 'Percentile')


async def go(pg, path, shot):
    await pg.goto(BASE + path, wait_until='networkidle'); await pg.wait_for_timeout(1200)
    await pg.screenshot(path=EYE + shot)
    t = await pg.inner_text('body')
    return t, await pg.evaluate(SIDE), [w for w in BAD if w in t]


async def owner(pw, width, save):
    br, ctx, pg = await context(pw, width, False); out = {'width': width}
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        t, side, bad = await go(pg, '/super-admin/exam/neet-ug/neet-ug:mocks', f'mastertype_{width}.png')
        out['mastertype'] = {'key_link': await pg.locator(f"[data-testid='mock-key-{LV['set']}']").count() == 1, 'sideways': side, 'bad': bad}
        t, side, bad = await go(pg, f"/super-admin/key/{LV['set']}", f'key_picker_{width}.png')
        out['picker'] = {'rows': await pg.locator("[data-testid^='key-row-']").count(), 'sideways': side, 'bad': bad}
        if save:
            await pg.select_option("[data-testid='key-choice-2']", 'bonus_all')
            new = 'ABCD'[('ABCD'.index(LV['q3_answer']) + 1) % 4]
            await pg.click(f"[data-testid='key-answer-3-{new}']")
            await pg.fill("[data-testid='key-note']", 'TEST: NTA final key.')
            await pg.click("[data-testid='key-save']")
            await pg.wait_for_selector("[data-testid='key-saved-note']", timeout=20000)
            out['saved_note'] = await pg.inner_text("[data-testid='key-saved-note']")
            await pg.screenshot(path=EYE + f'key_saved_{width}.png')
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def student(pw, width):
    br, ctx, pg = await context(pw, width, False); out = {'width': width}
    try:
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
        for _ in range(10):
            t, side, bad = await go(pg, f"/results/{LV['attempt']}", f'result_note_{width}.png')
            if await pg.locator("[data-testid='key-change-note']").count():
                break
            await pg.wait_for_timeout(2500)
        out['note'] = (await pg.inner_text("[data-testid='key-change-note']")) if await pg.locator("[data-testid='key-change-note']").count() else None
        await pg.locator("[data-testid='key-change-note']").scroll_into_view_if_needed() if out['note'] else None
        await pg.screenshot(path=EYE + f'result_note_{width}.png')
        out.update(sideways=side, bad=bad, errors=pg.errs)
    finally:
        await br.close()
    return out


async def main():
    async with async_playwright() as pw:
        res = [await owner(pw, 390, False), await owner(pw, 1440, True), await student(pw, 390), await student(pw, 1440)]
    print(json.dumps(res, indent=1))
    o390, o1440, s390, s1440 = res
    ok = (all(o['mastertype']['key_link'] and o['picker']['rows'] == 180 and not o['picker']['sideways'] and not o['mastertype']['sideways'] and not o['errors']
              and not o['picker']['bad'] for o in (o390, o1440)) and 'Physics Q2: sabko +4' in (o1440.get('saved_note') or '')
          and all(s['note'] and 'Physics Q2' in s['note'] and 'Physics Q3' in s['note'] and not s['sideways'] and not s['errors'] and not s['bad'] for s in (s390, s1440)))
    print('P35 WALK', 'OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)

asyncio.run(main())
