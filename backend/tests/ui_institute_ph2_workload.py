"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 6 (teacher workload, calendar export) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=4 BRIDGE_EXTRA=workload_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_workload
The owner reads the workload of both teachers, opens Mehta's hours by subject and downloads Excel; Mehta sees only himself; from the
Timetable, Mehta downloads his calendar file and makes, copies and stops a private link; Riya gets her file. 340 px and Android fit."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402

IID, T1, T2 = B['iid'], B['t1'], B['t2']
HOME = f'{BASE}/institute/{IID}'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def download(page, tid):
    async with page.expect_download(timeout=40000) as dl:
        await page.get_by_test_id(tid).click()
    d = await dl.value
    return d.suggested_filename, Path(await d.path()).read_bytes()


async def owner(page):
    await page.goto(HOME + '/workload', wait_until='domcontentloaded'); await page.get_by_test_id('wl-row-' + T1).wait_for(timeout=25000)
    say('owner: Workload, this month: both teachers', await page.locator('[data-testid^="wl-row-"]').count() == 2
        and await page.get_by_test_id('wl-period-month').get_attribute('aria-pressed') == 'true')
    say('Mehta: 2 held, 2 hours, 1 ahead, 1 covered by others, 1 not marked', [await words(page, f'wl-{k}-{T1}') for k in ('held', 'hours', 'ahead', 'covered_by_others', 'unmarked')]
        == ['2', '2', '1', '1', '1'], [await words(page, f'wl-{k}-{T1}') for k in ('held', 'hours', 'ahead', 'covered_by_others', 'unmarked')])
    say('Rao: took 1 class for others', await words(page, f'wl-took_for_others-{T2}') == '1')
    await page.get_by_test_id('wl-open-' + T1).click(); await page.get_by_test_id('wl-detail-' + T1).wait_for(timeout=5000)
    say("tapping Mehta shows his hours by subject and batch", 'Physics 2 h' in await words(page, 'wl-detail-' + T1) and 'Morning 2' in await words(page, 'wl-detail-' + T1))
    await shot(page, 'ph2wl_01_owner')
    name, raw = await download(page, 'wl-excel')
    say('Excel downloads', name.endswith('.xlsx') and raw[:2] == b'PK', name)
    K.no_errors(page, 'owner workload')


async def teacher(page):
    await page.goto(HOME + '/workload', wait_until='domcontentloaded'); await page.get_by_test_id('wl-row-' + T1).wait_for(timeout=25000)
    say('Mehta: My workload, only his own row, no Excel', await page.locator('[data-testid^="wl-row-"]').count() == 1 and await page.get_by_test_id('wl-excel').count() == 0
        and 'My workload' in await words(page, 'wl-page'))
    await page.goto(HOME + '/timetable', wait_until='domcontentloaded'); await page.get_by_test_id('cal-open').wait_for(timeout=25000)
    await page.get_by_test_id('cal-open').click(); await page.get_by_test_id('cal-dialog').wait_for(timeout=10000)
    say('the Calendar dialog: no All classes choice for a teacher', await page.get_by_test_id('cal-scope-all').count() == 0)
    name, raw = await download(page, 'cal-file')
    say('his calendar file downloads (.ics with his classes)', name.endswith('.ics') and raw.startswith(b'BEGIN:VCALENDAR') and raw.count(b'BEGIN:VEVENT') == 3, (name, raw.count(b'BEGIN:VEVENT')))
    await page.get_by_test_id('cal-make').click(); await page.get_by_test_id('cal-link-url').wait_for(timeout=10000)
    url = await page.get_by_test_id('cal-link-url').input_value()
    say('a private link is shown once, with a one-tap iPhone link', '/api/calendar/' in url and url.endswith('.ics')
        and (await page.get_by_test_id('cal-webcal').get_attribute('href')).startswith('webcal:'), url[:60])
    await shot(page, 'ph2wl_02_calendar')
    await page.get_by_test_id('cal-stop').click(); await page.get_by_test_id('cal-stop').wait_for(state='detached', timeout=10000)
    say('Stop ends the link', await page.get_by_test_id('cal-stop').count() == 0)
    K.no_errors(page, 'teacher calendar')


async def student(page):
    await page.goto(HOME + '/timetable', wait_until='domcontentloaded'); await page.get_by_test_id('cal-open').wait_for(timeout=25000)
    await page.get_by_test_id('cal-open').click(); await page.get_by_test_id('cal-dialog').wait_for(timeout=10000)
    name, raw = await download(page, 'cal-file')
    say("Riya's calendar file has her batch's 4 classes", raw.count(b'BEGIN:VEVENT') == 4, raw.count(b'BEGIN:VEVENT'))
    K.no_errors(page, 'student calendar')


async def phone(pw, dev):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, B['phones'][0])
        await page.goto(HOME + '/workload', wait_until='domcontentloaded'); await page.get_by_test_id('wl-table').wait_for(timeout=25000); await page.wait_for_timeout(600)
        await no_sideways(page, f'{dev} workload'); await shot(page, f'ph2wl_{dev}_workload')
        await page.goto(HOME + '/timetable', wait_until='domcontentloaded'); await page.get_by_test_id('cal-open').wait_for(timeout=25000)
        await page.get_by_test_id('cal-open').click(); await page.get_by_test_id('cal-dialog').wait_for(timeout=10000); await page.wait_for_timeout(500)
        say(f'{dev}: the owner may choose All classes', await page.get_by_test_id('cal-scope-all').count() == 1)
        await no_sideways(page, f'{dev} calendar'); await shot(page, f'ph2wl_{dev}_calendar')
        K.no_errors(page, dev)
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
        await walk(pw, B['phones'][0], owner)
        await walk(pw, B['phones'][1], teacher)
        await walk(pw, B['phones'][3], student)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
