"""TEST-ONLY iteration 275 browser walk (Phase 2, charan 5): the owner's "Tags students ko" switch and Class 11 / 12 list, and the student's
analysis and Solutions of a chapter test with card tags, and the one chapter name of the chapter 9 test. /api is routed to
tests/chapter_bridge275.py (127.0.0.1:8795). Run: cd /app/backend && python tests/ui_chapter275.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge275'); os.environ.setdefault('BRIDGE_PORT', '8795')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402


async def _open_blocked(pw, role, size, _o=open_as):
    """TEST: every walk blocks the real tracking collector (https://tribeapp.pro, fulfilled 204)."""
    br, page, bad, logs = await _o(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs
open_as = _open_blocked  # noqa: E305

INFO = json.load(open('/root/p2/uibridge275/bridge.json'))
SS = '/app/.screenshots/ui275'; os.makedirs(SS, exist_ok=True)
URL = f"{BASE}/results/{INFO['attempt']}"
CH9 = 'TEST Chemistry chapter 9'


async def walk(pw, size):
    sbr, sp, sbad, slogs = await open_as(pw, 'student', size)
    obr, op, obad, ologs = await open_as(pw, 'owner', size)
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731
    O = lambda t: op.locator(f'[data-testid="{t}"]')  # noqa: E731

    async def text(loc):
        return ' '.join((await loc.first.inner_text()).split()) if await loc.count() else ''

    async def section(key, url=URL):
        await sp.goto(f'{url}?a={key}'); await sp.wait_for_selector(f'[data-testid=a2-section-{key}]', timeout=40000); await sp.wait_for_timeout(900)

    async def shot(page, name):
        await page.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')
    try:
        await op.goto(BASE + '/super-admin/levels'); await op.wait_for_selector('[data-testid=level-row-tags]', timeout=30000); await op.wait_for_timeout(800)
        say(f'{size}: owner page: the "Tags students ko" row is On, with who changed it', await O('level-state-tags').inner_text() == 'On'
            and await O('level-switch-tags').get_attribute('aria-checked') == 'true' and 'QA229 owner' in await text(O('level-last-tags')), await text(O('level-row-tags')))
        await O('class-levels-toggle').scroll_into_view_if_needed(); await O('class-levels-toggle').click()
        await op.wait_for_selector('[data-testid=class-levels-list]', timeout=20000)
        c9, c2 = O('class-select-TEST_C9'), O('class-select-TEST_C2')
        say(f'{size}: owner: Class 11 / 12 list, chapter 9 is Class 12 and chapter 2 Class 11 by the app\'s list', await c9.input_value() == '12' and await c2.input_value() == '11'
            and CH9 in await text(O('class-row-TEST_C9')), (await c9.input_value(), await c2.input_value()))
        await c9.select_option('11'); await op.wait_for_timeout(1200)
        row = await text(O('class-row-TEST_C9'))
        say(f'{size}: owner: chapter 9 changed to Class 11 shows "aapne badla"', await c9.input_value() == '11' and 'aapne badla' in row, row)
        await shot(op, 'owner_classes')
        if size == 'mob':
            await overflow(op, size + ' owner page')
        await c9.select_option('12'); await op.wait_for_timeout(1200)
        say(f'{size}: owner: back to Class 12', await c9.input_value() == '12')

        await section('qs')
        chips = await text(S('a2-qs-chips-1') if size == 'desk' else S('a2-qs-card-chips-1'))
        say(f'{size}: Qs by Qs: Q1 shows up to 3 card tags (topic, sub-topic, concept)', 'TEST Topic Alpha' in chips and 'TEST sub 1' in chips and 'TEST style' not in chips, chips)
        none = await (S('a2-qs-chips-9') if size == 'desk' else S('a2-qs-card-chips-9')).count()
        say(f'{size}: Qs by Qs: Q9 (its card is another subject) shows no tag', none == 0, none)
        await shot(sp, 'student_qs')
        if size == 'mob':
            await overflow(sp, size + ' Qs by Qs')
        await section('performance')
        table = S('a2-topic-table')
        await table.scroll_into_view_if_needed()
        alpha, owner = await text(S('a2-topic-row-test-topic-alpha')), await text(S('a2-topic-row-test-owner-topic'))
        say(f'{size}: Performance: the Topic-wise table has the card topics (Alpha 3, Beta 4, the owner\'s topic 1)', await table.count() == 1 and alpha.startswith('TEST Topic Alpha 3')
            and (await text(S('a2-topic-row-test-topic-beta'))).startswith('TEST Topic Beta 4') and owner.startswith('TEST Owner topic 1'), (alpha, owner))
        await shot(sp, 'student_topics')
        if size == 'mob':
            await overflow(sp, size + ' Performance')
        await sp.goto(f"{URL}?view=solutions&question={INFO['q1']}"); await sp.wait_for_selector('[data-testid=solution-tag-chips-1]', timeout=40000); await sp.wait_for_timeout(600)
        sol, notes = await text(S('solution-tag-chips-1')), (await text(S('question-tag-notes'))).casefold()
        say(f'{size}: Solutions: Q1 shows its tags with the source, and the notes Trap and Nirnayak kadam', all(w in sol for w in ('TEST Topic Alpha', 'TEST style', 'Concept', 'AITS Mock 03'))
            and 'trap' in notes and 'test trap 1' in notes and 'nirnayak kadam' in notes and 'shortcut' not in notes and '$' not in notes, (sol, notes))
        await shot(sp, 'student_solution')
        if size == 'mob':
            await overflow(sp, size + ' Solutions')
        await section('performance', f"{BASE}/results/{INFO['c9']}")
        body = await text(sp.locator('[data-testid=a2-section-performance]'))
        say(f'{size}: chapter 9 test: its chapter row says the one name, no "09"', CH9 in body and '09 TEST' not in body, body[:300])
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot(sp, 'err_student'); await shot(op, 'err_owner')
    finally:
        both = [b for b in sbad + obad if '/dream' not in b[1] and '/mission' not in b[1] and '/app/' not in b[1] and '/collect/' not in b[1]
                and not (b[0] == 404 and b[1].endswith('/question-tags/TEST_C9'))]   # chapter 9 has no card: its door says 404, as the app's contract
        print('   failed calls:', both[:8], '| console:', [l for l in slogs + ologs if 'dream' not in l and '503' not in l][:4], flush=True)
        say(f'{size}: no failed call for the tags, the classes or the analysis, and no server error', not [b for b in both if b[0] >= 500 or '/question-tags' in b[1]
            or '/classes' in b[1] or '/analysis' in b[1]], both[:6])
        await sbr.close(); await obr.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
