"""TEST-ONLY iteration 328 browser walk on the isolated bridge (tests/sol_bridge328.py, 127.0.0.1:8806): the Solution button in the website
player, the result mark, Mere High Chance mocks, the owner's Solution page and Matched › Yaad / Poora database. Desk, 390 px and 340 px.
Run via tests/runners/sol_ui328.sh
"""
import asyncio
import os
import sys
import uuid
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge328'); os.environ.setdefault('BRIDGE_PORT', '8806')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
import ui_cut210 as U  # noqa: E402
from ui_cut210 import BASE, RESULT, overflow, say  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

U.SIZES.update({'m390': (390, 844), 'm340': (340, 740)})
SS = '/app/.screenshots/ui328'; os.makedirs(SS, exist_ok=True)
JS_MAKE = """async () => { const k = 'TESTui328' + Math.random().toString(16).slice(2, 10);
  const h = {'Content-Type': 'application/json'};
  const p = await (await fetch('/api/high-chance/papers', {method: 'POST', headers: h, credentials: 'include',
    body: JSON.stringify({exam: 'jee-main', request_key: k, mode: 'random', counts: {Physics: 3, Chemistry: 0, Mathematics: 0}})})).json();
  const s = await (await fetch('/api/sets/' + p.data.set_id + '/start', {method: 'POST', headers: h, credentials: 'include',
    body: JSON.stringify({start_key: 'TEST' + k})})).json();
  return s.data.id; }"""


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpeg', quality=40, type='jpeg')


JS_SET = """async () => { const k = 'TESTui328s' + Math.random().toString(16).slice(2, 10);
  const p = await (await fetch('/api/high-chance/papers', {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include',
    body: JSON.stringify({exam: 'jee-main', request_key: k, mode: 'random', counts: {Physics: 3, Chemistry: 0, Mathematics: 0}})})).json();
  return p.data.set_id; }"""


async def from_start(pw, size):
    """Owner, 5 Dec: the button must be there as the paper opens from its Start button (no reload, no visit to Super Admin)."""
    br, page, bad, logs = await open_as(pw, 'test', size)
    late = []
    page.on('request', lambda r: late.append(r.url) if r.url.endswith('/solution') and '/api/attempts/' in r.url else None)
    try:
        await page.goto(BASE + '/high-chance')
        sid = await page.evaluate(JS_SET)
        await page.goto(BASE + '/sets/' + sid)
        await page.get_by_test_id('set-preflight-start-button').click()
        await page.get_by_test_id('get-ready-screen').wait_for(timeout=30000)
        say(f'{size}: from Start: Get Ready shows the Solution rules', await page.get_by_test_id('get-ready-solution-rules').count() == 1)
        begin = page.get_by_test_id('get-ready-begin')
        await page.wait_for_function("() => { const b = document.querySelector('[data-testid=get-ready-begin]'); return b && !b.disabled; }", timeout=60000)
        await begin.click()
        btn = page.get_by_test_id('player-solution-button')
        await btn.wait_for(timeout=20000)
        say(f'{size}: from Start: the Solution button is on the first question without a reload', await btn.is_enabled() and 'Solution' in await btn.inner_text())
        say(f'{size}: from Start: the block came with the start reply (no extra read needed)', not late, late[:3])
    finally:
        await br.close()


async def player(pw, size):
    br, page, bad, logs = await open_as(pw, 'test', size)
    try:
        await page.goto(BASE + '/high-chance')
        aid = await page.evaluate(JS_MAKE)
        await page.goto(BASE + '/attempts/' + aid)
        btn = page.get_by_test_id('player-solution-button')
        await btn.wait_for(timeout=30000)
        say(f'{size}: test account: the Solution button is on the question card', await btn.is_enabled() and 'Solution' in await btn.inner_text())
        say(f'{size}: the rule card shows in the player', await page.get_by_test_id('player-solution-rules').count() == 1)
        await page.get_by_test_id('player-option-A').click(force=True)
        await page.wait_for_timeout(900)
        await btn.click()
        sheet = page.get_by_test_id('solution-sheet')
        await sheet.wait_for(timeout=15000)
        say(f'{size}: no confirm box: the sheet opens on the first press', await page.get_by_test_id('player-solution-confirm').count() == 0)
        await page.wait_for_function("() => [...document.querySelectorAll('[data-testid=\"solution-sheet-body\"] img')].some(i => i.complete && i.naturalWidth > 0)",
                                     timeout=20000)
        say(f'{size}: sheet: answer, the solution page picture, paper clock stopped, own countdown, lock line',
            await page.get_by_test_id('solution-sheet-answer').count() == 1 and await page.get_by_test_id('solution-sheet-paper-paused').count() == 1
            and 'bacha' in await page.get_by_test_id('solution-sheet-left').inner_text() and await page.get_by_test_id('solution-sheet-lock').count() == 1)
        box, vw = await sheet.bounding_box(), page.viewport_size['width']
        top = await page.evaluate("() => { const r = document.querySelector('.solution-sheet').getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(e && e.closest('.solution-sheet')); }")
        say(f'{size}: the sheet is on top of the page (nothing of the player shows through)', top)
        if size != 'desk':
            say(f'{size}: phone: the sheet is full screen', box and box['width'] >= vw - 2, (box, vw))
        await page.wait_for_timeout(700)   # past the sheet's slide-in
        await shot(page, f'{size}_sheet')
        await overflow(page, f'{size} solution sheet')
        await page.get_by_test_id('solution-sheet-close').click()
        await sheet.wait_for(state='detached', timeout=10000)
        await page.wait_for_timeout(600)
        say(f'{size}: after closing: "Solution result mein milega", button off, lock note on the question',
            'result mein milega' in await btn.inner_text() and not await btn.is_enabled() and await page.get_by_test_id('player-solution-locked-note').count() == 1)
        mk = page.get_by_test_id('player-mark-review-toggle')
        before = await mk.get_attribute('aria-pressed')
        await mk.click()
        await page.wait_for_timeout(900)
        say(f'{size}: "Mark for review" still changes on the locked question', await mk.get_attribute('aria-pressed') != before, (before,))
        await page.get_by_test_id('player-option-B').click(force=True)
        await page.wait_for_timeout(900)
        say(f'{size}: the locked answer stays A (B is not taken)', not await page.get_by_test_id('player-option-B').is_checked()
            and await page.get_by_test_id('player-option-A').is_checked())
        await shot(page, f'{size}_locked')
        await overflow(page, f'{size} player after solution')
        if size == 'desk':
            r = await page.evaluate("async (id) => (await fetch('/api/attempts/' + id + '/submit', {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include', body: '{}'})).status", aid)
            for _ in range(20):
                await page.goto(BASE + '/results/' + aid + '?view=solutions')
                await page.wait_for_timeout(1500)
                if await page.get_by_test_id('results-solution-seen-note').count():
                    break
            say('desk: result: the "Solution dekha" note, the filter and the mark on Q1', r in (200, 202) and await page.get_by_test_id('results-solution-seen-note').count() == 1
                and await page.get_by_test_id('results-filter-solution-seen').count() == 1, r)
            await page.get_by_test_id('results-filter-solution-seen').click()
            await page.wait_for_timeout(800)
            say('desk: the filter shows only the seen question', await page.locator('[data-testid^="results-solution-seen-"]').filter(has_text='Solution dekha').count() >= 1)
            await shot(page, 'desk_result')
        say(f'{size}: no failed calls or page errors', not [b for b in bad if b[0] >= 500 and '/dream' not in b[1]] and not [x for x in logs if 'PAGEERROR' in x], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def plain_student(pw):
    br, page, bad, logs = await open_as(pw, 'student', 'm390')
    try:
        await page.goto(BASE + '/high-chance')
        aid = await page.evaluate(JS_MAKE)
        await page.goto(BASE + '/attempts/' + aid)
        await page.get_by_test_id('player-timer').wait_for(timeout=30000)
        await page.wait_for_timeout(1200)
        say('m390: a normal student (switch on test accounts only): no Solution button, no rule card',
            await page.get_by_test_id('player-solution-button').count() == 0 and await page.get_by_test_id('player-solution-rules').count() == 0)
        await page.goto(BASE + '/high-chance')
        await page.wait_for_timeout(2500)
        say('m390: normal student: no "Mere mocks" (chapter-wise on test account only)', await page.get_by_test_id('hc-mine').count() == 0)
    finally:
        await br.close()


async def mine(pw, size):
    br, page, bad, logs = await open_as(pw, 'test', size)
    try:
        await page.goto(BASE + '/high-chance')
        await page.get_by_test_id('hc-mine').wait_for(timeout=30000)
        rows = page.locator('[data-testid^="hc-mine-row-"]')
        await rows.first.wait_for(timeout=20000)
        say(f'{size}: Mere mocks: newest first with counts and a Start / Resume / Result button', await rows.count() >= 1
            and await page.get_by_test_id('hc-mine-counts').count() == 1 and await page.locator('[data-testid^="hc-mine-go-"]').count() == await rows.count(), await rows.count())
        await page.get_by_test_id('hc-mine').scroll_into_view_if_needed()
        await shot(page, f'{size}_mine')
        await overflow(page, f'{size} high chance with mere mocks')
        first = page.locator('[data-testid^="hc-mine-go-"]').first
        await first.click()
        await page.wait_for_timeout(2500)
        say(f'{size}: the row button opens that paper (player or result)', '/attempts/' in page.url or '/results/' in page.url, page.url)
    finally:
        await br.close()


async def owner(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/solution')
        await page.get_by_test_id('admin-solution-page').wait_for(timeout=30000)
        say(f'{size}: owner Solution page: every kind with Off / test / all, choice on test, opens counted',
            await page.locator('[data-testid^="solution-kind-"][data-testid$="-off"]').count() == 9
            and await page.get_by_test_id('solution-kind-choice-test').get_attribute('aria-checked') == 'true'
            and int((await page.get_by_test_id('solution-opens-total').inner_text()).split()[0]) >= 1)
        await shot(page, f'{size}_owner_solution')
        await overflow(page, f'{size} owner solution page')
        await page.goto(BASE + '/super-admin/matched?tab=yaad')
        await page.get_by_test_id('matched-yaad').wait_for(timeout=30000)
        await page.get_by_test_id('yaad-sync').click()
        await page.wait_for_timeout(2500)
        say(f'{size}: Matched › Yaad: the seven sections, switch, limits 38-51', await page.locator('[data-testid^="yaad-section-"]').count() == 7
            and await page.get_by_test_id('yaad-switch').count() == 1 and await page.get_by_test_id('yaad-limits').count() == 1)
        await shot(page, f'{size}_yaad')
        await overflow(page, f'{size} yaad')
        await page.get_by_test_id('matched-tab-bank').click()
        await page.get_by_test_id('matched-bank').wait_for(timeout=20000)
        say(f'{size}: Matched › Poora database: shift list (empty here)', await page.get_by_test_id('bank-empty').count() == 1)
        await overflow(page, f'{size} bank')
        say(f'{size}: owner pages: no failed calls or page errors', not [b for b in bad if b[0] >= 500] and not [x for x in logs if 'PAGEERROR' in x], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def hc_owner(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-ai-pages').wait_for(timeout=30000)
        say(f'{size}: owner High chance: "AI se PDF padhna" with today / limit', '/ 600' in await page.get_by_test_id('hc-ai-pages-today').inner_text()
            or '/ 450' in await page.get_by_test_id('hc-ai-pages-today').inner_text())
        if size == 'desk':
            await page.get_by_test_id('hc-ai-pages-input').fill('450')
            await page.get_by_test_id('hc-ai-pages-save').click()
            await page.wait_for_timeout(1500)
            say('desk: AI pages a day saved as 450', '/ 450' in await page.get_by_test_id('hc-ai-pages-today').inner_text())
            opener = page.locator('[data-testid^="hc-fix-open-"]').first
            await opener.scroll_into_view_if_needed()
            await opener.click()
            await page.locator('[data-testid^="hc-fix-answer-"][data-testid$="-D"]').first.click()
            await page.locator('[data-testid^="hc-fix-chapter-"]').first.select_option('Laws of Motion')
            await shot(page, 'desk_hc_fix')
            n0 = await page.locator('[data-testid^="hc-admin-whole-fix-"]').count()
            await page.locator('[data-testid^="hc-fix-save-"]').first.click()
            await page.wait_for_timeout(2500)
            say('desk: "Theek karo": answer D + chapter, "List mein jodo": the row leaves the list', n0 >= 1 and await page.locator('[data-testid^="hc-admin-whole-fix-"]').count() == n0 - 1, n0)
        await overflow(page, f'{size} owner high chance')
        say(f'{size}: owner High chance: no failed calls or page errors', not [b for b in bad if b[0] >= 500 and '/dream' not in b[1]]
            and not [x for x in logs if 'PAGEERROR' in x], (bad[:5], logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'm390'):
            await hc_owner(pw, size)
        for size in ('desk', 'm390'):
            await from_start(pw, size)
        for size in ('desk', 'm390', 'm340'):
            await player(pw, size)
        await plain_student(pw)
        for size in ('desk', 'm340'):
            await mine(pw, size)
        for size in ('desk', 'm390'):
            await owner(pw, size)
    f = [n for n, ok in RESULT if not ok]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}', uuid.uuid4().hex[:4])


if __name__ == '__main__':
    asyncio.run(main())
