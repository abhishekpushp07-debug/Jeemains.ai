"""TEST-ONLY walk: Run Your Institute pocket 6 (Today screens and attendance) in real browsers against tests/institute_bridge.py.
Owner: getting-started steps, a class starting in a few minutes, the staff desk, the attendance sheet (toggle, undo, all present, save).
Teacher: his day and week. Student: his day with attendance percent. Attendance tab per batch. Phones: no sideways scroll."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot, start  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402

STATE = {}


def soon():
    t = datetime.now(timezone(timedelta(hours=5, minutes=30))) + timedelta(minutes=5)
    m = (t.hour * 60 + t.minute + 4) // 5 * 5
    return t.date().isoformat(), f'{m // 60:02d}:{m % 60:02d}', f'{(m + 60) // 60:02d}:{(m + 60) % 60:02d}'


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_Today Classes', 'Kota', ['jee-main'])
        await page.get_by_test_id('institute-getting-started').wait_for(timeout=20000)
        say('owner Today: getting-started steps while setting up', await page.get_by_test_id('td-staff').count() == 1)
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
        K.no_errors(page, 'owner setup')
    finally:
        await br.close()


async def teacher_claims(page):
    await page.get_by_test_id('home-institute-open-' + STATE['iid']).wait_for(timeout=20000)


async def student_joins(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-join').wait_for(timeout=20000)
    await page.get_by_test_id('institute-join-code').fill(STATE['code']); await page.get_by_test_id('institute-join-submit').click()
    await page.get_by_test_id('td-student').wait_for(timeout=20000)


async def owner_desk(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        day, s, e = soon()
        await page.goto(f"{BASE}/institute/{STATE['iid']}/timetable", wait_until='domcontentloaded')
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Morning'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Sharma Sir')
        await page.get_by_test_id('tt-add-date').fill(day)
        await page.get_by_test_id('tt-add-start').fill(s); await page.get_by_test_id('tt-add-end').fill(e)
        await page.get_by_test_id('tt-add-save').click(); await toast(page, 'Class added.')
        await page.get_by_test_id('institute-tab-overview').click()
        await page.get_by_test_id('td-staff').wait_for(timeout=20000)
        say('desk: 1 class today', (await page.get_by_test_id('td-tile-classes-value').inner_text()) == '1')
        say('getting-started gone once people, batches and classes exist', await page.get_by_test_id('institute-getting-started').count() == 0)
        await shot(page, 'd01_desk')
        await page.locator('[data-testid^="td-mark-"]').first.click()
        await page.get_by_test_id('att-sheet').wait_for(timeout=15000)
        row = page.locator('[data-testid^="att-row-"]').first
        sid = (await row.get_attribute('data-testid'))[len('att-row-'):]
        say('sheet starts with all present', (await page.get_by_test_id('att-present-' + sid).get_attribute('aria-checked')) == 'true')
        await page.get_by_test_id('att-absent-' + sid).click()
        say('one tap marks absent', '1 absent' in await page.get_by_test_id('att-counts').inner_text())
        await page.get_by_test_id('att-undo').click()
        say('undo before saving', (await page.get_by_test_id('att-present-' + sid).get_attribute('aria-checked')) == 'true')
        await page.get_by_test_id('att-late-' + sid).click(); await page.get_by_test_id('att-all-present').click()
        say('all present resets', '1 present' in await page.get_by_test_id('att-counts').inner_text())
        await page.get_by_test_id('att-topic').fill('Kinematics')
        await shot(page, 'd02_sheet')
        await page.get_by_test_id('att-save').click(); await toast(page, 'Saved: 1 present, 0 absent')
        await page.locator('[data-testid^="td-marked-"]').first.wait_for(timeout=10000)
        say('desk shows the class marked: 1 of 1 came', '1 of 1 came' in await page.get_by_test_id('td-today').inner_text())
        await page.get_by_test_id('institute-tab-attendance').click(); await page.get_by_test_id('attendance-page').wait_for(timeout=15000)
        await pick(page, 'att-batch', 'Morning')
        await page.get_by_test_id('att-table').wait_for(timeout=15000)
        say('attendance tab: the student at 100%', '100%' in await page.get_by_test_id('att-table').inner_text())
        await shot(page, 'd03_batch')
        K.no_errors(page, 'owner desk')
    finally:
        await br.close()


async def teacher_day(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-teacher').wait_for(timeout=20000)
    say('teacher Today: his class, already marked', '1 of 1 came' in await page.get_by_test_id('td-today').inner_text())
    say('teacher Today: this week section, no getting-started', await page.get_by_test_id('td-week').is_visible() and await page.get_by_test_id('institute-getting-started').count() == 0)
    K.no_errors(page, 'teacher day')


async def student_day(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-student').wait_for(timeout=20000)
    say('student Today: his class', 'Physics' in await page.get_by_test_id('td-today').inner_text())
    say('student Today: attendance 100%', (await page.get_by_test_id('td-my-overall').inner_text()) == '100%')
    say('student has no Attendance tab', await page.get_by_test_id('institute-tab-attendance').count() == 0)
    await shot(page, 'd04_student')
    K.no_errors(page, 'student day')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
        await page.get_by_test_id('td-staff').wait_for(timeout=20000); await page.wait_for_timeout(800)
        await no_sideways(page, f'{dev} today desk'); await shot(page, f'{dev}_today')
        await page.locator('[data-testid^="td-remark-"]').first.click(); await page.get_by_test_id('att-sheet').wait_for(timeout=15000)
        await page.locator('[data-testid^="att-row-"]').first.wait_for(timeout=10000)
        await no_sideways(page, f'{dev} attendance sheet'); await shot(page, f'{dev}_sheet')
        await page.keyboard.press('Escape')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_joins)
        await owner_desk(pw)
        await sign_in_as(pw, B['phones'][1], teacher_day)
        await sign_in_as(pw, B['phones'][2], student_day)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
