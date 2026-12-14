"""TEST-ONLY iteration 278 browser walk (Phase 2, charan 8): "Badle hue sawaal" on Super Admin › JEE Main › All India Test Series (Jod).
Desk: the panel (150 found, 3 per mock, the list), "Inhe purana version maano" with its confirm, the 150-row sheet (dry run, then "Lagao"),
"Wapas lo" on one. Mob: the panel after that, the one offered again marked again, no sideways scroll.
/api is routed to tests/changed_bridge278.py (127.0.0.1:8798). Run: cd /app/backend && python tests/ui_changed278.py [desk] [mob]
"""
import asyncio, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge278'); os.environ.setdefault('BRIDGE_PORT', '8798')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402


async def _open_blocked(pw, role, size, _o=open_as):
    """TEST: every walk blocks the real tracking collector (https://tribeapp.pro, fulfilled 204)."""
    br, page, bad, logs = await _o(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs
open_as = _open_blocked  # noqa: E305

SS = '/app/.screenshots/ui278'; os.makedirs(SS, exist_ok=True)
PAGE = '/super-admin/exam/jee-main/jee-main:aits'
SHEET = Path('/root/p2/uibridge278/sheet.xlsx').read_bytes()


async def txt(page, tid):
    return ' '.join((await page.get_by_test_id(tid).inner_text()).split())


async def post(page, part, click):
    async with page.expect_response(lambda r: part in r.url and r.request.method == 'POST', timeout=30000) as resp:
        await click()
    return await resp.value


async def desk(op):
    O = op.get_by_test_id
    await O('badle-panel').scroll_into_view_if_needed()
    count = await txt(op, 'badle-count')
    chips = op.locator('[data-testid^="badle-mock-"]')
    say('desk: the panel says "Mile: 150 (ummeed: 150, har mock mein 3)", 50 mock chips, 150 in the list', 'Mile: 150' in count and 'ummeed: 150' in count and 'Baaki: 150' in count
        and await chips.count() == 50 and await op.locator('[data-testid^="badle-offer-"]:not([data-testid="badle-offer-list"])').count() == 150, (count, await chips.count()))
    first = await txt(op, 'badle-offer-0')
    say('desk: each offer names the address, the old copy and the new one', 'AITS Mock 01 / Q26' in first and 'Naya:' in first and 'Purana:' in first and 'Organic Mix 1' in first, first[:200])
    await op.screenshot(path=f'{SS}/desk_offers.jpg', quality=40, type='jpeg')
    await O('badle-mark').click()
    say('desk: "Inhe purana version maano" asks first (150 pate)', '150 pate' in await txt(op, 'badle-mark-confirm'), await txt(op, 'badle-mark-confirm'))
    r = await post(op, '/old-versions', lambda: O('badle-mark-yes').click())
    await O('badle-done').wait_for(timeout=20000)
    await op.wait_for_timeout(800)
    count = await txt(op, 'badle-count')
    say('desk: "Haan, maano": 150 split, the list is now "Alag kiye hue (150)", nothing left', r.status == 200 and 'Alag kiye: 150' in count and 'Baaki: 0' in count
        and await O('badle-offers').count() == 0 and 'Alag kiye hue (150)' in await txt(op, 'badle-done'), (r.status, count))
    say('desk: before the sheet each new question says Medium (Nayi sheet mein row nahi)', 'Nayi sheet mein row nahi' in await txt(op, 'badle-done-level-0'), await txt(op, 'badle-done-level-0'))
    await O('badle-sheet-file').set_input_files({'name': 'TEST_badle_150.xlsx', 'mimeType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'buffer': SHEET})
    await O('badle-sheet-dry').wait_for(timeout=20000)
    msg, lv = await txt(op, 'badle-sheet-dry-message'), await txt(op, 'badle-sheet-dry-levels')
    say('desk: the sheet: dry run first ("150 rows sahi", Easy 50 · Hard 50 · Extremely hard 50), nothing applied yet', 'Dry run theek: 150 rows' in msg and 'Easy 50' in lv and 'Hard 50' in lv
        and 'Extremely hard 50' in lv and 'Abhi koi sheet nahi lagi' in await txt(op, 'badle-sheet-state'), (msg, lv))
    await op.screenshot(path=f'{SS}/desk_dry.jpg', quality=40, type='jpeg')
    r = await post(op, '/new-sheet', lambda: O('badle-sheet-apply').click())
    await op.wait_for_timeout(1200)
    say('desk: "Lagao": the sheet is on (150 rows), and the first split address shows its new level', r.status == 200 and await O('badle-sheet-dry').count() == 0
        and 'Lagi hui: TEST_badle_150.xlsx (150 rows' in await txt(op, 'badle-sheet-state') and await txt(op, 'badle-done-level-0') == 'Level Hard', (r.status, await txt(op, 'badle-done-level-0')))
    r = await post(op, '/old-versions/undo', lambda: O('badle-undo-0').click())
    await O('badle-offers').wait_for(timeout=20000)
    count = await txt(op, 'badle-count')
    say('desk: "Wapas lo" on one: it is offered again (1), 149 stay split', r.status == 200 and 'Alag kiye: 149' in count and 'Baaki: 1' in count, (r.status, count))
    await op.screenshot(path=f'{SS}/desk_after.jpg', quality=40, type='jpeg')


async def mob(op):
    O = op.get_by_test_id
    await O('badle-panel').scroll_into_view_if_needed()
    say('mob: the panel: 1 offered, 149 split, the sheet on', 'Baaki: 1' in await txt(op, 'badle-count') and 'Lagi hui' in await txt(op, 'badle-sheet-state'), await txt(op, 'badle-count'))
    await overflow(op, 'mob Badle hue sawaal')
    await op.screenshot(path=f'{SS}/mob_panel.jpg', quality=40, type='jpeg')
    await O('badle-mark').click()
    r = await post(op, '/old-versions', lambda: O('badle-mark-yes').click())
    await op.wait_for_timeout(1000)
    say('mob: marked again: 150 split, nothing left', r.status == 200 and 'Alag kiye: 150' in await txt(op, 'badle-count') and await O('badle-offers').count() == 0, r.status)
    await O('badle-done').scroll_into_view_if_needed()
    await op.screenshot(path=f'{SS}/mob_done.jpg', quality=40, type='jpeg')
    await overflow(op, 'mob Badle hue sawaal done list')


async def walk(pw, size):
    br, op, bad, logs = await open_as(pw, 'owner', size)
    try:
        await op.goto(BASE + PAGE)
        await op.get_by_test_id('links-panel').wait_for(timeout=30000)
        await op.get_by_test_id('badle-panel').wait_for(timeout=30000)
        await (desk(op) if size == 'desk' else mob(op))
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500])
        await op.screenshot(path=f'{SS}/{size}_err.jpg', quality=40, type='jpeg')
    finally:
        both = [b for b in bad if '/dream' not in b[1] and '/mission' not in b[1] and '/app/' not in b[1] and '/collect/' not in b[1]]
        print('   failed calls:', both[:8], '| console:', [l for l in logs if 'dream' not in l and '503' not in l][:4], flush=True)
        say(f'{size}: no failed links call and no server error', not [b for b in both if b[0] >= 500 or '/admin/links' in b[1]], both[:6])
        await br.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
