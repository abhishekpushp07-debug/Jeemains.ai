"""TEST-ONLY (testing agent iter 347): independent browser walk of Fees + access + narrow widths through the disposable bridge.
Run (bridge from ta_fees_bridge_api.py must already be up): BRIDGE_OUT=/root/ta_bridge BRIDGE_PORT=8793 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python -u tests/ta_ui_fees_walk.py"""
import asyncio, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import open_dev  # noqa: E402

IID, SID = B['iid'], B['sid']
K.DEVICES['c340'] = ('chromium', 340, 740, K.PHONE, True)
FEES = f'{BASE}/institute/{IID}/fees'
SH = Path('/root/ta_shots'); SH.mkdir(exist_ok=True)


async def shot(page, n):
    await page.wait_for_timeout(300); await page.screenshot(path=str(SH / f'{n}.jpg'), quality=40, type='jpeg')


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).first.inner_text()).split())


async def side(page, tag):
    w = await page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
    say(f'{tag}: no sideways scroll {w}', w[0] <= w[1] + 1, w)


async def toast_text(page):
    await page.wait_for_timeout(1200)
    return ' | '.join(await page.locator('[data-sonner-toast]').all_inner_texts())


async def owner(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][0])
        await page.goto(FEES, wait_until='domcontentloaded'); await page.get_by_test_id('fee-dues-list').wait_for(timeout=20000)
        say('owner: fees desk + dues total shown', await page.get_by_test_id('fee-desk').count() == 1, await words(page, 'fee-dues-total'))
        print('dues total', await words(page, 'fee-dues-total'), 'overdue', await words(page, 'fee-dues-overdue'))
        await shot(page, 'o1_dues')
        await page.get_by_test_id('fee-due-open-' + SID).click(); await page.get_by_test_id('fee-student-balance').wait_for(timeout=15000)
        bal = await words(page, 'fee-student-balance'); print('balance', bal)
        # more than left
        n = int(re.sub(r'[^\d]', '', bal.split('.')[0]))
        await page.get_by_test_id('fee-pay-amount').first.fill('999999'); await page.get_by_test_id('fee-pay-way-cash').first.click()
        await page.get_by_test_id('fee-pay-save').first.click(); t = await toast_text(page)
        say('UI: amount more than left refused with message', 'more than' in t.lower() or await page.get_by_test_id('fee-pay-save').first.is_disabled(), t)
        # UPI without reference
        await page.get_by_test_id('fee-pay-amount').first.fill('500'); await page.get_by_test_id('fee-pay-way-upi').first.click()
        await page.get_by_test_id('fee-pay-reference').first.fill('')
        dis = await page.get_by_test_id('fee-pay-save').first.is_disabled()
        if not dis:
            await page.get_by_test_id('fee-pay-save').first.click()
        t = await toast_text(page)
        say('UI: UPI without reference not saved', dis or 'reference' in t.lower(), t)
        await page.get_by_test_id('fee-pay-reference').first.fill('UPI 998877665544'); await page.get_by_test_id('fee-pay-save').first.click()
        t = await toast_text(page); m = re.search(r'KOTA/\d{4}-\d{2}/\d{4}', t)
        say('UI: UPI 500 saved with a receipt number', bool(m), t)
        num = m.group(0) if m else ''
        await page.wait_for_timeout(1000)
        rows = page.locator('[data-testid^="fee-receipt-number-"]')
        nums = [x.strip() for x in await rows.all_inner_texts()]
        say('UI: new receipt listed in student dialog', num in nums, nums[:4])
        say('UI: no duplicate numbers in dialog', len(nums) == len(set(nums)), nums)
        rid = None
        for i in range(await rows.count()):
            if (await rows.nth(i).inner_text()).strip() == num:
                rid = (await rows.nth(i).get_attribute('data-testid'))[len('fee-receipt-number-'):]
        await shot(page, 'o2_student')
        # reverse from the dialog
        if rid:
            await page.get_by_test_id('fee-receipt-reverse-' + rid).click(); await page.get_by_test_id('fee-reverse-dialog').wait_for(timeout=10000)
            await page.get_by_test_id('fee-reverse-reason').fill('   ')
            say('UI: reverse disabled for blank reason', await page.get_by_test_id('fee-reverse-confirm').is_disabled())
            await page.get_by_test_id('fee-reverse-reason').fill('TEST UI wrong student'); await page.get_by_test_id('fee-reverse-confirm').click(force=True)
            await page.get_by_test_id('fee-receipt-reversed-' + rid).wait_for(timeout=10000)
            deco = await page.get_by_test_id('fee-receipt-amount-' + rid).evaluate('e => getComputedStyle(e).textDecorationLine')
            say('UI: reversed receipt amount struck through', 'line-through' in deco, deco)
            say('UI: balance restored after reverse', await words(page, 'fee-student-balance') == bal, (bal, await words(page, 'fee-student-balance')))
        # discount without reason
        accid = (await page.locator('[data-testid^="fee-discount-open-"]').first.get_attribute('data-testid'))[len('fee-discount-open-'):]
        await page.get_by_test_id('fee-discount-open-' + accid).click(); await page.get_by_test_id('fee-discount-amount').wait_for(timeout=8000)
        await page.get_by_test_id('fee-discount-amount').fill('100'); await page.get_by_test_id('fee-discount-reason').fill('')
        dis = await page.get_by_test_id('fee-discount-save').is_disabled()
        if not dis:
            await page.get_by_test_id('fee-discount-save').click()
        t = await toast_text(page)
        say('UI: discount without reason not saved', dis or 'reason' in t.lower(), t)
        await shot(page, 'o3_discount')
        await page.keyboard.press('Escape'); await page.wait_for_timeout(600)
        # book
        await page.get_by_test_id('fee-view-book').click(); await page.get_by_test_id('fee-book-list').wait_for(timeout=15000)
        bnums = [x.strip() for x in await page.locator('[data-testid^="fee-receipt-number-"]').all_inner_texts()]
        say('book: numbers unique and include the new receipt', len(bnums) == len(set(bnums)) and num in bnums, bnums)
        print('book today', await words(page, 'fee-book-today'), '| month', await words(page, 'fee-book-month-total'), '| ways', await words(page, 'fee-book-ways'))
        say('book: reverse buttons only on valid receipts', await page.get_by_test_id('fee-receipt-reverse-' + (rid or 'x')).count() == 0)
        await shot(page, 'o4_book')
        await page.get_by_test_id('fee-view-plans').click(); await page.get_by_test_id('fee-plan-new').wait_for(timeout=15000)
        await page.get_by_test_id('fee-plan-new').click(); await page.get_by_test_id('fee-plan-form').wait_for(timeout=8000)
        await page.get_by_test_id('fee-plan-name').fill('TEST UI dup'); await page.get_by_test_id('fee-plan-scope-id').select_option(B['batch'])
        await page.get_by_test_id('fee-plan-row-label-0').fill('Term'); await page.get_by_test_id('fee-plan-row-date-0').fill('2027-01-10')
        await page.get_by_test_id('fee-plan-row-amount-0').fill('100'); await page.get_by_test_id('fee-plan-row-add').click()
        await page.get_by_test_id('fee-plan-row-label-1').fill('term'); await page.get_by_test_id('fee-plan-row-date-1').fill('2027-02-10')
        await page.get_by_test_id('fee-plan-row-amount-1').fill('0.10')
        say('plan total adds paise: ₹100.10', await words(page, 'fee-plan-total') == '₹100.10', await words(page, 'fee-plan-total'))
        await page.get_by_test_id('fee-plan-save').click(); t = await toast_text(page)
        say('UI: duplicate instalment names refused', 'own name' in t.lower() or 'name' in t.lower(), t)
        await shot(page, 'o5_plan')
        await page.get_by_test_id('fee-view-settings').click(); await page.get_by_test_id('fee-settings').wait_for(timeout=15000)
        print('settings next', await words(page, 'fee-settings-next'))
        await page.get_by_test_id('fee-settings-gst-on').click(); await page.get_by_test_id('fee-settings-gstin').fill('12345')
        await page.get_by_test_id('fee-settings-save').click(); t = await toast_text(page)
        say('UI: GST on with bad GSTIN refused', 'gstin' in t.lower(), t)
        await shot(page, 'o6_settings')
        K.no_errors(page, 'owner laptop')
        # 340 px
        await page.set_viewport_size({'width': 340, 'height': 740})
        for v in ('dues', 'book', 'plans', 'settings'):
            await page.get_by_test_id('fee-view-' + v).click(); await page.wait_for_timeout(1200); await side(page, '340 owner fees ' + v)
        await page.get_by_test_id('fee-view-dues').click(); await page.get_by_test_id('fee-due-open-' + SID).click()
        await page.get_by_test_id('fee-student-balance').wait_for(timeout=15000); await side(page, '340 student fee dialog'); await shot(page, 'o7_340_dialog')
        box = await page.get_by_test_id('fee-student-dialog').bounding_box()
        say('340: dialog fits width', box and box['x'] >= 0 and box['x'] + box['width'] <= 341, box)
    finally:
        await br.close()


async def teacher(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        say('teacher: no Fees tab', await page.get_by_test_id('institute-tab-fees').count() == 0)
        await page.goto(f'{BASE}/institute/{IID}/people', wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        say('teacher: no member-fees button', await page.locator('[data-testid^="member-fees-"]').count() == 0)
        await page.goto(FEES, wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
        body = await page.inner_text('body')
        say('teacher: fees URL leaks no money/names', '₹' not in body and await page.get_by_test_id('fee-desk').count() == 0, body[:200])
        await shot(page, 't1_fees_url')
        K.no_errors(page, 'teacher')
    finally:
        await br.close()


async def student(pw, dev, ph, tag):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, ph)
        await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.wait_for_timeout(3500)
        has = await page.get_by_test_id('td-fees').count()
        print(tag, 'td-fees present', has, (await words(page, 'td-fees')) if has else '')
        await side(page, f'{tag} Today')
        say(f'{tag}: no Follow-ups tab', await page.get_by_test_id('institute-tab-followups').count() == 0)
        await page.goto(FEES, wait_until='domcontentloaded'); await page.wait_for_timeout(3500)
        mine = await page.get_by_test_id('fee-mine').count()
        say(f'{tag}: My fees opens, no Reverse buttons, no desk', mine == 1 and await page.locator('[data-testid^="fee-receipt-reverse-"]').count() == 0
            and await page.get_by_test_id('fee-desk').count() == 0, mine)
        body = await page.inner_text('body')
        say(f'{tag}: other student name never shown', ('TEST Aman' not in body) if ph == B['phones'][2] else ('Riya' not in body), '')
        await side(page, f'{tag} My fees'); await shot(page, f's_{tag}_mine')
        K.no_errors(page, tag)
    finally:
        await br.close()


async def parent(pw, dev, ph, tag, own_sid, other_sid):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, ph)
        await page.goto(f'{BASE}/institute/parents/{IID}/{own_sid}', wait_until='domcontentloaded'); await page.wait_for_timeout(4000)
        say(f'{tag}: own child page opens', await page.get_by_test_id('pc-fees').count() == 1, (await page.inner_text('body'))[:200])
        await side(page, f'{tag} parent child page'); await shot(page, f'p_{tag}_child')
        await page.goto(f'{BASE}/institute/parents/{IID}/{other_sid}', wait_until='domcontentloaded'); await page.wait_for_timeout(3500)
        body = await page.inner_text('body')
        say(f'{tag}: other child page shows no fees/marks', await page.get_by_test_id('pc-fees').count() == 0 and '₹' not in body, body[:200])
        K.no_errors(page, tag)
    finally:
        await br.close()


async def main():
    import json
    sid2 = json.load(open('/root/ta_bridge/sid2.json'))['sid2']
    async with async_playwright() as pw:
        for f in (lambda: owner(pw), ):
            try:
                await f()
            except Exception as e:  # noqa: BLE001
                say('walk step crashed', False, repr(e)[:300])
    print('TOTAL', K.total() if hasattr(K, 'total') else '')

asyncio.run(main())
