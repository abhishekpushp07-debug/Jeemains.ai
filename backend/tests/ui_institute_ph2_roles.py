"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 3 (more staff roles) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=5 BRIDGE_EXTRA=roles_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_roles
The owner sees the new role choices; the counsellor gets only his tabs, his Today and the students' side of People; accounts gets Fees
only. 340 px and Android: tabs, Today and People fit."""
import asyncio, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID, SID = B['iid'], B['sid']
HOME = f'{BASE}/institute/{IID}'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def tabs(page):
    return [(await t.get_attribute('data-testid'))[len('institute-tab-'):] for t in await page.locator('[data-testid^="institute-tab-"]').all()]


async def owner_adds(page):
    await page.goto(HOME + '/people', wait_until='domcontentloaded'); await page.get_by_test_id('people-add-staff').wait_for(timeout=20000)
    await page.get_by_test_id('people-add-staff').click(); await page.get_by_test_id('add-staff-dialog').wait_for(timeout=10000)
    chips = [await c.get_attribute('data-testid') for c in await page.locator('[data-testid^="add-staff-role-"]').all()]
    say('owner: Teacher, Manager, Counsellor, Front desk, Accounts to choose from', chips[:5] == ['add-staff-role-teacher', 'add-staff-role-manager', 'add-staff-role-counsellor',
        'add-staff-role-front_desk', 'add-staff-role-accounts'], chips)
    await page.get_by_test_id('add-staff-role-front_desk').click()
    say('picking Front desk says what that role can do', 'No fees' in await words(page, 'add-staff-role-note'))
    await page.get_by_test_id('add-staff-phone').fill('9' + str(random.randint(100000000, 999999999)))
    await shot(page, 'ph2ro_01_add')
    await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added.')
    await page.get_by_test_id('add-staff-dialog').wait_for(state='hidden', timeout=10000)
    await page.get_by_test_id('people-pane-staff').click(); await page.get_by_test_id('people-total-staff').wait_for(timeout=10000)
    say('the staff list shows the Counsellor and Accounts roles', 'Counsellor' in await words(page, 'people-staff') and 'Accounts' in await words(page, 'people-staff'))
    row = page.locator('[data-testid^="member-"]', has_text='TEST Neha Counsellor').first
    uid = (await row.get_attribute('data-testid'))[len('member-'):]
    await page.get_by_test_id('member-role-' + uid).click(); await page.get_by_test_id(f'member-role-front_desk-{uid}').wait_for(timeout=5000)
    items = [await i.get_attribute('data-testid') for i in await page.locator('[role="menuitem"]').all()]
    say('Change role: teacher, manager, front desk, accounts (not his own role)', sorted(items) == sorted(f'member-role-{k}-{uid}' for k in ('teacher', 'manager', 'front_desk', 'accounts')), items)
    await page.get_by_test_id(f'member-role-front_desk-{uid}').click()
    await page.wait_for_function(f"document.querySelector('[data-testid=\"member-{uid}\"]')?.innerText.includes('Front desk')", timeout=10000)
    say('the counsellor becomes Front desk', 'Front desk' in await words(page, 'member-' + uid))
    await page.wait_for_timeout(800)
    await page.get_by_test_id('member-role-' + uid).click(); await page.get_by_test_id(f'member-role-counsellor-{uid}').wait_for(timeout=8000)
    await page.get_by_test_id(f'member-role-counsellor-{uid}').click()
    await page.wait_for_function(f"document.querySelector('[data-testid=\"member-{uid}\"]')?.innerText.includes('Counsellor')", timeout=10000)
    say('...and back to Counsellor', 'Counsellor' in await words(page, 'member-' + uid))
    K.no_errors(page, 'owner adds')


async def counsellor(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('td-office').wait_for(timeout=20000)
    t = await tabs(page)
    say('counsellor: badge says Counsellor; tabs are Today, Timetable, Notices, Attendance, Follow-ups, People only',
        await words(page, 'institute-space-role') == 'Counsellor' and t == ['overview', 'timetable', 'notices', 'attendance', 'followups', 'people'], t)
    say('his Today: follow-ups due, doors to students and attendance, notices', await page.get_by_test_id('td-tile-followups').count() == 1
        and all([await page.get_by_test_id('td-office-' + p).count() == 1 for p in ('people', 'attendance')]) and await page.get_by_test_id('td-notices').count() == 1)
    await shot(page, 'ph2ro_02_counsellor_today')
    await page.get_by_test_id('td-office-people').click(); await page.get_by_test_id('people-students').wait_for(timeout=20000)
    await page.get_by_test_id('member-' + SID).wait_for(timeout=15000)
    say("People: students and Waiting only; no Add staff, no join-approval switch", await page.get_by_test_id('people-pane-staff').count() == 0
        and await page.get_by_test_id('people-add-staff').count() == 0 and await page.get_by_test_id('people-approval').count() == 0
        and await page.get_by_test_id('people-add-student').count() == 1)
    say("the student's row: batches, parents and rename; no remove, no fees", all([await page.get_by_test_id(f'member-{k}-{SID}').count() == 1 for k in ('batches', 'parents', 'label')])
        and await page.get_by_test_id('member-remove-' + SID).count() == 0 and await page.get_by_test_id('member-fees-' + SID).count() == 0)
    await shot(page, 'ph2ro_03_counsellor_people')
    await page.get_by_test_id('member-parents-' + SID).click(); await page.wait_for_timeout(800)
    say('he can open the parent link for the student', await page.locator('[role="dialog"]').count() == 1)
    await page.keyboard.press('Escape')
    await page.goto(HOME + '/fees', wait_until='domcontentloaded'); await page.wait_for_timeout(1500)
    say('typing the Fees address takes him back to Today', await page.get_by_test_id('fee-desk').count() == 0 and page.url.rstrip('/').endswith(IID))
    await page.goto(HOME + '/followups', wait_until='domcontentloaded'); await page.wait_for_timeout(1500)
    say('Follow-ups opens for him', await page.get_by_test_id('institute-tab-followups').get_attribute('aria-current') == 'page')
    K.no_errors(page, 'counsellor')


async def accounts(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('td-office').wait_for(timeout=20000)
    t = await tabs(page)
    say('accounts: badge Accounts; tabs are Today, Notices, Fees, People only', await words(page, 'institute-space-role') == 'Accounts' and t == ['overview', 'notices', 'fees', 'people'], t)
    say('his Today has a door to Fees and no follow-ups', await page.get_by_test_id('td-office-fees').count() == 1 and await page.get_by_test_id('td-tile-followups').count() == 0)
    await page.get_by_test_id('td-office-fees').click(); await page.get_by_test_id('fee-desk').wait_for(timeout=20000)
    say('Fees opens the full desk (dues, plans)', await page.get_by_test_id('fee-desk').count() == 1)
    await shot(page, 'ph2ro_04_accounts_fees')
    await page.goto(HOME + '/people', wait_until='domcontentloaded'); await page.get_by_test_id('member-' + SID).wait_for(timeout=20000)
    say("People for accounts: students only, each with Fees and nothing else", await page.get_by_test_id('member-fees-' + SID).count() == 1
        and all([await page.get_by_test_id(f'member-{k}-{SID}').count() == 0 for k in ('batches', 'parents', 'label', 'remove')])
        and await page.get_by_test_id('people-add-student').count() == 0 and await page.get_by_test_id('people-pane-pending').count() == 0)
    await page.get_by_test_id('member-fees-' + SID).click(); await page.wait_for_timeout(1200)
    say("the student's fees open from there", await page.locator('[role="dialog"]').count() == 1)
    await shot(page, 'ph2ro_05_accounts_student_fees')
    K.no_errors(page, 'accounts')


async def phone(pw, dev):
    for who, url, ready, name in ((3, HOME, 'td-office', 'counsellor_today'), (3, HOME + '/people', 'people-students', 'counsellor_people'), (4, HOME, 'td-office', 'accounts_today')):
        br, ctx, page = await open_dev(pw, dev)
        try:
            await K.sign_in(page, B['phones'][who])
            await page.goto(url, wait_until='domcontentloaded'); await page.get_by_test_id(ready).wait_for(timeout=20000); await page.wait_for_timeout(600)
            await no_sideways(page, f'{dev} {name}'); await shot(page, f'ph2ro_{dev}_{name}')
            K.no_errors(page, f'{dev} {name}')
        finally:
            await br.close()


async def walk(pw, phone_no, fn):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, phone_no)
        return await fn(page)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await walk(pw, B['phones'][0], owner_adds)
        await walk(pw, B['phones'][3], counsellor)
        await walk(pw, B['phones'][4], accounts)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
