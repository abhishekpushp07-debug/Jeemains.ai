"""TEST-ONLY browser walk (8 Dec 2026, owner: no "AI" word on student or public screens). Preview frontend, /api to tests/signin_bridge.py
(disposable DB, TEST students). Reads what a person or Google sees on each page: the visible words, the tab title, Google's line, the
share text, image alt / aria-label / title. The brand JEELIVE.AI / jeelive.ai is allowed. Saves the "after" pictures (phone + laptop).
Run: bash tests/runners/signin_ui.sh ui_no_ai_words1208"""
import asyncio
import re

from playwright.async_api import async_playwright

from signin_walk_kit import BASE, no_errors, open_dev, say, sign_in, total

WORD = re.compile(r"(?<![A-Za-z0-9_.])(AI|A\.I\.|एआई|Artificial Intelligence|ChatGPT|GPT|Claude|Gemini|OpenAI|gpt-[0-9][\w.-]*)(?![A-Za-z0-9_])|\bAI-")
BRAND = re.compile(r'JEELIVE\.AI|jeelive\.ai', re.I)
SEEN = """() => { const t = [document.body.innerText, document.title];
  document.querySelectorAll('meta[name="description"],meta[property^="og:"],meta[name^="twitter:"]').forEach(m => t.push(m.content || ''));
  document.querySelectorAll('[alt],[aria-label],[title],[placeholder]').forEach(e => ['alt', 'aria-label', 'title', 'placeholder'].forEach(a => { const v = e.getAttribute(a); if (v) t.push(v); }));
  return t.join('\\n'); }"""
PUBLIC = ['/', '/mission', '/series/all-india-jee', '/guides', '/how-we-check', '/about', '/jee-main/free-mock-tests', '/jee-main/pyq',
          '/jee-main/2027', '/jee-main/chapter-wise/physics', '/bitsat/free-mock-tests', '/privacy', '/accessibility', '/contact', '/login', '/signup', '/forgot-pin']
STUDENT = ['/home', '/profile', '/series/all-india-jee', '/mission', '/rank', '/exams/jee-main', '/my-tests', '/high-chance', '/choice', '/score-200']
SHOTS = '/app/.screenshots/no_ai/after_'


def found(text):
    s = BRAND.sub('', text)
    return [s[max(0, m.start() - 50):m.end() + 30].replace('\n', ' ') for m in WORD.finditer(s)]


async def look(page, path, who, name):
    await page.goto(BASE + path, wait_until='domcontentloaded')
    await page.wait_for_timeout(2500)
    hit = found(await page.evaluate(SEEN))
    say(f'{name} {who} {path}: no "AI" word (words, title, Google line, share text, alt)', not hit, hit[:4])


async def main():
    async with async_playwright() as pw:
        for name in ('android_phone', 'laptop'):
            br, ctx, page = await open_dev(pw, name)
            for path in PUBLIC:
                await look(page, path, 'signed out', name)
                if path in ('/', '/mission', '/series/all-india-jee'):
                    await page.screenshot(path=f'{SHOTS}{name}_public{path.replace("/", "_") or "_home"}.png', full_page=False)
            await page.goto(BASE + '/series/all-india-jee', wait_until='domcontentloaded')
            about = page.get_by_test_id('series-about')
            await about.wait_for(timeout=30000)
            await about.click()
            await page.get_by_test_id('series-explainer').wait_for(timeout=15000)
            hit = found(await page.evaluate(SEEN))
            say(f'{name}: the series "about" pop-up has no "AI" word', not hit, hit[:4])
            await page.screenshot(path=f'{SHOTS}{name}_series_about.png')
            await sign_in(page)
            for path in STUDENT:
                await look(page, path, 'signed in', name)
                if path in ('/home', '/profile'):
                    await page.screenshot(path=f'{SHOTS}{name}_student{path.replace("/", "_")}.png')
            card = page.locator('.sf-foot .sf-ai')
            await page.goto(BASE + '/home', wait_until='domcontentloaded')
            await card.wait_for(timeout=30000)
            say(f'{name}: Home AITS card says "100% Astra"', (await card.inner_text()).strip() == '100% Astra', await card.inner_text())
            await card.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SHOTS}{name}_home_card.png')
            no_errors(page, name)
            await br.close()
    total()


if __name__ == '__main__':
    asyncio.run(main())
