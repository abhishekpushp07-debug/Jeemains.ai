"""TEST-ONLY (NeetLive Phase 46 T3, JRN-333): on the NEET bridge, the A–D keys answer right after "Next question" / "Previous" (mouse click,
then the key at once), at 1440 and 390; Enter on the focused Next still moves on (Phase 24 keyboard rules); a key typed in another
button (palette) still does nothing. Run: bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p46_keys_walk.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402


async def one(pw, width, who, bad):
    br, ctx, pg = await context(pw, width, False)
    sid = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json')).get('n180')
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][who], 'pin': B['pin']})
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'p46k-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
    await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
    if await pg.locator('[data-testid=get-ready-begin]').count():
        await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
    await pg.wait_for_selector('[data-testid=player-next]', timeout=30000)
    o = {}
    await pg.click('[data-testid=player-next]'); await pg.keyboard.press('b')
    await pg.wait_for_timeout(500); o['after_next_B'] = await pg.locator('[data-testid=player-option-B]').is_checked()
    await pg.click('[data-testid=player-previous]'); await pg.keyboard.press('c')
    await pg.wait_for_timeout(500); o['after_previous_C'] = await pg.locator('[data-testid=player-option-C]').is_checked()
    before = await pg.locator('[data-testid=player-next]').evaluate('e => e.closest("section,main")?.innerText.match(/(\\d+) of 180/)?.[1]')
    await pg.focus('[data-testid=player-next]'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500)
    after = await pg.locator('[data-testid=player-next]').evaluate('e => e.closest("section,main")?.innerText.match(/(\\d+) of 180/)?.[1]')
    o['enter_moves_on'] = (before, after)
    pal = pg.locator('[data-testid^=player-nav-question-]').first
    if await pal.count() and await pal.is_visible():
        await pal.focus(); await pg.keyboard.press('d'); await pg.wait_for_timeout(400)
        o['palette_key_ignored'] = not await pg.locator('[data-testid=player-option-D]').is_checked()
    print(width, o, flush=True)
    if not o['after_next_B']:
        bad.append((width, 'B after Next'))
    if not o['after_previous_C']:
        bad.append((width, 'C after Previous'))
    if not (before and after and int(after) == int(before) + 1):
        bad.append((width, 'Enter on Next', o['enter_moves_on']))
    if o.get('palette_key_ignored') is False:
        bad.append((width, 'palette key answered'))
    await br.close()


async def main():
    bad = []
    async with async_playwright() as pw:
        for i, w in enumerate((1440, 390)):
            await one(pw, w, i, bad)
    print('P46 KEYS', 'OK' if not bad else 'FAIL', bad, flush=True)


asyncio.run(main())
