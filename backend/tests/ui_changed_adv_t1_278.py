"""TEST-ONLY (testing agent T1, Phase 2 QA) extra browser walk on the "Badle hue sawaal" panel (bridge tests/changed_bridge278.py, 127.0.0.1:8798).
Desk 1920: no sideways scroll; "Nahi" on the confirm marks nothing (no POST); a wrong file shows an error and applies nothing; dry run then
"Chhodo" applies nothing; dry run then "Lagao"; "Wapas lo" then mark again. Mob 390: no sideways scroll, dry run shown, buttons reachable.
Blocks https://tribeapp.pro. Run (fresh bridge): bash tests/runners/solo.sh bash tests/runners/changed_ui_t1.sh
"""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge278'); os.environ.setdefault('BRIDGE_PORT', '8798')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as as _open_as, overflow, BASE, say, RESULT  # noqa: E402

PAGE = '/super-admin/exam/jee-main/jee-main:aits'
SHEET = Path('/root/p2/uibridge278/sheet.xlsx').read_bytes()


async def open_as(pw, role, size):
    br, page, bad, logs = await _open_as(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def post(page, part, click):
    async with page.expect_response(lambda r: part in r.url and r.request.method == 'POST', timeout=30000) as resp:
        await click()
    return await resp.value


SS = '/app/.screenshots/ui278_t1'; os.makedirs(SS, exist_ok=True)
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'


async def desk(op, posts, tracked):
    O = op.get_by_test_id
    await O('badle-panel').scroll_into_view_if_needed()
    await overflow(op, 'T1 desk Badle hue sawaal (offers)')
    n0 = len(posts)
    await O('badle-mark').click()
    await O('badle-mark-confirm').wait_for(timeout=5000)
    await O('badle-mark-no').click()
    await op.wait_for_timeout(800)
    say('T1 desk: "Nahi" on the confirm marks nothing (no POST, still Baaki 150, button back)', len(posts) == n0 and 'Baaki: 150' in await txt(op, 'badle-count')
        and await O('badle-mark').count() == 1 and await O('badle-mark-confirm').count() == 0, (posts[n0:], await txt(op, 'badle-count')))
    await O('badle-sheet-file').set_input_files({'name': 'TEST_wrong.xlsx', 'mimeType': XLSX, 'buffer': b'not a workbook'})
    await op.wait_for_timeout(2500)
    toast = await op.locator('[data-sonner-toast]').all_inner_texts()
    say('T1 desk: a wrong file: error toast, no dry box, sheet not applied', any('xlsx' in t.lower() or 'workbook' in t.lower() for t in toast) and await O('badle-sheet-dry').count() == 0
        and 'Abhi koi sheet nahi lagi' in await txt(op, 'badle-sheet-state'), toast)
    await op.screenshot(path=f'{SS}/desk_wrong_file.jpg', quality=40, type='jpeg')
    await O('badle-sheet-file').set_input_files({'name': 'TEST_badle_150.xlsx', 'mimeType': XLSX, 'buffer': SHEET})
    await O('badle-sheet-dry').wait_for(timeout=20000)
    dry_msg = await txt(op, 'badle-sheet-dry-message')
    say('T1 desk: dry run before any mark says 150 addresses are still waiting', 'Dry run theek: 150 rows' in dry_msg and '150 pate abhi' in dry_msg, dry_msg)
    n1 = len([p for p in posts if 'new-sheet' in p and 'dry=true' not in p])
    await O('badle-sheet-cancel').click()
    await op.wait_for_timeout(600)
    say('T1 desk: "Chhodo" after the dry run applies nothing (no real POST; still "Abhi koi sheet nahi lagi")', await O('badle-sheet-dry').count() == 0
        and len([p for p in posts if 'new-sheet' in p and 'dry=true' not in p]) == n1 and 'Abhi koi sheet nahi lagi' in await txt(op, 'badle-sheet-state'), posts[-3:])
    await O('badle-mark').click()
    r = await post(op, '/old-versions', lambda: O('badle-mark-yes').click())
    await O('badle-done').wait_for(timeout=20000)
    await op.wait_for_timeout(800)
    say('T1 desk: mark after confirm: 150 split', r.status == 200 and 'Alag kiye: 150' in await txt(op, 'badle-count'), r.status)
    await overflow(op, 'T1 desk Badle hue sawaal (done)')
    await O('badle-sheet-file').set_input_files({'name': 'TEST_badle_150.xlsx', 'mimeType': XLSX, 'buffer': SHEET})
    await O('badle-sheet-dry').wait_for(timeout=20000)
    r = await post(op, '/new-sheet', lambda: O('badle-sheet-apply').click())
    await op.wait_for_timeout(1200)
    say('T1 desk: Lagao after dry run: sheet on, first level shown', r.status == 200 and 'Lagi hui' in await txt(op, 'badle-sheet-state') and (await txt(op, 'badle-done-level-0')).startswith('Level'),
        await txt(op, 'badle-done-level-0'))
    r = await post(op, '/old-versions/undo', lambda: O('badle-undo-1').click())
    await O('badle-offers').wait_for(timeout=20000)
    say('T1 desk: Wapas lo (2nd row) offers it again', r.status == 200 and 'Baaki: 1' in await txt(op, 'badle-count'), await txt(op, 'badle-count'))
    await O('badle-mark').click()
    r = await post(op, '/old-versions', lambda: O('badle-mark-yes').click())
    await op.wait_for_timeout(1000)
    say('T1 desk: marked again: 150 split, nothing offered', r.status == 200 and 'Alag kiye: 150' in await txt(op, 'badle-count') and await O('badle-offers').count() == 0, r.status)
    await op.screenshot(path=f'{SS}/desk_final.jpg', quality=40, type='jpeg')


async def mob(op, posts, tracked):
    O = op.get_by_test_id
    await O('badle-sheet').scroll_into_view_if_needed()
    await O('badle-sheet-file').set_input_files({'name': 'TEST_badle_150.xlsx', 'mimeType': XLSX, 'buffer': SHEET})
    await O('badle-sheet-dry').wait_for(timeout=20000)
    await O('badle-sheet-apply').scroll_into_view_if_needed()
    box = await O('badle-sheet-apply').bounding_box()
    cbox = await O('badle-sheet-cancel').bounding_box()
    say('T1 mob: dry run box fits 390 and Lagao / Chhodo are on screen and at least 32 px tall', box and cbox and box['x'] >= 0 and cbox['x'] + cbox['width'] <= 390
        and box['height'] >= 32, (box, cbox))
    await overflow(op, 'T1 mob dry run')
    await op.screenshot(path=f'{SS}/mob_dry.jpg', quality=40, type='jpeg')
    await O('badle-sheet-cancel').click()
    await O('badle-done-0').scroll_into_view_if_needed()
    u = await O('badle-undo-0').bounding_box()
    say('T1 mob: Wapas lo button reachable and full row width (touch target >= 32 px)', u and u['height'] >= 32 and u['x'] >= 0 and u['x'] + u['width'] <= 390, u)


async def walk(pw, size):
    br, op, bad, logs = await open_as(pw, 'owner', size)
    posts, tracked = [], []
    op.on('request', lambda r: posts.append(r.url.split('/api')[-1]) if r.method == 'POST' and '/admin/links' in r.url else None)
    op.context.on('request', lambda r: tracked.append(r.url) if 'tribeapp.pro' in r.url else None)
    try:
        await op.goto(BASE + PAGE)
        await op.get_by_test_id('badle-panel').wait_for(timeout=30000)
        await (desk(op, posts, tracked) if size == 'desk' else mob(op, posts, tracked))
    except Exception as e:
        say(f'T1 {size}: walk', False, repr(e)[:500])
        await op.screenshot(path=f'{SS}/{size}_err.jpg', quality=40, type='jpeg')
    finally:
        print('   4xx/5xx:', bad[:10], '| console:', logs[:5], '| tribeapp requests (fulfilled 204):', len(tracked), flush=True)
        say(f'T1 {size}: no 5xx and no failed links call other than the expected 422 for the wrong file',
            not [b for b in bad if b[0] >= 500 or ('/admin/links' in b[1] and b[0] != 422)], bad[:6])
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
