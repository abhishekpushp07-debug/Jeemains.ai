"""TEST-ONLY T1 extension of the charan-11 UI walk (iteration 292) on c11_bridge291 (127.0.0.1:8801): Rank X details per exam, bad marks,
exam switch, handover, Compare max 3; Cut off toggle/shortlist/ready line; Matched page + analysis; Misfire kinds; owner Wapas lo / Publish / card.
Run: BRIDGE_OUT=/root/p2/uibridge291 BRIDGE_PORT=8801 python -u tests/t1_ui_c11_ext292.py
"""
import asyncio, json, os, sys
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge291'); os.environ.setdefault('BRIDGE_PORT', '8801')
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, quiet  # noqa: E402

R = []
SID = '2027-01-22-s1'
SS = '/root/p2/uibridge291'
SW = "() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]"


def check(name, ok, detail=''):
    R.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


async def step(name, fn):
    try:
        out = await fn()
        check(name, out is True, out)
    except Exception as e:  # noqa: BLE001
        check(name, False, repr(e)[:300])


async def tid(page, t, timeout=15000):
    loc = page.get_by_test_id(t).first
    await loc.wait_for(timeout=timeout)
    return loc


async def nowide(page, size, tag):
    if size == 'mob':
        sw, cw = await page.evaluate(SW)
        check(f'{size} {tag}: document scrollWidth <= clientWidth', sw <= cw + 1, (sw, cw))


async def rank_x(page, size, reqs):
    await page.goto(BASE + '/rank')
    await (await tid(page, 'rank-tool-x')).click()
    await tid(page, 'xr-marks')

    async def bad_marks():
        await (await tid(page, 'xr-marks')).fill('999')
        n = len([u for u in reqs if '/rank/x/adv/estimate' in u])
        await (await tid(page, 'xr-show')).click()
        e = await (await tid(page, 'xr-input-error', 5000)).inner_text()
        await page.wait_for_timeout(600)
        sent = len([u for u in reqs if '/rank/x/adv/estimate' in u]) - n
        return ('360' in e and sent == 0) or (e, sent)
    await step(f'{size} X Adv: 999 marks -> xr-input-error, no request', bad_marks)

    cat = {}

    async def adv_save():
        chips = page.locator('[data-testid^="xr-cat-"]')
        cat['adv'] = await chips.nth(1).get_attribute('data-testid')
        await chips.nth(1).click()
        await (await tid(page, 'xr-marks')).fill('180')
        await (await tid(page, 'xr-show')).click()
        await tid(page, 'xr-rank')
        notes = await (await tid(page, 'xr-notes')).inner_text()
        return 'guarantee nahi' in notes or notes
    await step(f'{size} X Adv: pick category + 180 -> answer with "guarantee nahi"', adv_save)

    async def switch_wb():
        await (await tid(page, 'x-exam-wb')).click()
        await tid(page, 'xr-marks')
        card = await page.get_by_test_id('xr-card').count()
        marks = await (await tid(page, 'xr-marks')).input_value()
        home, tfw = await page.get_by_test_id('xr-home').count(), await page.get_by_test_id('xr-tfw').count()
        return (card == 0 and marks == '' and home == 1 and tfw == 1) or dict(card=card, marks=marks, home=home, tfw=tfw)
    await step(f'{size} X switch to WBJEE: no old Adv answer, own empty marks, domicile + TFW chips', switch_wb)

    async def wb_run():
        await (await tid(page, 'xr-marks')).fill('120')
        await (await tid(page, 'xr-show')).click()
        await tid(page, 'xr-sources-2')
        head = await (await tid(page, 'xr-card')).inner_text()
        return ('WBJEE' in head.upper() or 'WEST' in head.upper() or 'WB' in head.upper()) or head[:120]
    await step(f'{size} X WBJEE: 3 analyses, heading is WBJEE', wb_run)

    async def back_adv():
        await (await tid(page, 'x-exam-adv')).click()
        await tid(page, 'xr-marks')
        await page.wait_for_timeout(500)
        return (await page.get_by_test_id('xr-sources').count() == 0 and await page.get_by_test_id('xr-card').count() == 0) or 'WB answer still shown under Adv'
    await step(f'{size} X back to Adv: WB answer never shown under Adv', back_adv)

    async def persist():
        ls = await page.evaluate("() => [localStorage.getItem('rank.x.adv.v1'), localStorage.getItem('rank.x.wb.v1')]")
        adv, wb = json.loads(ls[0] or '{}'), json.loads(ls[1] or '{}')
        await page.reload()
        await (await tid(page, 'rank-tool-x')).click()
        m = await (await tid(page, 'xr-marks')).input_value()
        on = await (await tid(page, cat['adv'])).get_attribute('aria-pressed') or await (await tid(page, cat['adv'])).get_attribute('class')
        await (await tid(page, 'x-exam-wb')).click()
        await page.wait_for_timeout(400)
        mw = await (await tid(page, 'xr-marks')).input_value()
        return (adv.get('marks') == '180' and wb.get('marks') == '120' and adv.get('category') != wb.get('category') and m == '180' and mw == '120'
                and ('true' in str(on) or 'on' in str(on))) or dict(adv=adv, wb=wb, m=m, mw=mw, on=on)
    await step(f'{size} X details survive reload per exam, two exams do not share', persist)

    async def handover():
        await (await tid(page, 'x-exam-adv')).click()
        await (await tid(page, 'xr-show')).click()
        await (await tid(page, 'xr-colleges')).click()
        await tid(page, 'xc-seat-0')
        v = await (await tid(page, 'xc-marks')).input_value()
        return v == '180' or v
    await step(f'{size} X "xr-colleges" hands 180 to the Colleges tool', handover)

    async def compare():
        await (await tid(page, 'x-tool-compare')).click()
        await (await tid(page, 'xcmp-add')).click()
        await tid(page, 'xcmp-sheet-hit-0')
        hits = await page.locator('[data-testid^="xcmp-sheet-hit-"]').count()
        for i in range(min(hits, 4)):
            await page.get_by_test_id(f'xcmp-sheet-hit-{i}').click()
        print('   compare picker offers', hits, 'colleges')
        await page.keyboard.press('Escape')
        await page.wait_for_timeout(700)
        n3, add = await page.locator('[data-testid^="xcmp-remove-"]').count(), await page.get_by_test_id('xcmp-add').count()
        await tid(page, 'xcmp-head-2')
        await (await tid(page, 'xcmp-remove-0')).click()
        n2 = await page.locator('[data-testid^="xcmp-remove-"]').count()
        await (await tid(page, 'xcmp-remove-0')).click()
        need = await page.get_by_test_id('xcmp-need').count()
        table = await page.get_by_test_id('xcmp-table').count()
        return (n3 == 3 and add == 0 and n2 == 2 and need == 1 and table == 0) or dict(n3=n3, add=add, n2=n2, need=need, table=table)
    await step(f'{size} X compare: max 3, remove one, under 2 -> xcmp-need', compare)
    await nowide(page, size, 'X compare')


async def cutoff(page, size):
    await page.goto(BASE + '/rank')
    await (await tid(page, 'rank-tool-cutoff')).click()
    await (await tid(page, 'cut-pick')).click()
    await (await tid(page, 'cut-pick-sheet-hit-0')).click()

    async def trend():
        t0 = await tid(page, 'cut-row-0-trend')
        c0 = await t0.evaluate("e => getComputedStyle(e).color")
        c1 = await (await tid(page, 'cut-row-1-trend')).evaluate("e => getComputedStyle(e).color")
        import re
        rgb = lambda c: [float(x) for x in re.findall(r'[\d.]+', c)[:3]]  # noqa: E731
        red = lambda c: (lambda v: v[0] > v[1] and v[0] > v[2])(rgb(c))  # noqa: E731
        green = lambda c: (lambda v: v[1] > v[0] and v[1] >= v[2])(rgb(c))  # noqa: E731
        print('   trend colours', c0, c1)
        return (red(c0) and green(c1)) or (c0, c1)
    await step(f'{size} Cut off: harder arrow red, easier green', trend)

    async def toggle():
        b = await tid(page, 'cut-row-1-save')
        t_a = await b.inner_text()
        await b.click(); t_b = await b.inner_text()
        await b.click(); t_c = await b.inner_text()
        await b.click()
        sl = await page.evaluate("() => localStorage.getItem('rank.shortlist.v1')")
        return ('Compare' in t_a and 'Compare mein' in t_b and 'Compare mein' not in t_c and sl and len(json.loads(sl)) >= 1) or (t_a, t_b, t_c, sl)
    await step(f'{size} Cut off: + Compare <-> Compare mein, saved in rank.shortlist.v1', toggle)

    async def ready():
        async with page.expect_download(timeout=20000) as dl:
            await (await tid(page, 'cut-pdf')).click()
        name = (await dl.value).suggested_filename
        await tid(page, 'cut-pdf-ready')
        await (await tid(page, 'cut-pick')).click()
        await tid(page, 'cut-pick-sheet-hit-0')
        n = await page.locator('[data-testid^="cut-pick-sheet-hit-"]').count()
        if n < 2:
            await page.keyboard.press('Escape'); await page.wait_for_timeout(500)
            return (name, 'only one college in the bridge list; college change not testable')
        await page.get_by_test_id('cut-pick-sheet-hit-1').click()
        await page.wait_for_timeout(1500)
        gone = await page.get_by_test_id('cut-pdf-ready').count()
        return (name == 'JEELIVE-cutoff-jee-college-TEST.pdf' and gone == 0) or (name, gone)
    await step(f'{size} Cut off: "taiyaar" line clears when the college changes', ready)

    async def ready_score():
        async with page.expect_download(timeout=20000):
            await (await tid(page, 'cut-pdf')).click()
        await tid(page, 'cut-pdf-ready')
        lv = page.locator('[data-testid^="cut-level-"]')
        await lv.nth(1).click(); await page.wait_for_timeout(1200)
        after_level = await page.get_by_test_id('cut-pdf-ready').count()
        await (await tid(page, 'cut-score-input')).fill('150')
        await (await tid(page, 'cut-apply')).click()
        await page.wait_for_timeout(2000)
        after_score = await page.get_by_test_id('cut-pdf-ready').count()
        label = await (await tid(page, 'cut-pdf')).inner_text()
        async with page.expect_download(timeout=20000):
            await (await tid(page, 'cut-pdf')).click()
        await tid(page, 'cut-pdf-ready')
        lv2 = page.locator('[data-testid^="cut-level-"]')
        if await lv2.count() > 1:
            await lv2.nth(0).click(); await page.wait_for_timeout(1500)
        after_level2 = await page.get_by_test_id('cut-pdf-ready').count() if await lv2.count() > 1 else 'n/a (no level chips with a score)'
        print('   ready after level chip (no score):', after_level, '| after score apply:', after_score, '| after level chip with score:', after_level2, '| label:', label)
        return (after_score == 0 and 'Eligible list ki PDF' in label) or dict(after_level=after_level, after_score=after_score, after_level2=after_level2, label=label)
    await step(f'{size} Cut off: "taiyaar" line clears when the chip/score changes', ready_score)

    async def wa():
        b = await tid(page, 'cut-pdf-wa')
        bg = await b.evaluate("e => getComputedStyle(e).backgroundColor")
        pops = []
        page.context.on('page', lambda p: pops.append(p.url))
        async with page.expect_download(timeout=20000) as dl:
            await b.click()
        await page.wait_for_timeout(800)
        import re
        v = [float(x) for x in re.findall(r'[\d.]+', bg)[:3]]
        return (v[1] > v[0] and v[1] > v[2] and (await dl.value).suggested_filename.endswith('.pdf')) or (bg, pops)
    await step(f'{size} Cut off: green "PDF WhatsApp" downloads the PDF (no share API on desktop)', wa)

    async def in_compare():
        await page.goto(BASE + '/rank')
        await (await tid(page, 'rank-tool-compare')).click()
        await page.wait_for_timeout(1500)
        body = await page.locator('main').inner_text()
        return ('Saved' in body or 'saved' in body) or body[:300]
    await step(f'{size} College compare tool shows the saved shortlist', in_compare)
    if size == 'desk':
        await page.screenshot(path=SS + '/t1_compare_desk.png', quality=40, type='jpeg')
    await nowide(page, size, 'Cut off/Compare')


async def matched(page, size):
    await page.goto(BASE + '/matched')

    async def page1():
        await tid(page, 'matched-student-page')
        s = await (await tid(page, 'matched-tab-shifts')).inner_text()
        m = await (await tid(page, 'matched-tab-mocks')).inner_text()
        await tid(page, 'matched-shift-card-' + SID)
        c = await (await tid(page, 'matched-shift-count-' + SID)).inner_text()
        return (any(ch.isdigit() for ch in s) and any(ch.isdigit() for ch in m) and '2' in c) or (s, m, c)
    await step(f'{size} /matched: tabs with counts, shift card with count', page1)
    await nowide(page, size, '/matched')
    await page.goto(BASE + '/matched/' + SID)

    async def shift():
        await tid(page, 'matched-attempt-all')
        items = await page.locator('[data-testid^="matched-item-"]').count()
        ours = await page.locator('[data-testid^="matched-ours-"]').count()
        tags = page.locator('[data-testid^="matched-tag-"]')
        tt = [(await tags.nth(i).inner_text()).lower() for i in range(await tags.count())]
        return (items >= 2 and ours >= 1 and any('100% match' in x for x in tt)) or (items, ours, tt)
    await step(f'{size} /matched/{SID}: items, ours, "100% match" tag, Attempt all', shift)
    if size == 'desk':
        await page.screenshot(path=SS + '/t1_matched_shift_desk.png', quality=40, type='jpeg')
    await nowide(page, size, '/matched/shift')

    async def analysis():
        d = await page.evaluate("() => fetch('/api/my/tests?tab=completed&page=1', {credentials: 'include'}).then(r => r.json())")
        items = (d.get('data') or d).get('items') or []
        hit = next((x for x in items if x.get('test_kind') == 'matched'), None)
        if not hit:
            return ('no matched in My Tests', [(x.get('title'), x.get('test_kind')) for x in items][:5])
        aid = hit.get('attempt_id') or hit.get('id')
        await page.goto(f'{BASE}/results/{aid}')
        await (await tid(page, 'result-view-rank', 25000)).click()
        norank = await (await tid(page, 'result-matched-no-rank')).inner_text()
        print('   matched rank view:', norank[:80].replace('\n', ' '))
        await (await tid(page, 'result-view-solutions')).click()
        await tid(page, 'result-solutions-panel', 25000)
        panel = page.locator('[data-testid^="solution-matched-"]:not([data-testid*="-q-"])')
        nav = page.locator('[data-testid="solution-question-navigation"] button')
        for i in range(await nav.count()):
            if await panel.count():
                break
            await nav.nth(i).click(); await page.wait_for_timeout(800)
        n = await panel.count()
        txt = await panel.first.inner_text() if n else ''
        rank = await page.locator('[data-testid*="leaderboard"], [data-testid*="rank-card"], [data-testid*="dream-meter"]').count()
        opts = await panel.first.locator('[data-testid*="option"]').count() if n else -1
        print('   matched panel options inside:', opts)
        return (n >= 1 and 'HAMARA QUESTION' in txt.upper() and rank == 0) or dict(aid=aid, n=n, txt=txt[:150], rank=rank,
                                                                                  tids=await page.evaluate("() => [...document.querySelectorAll('[data-testid*=tab]')].map(e => e.dataset.testid).slice(0, 12)"))
    await step(f'{size} matched shift paper: My Tests kind matched; Solutions show HAMARA QUESTION panel, no rank/leaderboard', analysis)
    if size == 'desk':
        await page.screenshot(path=SS + '/t1_matched_solution_desk.png', quality=40, type='jpeg')


async def misfire(page, size, bad):
    await page.goto(BASE + '/misfire')

    async def kinds():
        await tid(page, 'misfire-kind-all')
        await tid(page, 'misfire-list')
        await page.locator('[data-testid^="misfire-item-"]').first.wait_for(timeout=15000)
        IT = '[data-testid="misfire-list"] > [data-testid^="misfire-item-"], [data-testid="misfire-list"] > * > [data-testid^="misfire-item-"]'
        all_n = await page.locator(IT).count()
        await (await tid(page, 'misfire-kind-matched')).click()
        await page.wait_for_timeout(1500)
        m_n = await page.locator(IT).count()
        await (await tid(page, 'misfire-kind-chapter')).click()
        await page.wait_for_timeout(1500)
        c_n = await page.locator(IT).count()
        return (m_n >= 1 and c_n >= 1 and m_n <= all_n and c_n <= all_n and m_n + c_n <= all_n) or dict(all=all_n, matched=m_n, chapter=c_n)
    await step(f'{size} Misfire: kind chips narrow the list', kinds)

    async def tab_reset():
        tabs = page.locator('[data-testid^="misfire-tab-"]')
        names = [await tabs.nth(i).get_attribute('data-testid') for i in range(await tabs.count())]
        if len(names) < 2:
            return ('tabs', names)
        await tabs.nth(1).click(); await page.wait_for_timeout(800); await tabs.nth(0).click(); await page.wait_for_timeout(1200)
        k = page.get_by_test_id('misfire-kind-all')
        on = (await k.get_attribute('aria-pressed')) or (await k.get_attribute('class'))
        return ('true' in str(on) or 'on' in str(on) or 'active' in str(on)) or (names, on)
    await step(f'{size} Misfire: switching tab resets the kind to all', tab_reset)

    async def waiting():
        w = page.get_by_test_id('misfire-waiting')
        if not await w.count():
            return 'no misfire-waiting shown (bridge may have none queued)'
        t = await w.first.inner_text()
        return ('jud rahe hain' in t and 'intezaar' in t) or t
    await step(f'{size} Misfire: waiting line text', waiting)
    await page.wait_for_timeout(1000)
    check(f'{size} Misfire: no 404 on a question picture', not [b for b in bad if '/asset' in b[1]], [b for b in bad if '/asset' in b[1]][:3])
    await nowide(page, size, '/misfire')


async def owner(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    try:
        await page.goto(BASE + '/super-admin/matched?tab=students')
        row = await tid(page, 'matched-students-shift-TEST_N1')
        txt = await row.inner_text()
        check(f'{size} owner: shift row shows the ready count', any(ch.isdigit() for ch in txt), txt[:200])
        await (await tid(page, 'matched-students-takeback-TEST_N1')).click()
        conf = page.get_by_role('button', name='Wapas lo')
        await page.wait_for_timeout(500)
        if await page.get_by_test_id('matched-students-publish-TEST_N1').count() == 0 and await conf.count() > 1:
            await conf.last.click()
        ok = await tid(page, 'matched-students-publish-TEST_N1')
        check(f'{size} owner: Wapas lo -> Publish shows', bool(ok))
        pub = await page.evaluate("() => fetch('/api/matched', {credentials: 'include'}).then(r => r.json())")
        check(f'{size} public /api/matched hides the taken-back shift', SID not in json.dumps(pub), json.dumps(pub)[:300])
        await (await tid(page, 'matched-students-publish-TEST_N1')).click()
        await page.wait_for_timeout(500)
        cb = page.get_by_role('button', name='Publish')
        if await page.get_by_test_id('matched-students-takeback-TEST_N1').count() == 0 and await cb.count() > 1:
            await cb.last.click()
        await tid(page, 'matched-students-takeback-TEST_N1')
        pub = await page.evaluate("() => fetch('/api/matched', {credentials: 'include'}).then(r => r.json())")
        check(f'{size} Publish brings the shift back on /api/matched', SID in json.dumps(pub), json.dumps(pub)[:300])
        await tid(page, 'matched-students-mock-matched-mock-01')
        card = await tid(page, 'matched-students-card')
        ct = await card.inner_text()
        check(f'{size} owner: card switch auto/on/off', all(w in ct.lower() for w in ('auto', 'on', 'off')), ct[:200])
        await nowide(page, size, 'owner Students tak')
        check(f'{size} owner: no page error, no 5xx', not [x for x in logs if 'PAGEERROR' in x] and not [b for b in bad if b[0] >= 500], (logs[:3], bad[:3]))
    except Exception as e:  # noqa: BLE001
        check(f'{size} owner flow', False, repr(e)[:300])
    await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            br, page, bad, logs = await open_as(pw, 'student', size)
            reqs = []
            page.on('request', lambda r: reqs.append(r.url) if '/api/' in r.url else None)
            await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
            only = os.environ.get('ONLY', 'rank_x,cutoff,matched,misfire').split(',')
            parts = {'rank_x': lambda: rank_x(page, size, reqs), 'cutoff': lambda: cutoff(page, size), 'matched': lambda: matched(page, size), 'misfire': lambda: misfire(page, size, bad)}
            for part in [parts[k] for k in only if k in parts]:
                try:
                    await part()
                except Exception as e:  # noqa: BLE001
                    check(f'{size} part ran', False, repr(e)[:300])
            r = await page.evaluate("() => fetch('/api/admin/matched-students', {credentials: 'include'}).then(r => r.status)")
            check(f'{size} student gets 403 on /api/admin/matched-students', r == 403, r)
            qb, ql = quiet(bad, logs)
            check(f'{size} student: no page error', not [x for x in ql if 'PAGEERROR' in x], ql[:5])
            check(f'{size} student: no 5xx (except dream)', not [b for b in qb if b[0] >= 500], qb[:8])
            print('   4xx seen:', sorted(set(qb))[:12])
            await br.close()
            if 'owner' in os.environ.get('ONLY', 'owner'):
                await owner(pw, size)
    f = [r for r in R if not r[1]]
    print(f'UITOTAL {len(R)} PASS {len(R) - len(f)} FAIL {len(f)}')

asyncio.run(main())
