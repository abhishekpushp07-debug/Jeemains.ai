"""TEST-ONLY iteration 279 browser walk (Phase 3, charan 9): 2027 Jan Attempt level sheet on the paper's own row (Master › JEE Main ›
2027 Jan Attempt), dry run then "Lagao", a bad sheet refused; Level aur Tags row "2027 Jan Attempt" with its switch and Medium list; the
student's paper page. Desk 1920 + mob 390. /api is routed to tests/shift_bridge279.py (127.0.0.1:8799).
Run: cd /app/backend && python tests/ui_shift279.py [desk] [mob]
"""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge279'); os.environ.setdefault('BRIDGE_PORT', '8799')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402


async def _open_blocked(pw, role, size, _o=open_as):
    """TEST: every walk blocks the real tracking collector (https://tribeapp.pro, fulfilled 204)."""
    br, page, bad, logs = await _o(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs
open_as = _open_blocked  # noqa: E305

SS = '/app/.screenshots/ui279'; os.makedirs(SS, exist_ok=True)
PAGE = '/super-admin/exam/jee-main/jee-main:jan-2027'
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
GOOD, BAD = Path('/root/p2/uibridge279/good.xlsx').read_bytes(), Path('/root/p2/uibridge279/bad.xlsx').read_bytes()


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def master(op, size):
    O = op.get_by_test_id
    await op.goto(BASE + PAGE); await O('mock-row-TEST_S1').wait_for(timeout=30000); await op.wait_for_timeout(600)
    say(f'{size}: Master row of each built paper has "Level sheet"', await O('mock-level-sheet-TEST_S1').count() == 1 and await O('mock-level-sheet-TEST_S2').count() == 1)
    await O('mock-level-sheet-TEST_S1').click(); await O('shift-sheet-dialog').wait_for(timeout=10000)
    first = 'Abhi koi sheet nahi lagi' in await txt(op, 'shift-sheet-state')
    if size == 'desk':
        say('desk: the dialog says no sheet yet (students\' results, as today)', first, await txt(op, 'shift-sheet-state'))
        await O('shift-sheet-file').set_input_files({'name': 'TEST_bad.xlsx', 'mimeType': XLSX, 'buffer': BAD})
        await op.wait_for_timeout(1500)
        say('desk: a sheet with a bad row: refused, no "Lagao" offered', await O('shift-sheet-dry').count() == 0 and await op.get_by_text('kuch nahi badla').count() >= 1)
    await O('shift-sheet-file').set_input_files({'name': 'TEST_levels.xlsx', 'mimeType': XLSX, 'buffer': GOOD})
    await O('shift-sheet-dry').wait_for(timeout=20000)
    msg, lv = await txt(op, 'shift-sheet-dry-message'), await txt(op, 'shift-sheet-dry-levels')
    say(f'{size}: dry run first ("5 rows sahi", Q6 Medium), 2 Easy · 2 Medium · 1 Hard · 1 Extremely hard', 'Dry run theek: 5 rows' in msg and '1 sawaal ki row nahi' in msg
        and lv == '2 Easy · 2 Medium · 1 Hard · 1 Extremely hard', (msg, lv))
    await op.screenshot(path=f'{SS}/{size}_dry.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(op, size + ' level sheet dialog')
    async with op.expect_response(lambda r: '/level-sheet' in r.url and r.request.method == 'POST', timeout=30000) as resp:
        await O('shift-sheet-apply').click()
    r = await resp.value
    await O('mock-level-line-TEST_S1').wait_for(timeout=15000)
    await O('shift-sheet-dialog').wait_for(state='detached', timeout=10000)
    say(f'{size}: "Lagao": the row says its levels', r.status == 200 and await O('shift-sheet-dialog').count() == 0
        and 'Level sheet: 2 Easy · 2 Medium · 1 Hard · 1 Extremely hard' in await txt(op, 'mock-level-line-TEST_S1'), (r.status, await txt(op, 'mock-level-line-TEST_S1')))
    await op.screenshot(path=f'{SS}/{size}_row.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(op, size + ' Master list')


async def levels(op, size):
    O = op.get_by_test_id
    await op.goto(BASE + '/super-admin/levels'); await O('level-row-shift').wait_for(timeout=30000); await op.wait_for_timeout(600)
    counts = await txt(op, 'level-counts-shift')
    say(f'{size}: Level aur Tags: "2027 Jan Attempt" row with a switch; 5 by the sheet, 1 Medium, 2 papers, 1 without a sheet', await O('level-switch-shift').count() == 1
        and '5 sawaal ka level paper ki level sheet se' in counts and '1 "Medium"' in counts and await txt(op, 'level-shift-no-sheet') == '1', counts)
    if size == 'desk':
        state = await txt(op, 'level-state-shift')
        async with op.expect_response(lambda r: '/switch' in r.url and r.request.method == 'PUT', timeout=30000) as resp:
            await O('level-switch-shift').click()
        await op.wait_for_timeout(800)
        say('desk: the switch goes On', state == 'Off' and (await resp.value).status == 200 and await txt(op, 'level-state-shift') == 'On')
        await O('level-medium-toggle-shift').click(); await O('level-medium-shift-item-0').wait_for(timeout=15000)
        item = await txt(op, 'level-medium-shift-item-0')
        say('desk: the owner\'s Medium list: Q6, "Sheet mein row nahi"', '· Q6' in item and 'row nahi' in item, item)
    await op.screenshot(path=f'{SS}/{size}_levels.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(op, size + ' Level aur Tags')


async def student(pw, size):
    br, page, bad, logs = await open_as(pw, 'student', size)
    try:
        await page.goto(BASE + '/sets/TEST_S1'); await page.get_by_text('A real JEE Main 2027 January paper').first.wait_for(timeout=30000)
        say(f'{size}: student paper page names it a real 2027 paper', True)
        await page.screenshot(path=f'{SS}/{size}_student.jpg', quality=40, type='jpeg')
    except Exception as e:  # noqa: BLE001
        say(f'{size}: student paper page', False, repr(e)[:300])
    finally:
        await br.close()


async def main():
    sizes = [a for a in sys.argv[1:] if a in ('desk', 'mob')] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            br, op, bad, logs = await open_as(pw, 'owner', size)
            try:
                if size == 'desk':
                    await master(op, size)
                    await levels(op, size)
                else:
                    await levels(op, size)
                    await op.goto(BASE + PAGE); await op.get_by_test_id('mock-row-TEST_S1').wait_for(timeout=30000); await op.wait_for_timeout(600)
                    say('mob: the row keeps its levels', 'Level sheet: 2 Easy' in await txt(op, 'mock-level-line-TEST_S1'))
                    await op.get_by_test_id('mock-level-sheet-TEST_S1').click(); await op.get_by_test_id('shift-sheet-dialog').wait_for(timeout=10000)
                    say('mob: the dialog shows the sheet that is on', 'Lagi hui: TEST_levels.xlsx (5 / 6 rows' in await txt(op, 'shift-sheet-state'), await txt(op, 'shift-sheet-state'))
                    await overflow(op, size + ' level sheet dialog (on)')
                    await op.screenshot(path=f'{SS}/{size}_dialog.jpg', quality=40, type='jpeg')
            except Exception as e:  # noqa: BLE001
                say(f'{size}: walk finished', False, repr(e)[:400])
            finally:
                fails = [b for b in bad if b[0] >= 500 or ('/level-sheet' in b[1] and b[0] != 422)]
                print('   failed calls:', bad[:6], '| console:', logs[:3])
                say(f'{size}: no server error (only the expected 422 for the bad sheet)', not fails, fails)
                await br.close()
            await student(pw, size)
    ok = sum(1 for _, p in RESULT if p)
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
