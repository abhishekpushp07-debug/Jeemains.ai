"""TEST-ONLY (NeetLive Phase 38, JRN-307 / 308 + pocket U): Picture badlo walked on the NEET bridge (BRIDGE_BOOKS=1, disposable DB) at 1440 and 390.
Owner, Draft (base book): opens Picture badlo for Q1's question picture, uploads a picture, previews, saves → "Badli hui". Owner, Live paper
(books['live']): a student has it open; the owner switches Q1's question picture → the player's picture links (read from the page) all change, the
old link answers 404, the new one 200. Screens → memory/neetlive/p38_eye/. No sideways scroll, no page errors."""
import asyncio, base64, io, json, os, sys, uuid
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

EYE = '/app/memory/neetlive/p38_eye/'; os.makedirs(EYE, exist_ok=True)
BK = B['books']; OK, LV = BK['base'], BK['live']


def picture(label):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (900, 320), 'white'); d = ImageDraw.Draw(im); d.rectangle((10, 10, 890, 310), outline='black', width=4); d.text((40, 140), label, fill='black')
    b = io.BytesIO(); im.save(b, 'PNG'); return base64.b64encode(b.getvalue()).decode()


async def choose(pg, b64):
    await pg.evaluate('''b64 => {const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const f = new File([raw], 'TEST_badlo.png', {type: 'image/png'});
        const dt = new DataTransfer(); dt.items.add(f); const i = document.querySelector('[data-testid=replace-file-input]'); i.files = dt.files;
        i.dispatchEvent(new Event('change', {bubbles: true}));}''', b64)


async def badlo(pg, book, mock, label, width, name, every=False):
    out = {}
    await pg.goto(BASE + f'/super-admin/fix/{book}/{mock}', wait_until='domcontentloaded')
    if every:   # a Live paper has no problems listed: the owner shows every question first
        await pg.wait_for_selector('[data-testid=held-fixer-every]', timeout=40000); await pg.click('[data-testid=held-fixer-every]')
    await pg.wait_for_selector('fieldset[data-testid$=-replace]', timeout=40000)
    tag = await pg.locator('fieldset[data-testid$=-replace]').first.get_attribute('data-testid'); out['tag'] = tag
    fix = tag[:-len('-replace')]
    out['letters'] = [l for l in 'ABCDE' if await pg.locator(f'[data-testid="{fix}-option-{l}"]').count()]
    btn = pg.locator(f'[data-testid^={tag}-]').first; out['target'] = await btn.get_attribute('data-testid')
    await btn.click(); await pg.wait_for_selector('[data-testid=replace-dialog]')
    out['live_warning'] = await pg.locator('[data-testid=replace-live-warning]').count()
    await choose(pg, picture(label)); await pg.wait_for_selector('[data-testid=replace-source-page]', timeout=40000)
    await pg.click('[data-testid=replace-whole-page]') if await pg.locator('[data-testid=replace-whole-page]').count() else None
    await pg.click('[data-testid=replace-preview-button]'); await pg.wait_for_selector('[data-testid=replace-preview-img]', timeout=30000)
    await pg.wait_for_timeout(500); await pg.screenshot(path=EYE + f'{name}_preview_{width}.png'); out['dialog_sideways'] = await pg.evaluate(SIDE)
    await pg.click('[data-testid=replace-save-button]'); await pg.wait_for_selector(f'[data-testid^={tag}-badge-]', timeout=40000)
    await pg.wait_for_timeout(600); await pg.screenshot(path=EYE + f'{name}_saved_{width}.png'); out['sideways'] = await pg.evaluate(SIDE)
    return out


async def owner(pw, width):
    br, ctx, pg = await context(pw, width); out = {}
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        out['draft'] = await badlo(pg, BK['crossing']['book'], BK['crossing']['mock'], f'TEST Draft picture {width}', width, 'draft')
        if width == 1440:
            out['live'] = await live_switch(pw, pg)
        out['errors'] = pg.errs
    finally:
        await br.close()
    return out


async def live_switch(pw, opg):
    br, ctx, pg = await context(pw, 1440); out = {}
    try:
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][1], 'pin': B['pin']})
        sid = LV['set']
        await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
        aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'p38-' + uuid.uuid4().hex[:8], 'device_checked': True}, 'POST')).get('id')
        l1 = unwrap(await api(pg, f'/api/attempts/{aid}/assets/links')).get('parts', [])
        l1 += unwrap(await api(pg, f'/api/attempts/{aid}/assets/links?look=cut')).get('parts', [])   # the player asks with the cut look
        await pg.goto(BASE + f'/attempts/{aid}', wait_until='domcontentloaded'); await pg.wait_for_timeout(4000); await pg.screenshot(path=EYE + 'player_before_1440.png')
        out['switch'] = await badlo(opg, OK['book'], OK['mock'], 'TEST Live switched picture', 1440, 'live', every=True)
        seen, got = [], {}   # listeners first, then the reload: every request of the reloaded player is seen
        pg.on('request', lambda r: seen.append(r.url) if '/api/media/pack/' in r.url else None)
        pg.on('response', lambda r: got.__setitem__(r.url, r.status) if '/api/media/pack/' in r.url else None)
        pg.on('requestfailed', lambda r: got.__setitem__(r.url, 'failed') if '/api/media/pack/' in r.url else None)
        await pg.reload(wait_until='domcontentloaded')
        await pg.wait_for_timeout(6000); await pg.screenshot(path=EYE + 'player_after_1440.png')
        l2 = unwrap(await api(pg, f'/api/attempts/{aid}/assets/links')).get('parts', [])
        l2 += unwrap(await api(pg, f'/api/attempts/{aid}/assets/links?look=cut')).get('parts', [])
        mine, got = list(seen), dict(got)   # the player's own requests only (the probes below append to `seen`, not `mine`)
        olds = {BASE + p if p.startswith('/') else p for p in l1}
        out['old_answers'] = sorted(str(got.get(u)) for u in mine if u in olds)
        out['new_names_ok'] = all(got.get(u) == 200 for u in mine if u not in olds and '-v' in u)
        old = await pg.evaluate('u => fetch(u, {credentials: "omit"}).then(r => r.status)', l1[0]) if l1 else None
        new = await pg.evaluate('u => fetch(u, {credentials: "omit"}).then(r => r.status)', l2[0]) if l2 else None
        out.update(parts=len(l1), changed=not set(l1) & set(l2) and len(l2) == len(l1), old_status=old, new_status=new,
                   player_asked_old=bool(set(mine) & {BASE + p if p.startswith('/') else p for p in l1}), player_requests=len(mine), errors=pg.errs,
                   asked_old=len(set(mine) & {BASE + p if p.startswith('/') else p for p in l1}), asked_new=len(set(mine) & {BASE + p if p.startswith('/') else p for p in l2}),
                   sample=[u.split('/')[-1][:40] for u in mine[:3]], l1s=[u.split('/')[-1][:40] for u in l1[:2]], l2s=[u.split('/')[-1][:40] for u in l2[:2]])
    finally:
        await br.close()
    return out


async def main():
    async with async_playwright() as pw:
        out = {'owner_1440': await owner(pw, 1440), 'owner_390': await owner(pw, 390)}
    o, lv = out['owner_1440'], out['owner_1440'].get('live', {})
    checks = {
        'Draft: Picture badlo saved (Badli hui) at 1440 and 390': all(out[k]['draft'].get('sideways') is False for k in out),
        'Live: the dialog warns every student sees it at once': lv.get('switch', {}).get('live_warning') == 1,
        'Live switch: every player link changed': lv.get('changed') is True,
        'Live switch: the old link 404, the new one 200': (lv.get('old_status'), lv.get('new_status')) == (404, 200),
        'Live switch: the reloaded player asks no old link at all (cut and plain looks); every new name loads (200)': lv.get('player_requests', 0) > 0 and lv.get('asked_old') == 0 and all(x in ('404', 'failed') for x in lv.get('old_answers', ['?'])) and lv.get('new_names_ok') is True,
        'NEET fix form: options A–D only, no E (1440 and 390)': all(out[k]['draft'].get('letters') == list('ABCD') for k in out),
        'no sideways scroll': not any(out[k]['draft'].get(x) for k in out for x in ('sideways', 'dialog_sideways')),
        'no page errors': not any(out[k].get('errors') for k in out) and not lv.get('errors'),
    }
    print(json.dumps({'checks': checks, 'out': out}, default=str)[:4000])
    print('P38 WALK', 'OK' if all(checks.values()) else 'FAIL', [k for k, v in checks.items() if not v])


asyncio.run(main())
