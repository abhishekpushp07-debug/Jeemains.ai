"""TEST-ONLY iteration 271 browser walk (Phase 1, charan 1e): the owner's "Level aur Tags" page and the student's analysis of a chapter test
with the Chapter-wise switch Off -> On -> Off. /api is routed to tests/levels_bridge271.py (127.0.0.1:8791).
Run: cd /app/backend && python tests/ui_levels271.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge271'); os.environ.setdefault('BRIDGE_PORT', '8791')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402

INFO = json.load(open('/root/p2/uibridge271/bridge.json'))
SS = '/app/.screenshots/ui271'; os.makedirs(SS, exist_ok=True)
URL = f"{BASE}/results/{INFO['attempt']}"


async def walk(pw, size):
    sbr, sp, sbad, slogs = await open_as(pw, 'student', size)
    obr, op, obad, ologs = await open_as(pw, 'owner', size)
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731
    O = lambda t: op.locator(f'[data-testid="{t}"]')  # noqa: E731

    async def text(loc):
        return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''

    async def section(key, query=''):
        await sp.goto(f'{URL}?a={key}{query}'); await sp.wait_for_selector(f'[data-testid=a2-section-{key}]', timeout=40000); await sp.wait_for_timeout(700)

    async def shot(page, name):
        await page.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')

    async def flip(on):
        await op.goto(BASE + '/super-admin/levels'); await op.wait_for_selector('[data-testid=level-switch-chapters]', timeout=30000)
        sw = O('level-switch-chapters'); await sw.scroll_into_view_if_needed()
        if (await sw.get_attribute('aria-checked') == 'true') != on:
            await sw.click()
        for _ in range(80):
            if (await O('level-switch-chapters').get_attribute('aria-checked') == 'true') == on and not await O('level-switch-chapters').is_disabled():
                break
            await op.wait_for_timeout(250)
        await op.wait_for_timeout(400)
        return await O('level-state-chapters').inner_text()
    try:
        await op.goto(BASE + '/super-admin/levels'); await op.wait_for_selector('[data-testid=level-rows]', timeout=30000); await op.wait_for_timeout(800)
        rows = [await O('level-row-' + k).count() for k in ('aits', 'chapters', 'choice', 'jan-2027', 'pyq')]
        say(f'{size}: owner page "Level aur Tags": five rows, both switches Off', rows == [1] * 5 and await O('level-state-chapters').inner_text() == 'Off'
            and await O('level-state-aits').inner_text() == 'Off', rows)
        await shot(op, 'owner_off')
        if size == 'mob':
            await overflow(op, size + ' owner page')
        await section('difficulty')
        off_rows = [l for l in ('easy', 'moderate', 'tough', 'medium', 'hard', 'extremely_hard') if await S('a2-difficulty-row-' + l).count()]
        say(f'{size}: Off: the Difficulty table is the old one (Moderate 13), no four levels', off_rows == ['moderate'] and 'Moderate' in await text(S('a2-difficulty-row-moderate')), off_rows)
        await shot(sp, 'student_off_difficulty')
        await section('potential')
        g = await text(S('a2-potential-step-guard'))
        say(f'{size}: Off: Score Potential\'s risk step says "Tough"', 'Jo Tough sawaal' in g, g[:160])
        state = await flip(True)
        say(f'{size}: the owner turns Chapter-wise On', state == 'On', state)
        await shot(op, 'owner_on')
        await section('difficulty')
        on_rows = [l for l in ('easy', 'moderate', 'tough', 'medium', 'hard', 'extremely_hard') if await S('a2-difficulty-row-' + l).count()]
        src = await text(S('a2-difficulty-card-source'))
        say(f'{size}: On: four rows Easy 2, Medium 7, Hard 2, Extremely hard 2; "8 sawaal: sawaal ke card se"', on_rows == ['easy', 'medium', 'hard', 'extremely_hard']
            and '(7)' in await text(S('a2-difficulty-row-medium')) and 'Extremely hard' in await text(S('a2-difficulty-row-extremely_hard')) and '8' in src and 'card se' in src, (on_rows, src))
        body = await sp.locator('[data-testid=a2-section-difficulty]').inner_text()
        say(f'{size}: On: the Difficulty section says no Moderate and no Tough', 'Moderate' not in body and 'Tough' not in body, body[:300])
        await shot(sp, 'student_on_difficulty')
        if size == 'mob':
            await overflow(sp, size + ' Difficulty On')
        await section('potential')
        g = await text(S('a2-potential-step-guard'))
        say(f'{size}: On: Score Potential\'s risk step says "Hard aur Extremely hard", not "Tough"', 'Hard aur Extremely hard' in g and 'Tough' not in g, g[:160])
        await section('qs')
        lv = await text(S('a2-qs-level-7')) if size == 'desk' else await text(S('a2-qs-card-7'))
        say(f'{size}: On: Qs by Qs shows Q7 as Extremely hard', 'Extremely hard' in lv, lv)
        await shot(sp, 'student_on_qs')
        if size == 'mob':
            await overflow(sp, size + ' Qs by Qs On')
        await section('difficulty', '&mode=compare&vs=topper')
        await sp.wait_for_timeout(1500)
        bands = [b for b in ('easy', 'medium', 'hard', 'extremely_hard') if await S('a2-compare-band-' + b).count()]
        say(f'{size}: On: Compare\'s "Difficulty par Accuracy" has the four levels', bands == ['easy', 'medium', 'hard', 'extremely_hard'], bands)
        await shot(sp, 'student_on_compare')
        state = await flip(False)
        await section('difficulty')
        again = [l for l in ('easy', 'moderate', 'tough', 'medium', 'hard', 'extremely_hard') if await S('a2-difficulty-row-' + l).count()]
        say(f'{size}: Off again: the old table is back', state == 'Off' and again == ['moderate'], (state, again))
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot(sp, 'err_student'); await shot(op, 'err_owner')
    finally:
        both = [b for b in sbad + obad if '/dream' not in b[1]]
        print('   failed calls:', both[:8], '| console:', [l for l in slogs + ologs if 'dream' not in l and '503' not in l][:4], flush=True)
        say(f'{size}: no failed call for the analysis or the switch, and no server error anywhere', not [b for b in both if b[0] >= 500 or '/analysis' in b[1] or '/admin/levels' in b[1]], both[:6])
        await sbr.close(); await obr.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
