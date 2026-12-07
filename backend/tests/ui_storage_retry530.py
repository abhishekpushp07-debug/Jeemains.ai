"""TEST-ONLY (T1, 7 Dec 2026) UI walk: Fix page "Dobara koshish karo" for a storage hold. /api routed to tests/storage_retry_bridge530.py.
Run: cd /app/backend && BRIDGE_OUT=/tmp/uibridge_r530 BRIDGE_PORT=8791 python tests/ui_storage_retry530.py"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, BASE, say, RESULT  # noqa: E402

INFO = json.load(open(os.environ['BRIDGE_OUT'] + '/bridge.json'))
SS = '/app/.screenshots/ui530'; os.makedirs(SS, exist_ok=True)


def url(k):
    return f"{BASE}/super-admin/fix/{INFO[k]['book']}/{INFO[k]['mock']}"


async def fixed(page, k, timeout=20000):
    await page.goto(url(k)); await page.wait_for_selector('[data-testid=held-fixer-title]', timeout=timeout)
    await page.wait_for_function("() => !document.querySelector('[data-testid=held-fixer-title]').innerText.includes('Khul raha')", timeout=timeout)
    await page.wait_for_timeout(600)


async def owner(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size)
    at = lambda t: page.locator(f'[data-testid={t}]')  # noqa: E731
    calls = []
    page.on('request', lambda r: calls.append((r.method, r.url.split('/api')[-1], r.post_data)) if '/api/admin/books/' in r.url else None)
    try:
        await page.goto(BASE + '/super-admin/fix'); await page.wait_for_selector('[data-testid=fix-page]', timeout=25000); await page.wait_for_timeout(2500)
        listed = [await at('fix-item-' + INFO[k]['mock']).count() for k in ('off', 'on', 'real')]
        say(f'{size}: Fix karna hai lists the three held mocks', listed == [1, 1, 1], listed)
        await fixed(page, 'off')
        box = at('held-storage-retry')
        say(f'{size}: storage-held mock shows the retry box with the no-mistake text', await box.is_visible() and 'koi galti nahi' in await box.inner_text(), await box.count())
        btn = at('held-storage-retry-button')
        say(f'{size}: button says Dobara koshish karo and is enabled', (await btn.inner_text()).strip() == 'Dobara koshish karo' and await btn.is_enabled(), await btn.inner_text())
        say(f'{size}: the raw storage note is not shown beside the no-mistake box', await at('held-general').count() == 0)
        if size == 'mob':
            await overflow(page, size + ' fix page')
        await box.scroll_into_view_if_needed(); await page.screenshot(path=f'{SS}/{size}_box.jpg', quality=40, type='jpeg')
        calls.clear()
        await btn.click()
        await page.wait_for_selector('[data-sonner-toast]', timeout=10000)
        toast = await page.locator('[data-sonner-toast]').first.inner_text()
        say(f'{size}: success toast after the click', 'Dobara check shuru' in toast, toast)
        gets = [c for c in calls if c[0] == 'GET' and c[1] == f"/admin/books/{INFO['off']['book']}"]
        posts = [c for c in calls if c[0] == 'POST' and c[1].endswith('/control')]
        body = json.loads(posts[0][2]) if posts else {}
        say(f'{size}: GET book revision then POST control {{revision, action:retry}}', gets and posts and body.get('action') == 'retry' and isinstance(body.get('revision'), int), (gets, posts))
        await page.wait_for_timeout(12500)   # HeldFixer reloads at 4 s and 11 s
        say(f'{size}: after reload the page says nothing left to fix (state ready), no retry box',
            await at('held-fixer-clear').count() == 1 and await at('held-storage-retry').count() == 0, (await at('held-fixer-clear').count(), await at('held-storage-retry').count()))
        await page.screenshot(path=f'{SS}/{size}_after.jpg', quality=40, type='jpeg')
        # the publish_requested=True one
        await fixed(page, 'on'); await at('held-storage-retry-button').click(); await page.wait_for_timeout(12500)
        say(f'{size}: Live-requested held mock: after retry nothing to fix', await at('held-fixer-clear').count() == 1, await at('held-fixer-clear').count())
        await page.goto(BASE + '/super-admin/fix'); await page.wait_for_selector('[data-testid=fix-page]', timeout=25000); await page.wait_for_timeout(2500)
        left = [await at('fix-item-' + INFO[k]['mock']).count() for k in ('off', 'on', 'real')]
        say(f'{size}: both storage mocks left "Fix karna hai"; the real one stays', left == [0, 0, 1], left)
        await page.goto(BASE + '/super-admin/fix?tab=ready'); await page.wait_for_timeout(3000)
        say(f'{size}: the Live-off mock is in "Live ke liye taiyaar"', await at('fix-item-' + INFO['off']['mock']).count() == 1, await at('fix-item-' + INFO['off']['mock']).count())
        await fixed(page, 'real')
        say(f'{size}: real issue + storage note: no retry box', await at('held-storage-retry').count() == 0)
        await fixed(page, 'ready')
        say(f'{size}: ready mock: no retry box', await at('held-storage-retry').count() == 0 and await at('held-fixer-clear').count() == 1)
        print('   bad responses:', [b for b in bad if '/dream' not in b[1]][:8]); print('   console errors:', logs[:5])
    finally:
        await br.close()


async def reviewer(pw):
    br, page, bad, logs = await open_as(pw, 'reviewer', 'desk')
    at = lambda t: page.locator(f'[data-testid={t}]')  # noqa: E731
    try:
        await fixed(page, 'off')
        say('reviewer: Fix page opens', await at('held-fixer').count() == 1)
        say('reviewer: no retry box (owner only)', await at('held-storage-retry').count() == 0)
    finally:
        await br.close()


async def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'desk'
    async with async_playwright() as pw:
        if which == 'reviewer':
            await reviewer(pw)
        else:
            await owner(pw, which)
    print('TOTAL', len(RESULT), 'PASS', sum(ok for _, ok in RESULT), 'FAIL', sum(not ok for _, ok in RESULT))

asyncio.run(main())
