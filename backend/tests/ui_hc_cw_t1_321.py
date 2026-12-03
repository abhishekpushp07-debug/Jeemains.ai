"""TEST-ONLY T1 iteration 321 exploration walk (High Chance 900, Phase 4 chapter-wise screens) on tests/hc_bridge_t1_321.py
(Physics 80 in 20 chapters, Chemistry 8 in 2, switch 'all'). Keyboard focus on the big buttons; Subject-wise with 0 in a subject; the
75 cap in Khud chuno; back links; owner removes a question while the review box is open -> 409 line and fresh counts; made-not-started
mocks leave the coverage at 0%; dark mode readability; 390 px overflow. Run via tests/runners/hc_ui_cw_t1_321.sh
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import overflow, BASE, say, RESULT  # noqa: E402
from ui_hc_t1_311 import open_as  # noqa: E402

SS = '/app/.screenshots/ui321t1'; os.makedirs(SS, exist_ok=True)
ADMIN = '/api/admin/high-chance/jee-main'
PW = []


async def shot(page, name):
    await page.screenshot(path=f'{SS}/{name}.jpg', quality=40, type='jpeg')


async def row(page, title):
    """The chapter row whose title is exactly this."""
    return page.locator('[data-testid^="hc-cw-chapter-"][role="checkbox"]').filter(has=page.get_by_text(title, exact=True))


async def keyboard(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance')
    await T('hc-cw-doors').wait_for(timeout=30000)
    got = None
    for _ in range(40):
        await page.keyboard.press('Tab')
        got = await page.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-testid')")
        if got == 'hc-cw-door-weightage':
            break
    ring = await page.evaluate("""() => { const s = getComputedStyle(document.activeElement);
        return {outline: s.outlineStyle + ' ' + s.outlineWidth + ' ' + s.outlineColor, shadow: s.boxShadow}; }""")
    visible = got == 'hc-cw-door-weightage' and (('none' not in ring['outline'] and not ring['outline'].endswith(' 0px')) or ring['shadow'] not in ('none', ''))
    say(f'{size}: Tab reaches the Weightage big button with a visible focus ring', visible, (got, ring))
    await shot(page, f'{size}_focus')
    await page.keyboard.press('Tab')
    say(f'{size}: next Tab goes to the Khud chuno big button', await page.evaluate("() => document.activeElement.getAttribute('data-testid')") == 'hc-cw-door-pick')
    await page.keyboard.press('Shift+Tab')
    await page.keyboard.press('Enter')
    await T('hc-cw-chapters').wait_for(timeout=20000)
    say(f'{size}: Enter on the big button opens the chapters step', 'cw=weightage' in page.url, page.url)
    await T('hc-cw-back').click()
    await T('hc-page').wait_for(timeout=20000)
    say(f'{size}: back link on chapters goes to the High chance page', page.url.rstrip('/').endswith('/high-chance'), page.url)


async def subject_zero(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-chapters').wait_for(timeout=30000)
    tabs = await page.locator('[data-testid^="hc-cw-subject-"]').count()
    say(f'{size}: chapters step has subject tabs for the two open subjects', tabs >= 2, tabs)
    await (await row(page, 'TEST Physics import topic 1')).click()
    await (await row(page, 'TEST Physics import topic 2')).click()
    await page.locator('[data-testid^="hc-cw-subject-"]').filter(has_text='Chem').first.click()
    await (await row(page, 'TEST Chemistry import topic 1')).click()
    bar = await T('hc-cw-chapters-bar-count').inner_text()
    say(f'{size}: 3 chapters across two subjects ticked', '3 chapters' in bar, bar)
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-count').wait_for(timeout=20000)
    await T('hc-cw-split-subject').click()
    say(f'{size}: Subject-wise shows Physics and Chemistry cards', await T('hc-cw-subject-count-physics').count() == 1 and await T('hc-cw-subject-count-chemistry').count() == 1)
    # Physics 3, Chemistry 0
    for tid in ('hc-cw-count-physics', 'hc-cw-count-chemistry'):
        while int(await T(tid + '-value').inner_text()) > 0:
            await T(tid + '-minus-1').click()
    for _ in range(3):
        await T('hc-cw-count-physics-plus-1').click()
    # Zyada on the Chemistry chapter while Chemistry is 0
    chem_more = page.locator('[data-testid^="hc-cw-more-"]').filter(has_text='Chemistry import topic 1')
    if await chem_more.count():
        await chem_more.first.click()
    bar = await T('hc-cw-count-bar-count').inner_text(); note = await T('hc-cw-count-bar-note').inner_text()
    say(f'{size}: bar says 3 sawaal, Phy 3 · Chem 0', '3 sawaal' in bar and 'Phy 3' in note and 'Chem 0' in note, (bar, note))
    await overflow(page, f'{size} subject-wise')
    await T('hc-cw-count-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    txt = await T('hc-cw-review-rows').inner_text()
    ns = [int(await x.inner_text()) for x in await page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]').all()]
    rule = await T('hc-cw-review-rule').inner_text()
    say(f'{size}: review with Chemistry 0: only Physics rows, adds up to 3, no Zyada line for the 0 subject', sum(ns) == 3 and 'Chemistry import' not in txt and 'Zyada' not in rule, (ns, txt[:200], rule))
    await shot(page, f'{size}_subject_zero_review')
    await T('hc-cw-review-make').click()
    await page.wait_for_url('**/sets/**', timeout=30000)
    say(f'{size}: the Subject-wise mock (Chemistry 0) is made', '/sets/' in page.url, page.url)
    await page.goto(BASE + '/high-chance?cw=weightage&step=next')
    await T('hc-cw-count').wait_for(timeout=20000)
    say(f'{size}: Subject-wise and the counts are remembered on reload', await T('hc-cw-split-subject').get_attribute('aria-pressed') == 'true'
        and await T('hc-cw-count-physics-value').inner_text() == '3' and await T('hc-cw-count-chemistry-value').inner_text() == '0')
    # all-zero: the bar is disabled
    while int(await T('hc-cw-count-physics-value').inner_text()) > 0:
        await T('hc-cw-count-physics-minus-1').click()
    say(f'{size}: all subjects 0 -> "Review dekho" disabled', await T('hc-cw-count-bar-go').is_disabled())
    await T('hc-cw-split-all').click()
    await T('hc-cw-back').click()
    await T('hc-cw-chapters').wait_for(timeout=20000)
    say(f'{size}: back link on the count step goes to chapters (ticks kept)', 'step=next' not in page.url and '3 chapters' in await T('hc-cw-chapters-bar-count').inner_text(), page.url)


async def cap75(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance?cw=pick')
    await T('hc-cw-chapters').wait_for(timeout=30000)
    await page.locator('[data-testid^="hc-cw-subject-"]').filter(has_text='Phy').first.click()
    if (await T('hc-cw-select-all').inner_text()).startswith('Sab hatao'):
        await T('hc-cw-select-all').click()
    await T('hc-cw-select-all').click()
    bar = await T('hc-cw-chapters-bar-count').inner_text()
    say(f'{size}: Sab chuno Physics -> 20 Physics chapters (+1 Chemistry kept)', '21 chapters' in bar, bar)
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-pick').wait_for(timeout=30000)
    cards = page.locator('[data-testid="hc-cw-pick"] [data-testid^="choice-q-"][role="checkbox"]')
    await cards.first.wait_for(timeout=20000)
    n = await cards.count()
    want = 84 if size == 'desk' else 80  # desk's stale steps take 4 Physics questions off
    say(f'{size}: Khud chuno lists all {want} questions of the 21 ticked chapters', n == want, n)
    for i in range(76):
        await cards.nth(i).click()
    bar = await T('hc-cw-pick-bar-count').inner_text()
    say(f'{size}: the 76th tap refuses: hc-cw-pick-full shown, bar 75 / 75', await T('hc-cw-pick-full').count() == 1 and '75 / 75' in bar
        and await cards.nth(75).get_attribute('aria-checked') == 'false', bar)
    await T('hc-cw-pick-full').scroll_into_view_if_needed()
    await shot(page, f'{size}_pick_full')
    await overflow(page, f'{size} pick full')
    await cards.nth(0).click()
    say(f'{size}: untick one -> 74 / 75 and the "full" line goes', '74 / 75' in await T('hc-cw-pick-bar-count').inner_text() and await T('hc-cw-pick-full').count() == 0)
    await cards.nth(0).click()
    await T('hc-cw-pick-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    ns = [int(await x.inner_text()) for x in await page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]').all()]
    rule = await T('hc-cw-review-rule').inner_text()
    say(f'{size}: review of 75 chosen: adds up to 75, 300 marks', sum(ns) == 75 and 'Poore 300 marks' in rule, (sum(ns), rule))
    await T('hc-cw-review-back').click()
    await page.wait_for_timeout(400)
    say(f'{size}: "Badlo" closes the review, the picks stay', await T('hc-cw-review').count() == 0 and '75 / 75' in await T('hc-cw-pick-bar-count').inner_text())
    await T('hc-cw-back').click()
    await T('hc-cw-chapters').wait_for(timeout=20000)
    say(f'{size}: back link on Khud chuno goes to its chapters step', 'cw=pick' in page.url and 'step=next' not in page.url, page.url)
    # untick Physics: picks of those chapters go
    await T('hc-cw-select-all').click()
    await page.goto(BASE + '/high-chance?cw=pick&step=next')
    await T('hc-cw-pick').wait_for(timeout=30000)
    await page.locator('[data-testid="hc-cw-pick"] [data-testid^="choice-q-"]').first.wait_for(timeout=20000)
    say(f'{size}: unticking the Physics chapters drops their picks (0 / 75)', '0 / 75' in await T('hc-cw-pick-bar-count').inner_text(), await T('hc-cw-pick-bar-count').inner_text())


async def take_off(page, title, k):
    """(owner, own browser) takes the first k questions of this Physics chapter off the list."""
    ch = await page.evaluate("() => fetch('/api/high-chance/chapters?exam=jee-main', {credentials: 'include'}).then(r => r.json())")
    ch = ch.get('data', ch)
    phy = next(s for s in ch['subjects'] if s['name'] == 'Physics')
    qids = next(c for c in phy['chapters'] if c['name'] == title)['ids'][:k]
    obr, opage, _, _ = await open_as(PW[0], 'owner', 'desk')
    out = []
    try:
        await opage.goto(BASE + '/super-admin/high-chance')
        await opage.wait_for_timeout(1500)
        for qid in qids:
            out.append(await opage.evaluate("""async (qid) => { const g = await fetch('/api/admin/high-chance/jee-main', {credentials: 'include'}).then(r => r.json());
                const r = await fetch('/api/admin/high-chance/jee-main/items/' + qid + '/remove', {method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/json'},
                  body: JSON.stringify({removed: true, expected_revision: (g.data || g).revision})}); return r.status; }""", qid))
    finally:
        await obr.close()
    return out


async def to_review(page, titles, total):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-chapters').wait_for(timeout=30000)
    for sub in ('Chem', 'Phy'):  # untick everything
        await page.locator('[data-testid^="hc-cw-subject-"]').filter(has_text=sub).first.click()
        if (await T('hc-cw-select-all').inner_text()).startswith('Sab chuno'):
            await T('hc-cw-select-all').click()
        await T('hc-cw-select-all').click()
    for t in titles:
        await (await row(page, t)).click()
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-count').wait_for(timeout=20000)
    await T('hc-cw-split-all').click()
    while int(await T('hc-cw-total-value').inner_text()) < total and not await T('hc-cw-total-plus-1').is_disabled():
        await T('hc-cw-total-plus-1').click()
    while int(await T('hc-cw-total-value').inner_text()) > total:
        await T('hc-cw-total-minus-1').click()
    await T('hc-cw-count-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    return [int(await x.inner_text()) for x in await page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]').all()]


async def stale_full(page, size):
    """Boundary: he asked for every question of the ticked chapters; owner takes one off while the review is open."""
    T = page.get_by_test_id
    t = 'TEST Physics import topic 5' if size == 'desk' else 'TEST Physics import topic 6'
    ns = await to_review(page, [t, 'TEST Physics import topic 7'], 8)
    say(f'{size}: [all of 2 chapters] review shows 4 + 4', ns == [4, 4], ns)
    say(f'{size}: (owner) one question of {t} taken off', await take_off(page, t, 1) == [200])
    await T('hc-cw-review-make').click()
    await T('hc-cw-review-changed').wait_for(timeout=20000)
    await page.wait_for_timeout(2500)
    err = await T('hc-cw-review-changed').inner_text()
    ns = [int(await x.inner_text()) for x in await page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]').all()]
    say(f'{size}: [all of 2 chapters] after the take-off: 409 line + fresh counts (3 + 4), page caps at 7, no stale error',
        'ginti abhi badli' in err and sorted(ns) == [3, 4] and await T('hc-cw-total-value').inner_text() == '7' and await T('hc-cw-review-error').count() == 0,
        (err, ns, await T('hc-cw-total-value').inner_text()))
    await shot(page, f'{size}_stale_full_review')
    await page.goto(BASE + '/high-chance?cw=weightage&step=next')
    await T('hc-cw-count').wait_for(timeout=20000)
    say(f'{size}: [all of 2 chapters] after a page reload the total caps at 7', await T('hc-cw-total-value').inner_text() == '7', await T('hc-cw-total-value').inner_text())


async def stale(page, size):
    """Owner takes 3 of 4 off the first of three ticked chapters while the review box is open (shares change)."""
    T = page.get_by_test_id
    ts = [f'TEST Physics import topic {n}' for n in ((9, 10, 11) if size == 'desk' else (12, 13, 14))]
    ns = await to_review(page, ts, 8)
    say(f'{size}: [3 chapters, 8 of 12] review adds up to 8', sum(ns) == 8 and ns[0] >= 2, ns)
    say(f'{size}: (owner) 3 questions of {ts[0]} taken off', await take_off(page, ts[0], 3) == [200, 200, 200])
    await T('hc-cw-review-make').click()
    await T('hc-cw-review-changed').wait_for(timeout=20000)
    await page.wait_for_timeout(2500)
    err = await T('hc-cw-review-changed').inner_text()
    ns2 = [int(await x.inner_text()) for x in await page.locator('[data-testid^="hc-cw-review-row-"][data-testid$="-n"]').all()]
    say(f'{size}: "Haan, mock banao" -> 409 line "Chune hue chapters ki ginti abhi badli hai"', 'ginti abhi badli' in err, err)
    say(f'{size}: the review shows fresh counts (first chapter 1, still 8 in all) with the line', ns2[0] == 1 and sum(ns2) == 8, (ns, ns2))
    await shot(page, f'{size}_stale_review')
    await T('hc-cw-review-make').click()
    await page.wait_for_url('**/sets/**', timeout=30000)
    say(f'{size}: second "Haan, mock banao" makes the mock with the fresh counts', '/sets/' in page.url, page.url)


async def coverage(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance')
    await T('hc-cov-physics-text').wait_for(timeout=30000)
    p, c = await T('hc-cov-physics-text').inner_text(), await T('hc-cov-chemistry-text').inner_text()
    say(f'{size}: mocks made but never started leave coverage at 0% (Physics, Chemistry)', p.startswith('0%') and c.startswith('0%'), (p, c))
    say(f'{size}: closed Maths box has no coverage bar', await T('hc-cov-mathematics').count() == 0)


async def dark(page, size):
    T = page.get_by_test_id
    await page.goto(BASE + '/high-chance')
    await T('hc-cw-doors').wait_for(timeout=30000)
    if await T('theme-toggle').get_attribute('aria-pressed') != 'true':
        await T('theme-toggle').click()
        await page.wait_for_timeout(500)
    js = """(sel) => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number); const [r,g,b] = m.slice(0,3).map(v => { v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }); return 0.2126*r+0.7152*g+0.0722*b; };
      const bgOf = el => { while (el) { const b = getComputedStyle(el).backgroundColor; if (b && !b.startsWith('rgba(0, 0, 0, 0)') && b !== 'transparent') return b; el = el.parentElement; } return 'rgb(255,255,255)'; };
      const el = document.querySelector(sel); if (!el) return null; const a = lum(getComputedStyle(el).color), b = lum(bgOf(el));
      return Math.round(((Math.max(a,b)+0.05)/(Math.min(a,b)+0.05))*10)/10; }"""
    out = {}
    for sel in ('[data-testid="hc-cw-door-weightage"] strong', '[data-testid="hc-cw-door-pick"] small', '[data-testid="hc-cov-physics-text"]', '[data-testid="hc-box-physics"] b'):
        out[sel] = await page.evaluate(js, sel)
    say(f'{size}: dark mode: doors and coverage text readable (contrast >= 4.5)', all(v and v >= 4.5 for v in out.values()), out)
    await shot(page, f'{size}_dark_doors')
    await page.goto(BASE + '/high-chance?cw=weightage')
    await T('hc-cw-chapters').wait_for(timeout=30000)
    out = {}
    for sel in ('[data-testid="hc-cw-chapters-title"]', '[data-testid^="hc-cw-chapter-"][role="checkbox"] small', '[data-testid="hc-cw-chapters-bar-count"]', '[data-testid="hc-cw-search-input"]'):
        out[sel] = await page.evaluate(js, sel)
    say(f'{size}: dark mode: chapters step readable (contrast >= 4.5)', all(v and v >= 4.5 for v in out.values()), out)
    await shot(page, f'{size}_dark_chapters')
    await T('hc-cw-chapters-bar-go').click()
    await T('hc-cw-count').wait_for(timeout=20000)
    await T('hc-cw-count-bar-go').click()
    await T('hc-cw-review-rows').wait_for(timeout=20000)
    out = {}
    for sel in ('[data-testid="hc-cw-review-row-0"] b', '[data-testid="hc-cw-review-row-0"] small', '[data-testid="hc-cw-review-rule"]', '[data-testid="hc-cw-review-back"]'):
        out[sel] = await page.evaluate(js, sel)
    say(f'{size}: dark mode: review box readable (contrast >= 4.5)', all(v and v >= 4.5 for v in out.values()), out)
    await shot(page, f'{size}_dark_review')
    await T('hc-cw-review-back').click()
    await T('theme-toggle').click()


async def student(pw, size):
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        for step in (keyboard, subject_zero, cap75, stale_full, stale, coverage, dark):
            try:
                await step(page, size)
            except Exception as e:  # noqa: BLE001
                say(f'{size}: {step.__name__} completed', False, repr(e)[:300])
                await shot(page, f'{size}_{step.__name__}_error')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: only the expected 409 failed, no page errors', all(x[0] == 409 and '/chapterwise/' in x[1] for x in b) and not [x for x in logs if 'PAGEERROR' in x], (b, logs[:3]))
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        PW.append(pw)
        for size in ('desk', 'mob'):
            await student(pw, size)
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
