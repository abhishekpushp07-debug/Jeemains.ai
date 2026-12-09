"""TEST-ONLY walk: Run Your Institute stage 2 pocket 7 (fees and receipts, offline) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_EXTRA=fees_bridge_seed BRIDGE_PHONES=4 bash tests/runners/institute_ui.sh ui_institute_s2_fees
Owner: dues (overdue first), records Rs. 12,000 by UPI, downloads the receipt PDF, reverses it in the counter book, records again
(number 0002), reminds, makes a plan, turns GST on. Teacher: no Fees. Student: Today line and My fees with the reminder.
Parent: the child's Fees card. 340 px and Android: the desk, the student's fees dialog and My fees fit."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID, SID = B['iid'], B['sid']
FEES = f'{BASE}/institute/{IID}/fees'
NUM = '[data-testid^="fee-receipt-number-"]'


def ist_day(n):
    return (datetime.now(timezone(timedelta(hours=5, minutes=30))).date() + timedelta(days=n)).isoformat()


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def open_student(page):
    await page.get_by_test_id('fee-due-open-' + SID).click(); await page.get_by_test_id('fee-student-dialog').wait_for(timeout=15000)
    await page.get_by_test_id('fee-student-balance').wait_for(timeout=15000)


async def pay(page, amount, way, ref):
    await page.locator('[data-testid^="fee-pay-amount-"]').first.fill(amount); await page.locator(f'[data-testid^="fee-pay-way-{way}-"]').first.click()
    await page.locator('[data-testid^="fee-pay-reference-"]').first.fill(ref); await page.locator('[data-testid^="fee-pay-save-"]').first.click()


async def owner_desk(page):
    await page.goto(FEES, wait_until='domcontentloaded'); await page.get_by_test_id('fee-dues-list').wait_for(timeout=20000)
    say('owner: Fees tab; dues show Rs. 50,000 due, Rs. 10,000 overdue', await page.get_by_test_id('institute-tab-fees').count() == 1
        and await words(page, 'fee-dues-total') == '₹50,000' and await words(page, 'fee-dues-overdue') == '₹10,000')
    say('the student is listed with Rs. 10,000 overdue', 'TEST Riya Sharma' in await words(page, 'fee-due-' + SID) and await words(page, 'fee-due-overdue-' + SID) == '₹10,000 overdue')
    await shot(page, 's2fee_01_dues')
    await open_student(page)
    say("the student's fees: Admission overdue, the form offers its Rs. 10,000", 'Overdue' in await words(page, 'fee-student-dialog')
        and await page.locator('[data-testid^="fee-pay-amount-"]').first.input_value() == '10000')
    await page.locator('[data-testid^="fee-pay-amount-"]').first.fill('12000'); await page.locator('[data-testid^="fee-pay-way-upi-"]').first.click()
    say('UPI asks for its reference', await page.locator('[data-testid^="fee-pay-reference-"]').count() == 1)
    await pay(page, '12000', 'upi', 'UPI 412345678901'); await toast(page, '/0001 saved')
    await page.locator(NUM).first.wait_for(timeout=15000)
    say('after Rs. 12,000: Rs. 38,000 still to pay, nothing overdue, receipt KOTA/…/0001 listed', await words(page, 'fee-student-balance') == '₹38,000'
        and await page.get_by_test_id('fee-student-overdue').count() == 0 and (await page.locator(NUM).first.inner_text()).endswith('/0001'))
    await shot(page, 's2fee_02_student')
    rid = (await page.locator(NUM).first.get_attribute('data-testid'))[len('fee-receipt-number-'):]
    async with page.expect_download(timeout=30000) as dl:
        await page.get_by_test_id('fee-receipt-pdf-' + rid).click()
    raw = Path(await (await dl.value).path()).read_bytes()
    say('the receipt downloads as a PDF', raw[:5] == b'%PDF-' and len(raw) > 5000, len(raw))
    await page.keyboard.press('Escape'); await page.get_by_test_id('fee-student-dialog').wait_for(state='hidden', timeout=10000)
    await page.get_by_test_id('fee-view-book').click(); await page.get_by_test_id('fee-book-list').wait_for(timeout=15000)
    say("counter book: today Rs. 12,000 by UPI, named student", await words(page, 'fee-book-today') == '₹12,000' and 'UPI ₹12,000' in await words(page, 'fee-book-ways')
        and await words(page, 'fee-receipt-student-' + rid) == 'TEST Riya Sharma')
    await page.get_by_test_id('fee-receipt-reverse-' + rid).click(); await page.get_by_test_id('fee-reverse-dialog').wait_for(timeout=10000)
    say('reversing needs a reason', await page.get_by_test_id('fee-reverse-confirm').is_disabled())
    await page.get_by_test_id('fee-reverse-reason').fill('Entered on the wrong student'); await page.get_by_test_id('fee-reverse-confirm').click()
    await toast(page, 'its number is not used again'); await page.get_by_test_id('fee-receipt-reversed-' + rid).wait_for(timeout=10000)
    say('reversed: kept in the book with its reason, today back to Rs. 0', 'wrong student' in await words(page, 'fee-receipt-reversed-' + rid)
        and await words(page, 'fee-book-today') == '₹0' and await page.get_by_test_id('fee-receipt-reverse-' + rid).count() == 0)
    await page.get_by_test_id('fee-receipt-student-' + rid).click(); await page.get_by_test_id('fee-student-balance').wait_for(timeout=15000)
    say('the money is owed again: Rs. 50,000, Rs. 10,000 overdue', await words(page, 'fee-student-balance') == '₹50,000' and await words(page, 'fee-student-overdue') == '₹10,000')
    await pay(page, '10000', 'cheque', 'SBI 004512'); await toast(page, '/0002 saved')
    say('the next receipt is 0002 (0001 is never used again)', any([(await n.inner_text()).endswith('/0002') for n in await page.locator(NUM).all()]))
    await page.keyboard.press('Escape'); await page.get_by_test_id('fee-student-dialog').wait_for(state='hidden', timeout=10000)
    K.no_errors(page, 'owner fees')


async def owner_setup(page):
    await page.get_by_test_id('fee-view-dues').click(); await page.get_by_test_id('fee-dues-list').wait_for(timeout=15000)
    await page.get_by_test_id('fee-due-pick-' + SID).check(); await page.get_by_test_id('fee-dues-remind').click()
    await toast(page, 'Reminder sent to 1 student')
    say('dues: the student shows as reminded', 'reminded' in await words(page, 'fee-due-' + SID))
    await page.get_by_test_id('fee-view-plans').click(); await page.get_by_test_id('fee-plans').wait_for(timeout=15000)
    await page.get_by_test_id('fee-plan-new').click(); await page.get_by_test_id('fee-plan-form').wait_for(timeout=10000)
    await page.get_by_test_id('fee-plan-name').fill('TEST Crash course')
    await page.get_by_test_id('fee-plan-scope-id').select_option(B['batch'])
    await page.get_by_test_id('fee-plan-row-date-0').fill(ist_day(20))
    await page.get_by_test_id('fee-plan-row-amount-0').fill('7500')
    await page.get_by_test_id('fee-plan-row-add').click(); await page.get_by_test_id('fee-plan-row-date-1').fill(ist_day(50))
    await page.get_by_test_id('fee-plan-row-amount-1').fill('2500.50')
    say('the plan form adds up: Rs. 10,000.50', await words(page, 'fee-plan-total') == '₹10,000.50')
    await page.get_by_test_id('fee-plan-save').click(); await toast(page, 'TEST Crash course')
    say('the new plan is listed with 2 instalments', 'TEST Crash course' in await words(page, 'fee-plans') and '2 instalments' in await words(page, 'fee-plans'))
    await page.get_by_test_id('fee-view-settings').click(); await page.get_by_test_id('fee-settings').wait_for(timeout=15000)
    say('settings: next receipt …/0003, numbering restarts each April', '/0003' in await words(page, 'fee-settings-next') and 'KOTA/' in await words(page, 'fee-settings-next'))
    await page.get_by_test_id('fee-settings-gst-on').click(); await page.get_by_test_id('fee-settings-gstin').fill('08aapfu0939f1zv')
    await page.get_by_test_id('fee-settings-save').click(); await toast(page, 'Fee settings saved')
    await page.goto(f'{BASE}/institute/{IID}/people', wait_until='domcontentloaded'); await page.get_by_test_id('member-fees-' + SID).wait_for(timeout=20000)
    await page.get_by_test_id('member-fees-' + SID).click(); await page.get_by_test_id('fee-student-balance').wait_for(timeout=15000)
    say("People: the student's Fees button opens the same fees (Rs. 40,000 left)", await words(page, 'fee-student-balance') == '₹40,000')
    K.no_errors(page, 'owner setup')


async def teacher(page):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('institute-tabs').wait_for(timeout=20000)
    say('teacher: no Fees tab', await page.get_by_test_id('institute-tab-fees').count() == 0)
    await page.goto(FEES, wait_until='domcontentloaded'); await page.wait_for_timeout(1500)
    say('teacher: the fees address shows no fees', await page.get_by_test_id('fee-desk').count() == 0 and await page.get_by_test_id('fee-dues').count() == 0)
    await page.goto(f'{BASE}/institute/{IID}/people', wait_until='domcontentloaded'); await page.wait_for_timeout(1500)
    say("teacher: no Fees button on students", await page.locator('[data-testid^="member-fees-"]').count() == 0)
    K.no_errors(page, 'teacher')


async def student(page):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('td-fees').wait_for(timeout=20000)
    t = await words(page, 'td-fees')
    say("student Today: Rs. 40,000 to pay and the reminder", '₹40,000 fees still to pay' in t and 'Fee reminder' in t, t)
    await page.get_by_test_id('td-fees').click(); await page.get_by_test_id('fee-mine').wait_for(timeout=15000)
    t = await words(page, 'fee-mine')
    say('My fees: own plan, the reminder, both receipts (one reversed), no Reverse button', await words(page, 'fee-mine-summary-balance') == '₹40,000'
        and await page.get_by_test_id('fee-mine-summary-reminder').count() == 1 and 'Reversed: Entered on the wrong student' in t
        and await page.locator('[data-testid^="fee-receipt-reverse-"]').count() == 0 and await page.locator(NUM).count() == 2, t[:300])
    async with page.expect_download(timeout=30000) as dl:
        await page.locator('[data-testid^="fee-receipt-pdf-"]').first.click()
    say('the student downloads his own receipt', (Path(await (await dl.value).path()).read_bytes())[:5] == b'%PDF-')
    await shot(page, 's2fee_03_mine')
    K.no_errors(page, 'student')


async def parent(page):
    await page.goto(f'{BASE}/institute/parents/{IID}/{SID}', wait_until='domcontentloaded'); await page.get_by_test_id('pc-fees').wait_for(timeout=20000)
    t = await words(page, 'pc-fees')
    say("parent: the child's Fees card shows Rs. 40,000 left, the reminder and 2 receipts", await words(page, 'pc-fees-summary-balance') == '₹40,000'
        and 'Fee reminder' in t and await page.locator(NUM).count() == 2 and await page.locator('[data-testid^="fee-receipt-reverse-"]').count() == 0, t[:300])
    async with page.expect_download(timeout=30000) as dl:
        await page.locator('[data-testid^="fee-receipt-pdf-"]').first.click()
    say("the parent downloads the child's receipt", (Path(await (await dl.value).path()).read_bytes())[:5] == b'%PDF-')
    await shot(page, 's2fee_04_parent')
    K.no_errors(page, 'parent')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][0])
        await page.goto(FEES, wait_until='domcontentloaded'); await page.get_by_test_id('fee-dues-list').wait_for(timeout=20000)
        await no_sideways(page, f'{dev} dues'); await shot(page, f's2fee_{dev}_dues')
        await open_student(page); await page.wait_for_timeout(400)
        await no_sideways(page, f'{dev} student fees'); await shot(page, f's2fee_{dev}_student')
        await page.keyboard.press('Escape')
        await page.get_by_test_id('fee-view-book').click(); await page.get_by_test_id('fee-book-list').wait_for(timeout=15000)
        await no_sideways(page, f'{dev} counter book')
        K.no_errors(page, f'{dev} owner')
    finally:
        await br.close()
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][2])
        await page.goto(FEES, wait_until='domcontentloaded'); await page.get_by_test_id('fee-mine').wait_for(timeout=20000)
        await no_sideways(page, f'{dev} my fees'); await shot(page, f's2fee_{dev}_mine')
        K.no_errors(page, f'{dev} student')
    finally:
        await br.close()


async def walk(pw, phone_no, fn):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, phone_no); await fn(page)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        async def desk(page):
            await owner_desk(page); await owner_setup(page)
        await walk(pw, B['phones'][0], desk)
        await walk(pw, B['phones'][1], teacher)
        await walk(pw, B['phones'][2], student)
        await walk(pw, B['phones'][3], parent)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
