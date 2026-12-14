"""TEST-ONLY T1 iteration 393/394 (394: + celebration banner text in Original / key version): picker at 390 on the NEET bridge — filter, multiple_accepted, dropped warning, save; student result original vs key version."""
import asyncio, json, os, re, sys
sys.path.insert(0, '/app/scripts/neetlive')
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402
LV = B['books']['live']; OUT = '/tmp/t1p35/'; os.makedirs(OUT, exist_ok=True)


async def main():
    res = {}
    async with async_playwright() as pw:
        br, ctx, pg = await context(pw, 390, False)
        toasts = []
        await signin(pg, '/api/auth/login', B['owner'])
        await pg.goto(BASE + f"/super-admin/key/{LV['set']}", wait_until='networkidle'); await pg.wait_for_timeout(1000)
        res['rows'] = await pg.locator("[data-testid^='key-row-']").count()
        res['now1'] = await pg.inner_text("[data-testid='key-now-1']")
        await pg.fill("[data-testid='key-filter']", 'Botany Q101')
        res['filter_rows'] = await pg.locator("[data-testid^='key-row-']").count()
        res['filter_ids'] = await pg.eval_on_selector_all("[data-testid^='key-row-']", 'e=>e.map(x=>x.dataset.testid)')
        await pg.fill("[data-testid='key-filter']", 'physics q5')
        res['filter_ci'] = await pg.eval_on_selector_all("[data-testid^='key-row-']", 'e=>e.map(x=>x.dataset.testid)')
        await pg.fill("[data-testid='key-filter']", '')
        await pg.select_option("[data-testid='key-choice-5']", 'multiple_accepted')
        await pg.click("[data-testid='key-accept-5-A']"); await pg.click("[data-testid='key-accept-5-C']")
        res['acc_pressed'] = [await pg.get_attribute(f"[data-testid='key-accept-5-{l}']", 'aria-pressed') for l in 'ABCD']
        await pg.select_option("[data-testid='key-choice-6']", 'dropped')
        res['drop_warn'] = await pg.inner_text("[data-testid='key-dropped-warning-6']")
        res['save_label'] = await pg.inner_text("[data-testid='key-save']")
        await pg.screenshot(path=OUT + 'picker390.jpg', quality=40, type='jpeg')
        res['sideways'] = await pg.evaluate(SIDE)
        await pg.click("[data-testid='key-save']")
        await pg.wait_for_selector("[data-testid='key-saved-note']", timeout=20000)
        res['saved'] = await pg.inner_text("[data-testid='key-saved-note']")
        await pg.wait_for_timeout(800)
        res['toasts'] = await pg.eval_on_selector_all('[data-sonner-toast]', 'e=>e.map(x=>x.innerText)')
        res['version_line'] = await pg.inner_text("[data-testid='key-picker-version']")
        res['now5'] = await pg.inner_text("[data-testid='key-now-5']"); res['now6'] = await pg.inner_text("[data-testid='key-now-6']")
        await pg.screenshot(path=OUT + 'picker390_saved.jpg', quality=40, type='jpeg')
        res['owner_errs'] = pg.errs
        await br.close()
        # student
        br, ctx, pg = await context(pw, 390, False)
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
        for _ in range(12):
            await pg.goto(BASE + f"/results/{LV['attempt']}", wait_until='networkidle'); await pg.wait_for_timeout(1000)
            if await pg.locator("[data-testid='key-change-note']").count():
                break
            await pg.wait_for_timeout(2500)
        res['note'] = await pg.inner_text("[data-testid='key-change-note']") if await pg.locator("[data-testid='key-change-note']").count() else None
        res['score_original'] = re.findall(r'-?\d+\s*/\s*7\d\d', await pg.inner_text('body'))[:6]; print('PARTIAL', json.dumps(res, ensure_ascii=False))
        btns = await pg.eval_on_selector_all("[data-testid^='score-version-']", 'e=>e.map(x=>[x.dataset.testid,x.innerText,x.disabled])')
        res['version_buttons'] = btns
        await pg.screenshot(path=OUT + 'student390_orig.jpg', quality=40, type='jpeg')
        res['sparkle_orig'] = await pg.inner_text("[data-testid='result-sparkle-sub']") if await pg.locator("[data-testid='result-sparkle-sub']").count() else None
        newest = [b for b in btns if b[0] != 'score-version-original']
        if newest:
            await pg.click(f"[data-testid='{newest[0][0]}']"); await pg.wait_for_timeout(2000)
            res['score_version'] = re.findall(r'-?\d+\s*/\s*7\d\d', await pg.inner_text('body'))[:6]
            await pg.screenshot(path=OUT + 'student390_ver.jpg', quality=40, type='jpeg')
            res['sparkle_ver'] = await pg.inner_text("[data-testid='result-sparkle-sub']") if await pg.locator("[data-testid='result-sparkle-sub']").count() else None
        res['body_has_original'] = 'Original score' in await pg.inner_text('body')
        res['student_errs'] = pg.errs; res['student_side'] = await pg.evaluate(SIDE)
        await br.close()
    print(json.dumps(res, indent=1, ensure_ascii=False))

asyncio.run(main())
