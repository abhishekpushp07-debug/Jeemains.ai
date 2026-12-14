"""TEST-ONLY (8 Dec 2026, testing agent): expired access token (refresh kept) landing DIRECTLY on the pages with two early reads
(/guides, /series/all-india-jee) and on a Protected page: no double-refresh sign-out, user stays signed in on the next reload too.
Run: BRIDGE_OUT=/tmp/sp2b python tests/perf/early_reads_expired.py http://127.0.0.1:8791"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/')
B = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
R = []


def say(n, ok, d=''):
    ok = bool(ok); R.append(ok); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:500]), flush=True)


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport={'width': 390, 'height': 844}); page = await ctx.new_page()
        calls, errs = [], []
        page.on('response', lambda r: calls.append((r.url.split('/api', 1)[1].split('?')[0], r.status)) if '/api/' in r.url and '/events' not in r.url and 'collect' not in r.url else None)
        page.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await page.goto(BASE + '/login', wait_until='load')
        await page.get_by_test_id('student-login-phone-input').fill(B['phones'][1])
        await page.get_by_test_id('student-pin-input').fill(B['pin'])
        await page.get_by_test_id('student-login-continue-button').click()
        await page.get_by_test_id('home-greeting').wait_for(timeout=45000)
        for path in ('/guides', '/series/all-india-jee', '/exams/jee-main', '/profile'):
            for rnd in range(2):
                await ctx.clear_cookies(name='access_token')
                calls.clear()
                await page.goto(BASE + path, wait_until='load'); await page.wait_for_timeout(5000)
                signed = await page.get_by_test_id('app-header-profile-menu').count() > 0
                auth = [c for c in calls if c[0].startswith('/auth/') or c[0] == path]
                say(f'{path} (try {rnd + 1}) access expired: still signed in, not on /login', signed and '/login' not in page.url, (page.url, auth))
                print('   ', auth)
        # final: plain reload with whatever cookies now exist
        await page.goto(BASE + '/home', wait_until='load')
        try:
            await page.get_by_test_id('home-greeting').wait_for(timeout=30000); ok = True
        except Exception:  # noqa: BLE001
            ok = False
        say('after all expired-token landings, /home still signed in (refresh chain not broken)', ok, page.url)
        say('no page errors', not errs, errs)
        await ctx.close(); await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
