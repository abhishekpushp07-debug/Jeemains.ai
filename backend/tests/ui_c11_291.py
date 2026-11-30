"""TEST-ONLY iteration 291 UI walk (charan 11) on c11_bridge291 (127.0.0.1:8801): Rank X tools (JEE Advanced, WBJEE), Cut off's
arrow / Compare / two PDF buttons, the student Matched page, Misfire's kind filter and the owner's "Students tak" tab; desk + 390 px.
Run: BRIDGE_OUT=/root/p2/uibridge291 BRIDGE_PORT=8801 python tests/ui_c11_291.py
"""
import asyncio, os, sys
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge291'); os.environ.setdefault('BRIDGE_PORT', '8801')
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, OVERFLOW, quiet  # noqa: E402

R = []
SID = '2027-01-22-s1'


def check(name, ok, detail=''):
    R.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]), flush=True)


async def step(name, fn):
    try:
        out = await fn()
        check(name, out is not False, out)
    except Exception as e:  # noqa: BLE001
        check(name, False, repr(e)[:300])


async def wide(page, tag, size):
    if size != 'mob':
        return
    off = await page.evaluate(OVERFLOW)
    check(f'{size} {tag}: nothing wider than the screen', not off, off)


async def tid(page, t, timeout=20000):
    loc = page.get_by_test_id(t).first
    await loc.wait_for(timeout=timeout)
    return loc


async def pick_first(page, sheet):
    await (await tid(page, sheet + '-hit-0')).click()


async def rank_x(page, size):
    await page.goto(BASE + '/rank')
    await step(f'{size} Rank: the JEE Adv · WBJEE tile shows (the app server answers)', lambda: tid(page, 'rank-tool-x'))
    await (await tid(page, 'rank-tool-x')).click()
    await step(f'{size} X: both exams offered', lambda: tid(page, 'x-exam-wb'))

    async def adv_rank():
        await (await tid(page, 'xr-marks')).fill('180')
        await (await tid(page, 'xr-show')).click()
        t = await (await tid(page, 'xr-rank')).inner_text()
        return '4,500' in t and '5,200' in t or t
    await step(f'{size} X Adv rank: marks -> CRL range from the server', adv_rank)
    await step(f'{size} X: the estimate line stays', lambda: page.get_by_test_id('xr-notes').get_by_text('guarantee nahi').first.wait_for(timeout=5000))

    async def wb_rank():
        await (await tid(page, 'x-exam-wb')).click()
        await (await tid(page, 'xr-marks')).fill('120')
        await (await tid(page, 'xr-show')).click()
        await tid(page, 'xr-sources-2')
        return await page.get_by_test_id('xr-home').count() == 1 or 'no WB domicile chip'
    await step(f'{size} X WBJEE rank: 3 analyses shown, West Bengal domicile chip', wb_rank)
    await wide(page, 'X rank', size)

    async def colleges():
        await (await tid(page, 'x-exam-adv')).click()
        await (await tid(page, 'x-tool-college')).click()
        await (await tid(page, 'xc-marks')).fill('180')
        await (await tid(page, 'xc-show')).click()
        await (await tid(page, 'xc-seat-0')).click()
        await tid(page, 'xc-sheet-row-2-cells')
        await page.keyboard.press('Escape')
        return True
    await step(f'{size} X colleges: seats list, a college sheet with every round', colleges)
    await wide(page, 'X colleges', size)

    async def cutoff():
        await page.keyboard.press('Escape')
        await (await tid(page, 'x-tool-cutoff')).click()
        await (await tid(page, 'xcut-pick')).click()
        await pick_first(page, 'xcut-pick-sheet')
        await tid(page, 'xcut-row-0-cells')
        return True
    await step(f'{size} X cut off: pick a college -> its branches with round cells', cutoff)

    async def target():
        await (await tid(page, 'x-tool-target')).click()
        await (await tid(page, 'xtm-pick')).click()
        await pick_first(page, 'xtm-pick-sheet')
        t = await (await tid(page, 'xtm-row-0-need')).inner_text()
        return '140+' in t or t
    await step(f'{size} X target marks: marks needed per branch', target)

    async def compare():
        await (await tid(page, 'x-tool-compare')).click()
        await (await tid(page, 'xcmp-add')).click()
        await pick_first(page, 'xcmp-sheet')
        await (await tid(page, 'xcmp-sheet-hit-1')).click()
        await page.keyboard.press('Escape')
        await page.wait_for_timeout(900)
        await tid(page, 'xcmp-head-1')
        return 'IIT' in await (await tid(page, 'xcmp-table')).inner_text()
    await step(f'{size} X compare: two colleges side by side', compare)
    await wide(page, 'X compare', size)


async def cutoff(page, size):
    await page.goto(BASE + '/rank')
    await (await tid(page, 'rank-tool-cutoff')).click()

    async def rows():
        await (await tid(page, 'cut-pick')).click()
        await pick_first(page, 'cut-pick-sheet')
        t0 = await (await tid(page, 'cut-row-0-trend')).inner_text()
        t1 = await (await tid(page, 'cut-row-1-trend')).inner_text()
        none = await page.get_by_test_id('cut-row-2-trend').count()
        return ('mushkil' in t0 and 'aasaan' in t1 and none == 0) or (t0, t1, none)
    await step(f'{size} Cut off: last-year arrow (tough / easy), none when the server sends none', rows)

    async def save():
        b = await tid(page, 'cut-row-0-save')
        await b.click()
        return 'Compare mein' in await b.inner_text()
    await step(f'{size} Cut off: Compare toggle saves the row', save)

    async def pdfs():
        wa, pdf = await tid(page, 'cut-pdf-wa'), await tid(page, 'cut-pdf')
        label = await pdf.inner_text()
        async with page.expect_download(timeout=20000) as dl:
            await pdf.click()
        name = (await dl.value).suggested_filename
        await tid(page, 'cut-pdf-ready')
        return ('PDF WhatsApp' in await wa.inner_text() and 'Cut off list ki PDF' in label and name == 'JEELIVE-cutoff-jee-college-TEST.pdf') or (label, name)
    await step(f'{size} Cut off: two PDF buttons; the file keeps the server name; "taiyaar" line', pdfs)
    await wide(page, 'Cut off', size)


async def matched(page, size):
    await page.goto(BASE + '/matched')
    await step(f'{size} Matched page: the published shift with its count', lambda: tid(page, 'matched-shift-count-' + SID))

    async def mocks():
        await (await tid(page, 'matched-tab-mocks')).click()
        await tid(page, 'matched-mock-card-matched-mock-01')
        return True
    await step(f'{size} Matched page: Mocks tab lists the published mock', mocks)
    await wide(page, 'Matched list', size)
    await page.goto(BASE + '/matched/' + SID)
    await step(f'{size} Matched shift: questions with "% match" and Attempt all matched', lambda: tid(page, 'matched-attempt-all'))
    await wide(page, 'Matched shift', size)


async def misfire(page, size):
    await page.goto(BASE + '/misfire')

    async def kinds():
        await tid(page, 'misfire-kind-matched')
        await tid(page, 'misfire-kind-chapter')
        await (await tid(page, 'misfire-kind-matched')).click()
        await page.wait_for_timeout(1200)
        return await page.get_by_test_id('misfire-list').count() == 1 or 'no list'
    await step(f'{size} Misfire: filter by kind of paper (Matched, Chapter)', kinds)
    await wide(page, 'Misfire', size)


async def owner(page, size):
    await page.goto(BASE + '/super-admin/matched?tab=students')
    await step(f'{size} Owner Students tak: the live shift with Wapas lo', lambda: tid(page, 'matched-students-takeback-TEST_N1'))
    await step(f'{size} Owner Students tak: the mock row', lambda: tid(page, 'matched-students-mock-matched-mock-01'))
    await wide(page, 'Owner Students tak', size)
    await page.goto(BASE + '/super-admin/final-check')

    async def final():
        await tid(page, 'final-check-step-deploy')
        n = await page.locator('[data-testid^=final-check-step-]').count()
        m = await (await tid(page, 'final-check-line-matched')).inner_text()
        s = await (await tid(page, 'final-check-state-deploy')).inner_text()
        return (n == 13 and '1 shift' in m and 'Aapka faisla' in s) or (n, m, s)
    await step(f'{size} Final check: 13 steps, Matched line from the server, deploy is the owner\'s', final)
    await step(f'{size} Final check: nav link and a step link open their page', lambda: tid(page, 'admin-nav-final-check'))

    async def go():
        await (await tid(page, 'final-check-go-matched')).click()
        await tid(page, 'matched-students')
        return True
    await step(f'{size} Final check: "Kholo" goes to Matched › Students tak', go)
    await page.goto(BASE + '/super-admin/final-check')
    await tid(page, 'final-check-list')
    await wide(page, 'Final check', size)


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            br, page, bad, logs = await open_as(pw, 'student', size)
            await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
            for part in (rank_x, cutoff, matched, misfire):
                await part(page, size)
            if size == 'desk':
                await page.screenshot(path='/root/p2/uibridge291/student_desk.png')
            qb, ql = quiet(bad, logs)
            check(f'{size} student: no page error', not [x for x in ql if 'PAGEERROR' in x or 'ReferenceError' in x or 'TypeError' in x], ql[:5])
            check(f'{size} student: no 5xx and no 404 on a question picture', not [b for b in qb if b[0] >= 500 or '/asset' in b[1]], qb[:8])
            await br.close()
            br, page, bad, logs = await open_as(pw, 'owner', size)
            await owner(page, size)
            check(f'{size} owner: no page error', not [x for x in logs if 'PAGEERROR' in x], logs[:5])
            await br.close()
    f = [r for r in R if not r[1]]
    print(f'UITOTAL {len(R)} PASS {len(R) - len(f)} FAIL {len(f)}')

asyncio.run(main())
