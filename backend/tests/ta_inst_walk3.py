"""TEST-ONLY (testing agent, iteration 1): logo + institute switcher, move a student between batches, owner marks a teacher's leave,
substitute, notices for the batch, paste paper with key + reorder, take back a test. Bridge only."""
import asyncio, re, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import LOGO, start  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p6 import soon  # noqa: E402
from ui_institute_p7 import STATE, open_dev, student_joins, teacher_claims  # noqa: E402
from ui_institute_p8 import PASTE  # noqa: E402

SH = Path('/root/ta_shots')


async def shot(page, name):
    await page.wait_for_timeout(400); await page.screenshot(path=str(SH / f'w3_{name}.jpg'), quality=40, type='jpeg')


async def toasts(page):
    await page.wait_for_timeout(1500)
    return ' | '.join(await page.locator('[data-sonner-toast]').all_inner_texts())


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1])
        iid = await start(page, 'TEST_TA Three ' + uuid.uuid4().hex[:4], 'Delhi', ['jee-main'], logo=True)
        img = page.locator('[data-testid="institute-space-logo"] img, img[data-testid="institute-space-logo"], [data-testid*="logo"] img').first
        say('logo shows on the institute header', await img.count() == 1)
        await page.get_by_test_id('institute-switcher').click(); await page.wait_for_timeout(400)
        n = await page.locator('[data-testid^="institute-switch-"]').count()
        say('switcher lists several institutes', n >= 2, n); await page.keyboard.press('Escape')
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2029'); await toast(page, 'JEE 2029 added.')
        await add(page, 'batch-add-jee-2029', 'Alpha'); await toast(page, 'Alpha added.')
        await add(page, 'batch-add-jee-2029', 'Beta'); await toast(page, 'Beta added.')
        rows = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]')
        ids = [(await rows.nth(i).get_attribute('data-testid'))[len('batch-row-'):-len('-name')] for i in range(await rows.count())]
        names = [await rows.nth(i).inner_text() for i in range(await rows.count())]
        bid = ids[names.index('Alpha')] if 'Alpha' in names else ids[0]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][0]); await page.get_by_test_id('add-staff-name').fill('Gupta Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Gupta Sir will see')
    finally:
        await br.close()


async def owner_main(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1])
        iid = STATE['iid']
        day, s, e = soon(); tomorrow = day
        await page.goto(f'{BASE}/institute/{iid}/timetable', wait_until='domcontentloaded')
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Alpha'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Gupta Sir')
        await page.get_by_test_id('tt-add-date').fill(tomorrow)
        await page.get_by_test_id('tt-add-start').fill(s); await page.get_by_test_id('tt-add-end').fill(e)
        await page.get_by_test_id('tt-add-save').click(); await toast(page, 'Class added.')
        # owner marks the teacher's leave
        await page.goto(f'{BASE}/institute/{iid}/cover', wait_until='domcontentloaded')
        await page.get_by_test_id('cover-leave-form').wait_for(timeout=20000)
        await pick(page, 'cover-leave-teacher', 'Gupta Sir')
        await page.get_by_test_id('cover-leave-from').fill(tomorrow)
        await page.get_by_test_id('cover-leave-save').click(); t = await toasts(page)
        say('owner marks leave: 1 class needs cover', '1 class needs cover' in t, t)
        await page.locator('[data-testid^="cover-fix-sub-"]').first.click(); await page.get_by_test_id('cover-sub-list').wait_for(timeout=15000)
        await shot(page, 'subs')
        await page.locator('[data-testid^="cover-sub-pick-"]').first.click(); t = await toasts(page)
        say('substitute given, batch told', 'The batch is told' in t, t)
        await page.get_by_test_id('cover-uncovered-none').wait_for(timeout=10000)
        # paste paper + reorder
        await page.goto(f'{BASE}/institute/{iid}/papers', wait_until='domcontentloaded')
        await page.get_by_test_id('pp-new').click(); await page.get_by_test_id('pp-new-title').fill('TA Paste')
        await page.get_by_test_id('pp-new-save').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
        await page.get_by_test_id('pp-paste-toggle').click(); await page.get_by_test_id('pp-paste-text').fill(PASTE)
        await page.get_by_test_id('pp-paste-send').click(); t = await toasts(page)
        say('paste: 3 questions added with key', '3 questions added' in t, t)
        await page.get_by_test_id('pp-question-3').click(); await page.get_by_test_id('pp-move-up').click(); t = await toasts(page)
        await page.get_by_test_id('pp-question-2').click(); await page.wait_for_timeout(500)
        say('reorder: Q2 now speed of light', 'Speed of light' in await page.get_by_test_id('question-text').input_value(), t)
        await page.get_by_test_id('pp-question-3').click(); await page.wait_for_timeout(500)
        say('pasted numerical Q keeps answer 5', '5' in (await page.locator('[data-testid="pp-editor"]').inner_text() + (await page.locator('input').evaluate_all('e=>e.map(x=>x.value).join(" ")'))))
        # move the student to Beta
        await page.goto(f'{BASE}/institute/{iid}/people', wait_until='domcontentloaded')
        await page.get_by_test_id('people-pane-students').click()
        mb = page.locator('[data-testid^="member-batches-"]:not([data-testid="member-batches-dialog"]):not([data-testid="member-batches-save"])').first
        await mb.wait_for(timeout=15000); await mb.click(); dlg = page.get_by_test_id('member-batches-dialog'); await dlg.wait_for(timeout=10000)
        await dlg.get_by_text('Beta', exact=False).first.click(); await dlg.get_by_text('Alpha', exact=False).first.click()
        await shot(page, 'move')
        await page.get_by_test_id('member-batches-save').click(); t = await toasts(page)
        await page.wait_for_timeout(800)
        row = await page.get_by_test_id('institute-people').inner_text() if await page.get_by_test_id('institute-people').count() else await page.locator('body').inner_text()
        say('student moved to Beta', 'Batches saved' in t and 'Beta' in row, t + ' || ' + row[:300])
        # notices tab
        await page.get_by_test_id('institute-tab-notices').click(); await page.get_by_test_id('notices-page').wait_for(timeout=15000)
        await page.wait_for_timeout(1000)
        say('notices: substitute change posted', await page.locator('[data-testid^="notice-change-"]').count() >= 1)
        K.no_errors(page, 'w3 owner')
    finally:
        await br.close()


async def student_notices(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}/notices", wait_until='domcontentloaded')
    await page.get_by_test_id('notices-page').wait_for(timeout=20000); await page.wait_for_timeout(1500)
    txt = await page.get_by_test_id('notices-page').inner_text()
    print('NOTE student notices:', txt[:300].replace('\n', ' / '))
    say('student (moved to Beta) notice view loads, no leave reason', 'on leave' not in txt)
    await shot(page, 'student_notices')
    K.no_errors(page, 'w3 student')


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][0], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_main(pw)
        await sign_in_as(pw, B['phones'][2], student_notices)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)[:600]); K.total()
