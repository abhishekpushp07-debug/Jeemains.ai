"""TEST-ONLY pocket 1C.5 (4 Dec) browser walk on the isolated bridge (tests/abh_bridge1c5.py, 127.0.0.1:8807): Matched > Yaad shows the
cost, finish date and Yaad's own daily limit; Matched > Abhyaas: pick a shift, the AI calls before it starts, start, the run, its result
(five checks, nearest per question, time, calls), "Abhyaas hatao" / "Wapas lo". Desk, 390 px and 340 px.
Run via tests/runners/abh_ui1c5.sh
"""
import asyncio
import os
import sys
import uuid
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge1c5'); os.environ.setdefault('BRIDGE_PORT', '8807')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import ui_cut210 as U  # noqa: E402
from ui_cut210 import BASE, RESULT, overflow, say  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

U.SIZES.update({'m390': (390, 844), 'm340': (340, 740)})
SS = '/app/.screenshots/ui1c5'; os.makedirs(SS, exist_ok=True)


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=40, type='jpeg', full_page=True)


async def runs(page):
    return page.locator('[data-testid^="abhyaas-run-"]')


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/matched?tab=yaad')
        await page.get_by_test_id('matched-yaad').wait_for(timeout=30000)
        cost = await page.get_by_test_id('yaad-cost').inner_text()
        say(f'{size}: Yaad: what is left to read and its finish ({cost[:60]})', 'Padhne ko kuch baaki nahi' in cost or 'AI calls sirf padhne ke (shift milaane ke calls alag' in cost)
        say(f'{size}: Yaad: per section "AITS se 1"', 'AITS se 1' in await page.get_by_test_id('yaad-left-aits').inner_text())
        say(f'{size}: Yaad: its own daily AI limit (600)', await page.get_by_test_id('yaad-limit-calls').input_value() == '600')
        await shot(page, f'{size}_yaad')
        await overflow(page, f'{size} yaad')

        await page.goto(BASE + '/super-admin/matched?tab=abhyaas')   # 5 Dec: not in the menu any more; the screen is still there
        await page.get_by_test_id('matched-abhyaas').wait_for(timeout=20000)
        await page.wait_for_timeout(800)
        n0 = await (await runs(page)).count()
        say(f'{size}: Abhyaas: the finished run is listed', n0 >= 1 and 'Poora' in await (await runs(page)).first.inner_text())
        await page.get_by_test_id('abhyaas-shift-select').select_option('TEST_abh')
        await page.get_by_test_id('abhyaas-plan').wait_for(timeout=15000)
        plan = await page.get_by_test_id('abhyaas-calls').inner_text()
        say(f'{size}: before it starts: the AI calls are shown ({plan})', 'lagbhag 9\u201321 AI calls' in plan)
        say(f'{size}: "Abhyaas chalao" is ready', await page.get_by_test_id('abhyaas-start').is_enabled())
        await shot(page, f'{size}_abhyaas_plan')
        await overflow(page, f'{size} abhyaas list')
        if size == 'desk':
            await page.get_by_test_id('abhyaas-start').click()
            for _ in range(40):
                await page.wait_for_timeout(500)
                if await (await runs(page)).count() == n0 + 1:
                    break
            say('desk: the new run appears', await (await runs(page)).count() == n0 + 1)
            for _ in range(30):
                await page.reload()
                await page.get_by_test_id('matched-abhyaas').wait_for(timeout=20000)
                await page.wait_for_timeout(500)
                if 'Poora' in await (await runs(page)).first.inner_text():
                    break
            say('desk: ... and finishes (its calls and time shown)', 'Poora' in await (await runs(page)).first.inner_text()
                and 'AI calls' in await (await runs(page)).first.inner_text())
        first = await (await runs(page)).first.get_attribute('data-testid')
        rid = first.replace('abhyaas-run-', '')
        await page.get_by_test_id('abhyaas-open-' + rid).click()
        await page.get_by_test_id('abhyaas-result').wait_for(timeout=20000)
        say(f'{size}: the result: five checks', await page.locator('[data-testid^="bank-check-"]').count() == 5)
        say(f'{size}: ... each question with its nearest matches', await page.locator('[data-testid^="abhyaas-row-"]').count() == 3
            and await page.get_by_test_id('abhyaas-row-2').locator('li').count() >= 1)
        summ = await page.get_by_test_id('abhyaas-summary').inner_text()
        say(f'{size}: ... time and AI calls, kept apart ({summ[:70]})', 'AI calls' in summ and 'Publish nahi hota' in summ)
        say(f'{size}: ... no Publish button on it', await page.get_by_test_id('bank-publish').count() == 0)
        await shot(page, f'{size}_abhyaas_result')
        await overflow(page, f'{size} abhyaas result')
        await page.get_by_test_id('abhyaas-back').click()
        await page.get_by_test_id('matched-abhyaas').wait_for(timeout=20000)
        await page.wait_for_timeout(600)
        if size == 'desk':
            n1 = await (await runs(page)).count()
            await page.get_by_test_id('abhyaas-hide-' + rid).click()
            await page.wait_for_timeout(1500)
            say('desk: "Abhyaas hatao" hides it from the list', await (await runs(page)).count() == n1 - 1)
            await page.get_by_test_id('abhyaas-show-hidden').check()
            await page.wait_for_timeout(400)
            say('desk: "Chhupe hue bhi dikhao" shows it, marked', await (await runs(page)).count() == n1
                and 'Chhupa hua' in await page.get_by_test_id('abhyaas-run-' + rid).inner_text())
            await page.get_by_test_id('abhyaas-hide-' + rid).click()
            await page.wait_for_timeout(1500)
            await page.get_by_test_id('abhyaas-show-hidden').uncheck()
            await page.wait_for_timeout(400)
            say('desk: "Wapas lo" brings it back', await (await runs(page)).count() == n1)
        say(f'{size}: no failed calls or page errors', not [b for b in bad if b[0] >= 500] and not [x for x in logs if 'PAGEERROR' in x], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'm390', 'm340'):
            await walk(pw, size)
    f = [n for n, ok in RESULT if not ok]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}', uuid.uuid4().hex[:4])


if __name__ == '__main__':
    asyncio.run(main())
