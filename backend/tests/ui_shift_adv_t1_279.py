"""TEST-ONLY T1 browser checks for charan 9 on the isolated bridge (tests/shift_bridge279.py, 127.0.0.1:8799): Chhodo writes nothing,
a non-xlsx file is refused in the dialog, Escape closes, phone 390 no side-scroll on Master + dialog + student page. tribeapp.pro blocked.
Run via: bash tests/runners/solo.sh bash tests/runners/shift_ui_t1.sh
"""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge279'); os.environ.setdefault('BRIDGE_PORT', '8799')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as as _open, overflow, BASE, say, RESULT  # noqa: E402

SS = '/app/.screenshots/ui279t1'; os.makedirs(SS, exist_ok=True)
PAGE = '/super-admin/exam/jee-main/jee-main:jan-2027'
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
GOOD = Path('/root/p2/uibridge279/good.xlsx').read_bytes()


async def open_as(pw, role, size):
    br, page, bad, logs = await _open(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def walk(op, size, posts):
    O = op.get_by_test_id
    op.on('request', lambda r: posts.append(r.url) if '/level-sheet' in r.url and r.method == 'POST' else None)
    await op.goto(BASE + PAGE); await O('mock-row-TEST_S2').wait_for(timeout=30000); await op.wait_for_timeout(600)
    if size == 'mob':
        await overflow(op, size + ' Master list (before)')
    await O('mock-level-sheet-TEST_S2').click(); await O('shift-sheet-dialog').wait_for(timeout=10000)
    await O('shift-sheet-file').set_input_files({'name': 'TEST_notes.txt', 'mimeType': 'text/plain', 'buffer': b'Question,Score\n1,20\n'})
    await op.wait_for_timeout(1500)
    toast = await op.locator('[data-sonner-toast]').all_inner_texts()
    say(f'{size}: non-xlsx file refused in dialog (toast, no dry box)', await O('shift-sheet-dry').count() == 0 and any('xlsx' in t for t in toast), toast)
    await O('shift-sheet-file').set_input_files({'name': 'TEST_levels.xlsx', 'mimeType': XLSX, 'buffer': GOOD})
    await O('shift-sheet-dry').wait_for(timeout=20000)
    msg = await txt(op, 'shift-sheet-dry-message')
    say(f'{size}: S2 (75 q) dry run: 5 rows, 70 without row Medium', 'Dry run theek: 5 rows' in msg and '70 sawaal ki row nahi' in msg, msg)
    await op.screenshot(path=f'{SS}/{size}_dry_s2.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(op, size + ' dialog dry run (S2)')
    n = len(posts)
    await O('shift-sheet-cancel').click(); await op.wait_for_timeout(500)
    say(f'{size}: Chhodo hides the dry box, no POST without dry, dialog stays open', await O('shift-sheet-dry').count() == 0 and len(posts) == n
        and all('dry=true' in u for u in posts) and await O('shift-sheet-dialog').count() == 1, posts)
    await op.keyboard.press('Escape'); await op.wait_for_timeout(500)
    say(f'{size}: Escape closes; S2 row still has no level line', await O('shift-sheet-dialog').count() == 0 and await O('mock-level-line-TEST_S2').count() == 0)


async def main():
    async with async_playwright() as pw:
        for size in ('desk', 'mob'):
            br, op, bad, logs = await open_as(pw, 'owner', size)
            posts = []
            try:
                await walk(op, size, posts)
            except Exception as e:  # noqa: BLE001
                say(f'{size}: walk finished', False, repr(e)[:400])
            finally:
                fails = [b for b in bad if b[0] >= 500]
                print('   failed calls:', bad[:6], '| console:', logs[:3])
                say(f'{size}: no server error', not fails, fails)
                await br.close()
        br, page, bad, logs = await open_as(pw, 'student', 'mob')
        try:
            await page.goto(BASE + '/sets/TEST_S2'); await page.get_by_text('A real JEE Main 2027 January paper').first.wait_for(timeout=30000)
            body = await page.locator('body').inner_text()
            say('mob student: NTA paper page says real 2027 paper; shows 180 min', '180' in body, body[:300])
            await overflow(page, 'mob student paper page')
            await page.screenshot(path=f'{SS}/mob_student_s2.jpg', quality=40, type='jpeg')
        except Exception as e:  # noqa: BLE001
            say('mob student page', False, repr(e)[:300])
        finally:
            await br.close()
    ok = sum(1 for _, p in RESULT if p)
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
