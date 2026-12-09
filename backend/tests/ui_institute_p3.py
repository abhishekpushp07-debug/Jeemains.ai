"""TEST-ONLY walk: Run Your Institute pocket 3 (People) in real browsers against tests/institute_bridge.py (disposable DB).
Owner: setup a batch, add a teacher by number, add a student by number, Excel list with preview, approval switch. Student: joins with the
code on the landing page and sees his batch. Teacher: lands on sign-in, sees no People tab. Owner: moves and removes. Phones: no sideways scroll."""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev as open_p1, shot, start  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402

CSV = ('Phone,Name,Batch\n9812300001,Asha,\n9812300001,Asha twice,\n12345,Bad,\n9812300002,Kiran,\n').encode()
STATE = {}


async def open_dev(pw, name):
    br, ctx, page = await open_p1(pw, name)

    async def upload(route):
        req = route.request
        if req.method != 'POST':
            return await route.fallback()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer', 'content-type', 'content-length')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        # Chromium does not hand a file part's bytes to a route; the walk re-sends the same list the page picked
        resp = await ctx.request.post(req.url.replace(BASE, K.API), headers=hd, multipart={
            'file': {'name': 'list.csv', 'mimeType': 'text/csv', 'buffer': CSV}, 'batch_id': STATE['bid']})
        await route.fulfill(response=resp)
    await page.route(re.compile(r'.*/api/institutes/[0-9a-f-]{36}/people/import$'), upload)
    return br, ctx, page


async def owner_first(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_People Classes', 'Kota', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2027'); await toast(page, 'JEE 2027 added.')
        await add(page, 'batch-add-jee-2027', 'Morning'); await toast(page, 'Morning added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('institute-people').wait_for(timeout=20000)
        await page.get_by_test_id('people-empty-students').wait_for(timeout=15000)
        say('people: empty students note', True)
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Sharma Sir')
        say('owner may choose Manager', await page.get_by_test_id('add-staff-role-manager').is_visible())
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Sharma Sir will see')
        await page.get_by_test_id('people-add-student').click()
        await page.get_by_test_id('add-student-phone').fill('9812399999'); await page.get_by_test_id('add-student-name').fill('Ravi')
        say('the only batch is pre-ticked', await page.get_by_test_id('add-student-save').is_enabled())
        await page.get_by_test_id('add-student-save').click(); await toast(page, 'Added. Ravi will see')
        await page.get_by_test_id('add-student-close').click()
        await page.get_by_test_id('people-import').click()
        await page.get_by_test_id('import-file').set_input_files({'name': 'list.csv', 'mimeType': 'text/csv', 'buffer': CSV})
        await page.get_by_test_id('import-preview').wait_for(timeout=20000)
        say('preview: 2 to add, 1 repeat, 1 bad', (await page.get_by_test_id('import-count-new').inner_text()).startswith('2')
            and (await page.get_by_test_id('import-count-repeat').inner_text()).startswith('1') and (await page.get_by_test_id('import-count-bad_number').inner_text()).startswith('1'))
        await shot(page, 'p01_import_preview')
        await page.get_by_test_id('import-apply').click(); await toast(page, '2 students added.')
        await page.get_by_test_id('people-pane-pending').click()
        await page.get_by_test_id('people-pending').wait_for(timeout=10000)
        say('waiting: 4 invites (teacher, Ravi, Asha, Kiran)', 'Waiting for sign-in (4)' in await page.get_by_test_id('people-pending').inner_text())
        await shot(page, 'p02_waiting')
        await page.get_by_test_id('people-approval-switch').click(); await toast(page, 'Each join now waits for you.')
        await page.get_by_test_id('people-approval-switch').click(); await toast(page, 'Students now join at once with the code.')
        say('approval switch on and off', True)
        K.no_errors(page, 'owner people')
    finally:
        await br.close()


async def student_joins(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][2])
        await page.goto(BASE + '/institute', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-join').wait_for(timeout=20000)
        await page.get_by_test_id('institute-join-code').fill(STATE['code'].lower())
        await page.get_by_test_id('institute-join-submit').click()
        await page.get_by_test_id('institute-my-batches').wait_for(timeout=20000)
        say('student joined by code and sees his batch', 'Morning' in await page.get_by_test_id('institute-my-batches').inner_text())
        say('student role shown', (await page.get_by_test_id('institute-space-role').inner_text()) == 'Student')
        say('student has no People or Setup tab', await page.get_by_test_id('institute-tab-people').count() == 0 and await page.get_by_test_id('institute-tab-setup').count() == 0)
        say('student can leave', await page.get_by_test_id('institute-leave').is_visible())
        await shot(page, 'p03_student')
        K.no_errors(page, 'student')
    finally:
        await br.close()


async def teacher_lands(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][1])
        await page.get_by_test_id('home-institute-open-' + STATE['iid']).wait_for(timeout=20000)
        say('teacher invited by number sees the institute on Home after sign-in', True)
        await page.get_by_test_id('home-institute-open-' + STATE['iid']).click()
        await page.get_by_test_id('institute-space-role').wait_for(timeout=20000)
        say('role Teacher', (await page.get_by_test_id('institute-space-role').inner_text()) == 'Teacher')
        say('teacher sees Setup, not People', await page.get_by_test_id('institute-tab-setup').count() == 1 and await page.get_by_test_id('institute-tab-people').count() == 0)
        K.no_errors(page, 'teacher')
    finally:
        await br.close()


async def owner_after(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/people", wait_until='domcontentloaded')
        await page.get_by_test_id('people-total-students').wait_for(timeout=20000)
        say('one student in the list', (await page.get_by_test_id('people-total-students').inner_text()).startswith('1 student'))
        sid = (await page.locator('[data-testid^="member-batches-"]').first.get_attribute('data-testid'))[len('member-batches-'):]
        await page.get_by_test_id('member-batches-' + sid).click()
        await page.get_by_test_id('member-batches-dialog').wait_for(timeout=10000)
        await page.get_by_test_id('member-batches-save').click(); await toast(page, 'Batches saved.')
        await page.get_by_test_id('people-pane-staff').click()
        await page.get_by_test_id('people-staff').wait_for(timeout=10000)
        await page.get_by_text('Sharma Sir').first.wait_for(timeout=10000)
        say('teacher listed with the given name', True)
        await page.get_by_test_id('people-pane-students').click()
        await page.get_by_test_id('member-remove-' + sid).click()
        await page.get_by_test_id('member-remove-confirm').click(); await toast(page, 'Removed.')
        await page.get_by_test_id('people-empty-students').wait_for(timeout=10000)
        await page.get_by_test_id('people-removed-students').click()
        await page.get_by_test_id('member-' + sid).wait_for(timeout=10000)
        say('removed student kept in the removed list', True)
        await shot(page, 'p04_removed')
        K.no_errors(page, 'owner after')
    finally:
        await br.close()


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/people", wait_until='domcontentloaded')
        await page.get_by_test_id('institute-people').wait_for(timeout=20000)
        for p in ('students', 'staff', 'pending'):
            await page.get_by_test_id('people-pane-' + p).click(); await page.wait_for_timeout(600)
            await no_sideways(page, f'{dev} people {p}'); await shot(page, f'{dev}_people_{p}')
        await page.get_by_test_id('people-add-student').click(); await page.get_by_test_id('add-student-dialog').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} add student dialog'); await shot(page, f'{dev}_add_student')
        await page.keyboard.press('Escape')
        await page.goto(BASE + '/institute', wait_until='domcontentloaded'); await page.get_by_test_id('institute-join').wait_for(timeout=20000)
        await no_sideways(page, f'{dev} landing with join box'); await shot(page, f'{dev}_landing_join')
        K.no_errors(page, dev)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_first(pw)
        await student_joins(pw)
        await teacher_lands(pw)
        await owner_after(pw)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
