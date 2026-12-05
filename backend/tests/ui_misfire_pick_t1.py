"""TEST-ONLY (T1, 5 Dec): Misfire 'Chapter chuno' bottom sheet walk at 390 and 1920 px on tests/analysis_bridge196.py (signed-in
student 'hero' with misfire items in a disposable DB). Opens the sheet, picks misfire-chapter-0, checks the list narrows to that
chapter's count and the trigger shows it, reopens and picks 'Saare chapter'.
Run: LOOK_SCRIPT=tests/ui_misfire_pick_t1.py bash /root/p2/solo.sh bash tests/runners/look_d0.sh   -> /root/p2/look_d0.log
"""
import asyncio
import os
import re
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge260'); os.environ.setdefault('BRIDGE_PORT', '8783')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, BASE, quiet  # noqa: E402

SS = '/app/.screenshots/t1_misfire'; os.makedirs(SS, exist_ok=True)
R = []


def say(name, ok, detail=''):
    R.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


async def walk(pw, view):
    br, page, bad, logs = await open_as(pw, 'hero', view)
    items = page.locator('[data-testid^="misfire-item-"]')
    try:
        await page.goto(BASE + '/misfire'); await page.wait_for_timeout(4500)
        trig = page.locator('[data-testid="misfire-chapter-filter"]')
        say(f'{view}: chapter trigger present', await trig.count() == 1)
        say(f'{view}: trigger says Saare chapter', (await trig.inner_text()).strip() == 'Saare chapter', await trig.inner_text())
        total0 = await items.count()
        say(f'{view}: misfire list has items', total0 > 0, total0)
        await trig.click(); await page.wait_for_timeout(900)
        sheet = page.locator('[data-testid="misfire-chapters-sheet"]')
        say(f'{view}: sheet opens', await sheet.is_visible())
        say(f'{view}: sheet title Chapter chuno', 'Chapter chuno' in await sheet.inner_text())
        rows = page.locator('[data-testid^="misfire-chapter-"]:not([data-testid="misfire-chapter-filter"]):not([data-testid="misfire-chapter-all"])')
        nrows = await rows.count()
        say(f'{view}: chapter rows listed', nrows >= 1, nrows)
        row0 = page.locator('[data-testid="misfire-chapter-0"]')
        txt = await row0.text_content(); vis = (await row0.inner_text()).strip()
        m = re.match(r'^(.*) \((\d+)\)$', txt.strip())
        say(f'{view}: row text is "Name (count)"', bool(m), txt)
        say(f'{view}: brackets hidden visually', '(' not in vis, vis)
        b = await row0.bounding_box(); vp = page.viewport_size
        say(f'{view}: row inside screen', b and b['x'] >= 0 and b['x'] + b['width'] <= vp['width'] + 1, b)
        await page.screenshot(path=f'{SS}/{view}_sheet.jpg', quality=40, type='jpeg')
        name, cnt = (m.group(1), int(m.group(2))) if m else ('', -1)
        await row0.click(); await page.wait_for_timeout(2500)
        say(f'{view}: sheet closes after pick', not await sheet.is_visible())
        say(f'{view}: trigger shows chosen chapter', (await trig.inner_text()).strip() == name, await trig.inner_text())
        n1 = await items.count()
        # first page holds at most a page of items; when the chapter fits, the count matches exactly
        more = await page.locator('[data-testid="misfire-more"]').count()
        say(f'{view}: list narrows to chapter count', (n1 == cnt) or (more and n1 <= cnt), f'shown {n1} count {cnt} more {more}')
        heads = [await items.nth(i).locator('header strong').inner_text() for i in range(min(n1, 30))]
        say(f'{view}: every shown item is that chapter', all(h.endswith(' · ' + name) for h in heads), heads[:5])
        await page.screenshot(path=f'{SS}/{view}_picked.jpg', quality=40, type='jpeg')
        await trig.click(); await page.wait_for_timeout(900)
        say(f'{view}: picked row marked is-on', 'is-on' in (await row0.get_attribute('class') or ''))
        await page.locator('[data-testid="misfire-chapter-all"]').click(); await page.wait_for_timeout(2500)
        say(f'{view}: Saare chapter resets trigger', (await trig.inner_text()).strip() == 'Saare chapter', await trig.inner_text())
        say(f'{view}: Saare chapter restores list', await items.count() == total0, f'{await items.count()} vs {total0}')
        b2, l2 = quiet(bad, logs)
        say(f'{view}: no failed calls / page errors', not [x for x in b2 if '/collect' not in x[1]] and not [l for l in l2 if 'PAGEERROR' in l], (b2, l2))
    except Exception as e:  # noqa: BLE001
        say(f'{view}: walk ran', False, e)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for v in ('mob', 'desk'):
            await walk(pw, v)
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}', flush=True)

asyncio.run(main())
