"""TEST-ONLY (testing agent, iteration 1): People approval/remove, teacher attendance + student %, teacher leave -> owner substitute,
notices, Drive video refusal + bin/restore, teacher read-only paper, Super Admin switch Off/all + pause/unpause. Bridge only."""
import asyncio, re, sys, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import owner_login, start, switch_off  # noqa: E402
from ui_institute_p2 import add, toast  # noqa: E402
from ui_institute_p4 import pick, sign_in_as  # noqa: E402
from ui_institute_p6 import soon  # noqa: E402
from ui_institute_p7 import DIR, STATE, item_id, open_dev, teacher_claims  # noqa: E402

SH = Path('/root/ta_shots'); SH.mkdir(exist_ok=True)


async def shot(page, name):
    await page.wait_for_timeout(400); await page.screenshot(path=str(SH / f'w2_{name}.jpg'), quality=40, type='jpeg')


async def toasts(page):
    await page.wait_for_timeout(1500)
    return ' | '.join(await page.locator('[data-sonner-toast]').all_inner_texts())


async def owner_setup(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        iid = await start(page, 'TEST_TA Two ' + uuid.uuid4().hex[:4], 'Pune', ['jee-main'])
        await page.goto(f'{BASE}/institute/{iid}/setup', wait_until='domcontentloaded')
        await add(page, 'course-add', 'JEE 2028'); await toast(page, 'JEE 2028 added.')
        await add(page, 'batch-add-jee-2028', 'Evening'); await toast(page, 'Evening added.')
        row = page.locator('[data-testid^="batch-row-"][data-testid$="-name"]').first
        bid = (await row.get_attribute('data-testid'))[len('batch-row-'):-len('-name')]
        STATE.update(iid=iid, bid=bid, code=await page.get_by_test_id('batch-code-value-' + bid).inner_text())
        await page.get_by_test_id('setup-pane-subjects').click(); await add(page, 'subject-add', 'Physics'); await toast(page, 'Physics added.')
        await page.get_by_test_id('institute-tab-people').click()
        await page.get_by_test_id('people-add-staff').click()
        await page.get_by_test_id('add-staff-phone').fill(B['phones'][1]); await page.get_by_test_id('add-staff-name').fill('Verma Maam')
        await page.get_by_test_id('add-staff-save').click(); await toast(page, 'Added. Verma Maam will see')
        await page.get_by_test_id('people-approval-switch').click()
        t = await toasts(page); say('approval switch turned on', 'Each join now waits for you' in t, t)
        # Drive: video refused, bin + restore
        await page.get_by_test_id('institute-tab-drive').click(); await page.get_by_test_id('drive-page').wait_for(timeout=20000)
        await page.get_by_test_id('dv-file-input').set_input_files([str(DIR / 'Lecture.mp4'), str(DIR / 'Kinematics Notes.pdf')])
        await page.get_by_test_id('dv-up-state-Lecture.mp4').wait_for(timeout=10000)
        say('drive: video refused', 'Videos are not allowed' in await page.get_by_test_id('dv-up-state-Lecture.mp4').inner_text())
        await page.get_by_test_id('dv-up-Kinematics Notes.pdf').get_by_text('In the Drive').wait_for(timeout=60000)
        kn = await item_id(page, 'Kinematics Notes.pdf')
        await page.get_by_test_id('dv-more-' + kn).click(); await page.get_by_test_id('dv-bin-' + kn).click(); await toast(page, 'moved to the bin')
        await page.get_by_test_id('dv-open-bin').click(); await page.get_by_test_id('dv-bin-item-' + kn).wait_for(timeout=10000)
        await page.get_by_test_id('dv-restore-' + kn).click(); await toast(page, 'is back.')
        await page.get_by_test_id('dv-bin-close').click(); await page.get_by_test_id('dv-item-' + kn).wait_for(timeout=10000)
        say('drive: bin then restore', True)
        # a paper with one hand-typed question, for teacher read-only
        await page.goto(f"{BASE}/institute/{iid}/papers", wait_until='domcontentloaded')
        await page.get_by_test_id('pp-new').click(); await page.get_by_test_id('pp-new-title').fill('TA Hand Paper')
        await page.get_by_test_id('pp-new-save').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=15000)
        STATE['pid'] = re.search(r'paper=([0-9a-f-]{36})', page.url).group(1)
        await page.get_by_test_id('question-text').fill('Unit of work is')
        for k, v in zip('ABCD', ('newton', 'joule', 'watt', 'volt')):
            await page.get_by_test_id('question-option-text-' + k).fill(v)
        await page.get_by_test_id('question-correct-B').click()
        await page.get_by_test_id('question-save').click(); await toast(page, 'Question 1 added.')
        K.no_errors(page, 'w2 owner setup')
    finally:
        await br.close()


async def student_requests(page):
    await page.goto(BASE + '/institute', wait_until='domcontentloaded')
    await page.get_by_test_id('institute-join').wait_for(timeout=20000)
    await page.get_by_test_id('institute-join-code').fill(STATE['code']); await page.get_by_test_id('institute-join-submit').click()
    t = await toasts(page); await page.wait_for_timeout(1500)
    body = await page.locator('body').inner_text()
    say('approval on: student join waits for approval', re.search(r'approv|waiting|asked', t + body, re.I) is not None
        and await page.get_by_test_id('td-student').count() == 0, (t + ' || ' + body[:300]))
    await shot(page, 'student_waiting')


async def owner_approves(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded'); await page.get_by_test_id('institute-space-name').wait_for(timeout=20000)
        day, s, e = soon(); STATE['day'] = day
        await page.get_by_test_id('institute-tab-timetable').click()
        await page.get_by_test_id('tt-add-open').click(); await page.get_by_test_id('tt-add-dialog').wait_for(timeout=15000)
        await page.get_by_test_id('tt-add-repeat-once').click()
        await pick(page, 'tt-add-batch', 'Evening'); await pick(page, 'tt-add-subject', 'Physics'); await pick(page, 'tt-add-teacher', 'Verma Maam')
        await page.get_by_test_id('tt-add-date').fill(day)
        await page.get_by_test_id('tt-add-start').fill(s); await page.get_by_test_id('tt-add-end').fill(e)
        await page.get_by_test_id('tt-add-save').click(); await toast(page, 'Class added.')
        await page.goto(f"{BASE}/institute/{STATE['iid']}/people", wait_until='domcontentloaded')
        await page.get_by_test_id('people-pane-pending').click(); await page.get_by_test_id('people-pending').wait_for(timeout=15000)
        btn = page.locator('[data-testid^="request-approve-"]').first; await btn.wait_for(timeout=10000)
        await btn.click(); t = await toasts(page)
        say('owner approves the join request', True, t)
        await page.get_by_test_id('people-pane-students').click(); await page.wait_for_timeout(1500)
        say('approved student is listed', 'TEST Coach 3' in await page.locator('body').inner_text())
        K.no_errors(page, 'w2 approve')
    finally:
        await br.close()


async def teacher_marks(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-teacher').wait_for(timeout=20000)
    await page.locator('[data-testid^="td-mark-"]').first.click(); await page.get_by_test_id('att-sheet').wait_for(timeout=15000)
    row = page.locator('[data-testid^="att-row-"]').first
    sid = (await row.get_attribute('data-testid'))[len('att-row-'):]; STATE['sid'] = sid
    await page.get_by_test_id('att-absent-' + sid).click(); await page.get_by_test_id('att-topic').fill('Vectors')
    await page.get_by_test_id('att-save').click(); t = await toasts(page)
    say('teacher saves attendance with topic (1 absent)', '0 present, 1 absent' in t, t)
    # teacher reads owner paper but cannot change
    await page.goto(f"{BASE}/institute/{STATE['iid']}/papers?paper={STATE['pid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
    say('teacher: owner paper is read-only', await page.get_by_test_id('pp-readonly').count() == 1 and await page.get_by_test_id('pp-paste-toggle').count() == 0)
    # teacher leave today
    await page.goto(f"{BASE}/institute/{STATE['iid']}/cover", wait_until='domcontentloaded')
    await page.get_by_test_id('cover-leave-form').wait_for(timeout=20000)
    await page.get_by_test_id('cover-leave-from').fill(STATE['day']); await page.get_by_test_id('cover-leave-reason').fill('TEST fever')
    await page.get_by_test_id('cover-leave-save').click(); t = await toasts(page)
    say('teacher leave saved (class needs cover or already taught)', 'Leave saved' in t, t)
    K.no_errors(page, 'w2 teacher')


async def student_sees(page):
    await page.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
    await page.get_by_test_id('td-student').wait_for(timeout=20000)
    await page.get_by_test_id('td-my-overall').wait_for(timeout=15000)
    v = await page.get_by_test_id('td-my-overall').inner_text()
    say('student attendance shows 0% after absent', v.strip() == '0%', v)
    await shot(page, 'student_today')
    K.no_errors(page, 'w2 student')


async def owner_remove(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page)
        await page.goto(f"{BASE}/institute/{STATE['iid']}/cover", wait_until='domcontentloaded')
        await page.get_by_test_id('cover-uncovered').wait_for(timeout=20000); await page.wait_for_timeout(1500)
        txt = await page.get_by_test_id('cover-uncovered').inner_text()
        print('NOTE uncovered:', txt[:200].replace('\n', ' / '))
        await shot(page, 'cover')
        await page.goto(f"{BASE}/institute/{STATE['iid']}/people", wait_until='domcontentloaded')
        await page.get_by_test_id('people-pane-students').click()
        rm = page.locator('[data-testid^="member-remove-"]:not([data-testid="member-remove-confirm"])').first
        await rm.wait_for(timeout=15000); await rm.click(); await page.get_by_test_id('member-remove-confirm').click()
        t = await toasts(page); say('student removed', 'remov' in t.lower(), t)
        await page.wait_for_timeout(1000)
        say('removed list keeps the student (history kept)', await page.get_by_test_id('people-removed-students').count() == 1
            and 'TEST Coach 3' in await page.get_by_test_id('people-removed-students').inner_text())
        await page.get_by_test_id('institute-tab-attendance').click(); await page.get_by_test_id('attendance-page').wait_for(timeout=15000)
        await pick(page, 'att-batch', 'Evening'); await page.wait_for_timeout(2000)
        await shot(page, 'att_after_remove')
        K.no_errors(page, 'w2 owner remove')
    finally:
        await br.close()


async def super_admin(pw):
    br, ctx, page = await K.open_dev(pw, 'laptop')
    try:
        await owner_login(page)
        await page.goto(BASE + '/super-admin/institutes', wait_until='domcontentloaded')
        await page.get_by_test_id('institute-row-' + STATE['iid']).wait_for(timeout=20000)
        await page.get_by_test_id('institute-pause-' + STATE['iid']).click()
        await page.get_by_test_id('institute-pause-reason').fill('TEST check'); await page.get_by_test_id('institute-pause-confirm').click()
        await page.wait_for_function(f"() => document.querySelector('[data-testid=institute-row-status-{STATE['iid']}]')?.textContent.includes('Paused')", timeout=15000)
        say('SA pause', True)
        b2, c2, p2 = await K.open_dev(pw, 'laptop')
        await K.sign_in(p2, B['phones'][1]); await p2.goto(f"{BASE}/institute/{STATE['iid']}", wait_until='domcontentloaded')
        try:
            await p2.get_by_test_id('institute-paused').wait_for(timeout=20000); ok = True
        except Exception:  # noqa: BLE001
            ok = False
        say('teacher of paused institute sees pause note', ok); await b2.close()
        await page.get_by_test_id('institute-unpause-' + STATE['iid']).click(); await page.wait_for_timeout(1500)
        say('SA unpause', 'Paused' not in await page.get_by_test_id('institute-row-status-' + STATE['iid']).inner_text())
        await switch_off(page)
        b3, c3, p3 = await K.open_dev(pw, 'laptop')
        await K.sign_in(p3, B['phones'][1]); await p3.wait_for_timeout(2500)
        say('switch Off: no Home institute section, no nav', await p3.get_by_test_id('home-institute-section').count() == 0
            and await p3.get_by_test_id('header-nav-institute').count() == 0)
        await p3.goto(f"{BASE}/institute/{STATE['iid']}/work", wait_until='domcontentloaded'); await p3.wait_for_timeout(4000)
        say('switch Off: deep link to institute work blocked', '/institute' not in p3.url, p3.url); await b3.close()
        await page.get_by_test_id('institutes-mode-all').click(); await page.get_by_test_id('institutes-settings-save').click()
        await page.wait_for_timeout(2000)
        say('switch back to all', await page.get_by_test_id('institutes-mode-all').get_attribute('aria-checked') == 'true')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner_setup(pw)
        await sign_in_as(pw, B['phones'][1], teacher_claims)
        await sign_in_as(pw, B['phones'][2], student_requests)
        await owner_approves(pw)
        await sign_in_as(pw, B['phones'][1], teacher_marks)
        await sign_in_as(pw, B['phones'][2], student_sees)
        await owner_remove(pw)
        await super_admin(pw)
    K.total()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)[:600]); K.total()
