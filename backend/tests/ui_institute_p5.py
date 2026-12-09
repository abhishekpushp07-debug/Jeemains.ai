"""TEST-ONLY walk: Run Your Institute pocket 5 (Leave & cover) and Notices in real browsers against tests/institute_bridge.py (disposable DB).
Teacher marks his leave and sees the affected class. Owner: uncovered list, substitute, one-class leave, reschedule into a free slot,
posts a notice. Student: sees the substitute in the week and the notices. Phones: no sideways scroll."""
import asyncio, sys
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot, start  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402
from ui_institute_p4 import MON, days, pick, sign_in_as  # noqa: E402

STATE = {}


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_Cover Classes', 'Kota', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('setup-pane-rooms').click(); await add(page, 'room-add', 'Room 1'); await toast(page, 'Room 1 added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
        K.no_errors(page, 'owner setup')
    finally:
        await br.close()


async def teacher_claims(page):
    await page.get_by_test_id('home-institute-open-' + STATE['iid']).wait_for(timeout=20000)


async def owner_weekly(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/timetable", wait_until='domcontentloaded')
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await pick(page, 'tt-add-batch', 'Morning'); await pick(page, 'tt-add-subject', 'Physics')
        await pick(page, 'tt-add-teacher', 'Sharma Sir'); await pick(page, 'tt-add-room', 'Room 1')
        await page.get_by_test_id('tt-add-start').fill('09:00'); await page.get_by_test_id('tt-add-end').fill('10:00')
        await days(page, {0})
        await page.get_by_test_id('tt-add-from').fill(MON.isoformat()); await page.get_by_test_id('tt-add-until').fill((MON + timedelta(days=27)).isoformat())
        await page.get_by_test_id('tt-add-save').click(); await toast(page, '4 classes added to the timetable.')
        say('owner: 4 Monday classes with Sharma Sir', True)
        K.no_errors(page, 'owner weekly')
    finally:
        await br.close()


async def teacher_leave(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('institute-tab-cover').click()
    await page.get_by_test_id('cover-leave-form').wait_for(timeout=20000)
    say('teacher sees no uncovered list and no teacher picker', await page.get_by_test_id('cover-uncovered').count() == 0
        and await page.get_by_test_id('cover-leave-teacher').count() == 0)
    await page.get_by_test_id('cover-leave-from').fill(MON.isoformat())
    await page.get_by_test_id('cover-leave-reason').fill('Family function')
    await page.get_by_test_id('cover-leave-save').click(); await toast(page, 'Leave saved. 1 class needs cover.')
    await page.get_by_test_id('cover-leave-result').wait_for(timeout=10000)
    say('teacher sees the affected class at once', 'Physics' in await page.get_by_test_id('cover-leave-result').inner_text())
    await page.locator('[data-testid^="cover-leave-open-"]').first.wait_for(timeout=10000)
    say('his leave listed with 1 class still to cover', '1 class still needs cover' in await page.get_by_test_id('cover-leaves').inner_text())
    await shot(page, 'c01_teacher_leave')
    K.no_errors(page, 'teacher leave')


async def owner_cover(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/cover", wait_until='domcontentloaded')
        await page.get_by_test_id('cover-uncovered').wait_for(timeout=20000)
        await page.locator('[data-testid^="cover-uncovered-"][data-testid*="-"]').locator('.tt-class').first.wait_for(timeout=15000)
        say('owner: 1 uncovered class on top', 'Uncovered classes (1)' in await page.get_by_test_id('cover-uncovered').inner_text())
        await shot(page, 'c02_uncovered')
        await page.locator('[data-testid^="cover-fix-sub-"]').first.click()
        await page.get_by_test_id('cover-sub-list').wait_for(timeout=15000)
        await shot(page, 'c03_substitutes')
        await page.locator('[data-testid^="cover-sub-pick-"]').first.click(); await toast(page, 'takes this class. The batch is told.')
        await page.get_by_test_id('cover-uncovered-none').wait_for(timeout=10000)
        say('substitute given: nothing uncovered', True)
        # one-class leave marked by the owner for the teacher, then reschedule into a free slot
        await pick(page, 'cover-leave-teacher', 'Sharma Sir')
        await page.get_by_test_id('cover-leave-kind-one').click(); await page.wait_for_timeout(1500)
        await pick(page, 'cover-leave-class')
        await page.get_by_test_id('cover-leave-save').click(); await toast(page, 'Leave saved. 1 class needs cover.')
        await page.locator('[data-testid^="cover-fix-move-"]').first.wait_for(timeout=10000)
        await page.locator('[data-testid^="cover-fix-move-"]').first.click()
        await page.get_by_test_id('cover-slots').wait_for(timeout=15000)
        await page.locator('[data-testid^="cover-slot-"]').first.wait_for(timeout=10000)
        await shot(page, 'c04_slots')
        await page.locator('[data-testid^="cover-slot-"]').first.click(); await toast(page, 'Moved to')
        await page.get_by_test_id('cover-uncovered-none').wait_for(timeout=10000)
        say('one-class leave rescheduled into a free slot', True)
        # notices
        await page.get_by_test_id('institute-tab-notices').click(); await page.get_by_test_id('notices-page').wait_for(timeout=15000)
        await page.locator('[data-testid^="notice-change-"]').first.wait_for(timeout=10000)
        say('timetable notices posted by themselves', await page.locator('[data-testid^="notice-change-"]').count() >= 3)
        await page.get_by_test_id('notice-new').click()
        await page.get_by_test_id('notice-title').fill('Fees due Friday'); await page.get_by_test_id('notice-body').fill('Please pay at the desk.')
        await page.get_by_test_id('notice-send').click(); await toast(page, 'Notice posted.')
        await page.get_by_text('Fees due Friday').first.wait_for(timeout=10000)
        say('owner posts a notice to everyone', True)
        await shot(page, 'c05_notices')
        K.no_errors(page, 'owner cover')
    finally:
        await br.close()


async def student_sees(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-join').wait_for(timeout=20000)
    await page.get_by_test_id('institute-join-code').fill(STATE['code']); await page.get_by_test_id('institute-join-submit').click()
    await page.get_by_test_id('institute-my-batches').wait_for(timeout=20000)
    say('student has no Leave & cover tab', await page.get_by_test_id('institute-tab-cover').count() == 0)
    await page.get_by_test_id('institute-tab-notices').click(); await page.get_by_test_id('notices-page').wait_for(timeout=15000)
    await page.get_by_text('Fees due Friday').first.wait_for(timeout=10000)
    txt = await page.get_by_test_id('notices-page').inner_text()
    say('student sees the notice and the change, not the leave note', 'takes it' in txt and 'on leave' not in txt and await page.get_by_test_id('notice-composer').count() == 0, txt[:300])
    await page.get_by_test_id('institute-tab-timetable').click(); await page.get_by_test_id('tt-week').wait_for(timeout=15000)
    await page.get_by_test_id('tt-week-next').click(); await page.wait_for_timeout(1500)
    say('student week shows the substitute', 'Substitute for Sharma Sir' in await page.get_by_test_id('tt-week').inner_text())
    await shot(page, 'c06_student')
    K.no_errors(page, 'student')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/cover", wait_until='domcontentloaded')
        await page.get_by_test_id('cover-leave-form').wait_for(timeout=20000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} leave & cover'); await shot(page, f'{dev}_cover')
        await page.goto(f"{BASE}/institute/{STATE['iid']}/notices", wait_until='domcontentloaded')
        await page.get_by_test_id('notices-page').wait_for(timeout=20000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} notices'); await shot(page, f'{dev}_notices')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await owner_weekly(pw)
        await sign_in_as(pw, B['phones'][1], teacher_leave)
        await owner_cover(pw)
        await sign_in_as(pw, B['phones'][2], student_sees)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
