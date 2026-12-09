"""TEST-ONLY walk: Run Your Institute pocket 4 (Timetable) in real browsers against tests/institute_bridge.py (disposable DB).
Owner: setup, a teacher by number, a weekly class (dry-run check, then save), a clash shown with one-tap fixes, change one class, a
series change refused by a clash, cancel with a reason. Student: sees only his batch's week with the reason. Phones: no sideways scroll."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot, start  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402

STATE = {}
TODAY = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
MON = TODAY + timedelta(days=7 - TODAY.weekday())
WED = MON + timedelta(days=2)


async def pick(page, tid, text=None):
    await page.get_by_test_id(tid).click(); await page.wait_for_timeout(250)
    opts = page.locator(f'[role="option"][data-testid^="{tid}-"]')
    await (opts.filter(has_text=text).first if text else opts.first).click(); await page.wait_for_timeout(150)


async def days(page, want):
    for i in range(7):
        b = page.get_by_test_id(f'tt-add-day-{i}')
        if ((await b.get_attribute('aria-pressed')) == 'true') != (i in want):
            await b.click()


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_Time Classes', 'Kota', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        await add(page, 'batch-add-jee-2027', 'Evening'); await toast(page, 'Evening added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').filter(has_text='Morning').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('setup-pane-rooms').click()
        await add(page, 'room-add', 'Room 1'); await toast(page, 'Room 1 added.')
        await add(page, 'room-add', 'Room 2'); await toast(page, 'Room 2 added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
        say('setup done: 2 batches, Physics, 2 rooms, a teacher invited', True)
        K.no_errors(page, 'owner setup')
    finally:
        await br.close()


async def sign_in_as(pw, phone, then):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, phone)
        await then(page)
    finally:
        await br.close()


async def teacher_claims(page):
    await page.get_by_test_id('home-institute-open-' + STATE['iid']).wait_for(timeout=20000)
    say('teacher lands in the institute after sign-in', True)


async def owner_timetable(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('institute-tab-timetable').click()
        await page.get_by_test_id('tt-week').wait_for(timeout=20000)
        say('empty week note', await page.get_by_test_id('tt-week-none').is_visible())
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=10000)
        await pick(page, 'tt-add-batch', 'Morning'); await pick(page, 'tt-add-subject', 'Physics')
        await pick(page, 'tt-add-teacher'); await pick(page, 'tt-add-room', 'Room 1')
        await page.get_by_test_id('tt-add-start').fill('09:00'); await page.get_by_test_id('tt-add-end').fill('10:30')
        await days(page, {0, 2})
        await page.get_by_test_id('tt-add-from').fill(MON.isoformat()); await page.get_by_test_id('tt-add-until').fill((MON + timedelta(days=27)).isoformat())
        await page.get_by_test_id('tt-add-check').click(); await toast(page, 'No clashes in 8 classes.')
        say('check for clashes: none in 8 classes', True)
        await page.get_by_test_id('tt-add-save').click(); await toast(page, '8 classes added to the timetable.')
        await page.get_by_test_id('tt-add-dialog').wait_for(state='hidden', timeout=10000)
        await page.get_by_test_id('tt-week-next').click()
        await page.get_by_test_id(f'tt-day-{MON.isoformat()}').wait_for(timeout=15000)
        await page.wait_for_timeout(800)
        mon_cls = page.get_by_test_id(f'tt-day-{MON.isoformat()}').locator('[data-testid^="tt-class-"][type="button"]')
        say('next week: Monday and Wednesday classes shown', await mon_cls.count() == 1
            and await page.get_by_test_id(f'tt-day-{WED.isoformat()}').locator('[data-testid^="tt-class-"][type="button"]').count() == 1)
        await shot(page, 't01_week')
        # a clash comes back with the fix
        await page.get_by_test_id(f'tt-day-add-{MON.isoformat()}').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Evening'); await pick(page, 'tt-add-subject', 'Physics')
        await pick(page, 'tt-add-teacher'); await pick(page, 'tt-add-room', 'Room 1')
        await page.get_by_test_id('tt-add-start').fill('09:30'); await page.get_by_test_id('tt-add-end').fill('10:30')
        await page.get_by_test_id('tt-add-save').click()
        await page.get_by_test_id('tt-clash').wait_for(timeout=10000)
        txt = await page.get_by_test_id('tt-clash').inner_text()
        say('clash shown before saving: teacher and room busy', '1 clash found' in txt and 'Teacher, Room already busy' in txt, txt[:300])
        await shot(page, 't02_clash')
        await page.locator('[data-testid^="tt-fix-teacher-"]').filter(has_text='Sharma Sir').first.click()
        await page.locator('[data-testid^="tt-fix-room-"]').filter(has_text='Room 2').first.wait_for(timeout=3000) if await page.get_by_test_id('tt-clash').count() else None
        say('one tap on a fix clears the clash note', await page.get_by_test_id('tt-clash').count() == 0)
        await pick(page, 'tt-add-room', 'Room 2')
        await page.get_by_test_id('tt-add-save').click(); await toast(page, 'Class added.')
        say('saved after the fixes (other teacher, Room 2)', True)
        # change only this class; a series change that clashes is refused in the form
        await mon_cls.filter(has_text='Morning').first.click(); await page.get_by_test_id('tt-class-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('tt-class-change').click()
        await page.get_by_test_id('tt-change-scope-future').check()
        await pick(page, 'tt-change-room', 'Room 2')
        await page.get_by_test_id('tt-change-save').click()
        await page.get_by_test_id('tt-clash').wait_for(timeout=10000)
        say('series change into a busy room is refused with the clash', 'Room already busy' in await page.get_by_test_id('tt-clash').inner_text())
        await page.get_by_test_id('tt-change-scope-one').check()
        await pick(page, 'tt-change-room', 'Room 1')
        await page.get_by_test_id('tt-change-start').fill('11:00'); await page.get_by_test_id('tt-change-end').fill('12:00')
        await page.get_by_test_id('tt-change-save').click(); await toast(page, 'This class is changed.')
        await page.locator('[data-testid^="tt-class-changed-"]').first.wait_for(timeout=10000)
        say('the moved class shows "Changed" at 11:00', '11:00 am' in await page.get_by_test_id(f'tt-day-{MON.isoformat()}').inner_text())
        # cancel Wednesday with a reason
        await page.get_by_test_id(f'tt-day-{WED.isoformat()}').locator('[data-testid^="tt-class-"][type="button"]').first.click()
        await page.get_by_test_id('tt-class-cancel').click()
        await page.get_by_test_id('tt-cancel-reason').fill('Teacher at a seminar'); await page.get_by_test_id('tt-cancel-save').click()
        await toast(page, 'Class cancelled.')
        await page.locator('[data-testid^="tt-class-cancelled-"]').first.wait_for(timeout=10000)
        say('Wednesday shows cancelled with the reason', 'Teacher at a seminar' in await page.get_by_test_id(f'tt-day-{WED.isoformat()}').inner_text())
        await shot(page, 't03_changed')
        say('filters start at "All"', 'All batches' in await page.get_by_test_id('tt-filter-batch').inner_text())
        await pick(page, 'tt-filter-batch', 'Evening'); await page.wait_for_timeout(1200)
        week = await page.get_by_test_id('tt-week').inner_text()
        say('batch filter: only Evening shows', 'Evening' in week and 'Morning' not in week, week[:300])
        await pick(page, 'tt-filter-batch', 'All batches'); await page.wait_for_timeout(800)
        K.no_errors(page, 'owner timetable')
    finally:
        await br.close()


async def student_week(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-join').wait_for(timeout=20000)
    await page.get_by_test_id('institute-join-code').fill(STATE['code']); await page.get_by_test_id('institute-join-submit').click()
    await page.get_by_test_id('institute-my-batches').wait_for(timeout=20000)
    await page.get_by_test_id('institute-tab-timetable').click(); await page.get_by_test_id('tt-week').wait_for(timeout=20000)
    say('student has no Add class button', await page.get_by_test_id('tt-add-open').count() == 0)
    await page.get_by_test_id('tt-week-next').click(); await page.wait_for_timeout(1500)
    week = await page.get_by_test_id('tt-week').inner_text()
    say('student sees Morning with the cancel reason, not Evening', 'Morning' in week and 'Evening' not in week and 'Teacher at a seminar' in week, week[:400])
    say('student cannot open a class to change it', await page.locator('[data-testid^="tt-class-"][type="button"]').count() == 0)
    await shot(page, 't04_student')
    K.no_errors(page, 'student')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/timetable", wait_until='domcontentloaded')
        await page.get_by_test_id('tt-week').wait_for(timeout=20000)
        await page.get_by_test_id('tt-week-next').click(); await page.wait_for_timeout(1200)
        await no_sideways(page, f'{dev} timetable week'); await shot(page, f'{dev}_timetable')
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} add class dialog'); await shot(page, f'{dev}_add_class')
        await page.keyboard.press('Escape')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await owner_timetable(pw)
        await sign_in_as(pw, B['phones'][2], student_week)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
