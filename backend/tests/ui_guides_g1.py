"""TEST-ONLY (5 Dec, JEE Guides) browser walk at 390 px and 1920 px; /api goes to tests/guides_bridge.py (disposable DB, one owner,
two published TEST guides and one draft). Signed out: /guides, an article, a draft (not found), an unknown slug. Owner: the draft
preview, Super Admin › Guides (paste a new article, publish it, see it on /guides). Prints PASS / FAIL and a total.
Run: tests/runners/guides_g1.sh
"""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault('BRIDGE_OUT', '/tmp/uibridge_g1'); os.environ.setdefault('BRIDGE_PORT', '8784')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright.async_api import async_playwright  # noqa: E402
from ui_cut210 import open_as, overflow, quiet, BASE  # noqa: E402

SS = '/app/.screenshots/g1'; os.makedirs(SS, exist_ok=True)
PASS, FAIL = [], []
NEW = "slug: test-pasted-guide\n# TEST Pasted guide\nA pasted paragraph that the owner saves from the desk.\n"


def say(name, ok, info=''):
    (PASS if ok else FAIL).append(name)
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(info)[:300]), flush=True)


async def anon_walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'anon', size); S = page.get_by_test_id
    try:
        await page.goto(BASE + '/guides'); await S('guides-list').wait_for(timeout=30000); await page.wait_for_timeout(800)
        cards = await page.locator('[data-testid^="guide-card-"]').count()
        say(f'{size}: /guides lists the 2 published guides (not the draft)', cards == 2 and await S('guide-card-test-draft-guide').count() == 0, cards)
        say(f'{size}: /guides H1 + title', (await S('guides-h1').inner_text()).strip() == 'JEE Guides' and 'JEE Guides' in await page.title(), await page.title())
        canon = await page.evaluate("document.querySelector('link[rel=canonical]')?.href")
        say(f'{size}: /guides canonical', canon == BASE.rstrip('/') + '/guides', canon)
        await page.screenshot(path=f'{SS}/{size}_index.jpg', quality=45, type='jpeg', full_page=True)
        await S('guide-card-test-mock-score-leak').locator('a').first.click() if await S('guide-card-test-mock-score-leak').locator('a').count() else await S('guide-card-test-mock-score-leak').click()
        await S('guide-article').wait_for(timeout=20000); await page.wait_for_timeout(800)
        say(f'{size}: card opens the article', page.url.endswith('/guides/test-mock-score-leak'), page.url)
        say(f'{size}: article H1', (await S('guide-h1').inner_text()).strip() == 'TEST Where your mock score leaks', await S('guide-h1').inner_text())
        body = await S('guide-body').evaluate("b => ({h2: b.querySelectorAll('h2').length, ul: b.querySelectorAll('ul li').length, ol: b.querySelectorAll('ol li').length, strong: [...b.querySelectorAll('strong')].map(e => e.textContent), pyq: b.querySelectorAll('a[href=\"/jee-main/pyq\"]').length, scripts: b.querySelectorAll('script').length, text: b.textContent.includes('<script>alert(1)</script>')})")
        say(f'{size}: body: h2, list, bold, link; <script> shown as text', body['h2'] >= 1 and body['ul'] == 2 and body['ol'] == 2 and 'bold words' in body['strong']
            and body['pyq'] == 1 and body['scripts'] == 0 and body['text'], body)
        meta = await page.evaluate("({t:document.title,d:document.querySelector('meta[name=description]')?.content,c:document.querySelector('link[rel=canonical]')?.href,r:document.querySelector('meta[name=robots]')?.content||''})")
        say(f'{size}: article title, description, canonical, indexable', meta['t'].startswith('TEST Where your mock score leaks') and meta['d'].startswith('First paragraph')
            and meta['c'] == BASE.rstrip('/') + '/guides/test-mock-score-leak' and 'noindex' not in meta['r'], meta)
        prac = await S('guide-practice').locator('a').evaluate_all('els => els.map(e => e.getAttribute("href"))')
        say(f'{size}: practice links back to the free mocks', '/jee-main/free-mock-tests' in prac, prac)
        more = await S('guide-more').locator('a').evaluate_all('els => els.map(e => e.getAttribute("href"))') if await S('guide-more').count() else []
        say(f'{size}: "more guides" links the other one', '/guides/test-two-pass-mock-strategy' in more, more)
        if size == 'mob':
            await overflow(page, 'mob article')
        await page.screenshot(path=f'{SS}/{size}_article.jpg', quality=45, type='jpeg', full_page=True)
        await page.goto(BASE + '/guides/test-draft-guide'); await S('guide-missing').wait_for(timeout=20000)
        r = await page.evaluate("document.querySelector('meta[name=robots]')?.content||''")
        say(f'{size}: signed out, a draft is "not found" and noindex', 'noindex' in r and await S('guide-body').count() == 0, r)
        await page.goto(BASE + '/guides/no-such-guide-here'); await S('guide-missing').wait_for(timeout=20000)
        say(f'{size}: unknown slug -> not found with a way back', await S('guide-missing-all').count() == 1)
        b, l = quiet(bad, logs)
        say(f'{size}: signed out: no page errors', not [x for x in l if 'PAGEERROR' in x], l[:4])
        print(size, 'anon bad', b[:8], flush=True)
    finally:
        await br.close()


async def owner_walk(pw, size):
    br, page, bad, logs = await open_as(pw, 'owner', size); S = page.get_by_test_id
    try:
        await page.goto(BASE + '/guides/test-draft-guide'); await S('guide-draft-banner').wait_for(timeout=30000)
        r = await page.evaluate("document.querySelector('meta[name=robots]')?.content||''")
        say(f'{size}: owner previews the draft (banner, noindex)', 'noindex' in r and (await S('guide-h1').inner_text()).strip() == 'TEST Draft guide', r)
        await page.goto(BASE + '/super-admin/guides'); await S('admin-guides').wait_for(timeout=30000); await S('guides-list-admin').wait_for(timeout=20000)
        say(f'{size}: desk counts 2 published · 1 draft', '2 published · 1 draft' in await S('guides-counts').inner_text(), await S('guides-counts').inner_text())
        await S('guides-paste').fill('# Only a heading for this test\n'); await S('guides-paste-save').click(); await S('guides-log-0').wait_for(timeout=20000)
        say(f'{size}: a bad paste explains itself and keeps the text', 'paragraph' in await S('guides-log-0').inner_text() and '# Only a heading' in await S('guides-paste').input_value(),
            await S('guides-log-0').inner_text())
        await S('guides-paste').fill(NEW); await S('guides-paste-save').click(); await page.wait_for_timeout(2500)
        say(f'{size}: pasted article saves as a draft', '/guides/test-pasted-guide' in await S('guides-log-0').inner_text() and 'draft' in (await S('guide-status-test-pasted-guide').inner_text()).lower()
            and await S('guides-paste').input_value() == '', await S('guides-log-0').inner_text())
        await S('guide-toggle-test-pasted-guide').click(); await page.wait_for_timeout(2500)
        say(f'{size}: Publish turns it live', 'published' in (await S('guide-status-test-pasted-guide').inner_text()).lower(), await S('guide-status-test-pasted-guide').inner_text())
        await page.screenshot(path=f'{SS}/{size}_desk.jpg', quality=45, type='jpeg', full_page=True)
        if size == 'mob':
            await overflow(page, 'mob desk')
        await page.goto(BASE + '/guides'); await S('guides-list').wait_for(timeout=20000)
        say(f'{size}: the new guide is on /guides', await S('guide-card-test-pasted-guide').count() == 1)
        await page.goto(BASE + '/super-admin/guides'); await S('guide-toggle-test-pasted-guide').wait_for(timeout=20000)
        await S('guide-toggle-test-pasted-guide').click(); await page.wait_for_timeout(2500)  # back to draft for the next size
        page.once('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await S('guide-hide-test-pasted-guide').click(); await page.wait_for_timeout(2500)
        say(f'{size}: hide removes it from the desk', await S('guide-row-test-pasted-guide').count() == 0)
        b, l = quiet(bad, logs)
        say(f'{size}: owner: no page errors', not [x for x in l if 'PAGEERROR' in x], l[:4])
        print(size, 'owner bad', b[:8], flush=True)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for size in ('mob', 'desk'):
            for walk in (anon_walk, owner_walk):
                try:
                    await walk(pw, size)
                except Exception as e:  # noqa: BLE001
                    say(f'{size}: {walk.__name__} ran to the end', False, repr(e))
    print(f'TOTAL PASS {len(PASS)} FAIL {len(FAIL)}', flush=True)

asyncio.run(main())
