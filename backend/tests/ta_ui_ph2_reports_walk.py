"""TEST-ONLY walk (testing agent, iteration 349): Reports tab edge cases through the disposable-DB bridge.
Run: cd /app/backend && BRIDGE_PHONES=5 BRIDGE_EXTRA=reports_bridge_seed bash tests/runners/institute_ui.sh ta_ui_ph2_reports_walk
Fees column '–' / balance / 'Paid', empty batch, own period errors, all period chips, student chips, parent pc-report, 340 px."""
import asyncio, sys, uuid
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import signin_walk_kit as K  # noqa: E402
from signin_walk_kit import B, BASE, say  # noqa: E402
from ui_institute_p1 import no_sideways, open_dev, shot  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

IID, SID, SID2 = B['iid'], B['sid'], B['sid2']
HOME = f'{BASE}/institute/{IID}'
API = f'{BASE}/api/institutes/{IID}'


def day(n):
    return ((datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date() + timedelta(days=n)).isoformat()


async def call(page, method, url, data=None):
    return await page.evaluate("""async ([m,u,d]) => { const r = await fetch(u, {method:m, credentials:'include', headers:{'Content-Type':'application/json'},
        body: d ? JSON.stringify(d) : undefined}); let j=null; try { j = await r.json(); } catch(e) {} return {s:r.status, j: j && j.data !== undefined && j.meta ? j.data : j}; }""",
                               [method, url, data])


async def words(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def pick(page, bid):
    await page.get_by_test_id('rp-batch').click(); await page.wait_for_timeout(300)
    await page.get_by_test_id('rp-batch-' + bid).click(force=True); await page.wait_for_timeout(800)


async def owner(page):
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.get_by_test_id('rp-batch').wait_for(timeout=25000)
    await pick(page, B['batch']); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    say('no fee plans: fees column shows – for both', await words(page, 'rp-fee-' + SID) == '–' and await words(page, 'rp-fee-' + SID2) == '–',
        (await words(page, 'rp-fee-' + SID), await words(page, 'rp-fee-' + SID2)))
    # a plan for Riya, part paid
    r = await call(page, 'POST', API + '/fees/plans', {'name': 'TEST plan', 'scope': 'batch', 'scope_id': B['batch'],
                                                       'instalments': [{'label': 'Admission', 'due_on': day(-5), 'amount': 10000}]})
    say('plan made through the API (200)', r['s'] == 200, r)
    r2 = await call(page, 'POST', f'{API}/fees/students/{SID}/accounts', {'plan_id': r['j']['item']['id']})
    f = await call(page, 'GET', f'{API}/fees/students/{SID}')
    acc = (f['j'] or {}).get('accounts', [{}])[0]
    p = await call(page, 'POST', f"{API}/fees/accounts/{acc.get('id')}/payments", {'amount': 4000, 'way': 'cash', 'reference': '', 'paid_on': day(0), 'note': '',
                                                                                    'request_id': uuid.uuid4().hex, 'revision': acc.get('revision', 1)})
    say('account added and part payment saved', r2['s'] == 200 and p['s'] == 200, (r2['s'], p['s'], str(p['j'])[:200]))
    await page.get_by_test_id('rp-period-month').click(); await page.wait_for_timeout(500); await page.get_by_test_id('rp-period-d30').click()
    await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000); await page.wait_for_timeout(500)
    bal = await words(page, 'rp-fee-' + SID)
    say('part paid: fees column shows the balance (6,000)', '6,000' in bal, bal)
    acc = (await call(page, 'GET', f'{API}/fees/students/{SID}'))['j']['accounts'][0]
    p = await call(page, 'POST', f"{API}/fees/accounts/{acc['id']}/payments", {'amount': 6000, 'way': 'cash', 'reference': '', 'paid_on': day(0), 'note': '',
                                                                               'request_id': uuid.uuid4().hex, 'revision': acc.get('revision', 1)})
    await page.get_by_test_id('rp-period-m3').click(); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000); await page.wait_for_timeout(500)
    say('fully paid: fees column says Paid', await words(page, 'rp-fee-' + SID) == 'Paid', (p['s'], await words(page, 'rp-fee-' + SID)))
    for k in ('month', 'm3', 'year', 'd30'):
        await page.get_by_test_id('rp-period-' + k).click(); await page.wait_for_timeout(300)
        await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
        say(f'period chip {k} loads the table and is pressed', await page.get_by_test_id('rp-period-' + k).get_attribute('aria-pressed') == 'true')
    work = await words(page, 'rp-work-' + SID); hw = await words(page, 'rp-hw-' + SID)
    say('work/homework cells show – when nothing given', work == '–' and hw == '–', (work, hw))
    # own dates, from after to
    await page.get_by_test_id('rp-period-own').click(); await page.get_by_test_id('rp-period-from').wait_for(timeout=5000)
    await page.get_by_test_id('rp-period-from').fill(day(-1)); await page.get_by_test_id('rp-period-to').fill(day(-3))
    await page.get_by_test_id('rp-period-apply').click(); await page.wait_for_timeout(2500)
    body = ' '.join((await page.locator('main').first.inner_text()).split())
    say('own dates from after to: a clear message shows', 'start date is after the end date' in body, body[-300:])
    await shot(page, 'ta349_rp_own_err')
    await page.get_by_test_id('rp-period-from').fill(day(-60)); await page.get_by_test_id('rp-period-to').fill(day(0))
    await page.get_by_test_id('rp-period-apply').click(); await page.get_by_test_id('rp-row-' + SID).wait_for(timeout=20000)
    say('own dates fixed: table returns', await page.get_by_test_id('rp-table').count() == 1)
    # empty batch
    setup = await call(page, 'GET', API + '/setup')
    eb = next(b['id'] for b in setup['j']['batches'] if b['name'] == 'Evening')
    await pick(page, eb); await page.get_by_test_id('rp-empty').wait_for(timeout=20000)
    say('Evening (no students): rp-empty shows, All report cards disabled, Excel enabled', await page.get_by_test_id('rp-cards').is_disabled()
        and not await page.get_by_test_id('rp-excel').is_disabled())
    await shot(page, 'ta349_rp_empty')
    K.no_errors(page, 'owner edge')


async def student(page):
    await page.goto(HOME + '/reports', wait_until='domcontentloaded'); await page.get_by_test_id('rp-mine').wait_for(timeout=25000)
    for k in ('d30', 'month', 'm3', 'year', 'own'):
        say(f'student chip {k} present', await page.get_by_test_id('rp-mine-period-' + k).count() == 1)
    await page.get_by_test_id('rp-mine-period-d30').click()
    async with page.expect_download(timeout=40000) as dl:
        await page.get_by_test_id('rp-mine-card').click()
    d = await dl.value
    raw = Path(await d.path()).read_bytes()
    say('student downloads her card for last 30 days', raw[:4] == b'%PDF', d.suggested_filename)
    say('student: no batch table or Excel', await page.get_by_test_id('rp-table').count() == 0 and await page.get_by_test_id('rp-excel').count() == 0)
    r = await call(page, 'GET', f'{API}/reports/students/{SID2}/card?start={day(-29)}&end={day(0)}')
    say("student cannot fetch another student's card (404)", r['s'] == 404, r['s'])
    r = await call(page, 'GET', f"{API}/reports/batches/{B['batch']}?start={day(-29)}&end={day(0)}")
    say('student cannot read the batch report (403)', r['s'] == 403, r['s'])
    K.no_errors(page, 'student edge')


async def parent(page):
    await page.goto(f'{BASE}/institute/parents/{IID}/{SID}', wait_until='domcontentloaded'); await page.get_by_test_id('pc-report').wait_for(timeout=25000)
    say('parent: Report card section + button', await page.get_by_test_id('pc-report-card').count() == 1)
    r = await call(page, 'GET', f'{API}/reports/students/{SID2}/card?start={day(-29)}&end={day(0)}')
    say("parent cannot fetch another child's card (404)", r['s'] == 404, r['s'])
    await shot(page, 'ta349_pc_report')
    K.no_errors(page, 'parent edge')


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
    await page.get_by_test_id('rp-period-own').click(); await page.wait_for_timeout(400)
    await no_sideways(page, '340 owner own-dates'); await shot(page, 'ta349_rp_340')
    wrap = await page.evaluate("() => { const w = document.querySelector('.at-table-wrap'); return w ? [w.scrollWidth, w.clientWidth, getComputedStyle(w).overflowX] : null; }")
    say('340: table scrolls inside its wrapper', wrap and wrap[2] in ('auto', 'scroll'), wrap)
    K.no_errors(page, '340 owner')


async def main():
    async with async_playwright() as pw:
        await walk(pw, B['phones'][0], owner)
        await walk(pw, B['phones'][2], student)
        await walk(pw, B['phones'][4], parent)
        await walk(pw, B['phones'][0], small, 'chromium_340')
    K.total()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); say('walk completed without exception', False, repr(e)); K.total()
