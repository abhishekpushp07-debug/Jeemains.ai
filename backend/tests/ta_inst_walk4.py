"""TEST-ONLY (testing agent): student of the affected batch sees the substitute notice; a timed test is taken back; SA drive/student limits."""
import asyncio, re, sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import owner_login  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p6 import soon  # noqa: E402
from ui_institute_p7 import STATE, open_dev, student_joins, teacher_claims  # noqa: E402
import ta_inst_walk3 as W3  # noqa: E402
from ui_institute_p8 import IST  # noqa: E402


async def owner_cover_and_test(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1]); iid = STATE['iid']
        day, s, e = soon()
        await page.goto(f'{BASE}/institute/{iid}/timetable', wait_until='domcontentloaded')
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Alpha'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Gupta Sir')
        await page.get_by_test_id('tt-add-date').fill(day); await page.get_by_test_id('tt-add-start').fill(s); await page.get_by_test_id('tt-add-end').fill(e)
        await page.get_by_test_id('tt-add-save').click(); await W3.toasts(page)
        await page.goto(f'{BASE}/institute/{iid}/cover', wait_until='domcontentloaded'); await page.get_by_test_id('cover-leave-form').wait_for(timeout=20000)
        await pick(page, 'cover-leave-teacher', 'Gupta Sir'); await page.get_by_test_id('cover-leave-from').fill(day)
        await page.get_by_test_id('cover-leave-save').click(); await W3.toasts(page)
        await page.locator('[data-testid^="cover-fix-sub-"]').first.click(); await page.get_by_test_id('cover-sub-list').wait_for(timeout=15000)
        await page.locator('[data-testid^="cover-sub-pick-"]').first.click(); t = await W3.toasts(page)
        say('w4 substitute given', 'The batch is told' in t, t)
        await page.goto(f'{BASE}/institute/{iid}/papers', wait_until='domcontentloaded')
        await page.get_by_test_id('pp-new').click(); await page.get_by_test_id('pp-new-title').fill('TA TB Paper')
        await page.get_by_test_id('pp-new-save').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
        await page.get_by_test_id('question-text').fill('Unit of power is')
        for k, v in zip('ABCD', ('newton', 'joule', 'watt', 'volt')):
            await page.get_by_test_id('question-option-text-' + k).fill(v)
        await page.get_by_test_id('question-correct-C').click(); await page.get_by_test_id('question-save').click(); await W3.toasts(page)
        await page.goto(f'{BASE}/institute/{iid}/work', wait_until='domcontentloaded'); await page.wait_for_timeout(2000)
        await page.get_by_test_id('wk-give').click(); await page.get_by_test_id('wk-give-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('wk-kind-test').click(); await page.get_by_test_id('wk-title').fill('TA TakeBack Test')
        await page.get_by_test_id('wk-batch-' + STATE['bid']).click(); await pick(page, 'wk-paper', 'TA TB Paper')
        await page.get_by_test_id('wk-start').fill(datetime.now(IST).strftime('%Y-%m-%dT%H:%M')); await page.get_by_test_id('wk-minutes').fill('30')
        await page.get_by_test_id('wk-give-save').click(); t = await W3.toasts(page); say('w4 timed test given', 'Timed test given' in t, t)
        row = page.locator('[data-testid^="wk-given-"]:not([data-testid="wk-given-list"]):not([data-testid*="count"])', has_text='TA TakeBack Test').first
        await row.click(); await page.get_by_test_id('wk-detail').wait_for(timeout=20000)
        await page.get_by_test_id('wk-take-back').click(); await page.get_by_test_id('confirm-accept').click(); t = await W3.toasts(page)
        await page.wait_for_timeout(1000)
        say('w4 timed test taken back', 'taken back' in t and await page.locator('[data-testid^="wk-given-"]', has_text='TA TakeBack Test').count() == 0, t)
        K.no_errors(page, 'w4 owner')
    finally:
        await br.close()


async def student_sees(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/notices", wait_until='domcontentloaded')
    await page.get_by_test_id('notices-page').wait_for(timeout=20000); await page.wait_for_timeout(1500)
    txt = await page.get_by_test_id('notices-page').inner_text()
    say('student of the batch sees substitute notice, no leave reason', 'takes' in txt and 'on leave' not in txt, txt[:300])
    await page.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded'); await page.wait_for_timeout(3000)
    say('taken-back test not in student Work', 'TA TakeBack Test' not in await page.locator('body').inner_text())
    K.no_errors(page, 'w4 student')


async def sa_limits(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        iid = STATE['iid']
        await page.get_by_test_id('institute-limits-' + iid).click(); await page.get_by_test_id('institute-limits-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('institute-limit-drive').fill('5')
        sm = page.locator('[data-testid="institute-limit-students"]')
        if await sm.count():
            await sm.fill('1')
        await page.get_by_test_id('institute-limits-save').click(); await page.wait_for_timeout(1500)
        stats = await page.get_by_test_id('institute-row-stats-' + iid).inner_text()
        say('SA drive limit 5 GB shown', '5.0 GB' in stats, stats)
        say('SA students max field exists', await sm.count() == 1)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await W3.owner_setup(pw)
        await sign_in_as(pw, B['phones'][0], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_cover_and_test(pw)
        await sign_in_as(pw, B['phones'][2], student_sees)
        await sa_limits(pw)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)[:600]); K.total()
