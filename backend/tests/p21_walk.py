"""TEST-ONLY (NeetLive Phase 21, JRN-179/181, pockets V/W): a TEST student opens /exams and the old JEE / BITSAT / COMEDK hub URLs,
then the owner opens Super Admin Master. Read-only. Pictures -> /root/p2/p21_*.jpg. Secrets are read from the backend, never printed."""
import asyncio, json, subprocess
from playwright.async_api import async_playwright

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
pid = subprocess.check_output(['pgrep', '-f', 'uvicorn server:app']).split()[0].decode()
ENV = {k: v.strip().strip('"') for k, v in (l.strip().split('=', 1) for l in open('/app/backend/.env') if '=' in l)}
ENV.update(dict(x.split('=', 1) for x in open(f'/proc/{pid}/environ').read().split('\0') if '=' in x))
PATHS = ['/exams', '/exams/jee-main', '/exams/bitsat', '/exams/comedk', '/exams/jee-main/pyq', '/exams/jee-main/jan-2027', '/exams/bitsat/mocks',
         '/exams/comedk/chapters', '/exams/jee-main/results', '/exams?exam=JEE%20Main']
WORDS = ('JEE', 'BITSAT', 'COMEDK')


async def main():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 390, 'height': 860})
        pg = await ctx.new_page()
        await pg.goto(BASE + '/login', wait_until='networkidle')
        await pg.fill('[data-testid=student-login-phone-input]', '6000000933'); await pg.fill('[data-testid=student-pin-input]', '4821')
        await pg.click('[data-testid=student-login-continue-button]'); await pg.wait_for_url(lambda u: '/login' not in u, timeout=20000)
        out['student_login'] = pg.url.replace(BASE, '')
        for path in PATHS:
            await pg.goto(BASE + path, wait_until='networkidle')
            try:
                await pg.wait_for_selector('[data-testid=exam-hub-page]', timeout=15000)
            except Exception:   # noqa: BLE001
                out[path] = {'url': pg.url.replace(BASE, ''), 'hub': False}; continue
            body = await pg.inner_text('main') if await pg.locator('main').count() else await pg.inner_text('body')
            out[path] = {'url': pg.url.replace(BASE, ''), 'title': await pg.inner_text('[data-testid=exam-hub-eyebrow]'), 'exam_words': [w for w in WORDS if w in body]}
        out['sideways_390'] = await pg.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
        await pg.screenshot(path='/root/p2/p21_hub_390.jpg', quality=45, type='jpeg')
        await ctx.close()
        ctx = await br.new_context(viewport={'width': 1440, 'height': 900})
        out['owner_login'] = (await ctx.request.post(BASE + '/api/auth/login', data={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})).status
        pg = await ctx.new_page()
        await pg.goto(BASE + '/super-admin', wait_until='networkidle')
        await pg.wait_for_selector('[data-testid=master-exam-grid]', timeout=20000)
        cards = pg.locator('[data-testid=master-exam-grid] .master-exam-card')
        out['master_cards'] = [await cards.nth(i).get_attribute('data-testid') for i in range(await cards.count())]
        card = pg.locator('[data-testid=master-exam-neet-ug]')
        out['master_card'] = {'class': await card.get_attribute('class'), 'text': (await card.inner_text()).split('\n'),
                              'colour': await card.evaluate("e => getComputedStyle(e).getPropertyValue('--exam-colour').trim()")}
        await card.scroll_into_view_if_needed()
        await pg.screenshot(path='/root/p2/p21_master_1440.jpg', quality=45, type='jpeg')
        await pg.goto(BASE + '/exams/jee-main', wait_until='networkidle')
        out['owner_/exams/jee-main'] = pg.url.replace(BASE, '')
        await br.close()
    print(json.dumps(out, indent=1))


asyncio.run(main())
