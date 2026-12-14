"""TEST-ONLY iteration 276 browser walk (Phase 2, charan 6): the owner's Student Choice page with the new "pakki ginti" switch and the
"Zyada ×2" words, and "Meri details" kept with the account (saved in one browser, found in a fresh one; another account sees none).
/api is routed to tests/six_bridge276.py (127.0.0.1:8796). Run: cd /app/backend && python tests/ui_six276.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge276'); os.environ.setdefault('BRIDGE_PORT', '8796')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402


async def _open_blocked(pw, role, size, _o=open_as):
    """TEST: every walk blocks the real tracking collector (https://tribeapp.pro, fulfilled 204)."""
    br, page, bad, logs = await _o(pw, role, size)
    await page.context.route('https://tribeapp.pro/**', lambda r: r.fulfill(status=204, body=''))
    return br, page, bad, logs
open_as = _open_blocked  # noqa: E305

SS = '/app/.screenshots/ui276'; os.makedirs(SS, exist_ok=True)


async def exact_walk(sp, size):
    """Student: two chapters of one subject ticked, one given a "pakki ginti" of 3; the paper is asked with exact {subject: {id: 3}}."""
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731
    await sp.goto(BASE + '/choice?step=chapters'); await S('choice-pick-screen').wait_for(timeout=30000)
    home = await sp.evaluate("async u => (await (await fetch(u, {credentials: 'include'})).json())", BASE + '/api/choice/home')
    home = home.get('data', home)
    subj = next(s for s in home['subjects'] if len(s['chapters']) > 1 and max(c['count'] for c in s['chapters']) >= 3)
    a = max(subj['chapters'], key=lambda c: c['count']); b = next(c for c in subj['chapters'] if c['id'] != a['id'])
    for c in (a, b):
        if await S(f"choice-chapter-{c['id']}").get_attribute('aria-checked') != 'true':
            await S(f"choice-chapter-{c['id']}").click()
    await S('choice-shuffle-open').click(); await S('choice-shuffle-screen').wait_for(timeout=15000)
    for _ in range(3):
        await S(f"choice-exact-{a['id']}-plus-1").click()
    state = await S(f"choice-exact-{a['id']}-state").inner_text()
    say(f'{size}: student: "pakki ginti" on a chapter: + three times = "theek 3", and no "Zyada" chip on it',
        await S('choice-shuffle-exact-hint').count() == 1 and await S(f"choice-exact-{a['id']}-value").inner_text() == '3' and 'theek 3' in state
        and await S(f"choice-more-{a['id']}").count() == 0, state)
    await S(f"choice-exact-row-{a['id']}").scroll_into_view_if_needed(); await sp.screenshot(path=f'{SS}/{size}_student_exact.jpg', quality=40, type='jpeg')
    if size == 'mob':
        await overflow(sp, size + ' student Random sawaal with pakki ginti')
    await S('choice-shuffle-bar-go').click(); await S('choice-shuffle-sheet').wait_for(timeout=10000)
    rule = await S('choice-shuffle-rule').inner_text()
    async with sp.expect_response(lambda r: '/choice/papers' in r.url and r.request.method == 'POST', timeout=20000) as resp:
        await S('choice-shuffle-make').click()
    r = await resp.value
    sent = json.loads(r.request.post_data or '{}')
    say(f'{size}: the paper is asked with exact {{subject: {{chapter: 3}}}} and is made; the sheet says "pakki ginti"',
        r.status == 200 and sent.get('exact') == {subj['name']: {a['id']: 3}} and a['id'] not in (sent.get('more') or {}).get(subj['name'], [])
        and sent['counts'][subj['name']] >= 3 and 'pakki ginti' in rule, (r.status, sent, rule[:120]))
    await sp.wait_for_url('**/sets/**', timeout=20000)
    say(f'{size}: the student lands on the new paper', '/sets/' in sp.url, sp.url)
    await sp.evaluate("() => Object.keys(localStorage).filter(k => k.startsWith('jl-choice-')).forEach(k => localStorage.removeItem(k))")


async def walk(pw, size):
    obr, op, obad, ologs = await open_as(pw, 'owner', size)
    sbr, sp, sbad, slogs = await open_as(pw, 'student', size)
    O = lambda t: op.locator(f'[data-testid="{t}"]')  # noqa: E731
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731

    async def shot(page, name):
        await page.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')
    nbr = xbr = None
    nbad, xbad = [], []
    try:
        await op.goto(BASE + '/super-admin/choice'); await O('admin-choice-page').wait_for(timeout=30000); await op.wait_for_timeout(800)
        sw = O('admin-choice-shuffle-exact-switch')
        body = ' '.join((await O('admin-choice-page').inner_text()).split())
        say(f'{size}: owner: the "Chapter ki pakki ginti" switch is there and On; "Zyada ×2" says twice the chance, no "at least half"',
            await sw.count() == 1 and await sw.get_attribute('aria-checked') == 'true' and 'twice the chance' in body and 'at least half' not in body, body[:200])
        await sw.scroll_into_view_if_needed(); await shot(op, 'owner_choice')
        if size == 'mob':
            await overflow(op, size + ' owner Student Choice')
        await exact_walk(sp, size)
        if size == 'desk':
            await sp.goto(BASE + '/rank'); await S('rank-profile').wait_for(timeout=30000); await sp.wait_for_timeout(1200)
            await S('rank-profile-edit').click(); await S('rank-profile-form').wait_for(timeout=10000)
            await S('rpf-jee-marks').fill('182'); await S('rpf-exam-bitsat').click(); await S('rpf-bitsat-score').fill('276')
            async with sp.expect_response(lambda r: '/profile/rank-details' in r.url and r.request.method == 'PUT', timeout=15000) as resp:
                await S('rpf-save').click()
            saved = await (await resp.value).json()
            data = saved.get('data', saved)
            say(f'{size}: student: "Meri details" saved, and kept with the account', data.get('rank_details', {}).get('jee', {}).get('marks') == '182'
                and data['rank_details'].get('bitsat', {}).get('score') == '276' and data.get('at', 0) > 0, data)
            await shot(sp, 'student_saved')
            nbr, np_, nbad, _ = await open_as(pw, 'student', size)
            await np_.goto(BASE + '/rank'); await np_.locator('[data-testid=rank-profile]').wait_for(timeout=30000); await np_.wait_for_timeout(2500)
            summary = ' '.join((await np_.locator('[data-testid=rank-profile]').inner_text()).split())
            say(f'{size}: a fresh browser of the same account finds the details (182, 276)', '182' in summary and '276' in summary, summary[:200])
            await np_.screenshot(path=f'{SS}/{size}_fresh_browser.jpg', quality=40, type='jpeg')
            xbr, xp, xbad, _ = await open_as(pw, 'other', size)
            await xp.goto(BASE + '/rank'); await xp.locator('[data-testid=rank-profile]').wait_for(timeout=30000); await xp.wait_for_timeout(2500)
            other = ' '.join((await xp.locator('[data-testid=rank-profile]').inner_text()).split())
            say(f'{size}: another account never sees them', '182' not in other and '276' not in other, other[:200])
            await xp.evaluate("""() => localStorage.setItem('rank.profile.v1', JSON.stringify({at: Date.now(), uid: 'someone-else', jee: {marks: '199'}, comedk: {}, bitsat: {}}))""")
            await xp.reload(); await xp.locator('[data-testid=rank-profile]').wait_for(timeout=30000); await xp.wait_for_timeout(2500)
            left = ' '.join((await xp.locator('[data-testid=rank-profile]').inner_text()).split())
            say(f'{size}: details another account left in this browser are not shown to this account', '199' not in left, left[:200])
            await np_.locator('[data-testid=rank-profile-edit]').click(); await np_.locator('[data-testid=rpf-clear]').click(); await np_.wait_for_timeout(1500)
            await sp.reload(); await S('rank-profile').wait_for(timeout=30000); await sp.wait_for_timeout(2500)
            back = ' '.join((await S('rank-profile').inner_text()).split())
            say(f'{size}: removed in one browser, gone in the other after a reload', '182' not in back, back[:200])
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot(sp, 'err_student'); await shot(op, 'err_owner')
    finally:
        both = [b for b in sbad + obad + nbad + xbad if '/dream' not in b[1] and '/mission' not in b[1] and '/app/' not in b[1] and '/collect/' not in b[1]]
        print('   failed calls:', both[:8], '| console:', [l for l in slogs + ologs if 'dream' not in l and '503' not in l][:4], flush=True)
        say(f'{size}: no failed call for the details or the settings, and no server error', not [b for b in both if b[0] >= 500 or '/rank-details' in b[1] or '/admin/choice' in b[1]], both[:6])
        for b in (obr, sbr, nbr, xbr):
            if b:
                await b.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
