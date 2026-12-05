"""TEST-ONLY iteration 333 (T1): function + look walk of the 5 Dec pockets (Score 200 series art/colours, BITSAT hub, result header /
tabs / bottom bar / report tab, My Tests kind chips + More filters + identity at the bottom) on analysis_bridge196
(BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783, signed-in student in a disposable DB; /api routed by Playwright). Nothing is written
to the preview DB. Run: BRIDGE_OUT=/tmp/uibridge260 BRIDGE_PORT=8783 python tests/ui_look_t1_333.py [mob|desk]
"""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, B  # noqa: E402

SS = '/app/.screenshots/t1_333'; os.makedirs(SS, exist_ok=True)
R = []


def say(n, ok, d=''):
    R.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:500]), flush=True)


ST = """(sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); const r = e.getBoundingClientRect();
 return {bg: c.backgroundColor, bgi: c.backgroundImage.slice(0, 120), color: c.color, border: c.borderTopColor, clip: c.clipPath.slice(0, 120),
 w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), disp: c.display, fs: c.fontSize, cls: e.className.toString().slice(0, 80)}; }"""


async def noscroll(page, tag):
    vw = await page.evaluate('document.documentElement.clientWidth'); sw = await page.evaluate('document.documentElement.scrollWidth')
    say(f'{tag}: no horizontal page scroll', sw <= vw + 1, (vw, sw))


async def walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'hero', size)
    t = f'[{size}]'
    async def shot(n, full=False):
        await page.wait_for_timeout(500); await page.screenshot(path=f'{SS}/{size}_{n}.jpg', quality=40, type='jpeg', full_page=full)
    try:
        # 1) Score 200 series pages
        for s in ['wingfire', 'bloodline']:
            await page.goto(f'{BASE}/score-200/{s}'); await page.wait_for_selector('[data-testid=s2-hero]', timeout=45000); await page.wait_for_timeout(2500)
            boxes = await page.evaluate("() => [...document.querySelectorAll('[data-testid=s2-hero] svg.s2-art path')].map(p => { const r = p.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })")
            if s == 'wingfire':
                say(f'{t} wingfire art: 4 paths all non-zero', len(boxes) == 4 and all(w > 0 and h > 0 for w, h in boxes), boxes)
            else:
                say(f'{t} bloodline art paths non-zero', boxes and all(w > 0 and h > 0 for w, h in boxes), boxes)
            why = await page.evaluate(ST, '[data-testid=s2-why]'); print(t, s, 'why', why)
            say(f'{t} {s} why box shaped (clip-path)', why and why['clip'] not in ('none', ''), why)
            nxt = await page.evaluate(ST, '.s2-row.is-next'); print(t, s, 'next', nxt)
            ghost = await page.evaluate(ST, '.s2-btn.ghost'); print(t, s, 'ghost', ghost)
            await noscroll(page, f'{t} {s}'); await shot('s2_' + s, True)
            # recipe chips (fresh mock) if present
            if await page.get_by_test_id('s2-fresh-recipes').count():
                chips = page.locator('[data-testid^=s2-fresh-recipe-]')
                if await chips.count():
                    await chips.first.click(); await page.wait_for_timeout(400)
                    on = await page.evaluate(ST, '.s2-rchip.on'); cta = await page.evaluate(ST, '.s2-cta'); print(t, s, 'chip on', on, 'cta', cta)
                    say(f'{t} {s} recipe chip selects', on is not None, on)
            else:
                print(t, s, 'no fresh recipes on this bridge')
            rows = page.locator('[data-testid=s2-mocks] a, [data-testid=s2-mocks] button')
            print(t, s, 'mock row controls', await rows.count())
        # 2) BITSAT hub + JEE Main unchanged
        await page.goto(BASE + '/exams/bitsat'); await page.wait_for_selector('[data-testid=exam-hub-page]', timeout=30000); await page.wait_for_timeout(2500)
        root = await page.evaluate(ST, '[data-testid=exam-hub-page]')
        say(f'{t} bitsat root xb-bitsat xb-hub', root and 'xb-bitsat' in root['cls'] and 'xb-hub' in root['cls'], root)
        say(f'{t} bitsat title', (await page.get_by_test_id('exam-hub-title').inner_text()).strip() == 'BITSAT.')
        say(f'{t} bitsat kicker', 'BITSAT · ALL-IN-ONE' in (await page.get_by_test_id('exam-hub-eyebrow').inner_text()).upper())
        say(f'{t} bitsat Beyond JEE', await page.get_by_text('Beyond JEE', exact=True).count() == 1)
        stats = [await page.get_by_test_id(x).inner_text() for x in ('bitsat-stat-tests', 'bitsat-stat-subjects', 'bitsat-stat-sections')]
        cards = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=exam-hub-card-]')].filter(a => a.tagName === 'A').map(a => [a.dataset.testid, a.getAttribute('href')])")
        empty = await page.get_by_test_id('exam-hub-no-sections').count()
        print(t, 'bitsat stats', stats, 'cards', cards, 'empty', empty)
        say(f'{t} bitsat sections or empty text', len(cards) > 1 or empty == 1, (cards, empty))
        say(f'{t} bitsat stats sections == rows', stats[2] == str(len([c for c in cards if c[0] != 'exam-hub-card-results'])), (stats, cards))
        hero = await page.evaluate(ST, '.xb-hero'); print(t, 'xb-hero', hero)
        await noscroll(page, f'{t} bitsat'); await shot('bitsat', True)
        await page.get_by_test_id('exam-hub-card-results').click(); await page.wait_for_timeout(2500)
        say(f'{t} bitsat results row navigates', page.url.endswith('/exams/bitsat/results'), page.url)
        await page.go_back(); await page.wait_for_timeout(2000)
        await page.get_by_test_id('bitsat-back').click(); await page.wait_for_timeout(2000)
        say(f'{t} bitsat back -> /home', page.url.endswith('/home'), page.url)
        sec = [c for c in cards if c[0] != 'exam-hub-card-results']
        if sec:
            await page.goto(BASE + '/exams/bitsat'); await page.wait_for_timeout(2500)
            await page.get_by_test_id(sec[0][0]).click(); await page.wait_for_timeout(2500)
            say(f'{t} bitsat section row navigates', page.url.endswith(sec[0][1]), (page.url, sec[0]))
        await page.goto(BASE + '/exams/jee-main'); await page.wait_for_selector('[data-testid=exam-hub-page]', timeout=30000); await page.wait_for_timeout(2000)
        j = await page.evaluate(ST, '[data-testid=exam-hub-page]')
        say(f'{t} jee-main uses its own app hub (not BITSAT)', j and 'xb-hub' not in j['cls'] and 'jh-hub' in j['cls'] and (await page.get_by_test_id('exam-hub-title').inner_text()).strip() == 'JEE Main', j)
        # 3) Result page
        await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await page.wait_for_selector('[data-testid=result-view-navigation]', timeout=45000); await page.wait_for_timeout(4000)
        home = await page.evaluate(ST, '[data-testid=results-home]')
        say(f'{t} results-home round 44px', home and home['w'] == 44 and home['h'] == 44, home)
        acc = await page.get_by_test_id('results-home').inner_text()
        print(t, 'results-home text (hidden visually)', repr(acc[:40]), 'aria', await page.get_by_test_id('results-home').get_attribute('aria-label'))
        say(f'{t} results-home has accessible name', bool(acc.strip()) or bool(await page.get_by_test_id('results-home').get_attribute('aria-label')))
        tabs = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=result-view-]')].filter(e => e.getAttribute('role') === 'tab').map(e => [e.dataset.testid, e.textContent.trim(), Math.round(e.getBoundingClientRect().top)])")
        print(t, 'tabs', tabs)
        say(f'{t} result tabs one row', len(tabs) == 5 and len({x[2] for x in tabs}) == 1, tabs)
        say(f"{t} rank tab label 'Rank'", any(x[0] == 'result-view-rank' and x[1] == 'Rank' for x in tabs), tabs)
        act = await page.evaluate(ST, '[data-testid=result-view-analysis]'); say(f'{t} active tab black/white', act and act['bg'] == 'rgb(11, 11, 15)' and act['color'] == 'rgb(255, 255, 255)', act)
        tl = await page.evaluate("() => { const e = document.querySelector('[data-testid=result-view-navigation] [role=tablist]'); return [e.scrollWidth, e.clientWidth, getComputedStyle(e).flexWrap]; }"); print(t, 'tablist', tl)
        await shot('result_top')
        for v in ['progress', 'accuracy', 'rank', 'solutions', 'analysis']:
            await page.get_by_test_id('result-view-' + v).click(); await page.wait_for_timeout(1500)
            st = await page.get_by_test_id('result-view-' + v).get_attribute('data-state')
            say(f'{t} tab {v} activates', st == 'active', st)
        await page.wait_for_timeout(1500)
        tab = await page.evaluate(ST, '.a2-report-tab'); print(t, 'report tab', tab)
        say(f'{t} report folder tab present', tab and tab['h'] == 30 and 'gradient' in tab['bgi'], tab)
        if await page.get_by_test_id('a2-download-report').count():
            await page.get_by_test_id('a2-download-report').scroll_into_view_if_needed()
            try:
                async with page.expect_download(timeout=60000) as dl:
                    await page.get_by_test_id('a2-download-report').click()
                d = await dl.value; p = await d.path(); head = open(p, 'rb').read(5)
                say(f'{t} report download is PDF', head == b'%PDF-', (d.suggested_filename, head))
            except Exception as e:  # noqa: BLE001
                say(f'{t} report download', False, e)
        else:
            say(f'{t} a2-download-report exists', False)
        navs = await page.evaluate("() => [...document.querySelectorAll('[data-testid^=a2-nav-]')].map(e => e.dataset.testid)"); print(t, 'navs', navs)
        if navs:
            mode = await page.evaluate(ST, '[data-testid=a2-mode-personal]'); say(f'{t} Personal active black', mode and mode['bg'] == 'rgb(11, 11, 15)', mode)
            off = await page.evaluate(ST, f'[data-testid={navs[1]}]'); print(t, 'inactive pill', off)
            say(f'{t} inactive nav pill pastel gradient', off and 'gradient' in off['bgi'], off)
            await page.get_by_test_id(navs[1]).click(); await page.wait_for_timeout(1200)
            on = await page.evaluate(ST, f'[data-testid={navs[1]}]')
            say(f'{t} active nav pill solid red', on and on['bg'] == 'rgb(215, 19, 42)' and on['bgi'] == 'none' and on['color'] == 'rgb(255, 255, 255)', on)
            for _ in range(4):
                if await page.get_by_test_id('a2-next-section').count():
                    await page.get_by_test_id('a2-next-section').click()
            await page.wait_for_timeout(1500)
            cur = await page.evaluate("() => document.querySelector('[data-testid^=a2-nav-][aria-current=page]')?.dataset.testid")
            say(f'{t} rapid Next moves on', cur and cur != navs[1], cur)
            if await page.get_by_test_id('a2-prev-section').count():
                await page.get_by_test_id('a2-prev-section').click(); await page.wait_for_timeout(1200)
                cur2 = await page.evaluate("() => document.querySelector('[data-testid^=a2-nav-][aria-current=page]')?.dataset.testid")
                say(f'{t} Prev moves back', cur2 and cur2 != cur, (cur, cur2))
            for n in navs[::-1]:
                await page.get_by_test_id(n).click()
            await page.wait_for_timeout(1500)
            cur3 = await page.evaluate("() => document.querySelector('[data-testid^=a2-nav-][aria-current=page]')?.dataset.testid")
            say(f'{t} rapid pill clicks land on last clicked', cur3 == navs[0], cur3)
            await shot('result_bar')
        await noscroll(page, f'{t} result')
        # 4) My Tests
        await page.goto(BASE + '/profile?tab=completed'); await page.wait_for_selector('[data-testid=my-tests-total]', timeout=30000); await page.wait_for_timeout(1500)
        hdr = await page.evaluate("() => { const h = document.querySelector('.profile-library-header'); return [...h.querySelectorAll('.eyebrow, p')].map(e => getComputedStyle(e).display); }")
        say(f'{t} My Tests header eyebrow/desc hidden', all(d == 'none' for d in hdr), hdr)
        crumb = await page.evaluate(ST, '[data-testid=profile-home]')
        say(f'{t} profile-home breadcrumb ' + ('hidden' if size == 'mob' else 'visible'), (crumb['disp'] == 'none') == (size == 'mob'), crumb)
        ex = await page.evaluate("() => [...document.querySelectorAll('[data-testid=my-tests-exams] button')].map(e => Math.round(e.getBoundingClientRect().top))")
        say(f'{t} exam chips one line', len(ex) == 4 and len(set(ex)) == 1, ex)
        await page.get_by_test_id('my-tests-exam-bitsat').click(); await page.wait_for_timeout(1500)
        bs = await page.evaluate(ST, '[data-testid=my-tests-exam-bitsat]'); print(t, 'exam bitsat on', bs)
        say(f'{t} exam filter in URL', 'exam=BITSAT' in page.url, page.url)
        await page.get_by_test_id('my-tests-exam-all').click(); await page.wait_for_timeout(1500)
        kinds = await page.evaluate("() => [...document.querySelectorAll('[data-testid=my-tests-kinds] button')].map(e => [e.dataset.testid, e.textContent.trim(), Math.round(e.getBoundingClientRect().top)])")
        print(t, 'kinds', kinds)
        kc = [await page.get_by_test_id('my-tests-kind-count-' + k).count() for k in ('all', 'chapter', 'choice', 'score200', 'pyq')]
        say(f'{t} five kind chips with counts', len(kinds) == 5 and kc == [1] * 5, (kinds, kc))
        allc = await page.get_by_test_id('my-tests-kind-count-all').inner_text(); total = await page.get_by_test_id('my-tests-total').inner_text()
        say(f'{t} Sab count == total', total.startswith(allc + ' '), (allc, total))
        sab = await page.get_by_test_id('my-tests-kind-all').inner_text(); say(f"{t} Sab label", sab.startswith('Sab'), sab)
        await page.get_by_test_id('my-tests-kind-chapter').click(); await page.wait_for_timeout(1800)
        on = await page.evaluate(ST, '[data-testid=my-tests-kind-chapter]')
        cc = await page.get_by_test_id('my-tests-kind-count-chapter').inner_text(); total = await page.get_by_test_id('my-tests-total').inner_text()
        say(f'{t} kind=chapter in URL + total matches count', 'kind=chapter' in page.url and total.startswith(cc + ' '), (page.url, cc, total))
        say(f'{t} active kind chip black', on and on['bg'] in ('rgb(11, 11, 15)', 'rgb(0, 0, 0)', 'rgb(10, 10, 10)'), on)
        await page.get_by_test_id('my-tests-kind-score200').click(); await page.wait_for_timeout(1800)
        say(f'{t} kind=score200 no error', await page.get_by_test_id('my-tests-error').count() == 0 and 'kind=score200' in page.url)
        await page.get_by_test_id('my-tests-kind-all').click(); await page.wait_for_timeout(1500)
        say(f'{t} Sab clears kind', 'kind=' not in page.url, page.url)
        det = page.get_by_test_id('my-tests-more-filters')
        say(f'{t} More filters closed by default', await det.get_attribute('open') is None)
        await page.get_by_test_id('my-tests-more-filters-toggle').click(); await page.wait_for_timeout(400)
        say(f'{t} More filters opens', await det.get_attribute('open') is not None and await page.get_by_test_id('my-tests-date-from').is_visible())
        await page.get_by_test_id('my-tests-status-completed').click(); await page.wait_for_timeout(1500)
        say(f'{t} status chip filters (URL)', 'status=completed' in page.url and await det.get_attribute('open') is not None, page.url)
        await page.get_by_test_id('my-tests-status-all').click(); await page.wait_for_timeout(1500)
        stays = await det.get_attribute('open') is not None
        say(f'{t} More filters stays open after resetting status to all', stays, 'details collapsed when status went back to all')
        if not stays:
            await page.get_by_test_id('my-tests-more-filters-toggle').click(); await page.wait_for_timeout(400)
        await page.get_by_test_id('my-tests-refresh').click(); await page.wait_for_timeout(1200)
        say(f'{t} refresh keeps list', await page.get_by_test_id('my-tests-total').count() == 1)
        await page.goto(BASE + '/profile?tab=completed&status=expired'); await page.wait_for_timeout(2500)
        say(f'{t} details auto-open with status filter', await page.get_by_test_id('my-tests-more-filters').get_attribute('open') is not None)
        await page.get_by_test_id('my-tests-tab-saved').click(); await page.wait_for_timeout(1500)
        say(f'{t} kinds hidden on Saved', await page.get_by_test_id('my-tests-kinds').count() == 0)
        await page.get_by_test_id('my-tests-tab-completed').click(); await page.wait_for_timeout(1500)
        idt = await page.evaluate("() => { const i = document.querySelector('[data-testid=profile-identity]'); const l = document.querySelector('[data-testid=my-tests-total]'); return i && l ? (l.compareDocumentPosition(i) & 4) > 0 : null; }")
        say(f'{t} identity card below the list', idt, idt)
        await page.get_by_test_id('my-tests-search').fill('TEST_'); await page.wait_for_timeout(1500)
        say(f'{t} search works', 'q=TEST_' in page.url and await page.get_by_test_id('my-tests-error').count() == 0, page.url)
        await page.get_by_test_id('my-tests-search').fill(''); await page.wait_for_timeout(1500)
        boxes = page.locator('[data-testid^=compare-select-], input[type=checkbox]')
        print(t, 'compare checkboxes', await boxes.count())
        await noscroll(page, f'{t} my tests'); await shot('my_tests', True)
        print(t, 'bad api', [b for b in bad if '/collect/' not in b[1] and '/dream' not in b[1]][:8], 'logs', [l for l in logs if '403' not in l and '503' not in l][:5])
    except Exception as e:  # noqa: BLE001
        say(f'{t} walk crashed', False, e); await shot('crash')
    finally:
        await br.close()


async def main():
    sizes = sys.argv[1:] or ['mob', 'desk']
    async with async_playwright() as pw:
        for s in sizes:
            await walk(pw, s)
    print(f'TOTAL {sum(R)}/{len(R)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
