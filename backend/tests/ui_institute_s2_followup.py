"""TEST-ONLY walk: Run Your Institute stage 2 pocket 6 (the follow-up queue) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_EXTRA=followup_bridge_seed bash tests/runners/institute_ui.sh ui_institute_s2_followup
Owner taps "Check now" and sees 3 follow-ups; the teacher finds them from Today, picks a next action with a review date, marks one done
with a note, makes extra practice on the weak chapter and opens it; the student has no follow-ups tab; 340 px and Android views."""
import asyncio, sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ui_institute_p2 import toast  # noqa: E402

IID = B['iid']
FU = f'{BASE}/institute/{IID}/followups'
ROW = 'button[data-testid^="fu-item-"]'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def row(page, text):
    r = page.locator(ROW).filter(has_text=text).first
    await r.wait_for(timeout=15000)
    return r, (await r.get_attribute('data-testid'))[len('fu-item-'):]


async def owner(pw):
    br, ctx, page = await open_dev(pw, 'laptop')
    try:
        await K.sign_in(page, B['phones'][0])
        await page.goto(FU, wait_until='domcontentloaded'); await page.get_by_test_id('fu-page').wait_for(timeout=20000)
        say('owner: Follow-ups tab shows, queue empty and "not checked yet"', await page.get_by_test_id('institute-tab-followups').count() == 1
            and await page.get_by_test_id('fu-none').count() == 1 and 'Not checked yet' in await words(page, 'fu-last-run'))
        await page.get_by_test_id('fu-refresh').click(); await toast(page, 'Checked now: 3 new')
        await page.locator(ROW).nth(2).wait_for(timeout=15000)
        text = await words(page, 'fu-list')
        say('owner: 3 follow-ups for the student (absent, missed DPP, weak Kinematics)', await page.locator(ROW).count() == 3 and all(
            s in text for s in ('Absent 2 classes in a row', '1 DPP missed', 'Weak chapter: Kinematics')), text[:300])
        say('owner: the Open tab counts 3 due', '3 due' in await words(page, 'fu-show-open'))
        await shot(page, 's2f_01_owner_list')
        await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('td-tile-followups').wait_for(timeout=20000)
        say("owner's Today tile: 3 follow-ups due", (await page.get_by_test_id('td-tile-followups-value').inner_text()).strip() == '3')
        K.no_errors(page, 'owner follow-ups')
    finally:
        await br.close()


async def teacher_works(page):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('td-followups').wait_for(timeout=20000)
    say('teacher Today: "3 follow-ups to do"', '3 follow-ups' in await words(page, 'td-followups'))
    await page.get_by_test_id('td-followups').click(); await page.get_by_test_id('fu-list').wait_for(timeout=20000)
    r, ab = await row(page, 'Absent 2 classes in a row'); await r.click(); await page.get_by_test_id('fu-dialog').wait_for(timeout=10000)
    say('the item shows what happened (both absences)', 'Physics' in await words(page, 'fu-lines'))
    say('closing needs a note: Done and Dismiss are off until one is written', await page.get_by_test_id('fu-done').is_disabled() and await page.get_by_test_id('fu-dismiss').is_disabled())
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    await page.get_by_test_id('fu-action-call_parent').click(); await page.get_by_test_id('fu-review').fill(tomorrow)
    await shot(page, 's2f_02_dialog')
    await page.get_by_test_id('fu-save').click(); await toast(page, 'Saved.')
    await page.keyboard.press('Escape'); await page.get_by_test_id('fu-dialog').wait_for(state='hidden', timeout=10000)
    await page.wait_for_timeout(500)
    say('with a review date tomorrow the absence is no longer due', await page.get_by_test_id('fu-item-due-' + ab).count() == 0 and 'Review' in await words(page, 'fu-item-' + ab))
    r, mw = await row(page, '1 DPP missed'); await r.click(); await page.get_by_test_id('fu-dialog').wait_for(timeout=10000)
    await page.get_by_test_id('fu-note').fill('Spoke to him; he will finish it tonight.'); await page.get_by_test_id('fu-done').click(); await toast(page, 'Marked done.')
    await page.get_by_test_id('fu-dialog').wait_for(state='hidden', timeout=10000)
    say('marked done: it leaves the open list', await page.locator(f'[data-testid="fu-item-{mw}"]').count() == 0 and await page.locator(ROW).count() == 2)
    await page.get_by_test_id('fu-show-closed').click(); await page.get_by_test_id('fu-item-' + mw).wait_for(timeout=10000)
    say('it is kept under Done and dismissed', await page.locator(ROW).count() == 1)
    await page.get_by_test_id('fu-show-open').click(); await page.get_by_test_id('fu-list').wait_for(timeout=10000)
    r, _ = await row(page, 'Weak chapter: Kinematics'); await r.click(); await page.get_by_test_id('fu-practice').wait_for(timeout=10000)
    await page.get_by_test_id('fu-practice').click(); await toast(page, 'Extra practice made')
    await page.get_by_test_id('fu-practice-open').wait_for(timeout=15000)
    await page.get_by_test_id('fu-history').locator('summary').click()
    say('the history notes the practice paper', 'Extra practice made' in await words(page, 'fu-history'))
    await page.get_by_test_id('fu-practice-open').click(); await page.get_by_test_id('pp-editor').wait_for(timeout=20000)
    say('the practice paper opens in the editor, ready to check and give', '?paper=' in page.url and 'Extra practice' in await words(page, 'pp-editor'))
    K.no_errors(page, 'teacher follow-ups')


async def student(page):
    await page.goto(f'{BASE}/institute/{IID}', wait_until='domcontentloaded'); await page.get_by_test_id('institute-tabs').wait_for(timeout=20000)
    say('student: no Follow-ups tab, no follow-up line on Today', await page.get_by_test_id('institute-tab-followups').count() == 0
        and await page.get_by_test_id('td-followups').count() == 0)
    await page.goto(FU, wait_until='domcontentloaded'); await page.wait_for_timeout(1500)
    say('student: the follow-ups address leads back to Today', await page.get_by_test_id('fu-page').count() == 0)
    K.no_errors(page, 'student')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][1])
        await page.goto(FU, wait_until='domcontentloaded'); await page.get_by_test_id('fu-list').wait_for(timeout=20000)
        await no_sideways(page, f'{dev} follow-ups'); await shot(page, f's2f_{dev}_list')
        await page.locator(ROW).first.click(); await page.get_by_test_id('fu-dialog').wait_for(timeout=10000)
        await no_sideways(page, f'{dev} follow-up dialog'); await shot(page, f's2f_{dev}_dialog')
        K.no_errors(page, f'{dev} follow-ups')
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        await owner(pw)
        br, ctx, page = await open_dev(pw, 'laptop')
        try:
            await K.sign_in(page, B['phones'][1]); await teacher_works(page)
        finally:
            await br.close()
        br, ctx, page = await open_dev(pw, 'laptop')
        try:
            await K.sign_in(page, B['phones'][2]); await student(page)
        finally:
            await br.close()
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
