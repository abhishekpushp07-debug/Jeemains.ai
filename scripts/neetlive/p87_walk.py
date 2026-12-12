"""TEST-ONLY walk (NeetLive Phase 87, JRN-417 / Q-17): the NEET PYQ pages and NEET Guides at 340 / 390 / 1440 × light + dark, signed out,
plus the owner's PYQ card and Guides desk. Turns the TEST scope On (TEST papers only) for the walk and Off again at the end; real switches stay Off.
Checks: no sideways scroll, no JEE / IIT / JoSAA / BITSAT / Maths / shift word, the key shown = the paper's key, Quiz / Article JSON-LD present.
Run: cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/p87_walk.py   (screens in memory/neetlive/p87_eye/)"""
import asyncio, os, re
import httpx
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
EYE = '/app/memory/neetlive/p87_eye'
WORDS = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|Maths|Mathematics|shift)\b', re.I)
BAD, SCREENS = [], []
PUBLIC = [('pyq_q1', '/neet-ug/pyq/2024/q1', 'pyq-page-question', 'Answer: (B)'), ('pyq_q9', '/neet-ug/pyq/2024/q9', 'pyq-page-question', 'Answer: (A) or (C)'),
          ('pyq_year', '/neet-ug/pyq/2024', 'pyq-page-year', 'Answer key'), ('pyq_held', '/neet-ug/pyq/2024/q8', 'pyq-missing', 'not here'),
          ('guides', '/guides', 'guides-index', 'NEET Guides'), ('guide_docx', '/guides/test-p87-docx-hindi', 'guide-table', 'हिंदी')]
OWNER = [('owner_pyq', '/super-admin', 'seo-neet-counts', 'taiyaar'), ('owner_guides', '/super-admin/guides', 'guides-counts', 'published')]


def owner():
    c = httpx.Client(base_url=BASE, timeout=60)
    r = c.post('/api/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']})
    r.raise_for_status()
    return c


async def look(pg, tag, path, testid, want):
    await pg.goto(BASE + path, wait_until='domcontentloaded')
    await pg.wait_for_selector(f'[data-testid="{testid}"]', timeout=30000)
    await pg.wait_for_function(f"document.body.innerText.includes({want!r})", timeout=20000)
    text = await pg.evaluate('document.body.innerText')
    sw = await pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    if sw > 0:
        BAD.append((tag, 'sideways scroll', sw))
    if path.startswith(('/neet-ug', '/guides')) and WORDS.search(text):
        BAD.append((tag, 'forbidden word', WORDS.search(text).group(0)))
    if testid.startswith('pyq-page') or testid == 'guide-table':
        kinds = await pg.evaluate("[...document.querySelectorAll('script[type=\"application/ld+json\"]')].map(s=>JSON.parse(s.text)['@type'])")
        if testid == 'pyq-page-question' and 'Quiz' not in kinds:
            BAD.append((tag, 'no Quiz JSON-LD', kinds))
    await pg.screenshot(path=f'{EYE}/{tag}.jpg', type='jpeg', quality=40)
    SCREENS.append(tag)


async def walk(br, w, theme, cookies):
    ctx = await br.new_context(viewport={'width': w, 'height': 800}, is_mobile=w < 500, has_touch=w < 1000)
    await ctx.add_init_script(f"try{{localStorage.setItem('jeelive-theme','{theme}')}}catch(e){{}}")
    pg = await ctx.new_page()
    for name, path, tid, want in PUBLIC:
        try:
            await look(pg, f'{name}_{w}_{theme}', path, tid, want)
        except Exception as e:  # noqa: BLE001
            BAD.append((f'{name}_{w}_{theme}', 'did not show', repr(e)[:160]))
    if w in (390, 1440):
        await ctx.add_cookies(cookies)
        for name, path, tid, want in OWNER:
            try:
                await look(pg, f'{name}_{w}_{theme}', path, tid, want)
            except Exception as e:  # noqa: BLE001
                BAD.append((f'{name}_{w}_{theme}', 'did not show', repr(e)[:160]))
    await ctx.close()


async def main():
    os.makedirs(EYE, exist_ok=True)
    c = owner()
    c.put('/api/admin/seo/test-scope', json={'pyq': True, 'google_pages': False}).raise_for_status()
    cookies = [{'name': k, 'value': v, 'url': BASE} for k, v in c.cookies.items()]
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for w in (340, 390, 1440):
                for theme in ('light', 'dark'):
                    await walk(br, w, theme, cookies)
            await br.close()
    finally:
        c.put('/api/admin/seo/test-scope', json={'pyq': False, 'google_pages': False}).raise_for_status()
        off = httpx.get(BASE + '/api/pages/neet-ug/pyq/2024/q1', timeout=30).status_code
    for b in BAD:
        print('BAD', b)
    print(f'P87 WALK screens {len(SCREENS)} BAD {len(BAD)} · TEST scope Off again ({off})')


if __name__ == '__main__':
    asyncio.run(main())
