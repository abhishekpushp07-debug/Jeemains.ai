"""TEST-ONLY iteration 273 browser walk (charan 3): the public /delete-account page, Profile › "Account delete karo" with the PIN, and the
owner's "Wapas lao" in Super Admin › Students. /api is routed to tests/account_bridge273.py (127.0.0.1:8793).
Run: cd /app/backend && python tests/ui_account273.py [desk] [mob]
"""
import asyncio, json, os, sys
from pathlib import Path
os.environ.setdefault('BRIDGE_OUT', '/root/p2/uibridge273'); os.environ.setdefault('BRIDGE_PORT', '8793')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402

INFO = json.load(open('/root/p2/uibridge273/bridge.json'))
SS = '/app/.screenshots/ui273'; os.makedirs(SS, exist_ok=True)


async def walk(pw, size):
    abr, ap, abad, _ = await open_as(pw, 'anon', size)
    sbr, sp, sbad, _ = await open_as(pw, size, size)
    obr, op, obad, _ = await open_as(pw, 'owner', size)
    A = lambda t: ap.locator(f'[data-testid="{t}"]')  # noqa: E731
    S = lambda t: sp.locator(f'[data-testid="{t}"]')  # noqa: E731
    O = lambda t: op.locator(f'[data-testid="{t}"]')  # noqa: E731
    sid = INFO['ids'][size]

    async def shot(page, name):
        await page.screenshot(path=f'{SS}/{size}_{name}.jpg', quality=40, type='jpeg')
    try:
        await ap.goto(BASE + '/delete-account'); await ap.wait_for_selector('[data-testid=delete-account-page]', timeout=30000)
        facts = await A('delete-account-facts').locator('li').count()
        go = ' '.join((await A('delete-account-go').inner_text()).split())
        say(f'{size}: public /delete-account opens without sign-in: the steps, 3 facts, "Sign in karke delete karo"', facts == 3 and 'Sign in karke delete karo' in go
            and 'Profile' in await A('delete-account-page').inner_text(), (facts, go))
        await shot(ap, 'public')
        if size == 'mob':
            await overflow(ap, size + ' /delete-account')

        await sp.goto(BASE + '/profile'); await sp.wait_for_selector('[data-testid=account-delete-open]', timeout=30000)
        await S('account-delete-open').click(); await sp.wait_for_selector('[data-testid=account-delete-dialog]', timeout=10000)
        say(f'{size}: the dialog says what happens (3 facts); "Haan, delete karo" stays off until 4 digits', await S('account-delete-facts').locator('li').count() == 3
            and await S('account-delete-confirm').is_disabled(), '')
        await S('account-delete-pin').fill('1111'); await S('account-delete-confirm').click()
        await sp.wait_for_selector('[data-testid=account-delete-error]', timeout=15000)
        err = await S('account-delete-error').inner_text()
        say(f'{size}: a wrong PIN shows "PIN galat" and the student stays signed in', 'PIN galat' in err and '/profile' in sp.url, err)
        await shot(sp, 'dialog')
        if size == 'mob':
            await overflow(sp, size + ' delete dialog')
        await S('account-delete-pin').fill('8261'); await S('account-delete-confirm').click()
        await sp.wait_for_selector('[data-testid=delete-account-done]', timeout=20000)
        done = await S('delete-account-done').inner_text()
        say(f'{size}: the right PIN: "Aapka account delete ho gaya … 30 din" page', '30 din' in done and 'done=1' in sp.url, done[:160])
        await shot(sp, 'done')
        await sp.goto(BASE + '/profile'); await sp.wait_for_timeout(2500)
        say(f'{size}: Profile after delete asks to sign in again', '/login' in sp.url or await S('profile-page').count() == 0, sp.url)

        await op.goto(BASE + '/super-admin/students'); await op.wait_for_selector('[data-testid=student-directory]', timeout=30000)
        await O('student-search').fill(INFO['phones'][size]); await op.wait_for_timeout(1500)
        await op.wait_for_selector(f'[data-testid=student-deleted-{sid}]', timeout=15000)
        chip = await O('student-deleted-' + sid).inner_text()
        say(f'{size}: owner sees "Delete maanga · … tak hatega" with Wapas lao and Abhi hatao', 'Delete maanga' in chip and 'tak hatega' in chip
            and await O('student-restore-' + sid).count() == 1 and await O('student-purge-' + sid).count() == 1, chip)
        await shot(op, 'students')
        if size == 'mob':
            await overflow(op, size + ' Students deleted row')
        await O('student-restore-' + sid).click(); await op.wait_for_selector(f'[data-testid=student-test-on-{sid}]', timeout=15000)
        say(f'{size}: Wapas lao brings the row back to normal', await O('student-deleted-' + sid).count() == 0, '')
    except Exception as e:
        say(f'{size}: walk', False, repr(e)[:500]); await shot(sp, 'err_student'); await shot(op, 'err_owner')
    finally:
        both = [b for b in abad + sbad + obad if '/dream' not in b[1] and '/collect/' not in b[1]]
        say(f'{size}: no server error (the wrong-PIN 403 and the signed-out session after delete are expected)',
            not [b for b in both if b[0] >= 500 or ('/account/delete' in b[1] and b[0] not in (403,)) or '/restore' in b[1]], both[:8])
        await abr.close(); await sbr.close(); await obr.close()


async def main():
    sizes = [s for s in ('desk', 'mob') if s in sys.argv] or ['desk', 'mob']
    async with async_playwright() as pw:
        for size in sizes:
            await walk(pw, size)
    ok = sum(1 for r in RESULT if r[1])
    print('TOTAL', len(RESULT), 'PASS', ok, 'FAIL', len(RESULT) - ok)

asyncio.run(main())
