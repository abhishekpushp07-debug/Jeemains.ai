"""TEST-ONLY T1 iteration 323 browser walk (Phase 5A "poori PDF, AI se"): Super Admin › High chance › Physics on the isolated bridge
(tests/hc_bridge277.py, stand-in AI: 3 MCQs key B per page, chapter Kinematics). One upload button, row states, result, message,
no old machine links, list chapter, Hatao counts / Haan hatao / Wapas lao, overflow at 1920 and 390. Run via tests/runners/hc_ui_whole_t1_323.sh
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

SS = '/app/.screenshots/ui323'; os.makedirs(SS, exist_ok=True)
PANEL = '[data-testid="hc-admin-subject-physics"] '
N = int(os.environ.get('T1_PAGES', '1')); Q = 3 * N


def pdf(pages):
    import fitz
    import uuid
    doc = fitz.open()
    for i in range(pages):
        doc.new_page().insert_text((60, 80), f'TEST T1 323 page {i + 1} ' + uuid.uuid4().hex)
    raw = doc.tobytes()
    doc.close()
    return raw


async def listed(page):
    return await page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)').count()


async def walk(pw, size, state):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    G = page.get_by_test_id
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        txt = await P('hc-admin-machine').inner_text()
        say(f'{size}: TWO upload buttons (Machine se kaato, AI se padho), old Chapter-wise/Mock-wise gone', await P('hc-admin-upload-machine').count() == 1
            and await P('hc-admin-upload-ai').count() == 1 and await P('hc-admin-upload-file').count() == 1
            and await P('hc-admin-kind-chapters').count() == 0 and await P('hc-admin-kind-mocks').count() == 0, txt[:200])
        say(f'{size}: text says the owner chooses, questions join the list directly', 'chunaav aapka' in txt and 'Machine se kaato' in txt and 'AI se padho' in txt
            and 'seedha' in txt and 'list mein judenge' in txt, txt[:200])
        await P('hc-admin-machine').scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/{size}_panel.jpg', quality=40, type='jpeg')
        if not state.get('bid'):
            before = await listed(page)
            await P('hc-admin-upload-file').set_input_files({'name': 'TEST_T1_323_whole.pdf', 'mimeType': 'application/pdf', 'buffer': pdf(N)})
            states, bid = [], ''
            for i in range(150):
                rows = page.locator(PANEL + '[data-testid^="hc-admin-book-state-"]')
                if await rows.count():
                    bid = bid or (await rows.first.get_attribute('data-testid')).replace('hc-admin-book-state-', '')
                    s = await P('hc-admin-book-state-' + bid).inner_text()
                    if not states or states[-1] != s:
                        states.append(s)
                        row = await P('hc-admin-book-' + bid).inner_text()
                        state.setdefault('rows', []).append(row)
                        print('STATE', s, '| ROW', row.replace('\n', ' ')[:250], flush=True)
                        if s == 'AI padh raha hai':
                            await page.screenshot(path=f'{SS}/{size}_reading.jpg', quality=40, type='jpeg')
                    if s == 'List mein jud gaye':
                        break
                await page.wait_for_timeout(400)
                if i % (3 if N > 1 else 25) == (2 if N > 1 else 24):
                    await P('hc-admin-refresh').click()
            state['bid'] = bid
            print('STATES SEEN', states, flush=True)
            say(f'{size}: row reached "List mein jud gaye"', bool(states) and states[-1] == 'List mein jud gaye', states)
            print('INFO "AI padh raha hai" seen on the way (timing only, not counted):', 'AI padh raha hai' in states, flush=True)
            say(f'{size}: the row never showed the machine\'s English messages while waiting', not any(
                x in r for r in state.get('rows', []) for x in ('Transfer complete', 'Original received', 'Validating')), state.get('rows', [])[:2])
            row = await P('hc-admin-book-' + bid).inner_text()
            res = await P('hc-admin-book-result-' + bid).inner_text() if await P('hc-admin-book-result-' + bid).count() else ''
            msg = await P('hc-admin-book-message-' + bid).inner_text() if await P('hc-admin-book-message-' + bid).count() else ''
            print('ROW', row, '| RESULT', res, '| MSG', msg, flush=True)
            say(f'{size}: row shows 1/1 page', f'{N}/{N} page' in row, row[:200])
            say(f'{size}: result "3 sawaal mile · 3 list mein"', f'{Q} sawaal mile · {Q} list mein' in res, res)
            say(f'{size}: finished row says its counts once (no repeated message line)', not msg and row.count('sawaal mile') == 1, (row[:200], msg))
            say(f'{size}: no Pages/Chapters link, no Test banao, no Saare tests list mein jodo', await P('hc-admin-book-open-' + bid).count() == 0
                and await P('hc-admin-book-make-' + bid).count() == 0 and await P('hc-add-all-' + bid).count() == 0
                and 'Saare tests' not in row and 'Pages' not in row)
            say(f'{size}: red Hatao on row', await P('hc-remove-book-' + bid).count() == 1)
            after = await listed(page)
            say(f'{size}: 3 new sawaal in list', after == before + Q, (before, after))
            mine = page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)', has_text='TEST_T1_323_whole')
            chs = [await mine.nth(k).locator('small').first.inner_text() for k in range(await mine.count())]
            print('ITEMS', chs, flush=True)
            say(f'{size}: the 3 list rows carry chapter Kinematics and key B', len(chs) == Q and all(c.startswith('Kinematics') and 'key B' in c for c in chs), chs)
            await P('hc-admin-book-' + bid).scroll_into_view_if_needed()
            await page.screenshot(path=f'{SS}/{size}_done.jpg', quality=40, type='jpeg')
        bid = state['bid']
        if bid and await P('hc-admin-book-' + bid).count():
            full = await listed(page)
            await P('hc-remove-book-' + bid).click()
            await G('hc-remove-confirm-book-' + bid).wait_for(timeout=15000)
            t, q = await G('hc-remove-confirm-tests').inner_text(), await G('hc-remove-confirm-questions').inner_text()
            say(f'{size}: confirm counts 0 tests, 3 sawaal', t.startswith('0') and q.startswith(str(Q)), (t, q))
            await page.screenshot(path=f'{SS}/{size}_confirm.jpg', quality=40, type='jpeg')
            await G('hc-remove-confirm-yes').click(); await page.wait_for_timeout(2500)
            say(f'{size}: Haan hatao removes the row and its 3 sawaal', await P('hc-admin-book-' + bid).count() == 0 and await listed(page) == full - Q, await listed(page))
            await P('hc-removed-toggle').click(); await page.wait_for_timeout(500)
            await overflow(page, f'{size} removed area')
            await P('hc-restore-book-' + bid).click(); await page.wait_for_timeout(2500)
            say(f'{size}: Wapas lao brings row and 3 sawaal back', await P('hc-admin-book-' + bid).count() == 1 and await listed(page) == full, await listed(page))
            row_box = await P('hc-admin-book-' + bid).bounding_box()
            vw = await page.evaluate('document.documentElement.clientWidth')
            say(f'{size}: book row fits the width', row_box and row_box['x'] >= 0 and row_box['x'] + row_box['width'] <= vw + 1, (row_box, vw))
            await P('hc-admin-book-' + bid).scroll_into_view_if_needed()
            await page.screenshot(path=f'{SS}/{size}_restored.jpg', quality=40, type='jpeg')
        await overflow(page, f'{size} hc panel')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say(f'{size}: no failed API calls', not b, b)
    finally:
        await br.close()


async def main():
    state = {}
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            try:
                await walk(pw, size, state)
            except Exception as e:  # noqa: BLE001
                say(f'walk {size}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
