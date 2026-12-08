"""TEST-ONLY (speed plan Phase 2, 8 Dec 2026): on a production build served like the live host (tests/perf/serve_build.py), every page
asks /api/auth/session exactly ONCE (the HTML starts it, the app takes that answer), /guides and the AITS page ask their main reads once,
the pages show their content, and nothing breaks when the early read fails or is too late. Read-only visits to the preview backend.
Run: python tests/perf/early_reads_check.py http://127.0.0.1:8791 [expect_early=1]
"""
import asyncio
import sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/')
EXPECT = (sys.argv[2] if len(sys.argv) > 2 else '1') == '1'
CASES = [('/', None), ('/guides', 'guides-index'), ('/series/all-india-jee', None), ('/login', 'student-login-phone-input'),
         ('/exams/jee-main', 'student-login-phone-input'), ('/jee-main/free-mock-tests', None), ('/owner-login', 'login-email-input')]
R = []


def say(name, ok, detail=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]), flush=True)


async def visit(br, path, mark, block_early=False, slow_early=False):
    ctx = await br.new_context(viewport={'width': 390, 'height': 844})
    page = await ctx.new_page()
    calls, errs = [], []
    page.on('request', lambda r: calls.append(r.url.split('/api', 1)[1].split('?')[0]) if '/api/' in r.url and '/api/events' not in r.url and '/sdk/' not in r.url else None)
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    if block_early or slow_early:   # the HTML's own early read fails / answers late; the app must still work by itself
        hits = {'n': 0}

        async def route(rt):
            hits['n'] += 1
            if hits['n'] == 1:
                if block_early:
                    return await rt.abort()
                await asyncio.sleep(16)
            await rt.continue_()
        await page.route('**/api/auth/session', route)
    await page.goto(BASE + path, wait_until='load', timeout=90000)
    if mark:
        await page.locator(f'[data-testid="{mark}"], .{mark}').first.wait_for(timeout=40000)
    await page.wait_for_timeout(18000 if slow_early else 2500)
    early = await page.evaluate('() => !!window.__jlEarly')
    left = await page.evaluate('() => window.__jlEarly ? Object.keys(window.__jlEarly) : []')
    await ctx.close()
    return calls, errs, early, left


async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        for path, mark in CASES:
            calls, errs, early, left = await visit(br, path, mark)
            n = calls.count('/auth/session')
            say(f'{path}: page works, no page errors', not errs, errs)
            say(f'{path}: early script {"present" if EXPECT else "absent"}', early == EXPECT, early)
            say(f'{path}: /auth/session asked once', n == 1, calls)
            if EXPECT:
                say(f'{path}: every early read was taken by the app (none left over)', left == [], left)
            if path == '/guides':
                say('/guides: /guides asked once', calls.count('/guides') == 1, calls)
            if path == '/series/all-india-jee':
                say('/series/all-india-jee: its main read asked once', calls.count('/series/all-india-jee') == 1, calls)
        if EXPECT:
            calls, errs, early, left = await visit(br, '/login', 'student-login-phone-input', block_early=True)
            say('early session read fails: the app asks itself, login works', not errs and calls.count('/auth/session') == 2, (calls, errs))
            calls, errs, early, left = await visit(br, '/login', 'student-login-phone-input', slow_early=True)
            say('early session read hangs: at the 15 s mark the app asks itself, login works', not errs and calls.count('/auth/session') >= 2, (calls, errs))
        await br.close()
    print(f'TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')


asyncio.run(main())
