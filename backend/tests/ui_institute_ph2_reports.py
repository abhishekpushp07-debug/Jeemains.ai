"""TEST-ONLY walk: Run Your Institute Phase 2 pocket 4 (reports and report cards) in real Chromium through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=5 BRIDGE_EXTRA=reports_bridge_seed bash tests/runners/institute_ui.sh ui_institute_ph2_reports
The owner reads the Morning report (attendance, offline average, fees), changes the period, downloads Excel, all cards and one card; the
teacher sees no fees; Riya downloads her own card; her parent downloads it from the child page. 340 px and Android: the page fits."""
import asyncio, sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402

IID, SID, SID2 = B['iid'], B['sid'], B['sid2']
HOME = f'{BASE}/institute/{IID}'


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def download(page, tid, kind):
    async with page.expect_download(timeout=40000) as dl:
        await page.get_by_test_id(tid).click()
    d = await dl.value
    raw = Path(await d.path()).read_bytes()
    head = b'%PDF' if kind == 'pdf' else b'PK'
    return raw[:len(head)] == head and d.suggested_filename.endswith('.' + kind), d.suggested_filename, len(raw)


async def owner(page):
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.get_by_test_id('rp-batch').wait_for(timeout=25000)
    await page.get_by_test_id('rp-batch').click(); await page.get_by_test_id('rp-batch-' + B['batch']).click()
    try:
        await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=25000)
    except Exception:
        await shot(page, 'ph2rp_00_fail'); print('PAGE', page.url, ' '.join((await page.locator('main').first.inner_text()).split())[:800]); raise
    say('owner: Reports opens on Morning, last 30 days: Aman and Riya', await page.locator('[data-testid^="rp-row-"]').count() == 2
        and await page.get_by_test_id('rp-period-d30').get_attribute('aria-pressed') == 'true')
    say('Riya 80% attendance, offline 68.5%, a fees column', await words(page, 'rp-att-' + SID) == '80%' and await words(page, 'rp-off-' + SID) == '68.5%'
        and await page.get_by_test_id('rp-fee-' + SID).count() == 1)
    say("Aman's 50% attendance is marked low", 'rp-low' in (await page.get_by_test_id('rp-att-' + SID2).get_attribute('class') or ''))
    say('the batch average row', 'Batch average' in await words(page, 'rp-average'))
    await shot(page, 'ph2rp_01_owner')
    await page.get_by_test_id('rp-period-own').click(); await page.get_by_test_id('rp-period-from').wait_for(timeout=5000)
    await page.get_by_test_id('rp-period-from').fill((date.today() - timedelta(days=60)).isoformat())
    await page.get_by_test_id('rp-period-apply').click(); await page.wait_for_timeout(500); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    say('a longer period takes in the older absence: Riya 67%', await words(page, 'rp-att-' + SID) == '67%', await words(page, 'rp-att-' + SID))
    await page.get_by_test_id('rp-period-d30').click(); await page.wait_for_timeout(500); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    ok, name, n = await download(page, 'rp-excel', 'xlsx')
    say('Excel downloads (.xlsx)', ok and 'Morning' in name, (name, n))
    ok, name, n = await download(page, 'rp-cards', 'pdf')
    say('All report cards download as one PDF', ok and n > 5000, (name, n))
    ok, name, n = await download(page, 'rp-card-' + SID, 'pdf')
    say("Riya's report card downloads from her row", ok and 'TEST Riya Sharma' in name, (name, n))
    K.no_errors(page, 'owner reports')


async def teacher(page):
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=25000)
    say('teacher: the Morning report without fees', await page.locator('[data-testid^="rp-fee-"]').count() == 0 and 'Fees left' not in await words(page, 'rp-table'))
    await page.get_by_test_id('rp-batch').click(); await page.wait_for_timeout(300)
    say('...and only the batch he teaches to choose', await page.locator('[data-testid^="rp-batch-"]').count() == 1)
    await page.keyboard.press('Escape')
    await shot(page, 'ph2rp_02_teacher')
    K.no_errors(page, 'teacher reports')


async def student(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('institute-tab-reports').wait_for(timeout=25000)
    await page.get_by_test_id('institute-tab-reports').click(); await page.get_by_test_id('rp-mine').wait_for(timeout=20000)
    say('student: Reports shows My report card, this year chosen', await page.get_by_test_id('rp-mine-period-year').get_attribute('aria-pressed') == 'true')
    await shot(page, 'ph2rp_03_student')
    ok, name, n = await download(page, 'rp-mine-card', 'pdf')
    say('she downloads her own report card', ok, (name, n))
    K.no_errors(page, 'student report')


async def parent(page):
    await page.goto(f'{BASE}/institute/parents/{IID}/{SID}', wait_until='domcontentloaded'); await page.get_by_test_id('pc-report').wait_for(timeout=25000)
    ok, name, n = await download(page, 'pc-report-card', 'pdf')
    say("parent: Riya's report card downloads from the child page", ok and 'TEST Riya Sharma' in name, (name, n))
    await shot(page, 'ph2rp_04_parent')
    K.no_errors(page, 'parent report')


async def phone(pw, dev):
    for who, url, ready, name in ((0, HOME + '/reports', 'rp-filters', 'owner'), (2, HOME + '/reports', 'rp-mine', 'student')):
        br, ctx, page = await open_dev(pw, dev)
        try:
            await K.sign_in(page, B['phones'][who])
            await page.goto(url, wait_until='domcontentloaded'); await page.get_by_test_id(ready).wait_for(timeout=25000); await page.wait_for_timeout(600)
            if who == 0:
                await page.get_by_test_id('rp-batch').click(); await page.get_by_test_id('rp-batch-' + B['batch']).click()
                await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
            await no_sideways(page, f'{dev} {name}'); await shot(page, f'ph2rp_{dev}_{name}')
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
        await walk(pw, B['phones'][0], owner)
        await walk(pw, B['phones'][1], teacher)
        await walk(pw, B['phones'][2], student)
        await walk(pw, B['phones'][4], parent)
        for dev in ('chromium_340', 'android_phone'):
            await phone(pw, dev)
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
