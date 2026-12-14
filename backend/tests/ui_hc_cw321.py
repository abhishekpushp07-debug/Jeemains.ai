"""TEST-ONLY iteration 321 browser walk (High Chance 900, Phase 4): the student's chapter-wise screens on the isolated bridge.
Switch Off -> nothing new on the High chance page and the chapter-wise page says it is closed; owner turns it to "Sab students" on his
page; the student sees the two big buttons, ticks chapters (search, Sab chuno), Weightage: count, "Zyada x2", review box, "Haan, mock
banao" -> the mock; the ticks are remembered on this browser; Khud chuno: questions of the ticked chapters, review, mock; a chapter
that left the list loses its tick with one line; the list shrinks under an open review -> "ginti badli" and a fresh review;
owner back to Off -> the buttons go. Desk, then 390 px.
/api routed to tests/hc_bridge277.py (isolated DB). Run via tests/runners/hc_ui_cw321.sh
"""
import asyncio
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import overflow, BASE, say, RESULT  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

SS = '/app/.screenshots/ui321'; os.makedirs(SS, exist_ok=True)


async def switch(pw, state):
    br, page, bad, logs = await open_as(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-switch-chapterwise-' + state).click()
        await page.wait_for_timeout(1500)
        return await page.get_by_test_id('hc-switch-chapterwise-' + state).get_attribute('aria-checked') == 'true'
    finally:
        await br.close()


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpg', quality=40, type='jpeg')


async def closed(pw, size):
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        await page.goto(BASE + '/high-chance')
        await page.get_by_test_id('hc-page').wait_for(timeout=30000)
        await page.wait_for_timeout(1500)
        say(f'{size}: switch Off: the High chance page makes no failed call', not [b for b in bad if 'high-chance' in b[1]], bad)
        say(f'{size}: switch Off: no chapter-wise buttons, today\'s page as before (boxes there)', await page.get_by_test_id('hc-cw-doors').count() == 0
            and await page.get_by_test_id('hc-boxes').count() == 1)
        say(f'{size}: switch Off: no coverage badge on the boxes', await page.get_by_test_id('hc-cov-physics').count() == 0)
        await page.goto(BASE + '/high-chance?cw=weightage')
        await page.get_by_test_id('hc-cw-closed').wait_for(timeout=20000)
        say(f'{size}: switch Off: the chapter-wise page says "Chapter-wise abhi band hai"', 'band hai' in await page.get_by_test_id('hc-cw-closed').inner_text())
    finally:
        await br.close()


async def weightage(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance')
    await T('hc-cw-doors').wait_for(timeout=30000)
    say(f'{size}: the two big buttons are there', await T('hc-cw-door-weightage').count() == 1 and await T('hc-cw-door-pick').count() == 1)
    await T('hc-cov-physics-text').wait_for(timeout=20000)
    cov = await T('hc-cov-physics-text').inner_text()
    say(f'{size}: the Physics box shows the coverage bar "..% list dekh li" (closed subjects none)', cov.endswith('% list dekh li')
        and await page.locator('[data-testid="hc-cov-physics"] [role="progressbar"]').count() == 1 and await T('hc-cov-chemistry').count() == 0, cov)
    await shot(page, f'{size}_doors')
    await T('hc-cw-door-weightage').click()
    await T('hc-cw-chapters').wait_for(timeout=20000)
    rows = await page.locator('[data-testid^="hc-cw-chapter-"][role="checkbox"]').count()
    say(f'{size}: chapters step lists the open subject\'s chapters with counts', rows >= 2 and 'sawaal' in await T('hc-cw-chapter-list').inner_text(), rows)
    await T('hc-cw-search-input').fill('optics')
    say(f'{size}: search finds a chapter by name', '1 chapter mile' in await T('hc-cw-search-count').inner_text(), await T('hc-cw-search-count').inner_text())
    await T('hc-cw-search-clear').click()
    await T('hc-cw-select-all').click()
    bar = await T('hc-cw-chapters-bar-count').inner_text()
    say(f'{size}: "Sab chuno" ticks them all, the bar counts', f'{rows} chapter' in bar, bar)
    await shot(page, f'{size}_chapters')
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-count').wait_for(timeout=20000)
    await T('hc-cw-quick-10').click()
    say(f'{size}: count step: 10 asked, the bar says so', '10 sawaal' in await T('hc-cw-count-bar-count').inner_text())
    await page.locator('[data-testid^="hc-cw-more-"]').first.click()
    say(f'{size}: "Zyada x2" on a chapter', 'Zyada ×2' in await T('hc-cw-more').inner_text())
    await T('hc-cw-split-subject').click()
    say(f'{size}: "Subject-wise" shows the subject count', await T('hc-cw-subject-count-physics').count() == 1)
    await T('hc-cw-split-all').click()
    await shot(page, f'{size}_count')
    await T('hc-cw-count-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    rows = page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]')
    ns = [int(await rows.nth(i).inner_text()) for i in range(await rows.count())]
    say(f'{size}: review box: per chapter, adds up to 10, new and again, marks 40', sum(ns) == 10 and 'naye' in await T('hc-cw-review-rows').inner_text()
        and 'Poore 40 marks' in await T('hc-cw-review-rule').inner_text() and 'Zyada' in await T('hc-cw-review-rule').inner_text(), ns)
    await overflow(page, f'{size} review')
    await shot(page, f'{size}_review')
    await T('hc-cw-review-make').click()
    await page.wait_for_url('**/sets/**', timeout=30000)
    say(f'{size}: "Haan, mock banao" opens the new mock', '/sets/' in page.url, page.url)
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-chapters-bar-count').wait_for(timeout=20000)
    say(f'{size}: the ticks are remembered on this browser', 'chapter' in await T('hc-cw-chapters-bar-count').inner_text() and not await T('hc-cw-chapters-bar-go').is_disabled())


async def pick(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance?cw=pick&step=next')
    await T('hc-cw-pick').wait_for(timeout=30000)
    cards = page.locator('[data-testid="hc-cw-pick"] [data-testid^="choice-q-"][role="checkbox"]')
    n = await cards.count()
    say(f'{size}: Khud chuno shows the ticked chapters\' questions, without options', n >= 4 and await page.locator('[data-testid="hc-cw-pick"] .ch-q-opts').count() == 0, n)
    for i in range(3):
        await cards.nth(i).click()
    say(f'{size}: 3 chosen, the bar says 3 / 75', '3 / 75' in await T('hc-cw-pick-bar-count').inner_text(), await T('hc-cw-pick-bar-count').inner_text())
    await overflow(page, f'{size} pick')
    await shot(page, f'{size}_pick')
    await T('hc-cw-pick-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    rows = page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]')
    ns = [int(await rows.nth(i).inner_text()) for i in range(await rows.count())]
    say(f'{size}: Khud chuno review: exactly the 3 chosen', sum(ns) == 3, ns)
    await T('hc-cw-review-make').click()
    await page.wait_for_url('**/sets/**', timeout=30000)
    say(f'{size}: the Khud chuno mock opens', '/sets/' in page.url, page.url)


async def gone(page, size):
    T = page.get_by_test_id
    await page.evaluate("""() => { for (const k of Object.keys(localStorage)) if (k.startsWith('jl-hc-cw-chapters-')) {
        const v = JSON.parse(localStorage.getItem(k)); v.push('Physics|test chapter that left'); localStorage.setItem(k, JSON.stringify(v)); } }""")
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-gone').wait_for(timeout=20000)
    say(f'{size}: a chapter that left the list loses its tick quietly, with one line', '1 chuna hua chapter' in await T('hc-cw-gone').inner_text())
    await T('hc-cw-gone-ok').click()
    say(f'{size}: "Theek hai" closes the line; the stored ticks no longer have it', await T('hc-cw-gone').count() == 0
        and 'left' not in await page.evaluate("() => Object.entries(localStorage).filter(([k]) => k.startsWith('jl-hc-cw-chapters-')).map(([, v]) => v).join()"))
    await overflow(page, f'{size} chapters')


async def owner_remove(pw, qid, removed):
    br, page, bad, logs = await open_as(pw, 'owner', 'desk')
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-switch-chapterwise-all').wait_for(timeout=30000)
        return await page.evaluate("""async ([b, id, rm]) => { const j = await (await fetch(b + '/api/admin/high-chance/jee-main', {credentials: 'include'})).json(), a = j.data || j;
            const r = await fetch(b + `/api/admin/high-chance/jee-main/items/${id}/remove`, {method: 'POST', credentials: 'include',
                headers: {'Content-Type': 'application/json'}, body: JSON.stringify({removed: rm, expected_revision: a.revision})}); return r.status; }""", [BASE, qid, removed])
    finally:
        await br.close()


async def review_sum(page):
    rows = page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]')
    return sum([int(await rows.nth(i).inner_text()) for i in range(await rows.count())])


async def shrink(pw, page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-chapters-bar-count').wait_for(timeout=20000)
    if 'chuno' in (await T('hc-cw-select-all').inner_text()).lower():
        await T('hc-cw-select-all').click()
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-split-all').wait_for(timeout=20000)
    await T('hc-cw-split-all').click()
    for _ in range(20):
        if await T('hc-cw-total-plus-5').is_disabled() and await T('hc-cw-total-plus-1').is_disabled():
            break
        await T('hc-cw-total-plus-5' if not await T('hc-cw-total-plus-5').is_disabled() else 'hc-cw-total-plus-1').click()
    full = int(await T('hc-cw-total-value').inner_text())
    await T('hc-cw-count-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    say(f'{size}: asked for every question of the ticked chapters, the review shows them all', await review_sum(page) == full, full)
    got = await page.evaluate("""async (b) => { const r = await fetch(b + '/api/high-chance/chapters?exam=jee-main', {credentials: 'include'});
        return [r.status, await r.text()]; }""", BASE)
    print('CHAPTERS', got[0], flush=True)
    d = json.loads(got[1])
    qid = d.get('data', d)['subjects'][0]['chapters'][0]['ids'][0]
    say(f'{size}: owner removes one of those questions while the review box is open', await owner_remove(pw, qid, True) == 200)
    await T('hc-cw-review-make').click()
    await T('hc-cw-review-changed').wait_for(timeout=20000)
    err = await T('hc-cw-review-changed').inner_text()
    say(f'{size}: "Haan, mock banao" says the counts changed (not a dead end)', 'ginti abhi badli' in err, err)
    got = 0
    for _ in range(30):
        await page.wait_for_timeout(500)
        if await T('hc-cw-review-rows').count() and await T('hc-cw-review-error').count() == 0:
            got = await review_sum(page)
            if got == full - 1:
                break
    say(f'{size}: the review refreshes by itself with one question less, no stale error, the "ginti badli" line stays', got == full - 1
        and await T('hc-cw-review-error').count() == 0 and await T('hc-cw-review-changed').count() == 1, (got, full))
    await shot(page, f'{size}_changed')
    await T('hc-cw-review-make').click()
    await page.wait_for_url('**/sets/**', timeout=30000)
    say(f'{size}: then "Haan, mock banao" makes the mock', '/sets/' in page.url, page.url)
    say(f'{size}: (owner puts the question back)', await owner_remove(pw, qid, False) == 200)


async def student(pw, size):
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        await weightage(page, size)
        await pick(page, size)
        await gone(page, size)
        await shrink(pw, page, size)
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')
             and not (x[0] == 409 and x[1].endswith('/chapterwise/papers'))]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: no failed API calls, no page errors', not b and not [x for x in logs if 'PAGEERROR' in x], (b, logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        try:
            say('owner saves chapter-wise Off (never saved = "Sab students" since 4 Dec)', await switch(pw, 'off'))
            await closed(pw, 'desk')
            say('owner turns chapter-wise to "Sab students"', await switch(pw, 'all'))
            for size in ('desk', 'mob'):
                try:
                    await student(pw, size)
                except Exception as e:  # noqa: BLE001
                    say(f'walk {size}: completed', False, repr(e)[:300])
            say('owner turns chapter-wise back Off', await switch(pw, 'off'))
            await closed(pw, 'mob')
        except Exception as e:  # noqa: BLE001
            say('walk completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
