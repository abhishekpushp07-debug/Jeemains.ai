"""TEST-ONLY walk (testing agent, iteration 349): counsellor and front desk with Reports On, through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=7 BRIDGE_EXTRA=ta_rr_bridge_seed bash tests/runners/institute_ui.sh ta_ui_ph2_office_walk"""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from ta_ui_ph2_reports_walk import call, pick, words  # noqa: E402

IID, SID, SID2 = B['iid'], B['sid'], B['sid2']
HOME = f'{BASE}/institute/{IID}'
API = f'{BASE}/api/institutes/{IID}'


def day(n):
    return ((datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date() + timedelta(days=n)).isoformat()


async def tabs(page):
    await page.wait_for_timeout(800)
    return await page.locator('[data-testid^="institute-tab-"]').evaluate_all('els => els.map(e => e.getAttribute("data-testid").replace("institute-tab-",""))')


async def counsellor(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('institute-tab-reports').wait_for(timeout=25000)
    t = await tabs(page)
    say('counsellor tabs include reports + follow-ups, no fees/work/papers', 'reports' in t and 'followups' in t and not {'fees', 'work', 'papers', 'homework', 'offline'} & set(t), t)
    await page.get_by_test_id('institute-tab-reports').click(); await page.get_by_test_id('rp-batch').wait_for(timeout=20000)
    await pick(page, B['batch']); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    say('counsellor: Morning report, no fees column', await page.locator('[data-testid^="rp-fee-"]').count() == 0 and 'Fees left' not in await words(page, 'rp-table'))
    await page.get_by_test_id('rp-batch').click(); await page.wait_for_timeout(300)
    n = await page.locator('[data-testid^="rp-batch-"]').count(); await page.keyboard.press('Escape')
    say('counsellor sees every active batch (2)', n == 2, n)
    async with page.expect_download(timeout=40000) as dl:
        await page.get_by_test_id('rp-card-' + SID).click()
    d = await dl.value
    say('counsellor downloads a row card', Path(await d.path()).read_bytes()[:4] == b'%PDF', d.suggested_filename)
    r = await call(page, 'GET', f'{API}/fees/dues')
    say('counsellor fees API refused (403)', r['s'] == 403, r['s'])
    await shot(page, 'ta349_counsellor_reports')
    K.no_errors(page, 'counsellor reports')


async def front_desk(page):
    await page.goto(HOME, wait_until='domcontentloaded'); await page.get_by_test_id('institute-tab-people').wait_for(timeout=25000)
    t = await tabs(page)
    say('front desk tabs: Today, Timetable, Notices, People; no reports/follow-ups/fees/attendance', {'timetable', 'people', 'notices'} <= set(t)
        and not {'reports', 'followups', 'fees', 'attendance', 'work', 'papers'} & set(t), t)
    say('front desk Today has office doors', await page.locator('[data-testid^="td-office"]').count() >= 1, await page.locator('[data-testid^="td-office"]').count())
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.wait_for_timeout(2500)
    say('typing /reports does not show the reports page to front desk', await page.get_by_test_id('rp-page').count() == 0 and await page.get_by_test_id('rp-table').count() == 0, page.url)
    r = await call(page, 'GET', f"{API}/reports/batches/{B['batch']}?start={day(-29)}&end={day(0)}")
    r2 = await call(page, 'GET', f"{API}/reports/students/{SID}/card?start={day(-29)}&end={day(0)}")
    say('front desk: batch report 403, card 404', (r['s'], r2['s']) == (403, 404), (r['s'], r2['s']))
    await page.goto(HOME + '/people', wait_until='domcontentloaded'); await page.get_by_test_id('people-students').wait_for(timeout=25000)
    await page.get_by_test_id('member-' + SID).wait_for(timeout=20000)
    say('front desk People: Students + Waiting, Add student, no Add staff / staff pane / approval', await page.get_by_test_id('people-pane-pending').count() == 1
        and await page.get_by_test_id('people-pane-staff').count() == 0 and await page.get_by_test_id('people-add-staff').count() == 0
        and await page.get_by_test_id('people-add-student').count() == 1 and await page.get_by_test_id('people-approval').count() == 0)
    say("front desk student row: batches, rename; no remove, no fees", await page.get_by_test_id('member-batches-' + SID).count() == 1
        and await page.get_by_test_id('member-label-' + SID).count() == 1 and await page.get_by_test_id('member-remove-' + SID).count() == 0
        and await page.get_by_test_id('member-fees-' + SID).count() == 0)
    await no_sideways(page, 'front desk people laptop')
    await shot(page, 'ta349_frontdesk_people')
    K.no_errors(page, 'front desk')


async def walk(pw, phone_no, fn, dev='laptop'):
    br, ctx, page = await open_dev(pw, dev)
    try:
        await K.sign_in(page, phone_no)
        return await fn(page)
    finally:
        await br.close()


async def small(page):
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.get_by_test_id('rp-batch').wait_for(timeout=25000)
    await pick(page, B['batch']); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    await no_sideways(page, 'android counsellor reports'); await shot(page, 'ta349_counsellor_android')
    K.no_errors(page, 'android counsellor')


async def main():
    async with async_playwright() as pw:
        await walk(pw, B['phones'][5], counsellor)
        await walk(pw, B['phones'][6], front_desk)
        await walk(pw, B['phones'][5], small, 'android_phone')
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
