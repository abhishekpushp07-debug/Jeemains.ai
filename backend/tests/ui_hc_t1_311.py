"""TEST-ONLY T1 iteration 311 browser walk (Pocket 6): Super Admin › High chance, Physics panel. Mock-wise toggle, a small synthetic PDF
through 'PDF upload karo' (main machine), watch the book row and its made private test, then 'List mein jodo'. Desk + 390 px layout checks.
/api routed to tests/hc_bridge277.py (127.0.0.1:8797, isolated DB). Run via tests/runners/hc_ui_t1_311.sh
"""
import asyncio, os, sys, uuid
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge277'); os.environ.setdefault('BRIDGE_PORT', '8797')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as as _open_as, overflow, BASE, say, RESULT  # noqa: E402
import fitz  # noqa: E402

SS = '/app/.screenshots/ui311t1'; os.makedirs(SS, exist_ok=True)
INSTR = ['JEE Main Instructions', 'Duration: 180 minutes', 'Total Questions: 3', 'Correct: +4', 'Wrong: -1', 'Unanswered: 0',
         'All questions are compulsory', 'No worked solutions; answer key only.']


def pdf():
    tag = 'T1UI' + uuid.uuid4().hex[:4]
    qs = [(1, f'{tag}: a ball falls 20 m. Find time.', ['1 s', '2 s', '3 s', '4 s']), (2, f'{tag}: unit of force is', ['joule', 'newton', 'watt', 'pascal']),
          (3, f'{tag}: speed of light order', ['1e3', '1e5', '1e8', '1e10'])]
    doc = fitz.open(); p = doc.new_page(); p.insert_text((40, 60), 'Contents', fontsize=14)
    p.insert_text((40, 90), 'This practice book contains labelled synthetic papers with answer keys.', fontsize=10)
    p = doc.new_page(); p.insert_text((40, 60), 'Mock Test 1', fontsize=14); y = 90
    for line in INSTR:
        p.insert_text((40, y), line, fontsize=11); y += 20
    p = doc.new_page(); p.insert_text((40, 60), 'Physics', fontsize=13); y = 100
    for num, text, opts in qs:
        p.insert_text((40, y), f'Q{num}. {text}', fontsize=11); y += 20
        for lab, o in zip('ABCD', opts):
            p.insert_text((60, y), f'({lab}) {o}', fontsize=11); y += 18
        y += 22
    p = doc.new_page(); p.insert_text((40, 60), 'Answer Key', fontsize=13); y = 100
    for num, ans in ((1, 'B'), (2, 'B'), (3, 'C')):
        p.insert_text((40, y), f'Q{num}. ({ans})', fontsize=11); y += 20
    raw = doc.tobytes(); doc.close()
    return raw


async def open_as(pw, role, size):
    br, page, bad, logs = await _open_as(pw, role, size)
    await page.route('https://tribeapp.pro/**', lambda route: route.fulfill(status=204, body=''))
    return br, page, bad, logs


async def walk(pw, size, do_upload):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    P = lambda t: page.locator('[data-testid="hc-admin-subject-physics"] [data-testid="' + t + '"]')  # noqa: E731
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        say(f'{size}: Physics panel shows PDF upload (main machine) and no old machine link',
            'PDF upload (main machine)' in await page.get_by_test_id('hc-admin-subject-physics').inner_text() and await page.get_by_test_id('hc-admin-machine-open').count() == 0)
        say(f'{size}: Chapter-wise is default', await P('hc-admin-kind-chapters').get_attribute('aria-pressed') == 'true')
        say(f'{size}: empty tests note before any HC PDF', await P('hc-admin-tests-none').count() == 1 or await P('hc-admin-tests').count() == 1)
        await P('hc-admin-machine').scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/{size}_hc_panel.png', quality=40, type='jpeg')
        await overflow(page, f'{size} hc panel')
        if not do_upload:
            return
        await P('hc-admin-kind-mocks').click()
        say(f'{size}: Mock-wise chosen', await P('hc-admin-kind-mocks').get_attribute('aria-pressed') == 'true')
        await P('hc-admin-upload-file').set_input_files({'name': 'TEST_T1_HC_ui.pdf', 'mimeType': 'application/pdf', 'buffer': pdf()})
        seen_progress = False
        for _ in range(40):
            if await P('hc-admin-upload-progress').count():
                seen_progress = True
            if await P('hc-admin-books').count():
                break
            await page.wait_for_timeout(500)
        print('progress seen', seen_progress, flush=True)
        say(f'{size}: the book row appears in the Physics books list', await P('hc-admin-books').count() == 1)
        made = False
        for i in range(45):
            if await P('hc-admin-tests').count():
                made = True
                break
            await page.wait_for_timeout(2000)
            if i % 3 == 2:
                await P('hc-admin-refresh').click()
        rows = await page.evaluate("() => [...document.querySelectorAll('[data-testid=\"hc-admin-subject-physics\"] [data-testid^=\"hc-admin-book-state-\"]')].map(e=>e.textContent)")
        print('BOOK STATES', rows, flush=True)
        await page.screenshot(path=f'{SS}/{size}_hc_after_upload.png', quality=40, type='jpeg')
        say(f'{size}: the machine read/cut the PDF and the private test is listed under Bane hue tests', made, rows)
        bid = await page.evaluate("() => (document.querySelector('[data-testid=\"hc-admin-subject-physics\"] [data-testid^=\"hc-admin-book-open-\"]')||{}).getAttribute?.('href')")
        say(f'{size}: mock-wise book opens /super-admin/upload?book=', bool(bid) and '/super-admin/upload?book=' in bid, bid)
        if made:
            add = page.locator('[data-testid="hc-admin-subject-physics"] [data-testid^="hc-admin-test-add-"]').first
            before = await P('hc-admin-list').locator('li').count() if await P('hc-admin-list').count() else 0
            await add.click(); await page.wait_for_timeout(3000)
            after = await P('hc-admin-list').locator('li').count()
            say(f'{size}: List mein jodo adds the 3 questions to Physics list and the button goes away', after == before + 3
                and await page.locator('[data-testid="hc-admin-subject-physics"] [data-testid^="hc-admin-test-add-"]').count() == 0, (before, after))
            await page.screenshot(path=f'{SS}/{size}_hc_joined.png', quality=40, type='jpeg')
        await overflow(page, f'{size} hc after upload')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: no failed API calls', not b, b)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size, up in (('desk', True), ('mob', False)):
            try:
                await walk(pw, size, up)
            except Exception as e:  # noqa: BLE001
                say(f'walk {size}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
