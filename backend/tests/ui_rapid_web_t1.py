"""T1 independent walk (Dec 2026): Rapid Fire in-browser link on desktop/laptop/iPhone/iPad, Google Play unchanged on Android.
Preview frontend, /api routed to the isolated test bridge. Arena and Play Store are stand-in pages (nothing reaches them).
Env: BRIDGE_JSON (default /tmp/uibridge_rf_ta/bridge.json), BRIDGE_PORT (default 8787).
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

B = json.load(open(os.environ.get('BRIDGE_JSON', '/tmp/uibridge_rf_ta/bridge.json')))
BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0].rstrip('/')
API = 'http://127.0.0.1:' + os.environ.get('BRIDGE_PORT', '8787')
SS = '/app/.screenshots/rapid_web_t1'; os.makedirs(SS, exist_ok=True)
ARENA = 'https://jeelive-mobile.emergent.host/api/arena'
PLAY = 'https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15'
IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1'
MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
AND = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
TAB = 'Mozilla/5.0 (Linux; Android 13; SM-X710) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
DEV = {'desk': ((1920, 800), None), 'laptop': ((1366, 768), None), 'iphone': ((390, 844), IOS), 'ipad': ((820, 1180), MAC),
       'ipad_land': ((1180, 820), MAC), 'iphone340': ((340, 740), IOS), 'android': ((390, 844), AND), 'tablet': ((800, 1280), TAB)}
DROID = ('android', 'tablet')
R = []
NOISE = ('/dream', '/mission/me', '/collect', '/question-tags/')


def say(n, ok, d=''):
    R.append((n, bool(ok))); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:400]), flush=True)


async def open_dev(pw, dev, signed, app_first=None, reduced=False):
    (w, h), ua = DEV[dev]
    br = await pw.chromium.launch()
    kw = {'viewport': {'width': w, 'height': h}, 'has_touch': dev not in ('desk', 'laptop')}
    if ua: kw['user_agent'] = ua
    if reduced: kw['reduced_motion'] = 'reduce'
    ctx = await br.new_context(**kw)
    if dev.startswith('ipad'):
        await ctx.add_init_script("Object.defineProperty(Navigator.prototype,'maxTouchPoints',{get:()=>5})")
    if signed:
        await ctx.add_cookies([{'name': k, 'value': v, 'url': BASE} for k, v in B['hero'].items()])
    page = await ctx.new_page(); errs, bad, leaks = [], [], []

    async def to_bridge(route):
        req = route.request
        if not req.url.startswith(BASE):
            return await route.abort()
        hd = {k: v for k, v in req.headers.items() if k.lower() not in ('cookie', 'host', 'origin', 'referer')}
        hd['cookie'] = '; '.join(f"{c['name']}={c['value']}" for c in await ctx.cookies(BASE)); hd['origin'] = BASE
        try:
            await route.fulfill(response=await route.fetch(url=req.url.replace(BASE, API), headers=hd))
        except Exception:  # noqa: BLE001
            await route.abort()
    await page.route('**/api/**', to_bridge)
    if app_first is not None:
        await page.route(BASE + '/api/app-first**', lambda r: r.fulfill(status=200, body=json.dumps({'on': app_first}), content_type='application/json'))
    await page.route(ARENA + '**', lambda r: r.fulfill(status=200, body='<html><body>ARENA</body></html>', content_type='text/html'))
    await ctx.route('https://play.google.com/**', lambda r: r.fulfill(status=200, body='<html><body>PLAY</body></html>', content_type='text/html'))
    await ctx.route('https://jeelive-mobile.emergent.host/**', lambda r: (leaks.append(r.request.url), r.abort())[1])
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.on('response', lambda r: bad.append((r.status, r.url.split('/api')[-1][:80])) if r.url.startswith(BASE + '/api/') and r.status >= 400 else None)
    return br, ctx, page, errs, bad, leaks


async def attrs(loc):
    return {k: await loc.get_attribute(k) for k in ('href', 'target', 'rel', 'aria-label', 'title')}


async def overflow(page, tag):
    vw, sw = await page.evaluate('[document.documentElement.clientWidth, document.documentElement.scrollWidth]')
    say(f'{tag}: no sideways scroll', sw <= vw + 1, (vw, sw))


async def card_checks(page, card, tag, desktop):
    # layout: pill on one line, no overflow inside the card, colours
    m = await card.evaluate("""c=>{const p=c.querySelector('.rf-play'),s=c.querySelector('.rf-sub'),t=c.querySelector('.rf-title'),cr=c.getBoundingClientRect(),pr=p.getBoundingClientRect();
      const lh=parseFloat(getComputedStyle(p).lineHeight)||20;return {pillH:pr.height,pillLines:Math.round((pr.height-parseFloat(getComputedStyle(p).paddingTop)*2)/lh),
      pillInside:pr.right<=cr.right+0.5&&pr.left>=cr.left,cardW:cr.width,scrollW:c.scrollWidth,clientW:c.clientWidth,title:t.innerText,
      subColor:getComputedStyle(s).color,bg:getComputedStyle(c).backgroundImage.slice(0,40),anim:getComputedStyle(c.querySelector('.rf-gem img')).animationName,
      gemRadius:getComputedStyle(c.querySelector('.rf-gem')).borderRadius,pillBg:getComputedStyle(p).backgroundColor,textWrap:pr.width}}""")
    say(f'{tag}: card title RAPID FIRE, gold pill, round orb, spinning diamond', m['title'].strip() == 'RAPID FIRE' and m['pillBg'] == 'rgb(247, 169, 40)'
        and m['gemRadius'] == '50%' and m['anim'] == 'quiz-spin', m)
    say(f'{tag}: pill on one line and inside the card', m['pillLines'] <= 1 and m['pillInside'] and m['scrollW'] <= m['clientW'] + 1, m)
    if desktop:
        b = await card.bounding_box()
        await card.hover(); await page.wait_for_timeout(400)
        b2 = await card.bounding_box()
        say(f'{tag}: hover lifts the card', b2['y'] < b['y'] - 1, (b['y'], b2['y']))
        await page.mouse.move(0, 0)


async def signed_out(pw, dev):
    br, ctx, page, errs, bad, leaks = await open_dev(pw, dev, False)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/'); await T('landing-play').wait_for(timeout=40000); await page.wait_for_timeout(1500)
        say(f'{dev} /: signed-out header has no Rapid Fire mark', await T('header-rapid-fire').count() == 0)
        card = T('landing-rapid-fire-card')
        if dev in DROID:
            say(f'{dev} /: no landing Rapid Fire card', await card.count() == 0)
        else:
            order = await page.evaluate("""()=>{const c=document.querySelector('[data-testid=landing-rapid-fire-card]');if(!c)return null;
              return [c.previousElementSibling&&c.previousElementSibling.getAttribute('data-testid'),c.previousElementSibling&&c.previousElementSibling.className,c.nextElementSibling&&c.nextElementSibling.getAttribute('data-testid')]}""")
            say(f'{dev} /: card between practice grid and Play badge', order and order[2] == 'landing-play', order)
            a = await attrs(card)
            say(f'{dev} /: card same-tab arena link', a['href'] == ARENA and a['target'] is None, a)
            await card.scroll_into_view_if_needed()
            await card_checks(page, card, f'{dev} /', dev in ('desk', 'laptop', 'ipad_land'))
            if dev in ('iphone', 'iphone340', 'desk'):
                await page.screenshot(path=f'{SS}/{dev}_landing.png', quality=40, type='jpeg')
            if dev.startswith('iphone'):
                await overflow(page, f'{dev} /')
            await card.click(); await page.wait_for_url(ARENA + '**', timeout=10000)
            say(f'{dev} /: card opens arena same tab (signed out)', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)
        say(f'{dev} /: no page errors, no leaks', not errs and not leaks, (errs, leaks))
    except Exception as e:  # noqa: BLE001
        say(f'{dev} signed-out flow', False, e)
    finally:
        await br.close()


async def signed_in(pw, dev):
    br, ctx, page, errs, bad, leaks = await open_dev(pw, dev, True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1500)
        for tid in ('header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire'):
            n = await T(tid).count()
            if not n:
                print(f'  info {dev}: {tid} not rendered'); continue
            a = await attrs(T(tid).first); vis = await T(tid).first.is_visible()
            t = None if tid == 'home-for-you-rapid-fire' else ('Rapid Fire · app on Google Play' if dev in DROID else 'Rapid Fire · play in your browser')
            exp = ({'href': PLAY, 'target': '_blank', 'rel': 'noopener noreferrer', 'aria-label': 'Rapid Fire: JEELIVE.AI app on Google Play', 'title': t}
                   if dev in DROID else {'href': ARENA, 'target': None, 'rel': None, 'aria-label': 'Rapid Fire: play in your browser', 'title': t})
            say(f'{dev} /home: {tid} attrs (visible={vis})', a == exp, a)
            if tid == 'bottom-tab-rapid-fire':
                lab = (await T(tid).first.inner_text()).strip()
                say(f'{dev} /home: bottom orb label QUIZ', lab.upper() == 'QUIZ', lab)
        card = T('home-rapid-fire-card')
        if dev in DROID:
            say(f'{dev} /home: no Rapid Fire card', await card.count() == 0)
        else:
            prev = await card.evaluate("c=>c.previousElementSibling&&c.previousElementSibling.getAttribute('data-testid')")
            choice = await T('home-choice-card').count()  # ChoiceCard renders null while the owner's Choice switches are Off
            say(f'{dev} /home: card right after Choice card (or Misfire card when Choice is hidden)', prev == ('home-choice-card' if choice else 'home-misfire-card'), (prev, choice))
            sub = (await T('home-rapid-fire-card-sub').inner_text()).strip(); pl = (await T('home-rapid-fire-card-play').inner_text()).strip()
            say(f'{dev} /home: card texts', sub == 'Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo.' and pl == 'Play now', (sub, pl))
            await card.scroll_into_view_if_needed()
            await card_checks(page, card, f'{dev} /home', dev in ('desk', 'laptop', 'ipad_land'))
            if dev.startswith('iphone'):
                await overflow(page, f'{dev} /home')
            await page.screenshot(path=f'{SS}/{dev}_home.png', quality=40, type='jpeg')
            # every visible mark -> arena same tab, no Apple dialog
            for tid in ('home-rapid-fire-card', 'header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire'):
                if not await T(tid).count() or not await T(tid).first.is_visible():
                    continue
                await T(tid).first.click(); await page.wait_for_url(ARENA + '**', timeout=10000)
                say(f'{dev} /home: {tid} click -> arena same tab', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)
                await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(800)
        if dev in DROID:
            vis = [t for t in ('header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire') if await T(t).count() and await T(t).first.is_visible()]
            for tid in vis:
                before = page.url
                async with ctx.expect_page(timeout=8000) as p:
                    await T(tid).first.click()
                tab = await p.value; await tab.wait_for_load_state()
                say(f'{dev} /home: {tid} opens Play in new tab, page stays', tab.url.startswith(PLAY) and page.url == before, (tab.url, page.url))
                await tab.close()
        # result page
        await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await T('results-review-shortcuts').wait_for(timeout=45000); await page.wait_for_timeout(1000)
        link = T('results-rapid-fire')
        if dev in DROID:
            say(f'{dev} result: no Revise in Rapid Fire', await link.count() == 0)
        else:
            info = await link.evaluate("""l=>({cls:l.className,svg:!!l.querySelector('svg.lucide-zap'),txt:l.innerText.trim(),href:l.getAttribute('href'),target:l.getAttribute('target'),
               parent:l.closest('[data-testid=results-review-shortcuts]')&&'results-review-shortcuts',h:l.getBoundingClientRect().height,w:l.getBoundingClientRect().width,
               pr:l.closest('[data-testid=results-review-shortcuts]').getBoundingClientRect().right,r:l.getBoundingClientRect().right,ws:getComputedStyle(l).whiteSpace})""")
            say(f'{dev} result: Revise in Rapid Fire link', info['cls'].split() == ['btn', 'btn-secondary'] and info['svg'] and info['txt'] == 'Revise in Rapid Fire'
                and info['href'] == ARENA and info['target'] is None and info['parent'] == 'results-review-shortcuts', info)
            say(f'{dev} result: link fits row (h<=60, inside parent)', info['h'] <= 60 and info['r'] <= info['pr'] + 1, info)
            await T('results-review-shortcuts').screenshot(path=f'{SS}/{dev}_result_row.png', quality=40, type='jpeg')
            if dev.startswith('iphone'):
                await overflow(page, f'{dev} result')
            # keyboard focus ring
            await link.focus(); await page.keyboard.press('Shift+Tab'); await page.keyboard.press('Tab')
            fo = await link.evaluate("l=>({f:document.activeElement===l,o:getComputedStyle(l).outlineStyle,ow:getComputedStyle(l).outlineWidth,bs:getComputedStyle(l).boxShadow})")
            say(f'{dev} result: focus ring visible on keyboard focus', fo['f'] and ((fo['o'] != 'none' and fo['ow'] != '0px') or fo['bs'] != 'none'), fo)
            await link.click(); await page.wait_for_url(ARENA + '**', timeout=10000)
            say(f'{dev} result: link -> arena same tab', page.url.startswith(ARENA) and len(ctx.pages) == 1, page.url)
        real = [b for b in bad if not any(n in b[1] for n in NOISE)]
        say(f'{dev} signed-in: no page errors / failing calls / leaks', not errs and not real and not leaks, (errs, real, leaks))
    except Exception as e:  # noqa: BLE001
        say(f'{dev} signed-in flow', False, e)
    finally:
        await br.close()


async def extras(pw):
    # desktop keyboard focus ring on the Home card, light theme, reduced motion
    br, ctx, page, errs, bad, leaks = await open_dev(pw, 'desk', True, reduced=True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1000)
        card = T('home-rapid-fire-card')
        an = await card.evaluate("c=>getComputedStyle(c.querySelector('.rf-gem img')).animationName")
        say('desk reduced-motion: no spin', an == 'none', an)
        await card.scroll_into_view_if_needed(); await page.wait_for_timeout(300)
        b = await card.bounding_box(); await card.hover(); await page.wait_for_timeout(300); b2 = await card.bounding_box()
        say('desk reduced-motion: no hover lift', abs(b2['y'] - b['y']) < 0.5, (b['y'], b2['y']))
        await card.evaluate('c=>c.previousElementSibling.focus()'); await page.keyboard.press('Tab')
        fo = await card.evaluate("c=>({f:document.activeElement===c,o:getComputedStyle(c).outlineStyle,oc:getComputedStyle(c).outlineColor,ow:getComputedStyle(c).outlineWidth})")
        say('desk: Home card focus ring on keyboard Tab', fo['f'] and fo['o'] != 'none' and fo['ow'] != '0px', fo)
        await card.screenshot(path=f'{SS}/desk_card_focus.png', quality=40, type='jpeg')
        if await T('theme-toggle').count():
            dark0 = await T('theme-toggle').get_attribute('aria-pressed')
            await T('theme-toggle').first.click(); await page.wait_for_timeout(600)
            dark1 = await T('theme-toggle').get_attribute('aria-pressed')
            await card.scroll_into_view_if_needed()
            await page.screenshot(path=f'{SS}/desk_home_theme2.png', quality=40, type='jpeg')
            await page.goto(f"{BASE}/results/{B['hero_attempt']}"); await T('results-review-shortcuts').wait_for(timeout=45000); await page.wait_for_timeout(800)
            c = await T('results-rapid-fire').evaluate("l=>({c:getComputedStyle(l).color,bg:getComputedStyle(l).backgroundColor,pbg:getComputedStyle(document.body).backgroundColor})")
            print('  info theme', dark0, '->', dark1, 'result link colours', c)
            await T('results-review-shortcuts').screenshot(path=f'{SS}/desk_result_theme2.png', quality=40, type='jpeg')
            say('desk: theme toggled', dark0 != dark1, (dark0, dark1))
        say('desk extras: no page errors', not errs, errs)
    except Exception as e:  # noqa: BLE001
        say('desk extras', False, e)
    finally:
        await br.close()
    # iPhone light theme + App-first ON: Rapid Fire taps never show the Apple dialog; Play badge still does
    br, ctx, page, errs, bad, leaks = await open_dev(pw, 'iphone', True, app_first=True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1500)
        await T('bottom-tab-rapid-fire').first.click(); await page.wait_for_timeout(1200)
        say('iphone app-first ON: QUIZ orb -> arena, no Apple dialog', page.url.startswith(ARENA) and await T('apple-rapid-card').count() == 0, page.url)
        await page.goto(BASE + '/home'); await T('home-greeting').wait_for(timeout=45000); await page.wait_for_timeout(1000)
        await T('home-rapid-fire-card').click(); await page.wait_for_timeout(1200)
        say('iphone app-first ON: Home card -> arena, no Apple dialog', page.url.startswith(ARENA), page.url)
        await page.goto(BASE + '/'); await page.wait_for_timeout(2500)
        badge = T('landing-play-badge')
        if await badge.count():
            await badge.first.click(); await page.wait_for_timeout(1200)
            ok = await T('apple-rapid-title').count() and (await T('apple-rapid-title').inner_text()).strip() == 'JEELIVE.AI app abhi sirf Android par hai.'
            say('iphone app-first ON: Play badge shows new Apple dialog text', ok)
            if ok:
                await page.screenshot(path=f'{SS}/iphone_apple_dialog.png', quality=40, type='jpeg')
        else:
            print('  info: landing-play-badge not present for signed-in (redirect?) url=', page.url)
        say('iphone app-first: no page errors', not errs, errs)
    except Exception as e:  # noqa: BLE001
        say('iphone app-first flow', False, e)
    finally:
        await br.close()
    # Android phone with App-first ON, signed out (glimpse): Rapid Fire stays Google Play
    br, ctx, page, errs, bad, leaks = await open_dev(pw, 'android', False, app_first=True)
    T = page.get_by_test_id
    try:
        await page.goto(BASE + '/home'); await page.wait_for_timeout(5000)
        for tid in ('header-rapid-fire', 'bottom-tab-rapid-fire', 'home-for-you-rapid-fire'):
            if await T(tid).count():
                a = await attrs(T(tid).first)
                say(f'android glimpse: {tid} Google Play', a['href'] == PLAY and a['target'] == '_blank', a)
        say('android glimpse: no Rapid Fire card', await T('home-rapid-fire-card').count() == 0 and await T('landing-rapid-fire-card').count() == 0)
        say('android glimpse: no page errors', not errs, errs)
    except Exception as e:  # noqa: BLE001
        say('android glimpse flow', False, e)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for dev in DEV:
            await signed_out(pw, dev)
            await signed_in(pw, dev)
        await extras(pw)
    f = [r for r in R if not r[1]]
    print(f'TOTAL {len(R)} PASS {len(R) - len(f)} FAIL {len(f)}')
    for n, _ in f:
        print('  FAILED:', n)


asyncio.run(main())
