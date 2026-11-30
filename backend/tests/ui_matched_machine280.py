"""TEST-ONLY iteration 280 UI walk (charan 10, Matched machine): Super Admin › Matched on the preview frontend with /api routed to
tests/matched_machine_bridge280.py. 50 Mocks (number, bar, shifts, two-chapter note, Excel report), Jaanch (order, filters, Pass, Hatao,
Wapas kholo, X% se upar sab pass, Dekho, Khud jodo), Rehearsal and the two new switches; desk + 390 px.
Run via tests/runners/machine_ui.sh
"""
import asyncio
import os
import sys

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge280'); os.environ.setdefault('BRIDGE_PORT', '8800')
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import httpx
from playwright.async_api import async_playwright
from ui_cut210 import API, B, BASE, OVERFLOW, RESULT, open_as, say

SS = '/app/.screenshots/ui280'; os.makedirs(SS, exist_ok=True)
IDS = "els => els.map(e => e.dataset.testid)"


async def j(path, **params):
    async with httpx.AsyncClient(base_url=API, cookies=B['owner'], headers={'origin': BASE}, timeout=30) as c:
        r = await c.get('/api/admin/matched' + path, params=params)
        d = r.json()
        return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def text(page, tid):
    loc = page.get_by_test_id(tid)
    return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''


async def becomes(page, tid, *want, secs=30):
    for _ in range(secs * 2):
        got = await text(page, tid)
        if got and all(w in got for w in want):
            return True
        await asyncio.sleep(.5)
    return False


async def gone(page, tid, secs=20):
    for _ in range(secs * 2):
        if not await page.get_by_test_id(tid).count():
            return True
        await asyncio.sleep(.5)
    return False


async def rows(page):
    return await page.locator('[data-testid^="review-row-"]').evaluate_all(IDS)


def rid(r):
    return r['card'] + '-' + r['real']


def quiet(bad, logs, allowed=('/review/hand',)):
    logs = [x for x in logs if not ('422' in x and 'Failed to load resource' in x)] if any(a in b[1] for b in bad for a in allowed) else logs
    return not logs and not [b for b in bad if not any(a in b[1] for a in allowed)]


async def start(pw, size, path):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    await page.goto(BASE + path)
    await page.get_by_test_id('matched-page').wait_for(timeout=40000)
    return br, page, bad, logs


async def mocks(page):
    c = await j('/count')
    m1, p1 = c['mocks'][0], await j('/mocks/1/pairs')
    await page.get_by_test_id('matched-mocks').wait_for(timeout=30000)
    say('desk mocks: tile 1 shows "pairs / questions (share%)", its average and its bar', await text(page, 'matched-mock-count-1') == f"{m1['matched']}/{m1['questions']} ({m1['share']}%)"
        and f"ausat {m1['avg']}%" in await text(page, 'matched-mock-avg-1') and (f"bar {m1['bar']}% tak aaya" if m1['lowered'] else f"bar {m1['bar']}%") in await text(page, 'matched-mock-bar-1'),
        (await text(page, 'matched-mock-count-1'), await text(page, 'matched-mock-bar-1'), m1))
    say('desk mocks: 50 tiles; the rule line names the bar and its steps', await page.locator('[data-testid^="matched-mock-count-"]').count() == 50
        and f"Bar {c['settings']['bar']}%" in await text(page, 'matched-count-rule') and ', '.join(f'{b}%' for b in c['bars'][1:]) in await text(page, 'matched-count-rule'), await text(page, 'matched-count-rule'))
    say('desk mocks: the two-chapter note', f"{c['two_chapters']} AITS sawaal par dono Excel alag chapter" in await text(page, 'matched-two-chapters'), await text(page, 'matched-two-chapters'))
    sh = [(await text(page, 'matched-shift-found-' + s['set_id']), f"{s['questions']} mein se {s['found']} sawaal AITS mein mile") for s in c['shifts']]
    say('desk mocks: every shift "75 mein se 52 sawaal AITS mein mile"', len(sh) == 2 and all(a == b for a, b in sh), sh)
    await page.get_by_test_id('matched-mock-1').click()
    await page.get_by_test_id('matched-pairs-list').wait_for(timeout=20000)
    shown = await page.locator('[data-testid^="matched-pair-row-"]').evaluate_all(IDS)
    say('desk mocks: mock 1 opened lists its named pairs, highest first', shown == ['matched-pair-row-' + p['card'] for p in p1['pairs']]
        and p1['pairs'][0]['name'] in await text(page, 'matched-pair-row-' + p1['pairs'][0]['card']), (shown, [p['name'] for p in p1['pairs']]))
    async with page.expect_download(timeout=20000) as dl:
        await page.get_by_test_id('matched-report-export').click()
    say('desk mocks: "Excel report" downloads Matched_report.xlsx', (await dl.value).suggested_filename == 'Matched_report.xlsx')
    await page.screenshot(path=f'{SS}/desk_mocks.jpeg', quality=30)


async def review(page):
    await page.get_by_test_id('matched-tab-review').click()
    v = await j('/review')
    say('desk jaanch: the total and the order of the table', await becomes(page, 'review-total', f"{v['total']} jodiyan") and await rows(page) == ['review-row-' + rid(r) for r in v['items']],
        (await text(page, 'review-total'), v['total']))
    await page.get_by_test_id('review-filter-mock').select_option('2')
    v2 = await j('/review', mock=2)
    say('desk jaanch: filter mock 2', await becomes(page, 'review-total', f"{v2['total']} jodiyan") and await rows(page) == ['review-row-' + rid(r) for r in v2['items']], await text(page, 'review-total'))
    await page.get_by_test_id('review-filter-mock').select_option('')
    await page.get_by_test_id('review-filter-lo').fill('40')
    v3 = await j('/review', lo=40)
    say('desk jaanch: filter 40% or more', await becomes(page, 'review-total', f"{v3['total']} jodiyan") and all(r['pct'] >= 40 for r in v3['items']), await text(page, 'review-total'))
    await page.get_by_test_id('review-filter-lo').fill('')
    await becomes(page, 'review-total', f"{v['total']} jodiyan")
    opened = [r for r in v['items'] if r['status'] == 'SUGGESTED']
    a, b = opened[0], opened[-1]
    await page.get_by_test_id('review-pass-' + rid(a)).click()
    say('desk jaanch: "Pass" marks the row', await becomes(page, 'review-status-' + rid(a), 'Pass') and not await page.get_by_test_id('review-pass-' + rid(a)).count())
    await page.get_by_test_id('review-remove-' + rid(b)).click()
    say('desk jaanch: "Hatao" takes the pair out of the count', await gone(page, 'review-row-' + rid(b)), b['name'])
    await page.get_by_test_id('review-filter-status').select_option('removed')
    await page.get_by_test_id('review-reopen-' + rid(b)).wait_for(timeout=20000)
    say('desk jaanch: the removed list shows it, "Hatayi"', 'Hatayi' in await text(page, 'review-status-' + rid(b)))
    await page.get_by_test_id('review-reopen-' + rid(b)).click()
    say('desk jaanch: "Wapas kholo" brings it back', await gone(page, 'review-row-' + rid(b)))
    await page.get_by_test_id('review-filter-status').select_option('')
    say('desk jaanch: back in the table, open', await becomes(page, 'review-status-' + rid(b), 'Khuli'))
    await page.get_by_test_id('review-bulk-pct').fill('40')
    await page.get_by_test_id('review-bulk-start').click()
    await page.get_by_test_id('review-bulk-confirm').click()
    await page.wait_for_timeout(1500)
    left = [r for r in (await j('/review', lo=40))['items'] if r['status'] == 'SUGGESTED']
    say('desk jaanch: "40% se upar sab pass" asks once, then passes every open pair at 40% or more', not left and await page.get_by_test_id('review-bulk-start').count() == 1, left)
    v = await j('/review')
    two = next(r for r in v['items'] if r['agree'])
    await page.get_by_test_id('review-see-' + rid(two)).click()
    await page.get_by_test_id('pair-view-fields').wait_for(timeout=20000)
    say('desk dekho: both questions, the 7 fields with points, the second AI', await page.get_by_test_id('pair-view-real').count() == 1 and await page.get_by_test_id('pair-view-aits').count() == 1
        and await page.get_by_test_id('pair-view-fields').locator('tbody tr').count() == 7 and 'dono sehmat' in await text(page, 'pair-view-second')
        and await page.get_by_test_id('pair-view-second-fields').locator('tbody tr').count() == 7, await text(page, 'pair-view'))
    await page.screenshot(path=f'{SS}/desk_pair.jpeg', quality=30)
    await page.keyboard.press('Escape')
    await gone(page, 'pair-view')


async def hand(page):
    await page.get_by_test_id('review-filter-unpaired').check()
    u = await j('/review', unpaired='true')
    say('desk khud jodo: real questions without a pair', await becomes(page, 'review-total', f"{u['total']} real sawaal bina jodi"), await text(page, 'review-total'))
    pick = {(x['paper'], x['number']): x['real'] for x in u['items']}
    chem, phys = pick[('TEST_N1', 4)], pick[('TEST_N1', 12)]
    await page.get_by_test_id('review-hand-input-' + chem).fill('aits-m01-q03')
    await page.get_by_test_id('review-hand-' + chem).click()
    try:
        await page.get_by_text('Subject alag hai').first.wait_for(timeout=10000)
        refused = True
    except Exception:  # noqa: BLE001
        refused = False
    say('desk khud jodo: another subject is refused, in words', refused and await page.get_by_test_id('review-unpaired-' + chem).count() == 1)
    await page.get_by_test_id('review-hand-input-' + phys).fill('AITS-M01-Q03')
    await page.get_by_test_id('review-hand-' + phys).click()
    ok = await gone(page, 'review-unpaired-' + phys)
    now = await j('/review', unpaired='true')
    say('desk khud jodo: the pair is made and the question leaves this list (the card\'s old tags pair, if any, is freed)', ok
        and await becomes(page, 'review-total', f"{now['total']} real sawaal bina jodi") and phys not in [x['real'] for x in now['items']], (phys, u['total'], now['total']))
    await page.get_by_test_id('review-filter-unpaired').uncheck()
    row = next((r for r in (await j('/review', mock=1))['items'] if r['card'] == 'M01-Q03'), None)
    say('desk khud jodo: in the table, passed, made by the owner', row and row['real'] == phys and row['status'] == 'CONFIRMED' and row['hand'], row)


async def rest(page):
    await page.get_by_test_id('matched-tab-rehearsal').click()
    h = await j('/rehearsal')
    await page.get_by_test_id('rehearsal-summary').wait_for(timeout=20000)
    say('desk rehearsal: hand grades beside the engine', h['state'] == 'ready' and f"{h['rows']} haath ke grade, {h['read']} sawaal" in await text(page, 'rehearsal-summary')
        and await page.get_by_test_id('rehearsal-grade-B').count() == 1 and await page.get_by_test_id('rehearsal-q-9').count() == 1, (h.get('state'), await text(page, 'rehearsal-summary')))
    await page.get_by_test_id('matched-tab-settings').click()
    await page.get_by_test_id('matched-set-bar').wait_for(timeout=20000)
    say('desk settings: bar 60; extra check and second checker Off', await page.get_by_test_id('matched-set-bar').input_value() == '60'
        and await page.get_by_test_id('matched-set-extra-on').get_attribute('aria-checked') == 'false' and await page.get_by_test_id('matched-set-second-on').get_attribute('aria-checked') == 'false')


async def desk(pw):
    br, page, bad, logs = await start(pw, 'desk', '/super-admin/matched?tab=mocks')
    try:
        for step in (mocks, review, hand, rest):
            await step(page)
        say('desk: no console errors / failed API calls (the refused "Khud jodo" aside)', quiet(bad, logs), (logs[:3], bad[:5]))
    finally:
        print('desk bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


async def mob(pw):
    br, page, bad, logs = await start(pw, 'mob', '/super-admin/matched?tab=mocks')
    try:
        await page.get_by_test_id('matched-mock-1').click()
        await page.get_by_test_id('matched-pairs-list').wait_for(timeout=30000)
        say('mob mocks: no horizontal overflow (a mock open)', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_mocks.jpeg', quality=30)
        await page.get_by_test_id('matched-tab-review').click()
        await page.get_by_test_id('review-list').wait_for(timeout=30000)
        say('mob jaanch: no horizontal overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_review.jpeg', quality=30)
        await page.locator('[data-testid^="review-see-"]').first.click()
        await page.get_by_test_id('pair-view-real').wait_for(timeout=20000)
        say('mob dekho: the pair fits the screen', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_pair.jpeg', quality=30)
        await page.keyboard.press('Escape')
        await page.get_by_test_id('matched-tab-rehearsal').click()
        await page.get_by_test_id('rehearsal-summary').wait_for(timeout=20000)
        say('mob rehearsal: no horizontal overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        say('mob: no console errors / failed API calls', quiet(bad, logs), (logs[:3], bad[:5]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name, fn in (('desk', desk), ('mob', mob)):
            if name in (sys.argv[1:] or ['desk', 'mob']):
                try:
                    await fn(pw)
                except Exception as e:  # noqa: BLE001
                    say(f'{name}: walk finished without exception', False, repr(e)[:400])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
