"""TEST-ONLY iteration 281 (testing agent T1) UI walk on tests/matched_machine_bridge280.py: Jaanch edges the base walk does not press
(the unpaired toggle back and forth fast, % range up-to, status filters, subject, bulk cancel, Dekho on a tags-only pair), Settings and
Jaanch at 390 px. Run via tests/runners/machine_ui_t1.sh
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

SS = '/app/.screenshots/ui281'; os.makedirs(SS, exist_ok=True)
IDS = "els => els.map(e => e.dataset.testid)"


async def j(path, **params):
    async with httpx.AsyncClient(base_url=API, cookies=B['owner'], headers={'origin': BASE}, timeout=30) as c:
        d = (await c.get('/api/admin/matched' + path, params=params)).json()
        return d['data'] if isinstance(d, dict) and 'data' in d and 'meta' in d else d


async def text(page, tid):
    loc = page.get_by_test_id(tid)
    return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''


async def becomes(page, tid, *want, secs=20):
    for _ in range(secs * 2):
        got = await text(page, tid)
        if got and all(w in got for w in want):
            return True
        await asyncio.sleep(.5)
    return False


async def rows(page):
    return await page.locator('[data-testid^="review-row-"]').evaluate_all(IDS)


async def start(pw, size, path):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    await page.goto(BASE + path)
    await page.get_by_test_id('matched-page').wait_for(timeout=40000)
    return br, page, bad, logs


async def desk(pw):
    br, page, bad, logs = await start(pw, 'desk', '/super-admin/matched?tab=review')
    try:
        v = await j('/review')
        await becomes(page, 'review-total', f"{v['total']} jodiyan")
        box = page.get_by_test_id('review-filter-unpaired')
        for _ in range(4):   # fast, no waiting for the answer
            await box.click()
            await page.wait_for_timeout(120)
        await box.click()
        await page.wait_for_timeout(400)
        await box.click()
        ok = await becomes(page, 'review-total', f"{v['total']} jodiyan") and await page.get_by_test_id('matched-review').count() == 1
        say('desk jaanch: "Bina jodi wale" toggled 6 times fast, back to the table without a crash', ok and await rows(page) == ['review-row-' + r['card'] + '-' + r['real'] for r in v['items']],
            await text(page, 'review-total'))
        await page.get_by_test_id('review-filter-hi').fill('39')
        v2 = await j('/review', hi=39)
        say('desk jaanch: filter up to 39%', await becomes(page, 'review-total', f"{v2['total']} jodiyan") and all(r['pct'] <= 39 for r in v2['items']) and len(await rows(page)) == len(v2['items']),
            (await text(page, 'review-total'), v2['total']))
        await page.get_by_test_id('review-filter-lo').fill('30')
        v3 = await j('/review', lo=30, hi=39)
        say('desk jaanch: range 30 to 39%', await becomes(page, 'review-total', f"{v3['total']} jodiyan"), (await text(page, 'review-total'), v3['total']))
        await page.get_by_test_id('review-filter-hi').fill('')
        await page.get_by_test_id('review-filter-lo').fill('')
        for st, want in (('open', 'Khuli'), ('passed', 'Pass')):
            await page.get_by_test_id('review-filter-status').select_option(st)
            vs = await j('/review', status=st)
            await becomes(page, 'review-total', f"{vs['total']} jodiyan")
            shown = [await text(page, 'review-status-' + t[len('review-row-'):]) for t in await rows(page)]
            say(f'desk jaanch: status "{st}" shows only {want} rows', len(shown) == vs['total'] and all(s == want or want in s for s in shown), (shown, vs['total']))
        await page.get_by_test_id('review-filter-status').select_option('')
        await page.get_by_test_id('review-filter-subject').select_option('Physics')
        vp = await j('/review', subject='Physics')
        say('desk jaanch: subject Physics', await becomes(page, 'review-total', f"{vp['total']} jodiyan") and all(r['subject'] == 'Physics' for r in vp['items']), await text(page, 'review-total'))
        await page.get_by_test_id('review-filter-subject').select_option('')
        await becomes(page, 'review-total', f"{v['total']} jodiyan")
        before = (await j('/review', status='open'))['total']
        await page.get_by_test_id('review-bulk-pct').fill('20')
        await page.get_by_test_id('review-bulk-start').click()
        await page.get_by_test_id('review-bulk-cancel').click()
        await page.wait_for_timeout(800)
        say('desk jaanch: bulk "Chhodo" passes nothing and the start button is back', (await j('/review', status='open'))['total'] == before
            and await page.get_by_test_id('review-bulk-start').count() == 1, before)
        await page.get_by_test_id('review-bulk-pct').fill('10')
        say('desk jaanch: bulk under 20% cannot start', await page.get_by_test_id('review-bulk-start').is_disabled())
        tags = next((r for r in (await j('/review'))['items'] if r['by'] == 'tags' and not r['seen']), None)
        if tags:
            await page.get_by_test_id('review-see-' + tags['card'] + '-' + tags['real']).click()
            await page.get_by_test_id('pair-view').wait_for(timeout=20000)
            await page.wait_for_timeout(1000)
            say('desk dekho: a tags-only pair opens (no 7 fields, no crash) and closes with Escape', await page.get_by_test_id('pair-view-fields').count() == 0
                and await page.get_by_test_id('pair-view-real').count() == 1, await text(page, 'pair-view'))
            await page.screenshot(path=f'{SS}/desk_tags_pair.jpeg', quality=30)
            await page.keyboard.press('Escape')
            await page.wait_for_timeout(500)
            say('desk dekho: closed', await page.get_by_test_id('pair-view').count() == 0)
        say('desk: no console errors / failed API calls (before the refused bar)', not logs and not bad, (logs[:4], bad[:5]))
        await page.get_by_test_id('matched-tab-settings').click()
        await page.get_by_test_id('matched-set-bar').wait_for(timeout=20000)
        await page.get_by_test_id('matched-set-bar').fill('15')
        await page.get_by_test_id('matched-settings-save').click()
        await page.wait_for_timeout(1500)
        st = await j('/summary')
        bar = (st.get('settings') or {}).get('bar') if isinstance(st, dict) else None
        say('desk settings: a bar of 15 is not saved (stays 60 or refused in words)', bar in (60, None) and (await j('/count'))['settings']['bar'] == 60, bar)
        await page.screenshot(path=f'{SS}/desk_settings.jpeg', quality=30)
    finally:
        print('desk bad', bad[:8], 'logs', logs[:4], flush=True)
        await br.close()


async def mob(pw):
    br, page, bad, logs = await start(pw, 'mob', '/super-admin/matched?tab=review')
    try:
        await page.get_by_test_id('review-list').wait_for(timeout=30000)
        await page.get_by_test_id('review-filter-unpaired').check()
        await page.locator('[data-testid^="review-unpaired-"]').first.wait_for(timeout=20000)
        say('mob jaanch: unpaired list, no horizontal overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_unpaired.jpeg', quality=30)
        await page.get_by_test_id('review-filter-unpaired').uncheck()
        await page.get_by_test_id('matched-tab-settings').click()
        await page.get_by_test_id('matched-set-bar').wait_for(timeout=20000)
        say('mob settings: no horizontal overflow; both switches Off', not await page.evaluate(OVERFLOW)
            and await page.get_by_test_id('matched-set-extra-on').get_attribute('aria-checked') == 'false', await page.evaluate(OVERFLOW))
        await page.screenshot(path=f'{SS}/mob_settings.jpeg', quality=30)
        await page.get_by_test_id('matched-tab-mocks').click()
        await page.get_by_test_id('matched-mocks').wait_for(timeout=20000)
        say('mob mocks: no horizontal overflow', not await page.evaluate(OVERFLOW), await page.evaluate(OVERFLOW))
        say('mob: no console errors / failed API calls', not logs and not bad, (logs[:3], bad[:5]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for name, fn in (('desk', desk), ('mob', mob)):
            try:
                await fn(pw)
            except Exception as e:  # noqa: BLE001
                say(f'{name}: walk finished without exception', False, repr(e)[:400])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')

asyncio.run(main())
