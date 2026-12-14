"""TEST-ONLY iteration 324 browser walk (new Phase 1 "Machine se kaato" + two buttons): Super Admin › High chance › Physics on the
isolated bridge (tests/hc_bridge277.py, stand-in AI: 3 MCQs key B per page, chapter Kinematics). Desk: pick "Machine se kaato" with a
label-style book -> samajh-card, list grows by 3, PHY-004 in "Theek karo"; a plain PDF -> "Machine ko samajh nahi aayi" + "AI se padho"
-> the same PDF read by AI, list grows by 3. Phone 390: both rows, card fits, no overflow. Run via tests/runners/hc_ui_label324.sh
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
from hc_label_book324 import book_pdf, plain_pdf, tag_bank_xlsx  # noqa: E402

SS = '/app/.screenshots/ui324'; os.makedirs(SS, exist_ok=True)
PANEL = '[data-testid="hc-admin-subject-physics"] '


async def listed(page):
    return await page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)').count()


async def pick(page, P, which, name, raw):
    async with page.expect_file_chooser() as fc:
        await P('hc-admin-upload-' + which).click()
    await (await fc.value).set_files({'name': name, 'mimeType': 'application/pdf', 'buffer': raw})


async def wait_row(page, P, title, goal, known=()):
    bid, s = '', ''
    for i in range(150):
        rows = page.locator(PANEL + 'li[data-testid^="hc-admin-book-"]', has_text=title)
        for k in range(await rows.count()):
            t = await rows.nth(k).get_attribute('data-testid')
            if t.replace('hc-admin-book-', '') not in known:
                bid = t.replace('hc-admin-book-', '')
        if bid:
            s = await P('hc-admin-book-state-' + bid).inner_text()
            if s in goal:
                return bid, s
        await page.wait_for_timeout(400)
        if i % 10 == 9:
            await P('hc-admin-refresh').click()
    return bid, s


async def desk(pw, state):
    br, page, bad, logs = await open_as(pw, 'owner', 'desk')
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        txt = await P('hc-admin-machine').inner_text()
        say('desk: two buttons, owner chooses: "Machine se kaato" (free) and "AI se padho"', await P('hc-admin-upload-machine').count() == 1
            and await P('hc-admin-upload-ai').count() == 1 and 'Machine se kaato' in txt and 'free' in txt and 'AI se padho' in txt and 'chunaav aapka' in txt, txt[:300])
        await P('hc-admin-machine').scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/desk_panel.jpg', quality=40, type='jpeg')
        before = await listed(page)
        await pick(page, P, 'machine', 'TEST_324_label_book.pdf', book_pdf())
        bid, s = await wait_row(page, P, 'TEST_324_label_book', ('List mein jud gaye', 'Machine ko samajh nahi aayi', 'Ruka hua'))
        state['cut'] = bid
        row = await P('hc-admin-book-' + bid).inner_text() if bid else ''
        print('CUT ROW', s, '|', row.replace('\n', ' | ')[:500], flush=True)
        say('desk: machine row reaches "List mein jud gaye"', s == 'List mein jud gaye', (s, row[:200]))
        card = await P('hc-admin-card-' + bid).inner_text() if bid and await P('hc-admin-card-' + bid).count() else ''
        say('desk: samajh-card shows what the machine understood (4 sawaal 3 MCQ 1 numerical, key 4, solutions 4, chapter 4/4, index chhode)',
            all(x in card for x in ('Machine ki samajh', 'Sawaal 4 (3 MCQ, 1 numerical)', 'Key 4', 'Solutions 4', 'Chapter 4/4', 'Index page 8 chhode')), card)
        res = await P('hc-admin-book-result-' + bid).inner_text() if bid and await P('hc-admin-book-result-' + bid).count() else row
        say('desk: result says 4 sawaal mile · 3 list mein', '4 sawaal mile · 3 list mein' in res, res)
        fix = await P('hc-admin-book-fix-' + bid).inner_text() if bid and await P('hc-admin-book-fix-' + bid).count() else ''
        say('desk: "Theek karo" names PHY-004 with page and reason', 'PHY-004' in fix and 'Page 2' in fix and 'Key aur solution ka jawab alag' in fix, fix)
        say('desk: no "AI se padho" on a book the machine cut', await P('hc-admin-book-ai-' + bid).count() == 0)
        after = await listed(page)
        mine = page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)', has_text='TEST_324_label_book')
        chs = [await mine.nth(k).locator('small').first.inner_text() for k in range(await mine.count())]
        print('ITEMS', chs, flush=True)
        say('desk: 3 new sawaal in the list with chapters Kinematics, Kinematics, Laws of Motion', after == before + 3 and len(chs) == 3
            and sum(c.startswith('Kinematics') for c in chs) == 2 and sum(c.startswith('Laws of Motion') for c in chs) == 1, (before, after, chs))
        await P('hc-admin-book-' + bid).scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/desk_cut.jpg', quality=40, type='jpeg')
        await P('hc-tagbank-file').set_input_files({'name': 'TEST_324_tag_bank.xlsx', 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                                                    'buffer': tag_bank_xlsx()})
        await P('hc-tagbank-dry').wait_for(timeout=20000)
        dm = await P('hc-tagbank-dry-message').inner_text()
        print('TAGBANK DRY', dm, flush=True)
        say('desk: Tag Bank dry run names the book and says 3 match, 3 change, nothing changed yet', 'TEST_324_label_book' in dm and '3 sawaal mile' in dm
            and '3 badlenge' in dm and 'Abhi kuch nahi badla' in dm, dm)
        await P('hc-tagbank-dry').scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/desk_tagbank.jpg', quality=40, type='jpeg')
        await P('hc-tagbank-apply').click()
        await page.wait_for_timeout(2500)
        mine = page.locator(PANEL + '[data-testid="hc-admin-list"] li:not(.is-off)', has_text='TEST_324_label_book')
        rows_txt = [await mine.nth(k).inner_text() for k in range(await mine.count())]
        print('TAGGED', [t.replace('\n', ' | ')[:200] for t in rows_txt], flush=True)
        say('desk: after Lagao the 3 list rows show their topic and score (24, 55, 85)', len(rows_txt) == 3 and all(
            any(t in r for r in rows_txt) for t in ('Projectile height', 'Speed from impulse', 'Smooth plane force', 'score 24', 'score 55', 'score 85')), rows_txt)
        say('desk: the dry-run box closed after Lagao', await P('hc-tagbank-dry').count() == 0)
        before = await listed(page)
        await pick(page, P, 'machine', 'TEST_324_plain.pdf', plain_pdf(1))
        lid, s = await wait_row(page, P, 'TEST_324_plain', ('Machine ko samajh nahi aayi', 'List mein jud gaye'))
        state['lost'] = lid
        row = await P('hc-admin-book-' + lid).inner_text() if lid else ''
        print('LOST ROW', s, '|', row.replace('\n', ' | ')[:400], flush=True)
        say('desk: plain PDF: "Machine ko samajh nahi aayi", says why, points to "AI se padho"', s == 'Machine ko samajh nahi aayi'
            and 'PHY-001 jaise label nahi mile' in row and 'AI se padho' in row, row[:300])
        say('desk: that row offers "AI se padho" (not "Dobara chalao"), nothing added', await P('hc-admin-book-ai-' + lid).count() == 1
            and await P('hc-admin-book-retry-' + lid).count() == 0 and await listed(page) == before)
        await P('hc-admin-book-' + lid).scroll_into_view_if_needed()
        await page.screenshot(path=f'{SS}/desk_lost.jpg', quality=40, type='jpeg')
        await P('hc-admin-book-ai-' + lid).click()
        await page.wait_for_timeout(800)
        _, s = await wait_row(page, P, 'TEST_324_plain', ('List mein jud gaye',))
        row = await P('hc-admin-book-' + lid).inner_text()
        print('AI ROW', s, '|', row.replace('\n', ' | ')[:300], flush=True)
        say('desk: "AI se padho" reads that same PDF: row reaches "List mein jud gaye", 3 sawaal added, card gone, no new row',
            s == 'List mein jud gaye' and await listed(page) == before + 3 and await P('hc-admin-card-' + lid).count() == 0
            and await page.locator(PANEL + 'li[data-testid^="hc-admin-book-"]', has_text='TEST_324_plain').count() == 1, (s, await listed(page), before))
        await overflow(page, 'desk hc panel')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        print('BAD CALLS', b, 'LOGS', logs[:5], flush=True)
        say('desk: no failed API calls', not b, b)
    finally:
        await br.close()


async def mob(pw, state):
    br, page, bad, logs = await open_as(pw, 'owner', 'mob')
    P = lambda t: page.locator(PANEL + f'[data-testid="{t}"]')  # noqa: E731
    try:
        await page.goto(BASE + '/super-admin/high-chance')
        await page.get_by_test_id('hc-admin-subject-physics').wait_for(timeout=30000)
        await P('hc-admin-machine').scroll_into_view_if_needed()
        vw = await page.evaluate('document.documentElement.clientWidth')
        boxes = [await P(t).bounding_box() for t in ('hc-admin-upload-machine', 'hc-admin-upload-ai')]
        say('mob: both buttons fit the 390 width', all(x and x['x'] >= 0 and x['x'] + x['width'] <= vw + 1 for x in boxes), (boxes, vw))
        await page.screenshot(path=f'{SS}/mob_panel.jpg', quality=40, type='jpeg')
        bid = state.get('cut', '')
        card = P('hc-admin-card-' + bid)
        cb = await card.bounding_box() if bid and await card.count() else None
        say('mob: the samajh-card shows and fits the width', bool(cb) and cb['x'] >= 0 and cb['x'] + cb['width'] <= vw + 1, (cb, vw))
        if cb:
            await card.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SS}/mob_card.jpg', quality=40, type='jpeg')
        await overflow(page, 'mob hc panel')
        b = [x for x in bad if not x[1].startswith('/collect') and not x[1].startswith('/sdk')]
        say('mob: no failed API calls', not b, b)
    finally:
        await br.close()


async def main():
    state = {}
    async with async_playwright() as pw:
        for f in (desk, mob):
            try:
                await f(pw, state)
            except Exception as e:  # noqa: BLE001
                say(f'walk {f.__name__}: completed', False, repr(e)[:300])
    f = [r for r in RESULT if not r[1]]
    print(f'TOTAL {len(RESULT)} PASS {len(RESULT) - len(f)} FAIL {len(f)}')


if __name__ == '__main__':
    asyncio.run(main())
