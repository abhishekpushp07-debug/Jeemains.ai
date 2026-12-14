"""TEST-ONLY (NeetLive Phase 5 W / JRN-49, 51, 59): preview walk after rotation with a network log. Chromium, 390 px.
Prints only statuses, paths and host counts; the staff login is read from backend/.env, the old one from /root/p2/old_secrets."""
import asyncio, collections, json, random
from urllib.parse import urlparse
from dotenv import dotenv_values
from playwright.async_api import async_playwright

B = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL'].rstrip('/')
V = dotenv_values('/app/backend/.env')
OLD_E, OLD_P = (open(f'/root/p2/old_secrets/{n}').read().strip() for n in ('admin_email_old', 'admin_password_old'))
HOSTS, ERRS, RES = collections.Counter(), [], {}
API = collections.Counter()
COLLECTOR_SCRIPTS = []


async def ctx(pw):
    b = await pw.chromium.launch()
    c = await b.new_context(viewport={'width': 390, 'height': 844})
    pg = await c.new_page()
    def seen(r):
        u = urlparse(r.url); HOSTS.update([u.hostname])
        if u.path.startswith('/api/'): API.update([r.method + ' ' + u.path])
        if r.resource_type == 'script' and any(x in r.url for x in ('tribeapp', '/jl.js', 'jlive-command')): COLLECTOR_SCRIPTS.append(r.url[:80])
    pg.on('request', seen)
    pg.on('console', lambda m: m.type == 'error' and ERRS.append(m.text[:90]))
    return b, pg


async def staff(pg, email, pw):
    await pg.goto(B + '/owner-login', wait_until='networkidle')
    await pg.fill('input[type=email]', email)
    await pg.fill('input[type=password]', pw)
    await pg.locator('button[type=submit]').first.click()
    await pg.wait_for_timeout(3500)
    return urlparse(pg.url).path


async def main():
    async with async_playwright() as pw:
        b, pg = await ctx(pw)
        await pg.goto(B + '/', wait_until='networkidle'); RES['landing'] = urlparse(pg.url).path
        await pg.goto(B + '/login', wait_until='networkidle'); RES['signin_page'] = urlparse(pg.url).path
        phone = '60000' + str(random.randint(10000, 99999))
        r = await pg.evaluate("""async ([p]) => { const r = await fetch('/api/auth/phone/signup', {method:'POST', credentials:'include',
            headers:{'Content-Type':'application/json'}, body: JSON.stringify({phone:p, pin:'4821', confirm_pin:'4821'})}); const j = await r.json().catch(()=>({})); return [r.status, (j.user||j).id||null]; }""", [phone])
        RES['test_student_signup'], sid = r
        await pg.goto(B + '/home', wait_until='networkidle'); await pg.wait_for_timeout(1500); RES['home'] = urlparse(pg.url).path
        for path in ('/series/all-india-jee', '/my-tests', '/rank', '/mission'):
            await pg.goto(B + path, wait_until='networkidle'); await pg.wait_for_timeout(1200); RES[path] = urlparse(pg.url).path
        await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(1500); RES['home_after_reload'] = urlparse(pg.url).path
        RES['me_after_reload'] = await pg.evaluate("fetch('/api/auth/me',{credentials:'include'}).then(r=>r.status)")
        RES['test_phone_masked'] = phone[:5] + '*****'
        await b.close()
        b, pg = await ctx(pw)
        RES['old_staff_login'] = await staff(pg, OLD_E, OLD_P)
        RES['old_staff_me'] = await pg.evaluate("fetch('/api/auth/me',{credentials:'include'}).then(r=>r.status)")
        await b.close()
        b, pg = await ctx(pw)
        RES['new_staff_login'] = await staff(pg, V['ADMIN_EMAIL'], V['ADMIN_PASSWORD'])
        await pg.goto(B + '/super-admin', wait_until='networkidle'); await pg.wait_for_timeout(2000)
        RES['super_admin'] = urlparse(pg.url).path
        RES['super_admin_topbar'] = await pg.locator('[data-testid="super-admin-topbar"]').count()
        await pg.screenshot(path='/root/p2/p5_walk_super_admin.jpg', type='jpeg', quality=50)
        RES['marked_test_account'] = await pg.evaluate("""async ([i]) => i ? (await fetch('/api/admin/students/' + i + '/test-account', {method:'POST', credentials:'include'})).status : 'no id'""", [sid])
        await b.close()
    bad = {h: n for h, n in HOSTS.items() if h and any(x in h for x in ('jeelive', 'tribeapp'))}
    json.dump(sorted(API), open('/root/p2/p6_walk_api.json', 'w'))
    print(json.dumps({'api_paths': len(API), 'collector_scripts': COLLECTOR_SCRIPTS, 'res': RES, 'hosts': dict(HOSTS), 'jeelive_or_tribeapp': bad, 'console_errors': len(ERRS), 'errs': ERRS}))


asyncio.run(main())
