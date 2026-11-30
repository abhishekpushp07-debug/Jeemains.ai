"""TEST-ONLY (T1 iteration 248) UI walk for 'Picture badlo' via the isolated bridge (tests/cut_bridge210.py on 127.0.0.1:8772).
Run: BRIDGE_OUT=/root/p2/uibridge210 python tests/ui_replace300_t1.py [discover|draft|live|reviewer|mob]"""
import asyncio, io, json, os, sys
sys.path.insert(0, '/app/backend/tests')
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
import fitz
import ui_cut210 as U

SS = '/app/.screenshots/ui300r'; os.makedirs(SS, exist_ok=True)
F = U.F; BASE = U.BASE
R = []
OPEN_ROW = None
def say(n, ok, d=''):
    R.append((n, bool(ok))); print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else ' :: ' + str(d)[:500]), flush=True)


def mkpng(path, text):
    im = Image.new('RGB', (900, 500), 'white'); d = ImageDraw.Draw(im)
    d.rectangle((40, 40, 860, 460), outline='red', width=6); d.text((80, 200), text, fill='black'); im.save(path)
def mkpdf(path):
    d = fitz.open()
    for t in ('T1 replacement page one', 'T1 replacement page two'):
        p = d.new_page(); p.insert_text((60, 80), t, fontsize=22); p.draw_rect(fitz.Rect(50, 50, 500, 300), color=(0, 0, 1))
    d.save(path)
PNG, PDF = '/tmp/t1_rep.png', '/tmp/t1_rep.pdf'
mkpng(PNG, 'T1 NEW PICTURE'); mkpdf(PDF)


async def fixpage(page, key):
    bid, mid = F[key]
    await page.goto(f'{BASE}/super-admin/fix/{bid}/{mid}?all=1')
    await page.wait_for_selector('[data-testid^="all-q-toggle-"]', timeout=30000); await page.wait_for_timeout(1000)
    # open the first cut question (it lists pieces + solution pictures)
    rows = page.locator('[data-testid^="all-q-"].all-q-row')
    pick = None
    for i in range(await rows.count()):
        if await rows.nth(i).locator('[data-testid^="all-q-cut-"]').count():
            pick = rows.nth(i); break
    pick = pick or rows.first
    global OPEN_ROW
    OPEN_ROW = await pick.locator('[data-testid^="all-q-toggle-"]').get_attribute('data-testid')
    await pick.locator('[data-testid^="all-q-toggle-"]').click(); await page.wait_for_timeout(3000)


async def reopen(page):
    """The list closes the open question 4 s and 11 s after a save (AllQuestions.saved); wait both out and open it again."""
    await page.wait_for_timeout(11800)
    t = page.get_by_test_id(OPEN_ROW); await t.scroll_into_view_if_needed()
    if await t.get_attribute('aria-expanded') != 'true':
        await t.click()
    await page.wait_for_timeout(2500)


async def testids(page, prefix):
    return await page.evaluate("(p) => [...document.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => t.startsWith(p))", prefix)


async def discover(pw):
    br, page, bad, logs = await U.open_as(pw, 'owner', 'desk')
    for key in ('draft', 'boxed_held', 'boxed'):
        await fixpage(page, key)
        ids = await testids(page, 'held-q-')
        print(key, 'held-q ids:', [i for i in ids if 'replace' in i][:40])
        print(key, 'other ids sample:', [i for i in ids if 'replace' not in i][:25])
        print(key, 'all-questions:', (await testids(page, 'all-questions'))[:20])
        await page.screenshot(path=f'{SS}/discover_{key}.jpg', quality=40)
    print('bad', bad[:8], 'logs', logs[:4])
    await br.close()


async def drag_crop(page, mob, rect=(0.1, 0.1, 0.7, 0.6)):
    area = page.get_by_test_id('replace-crop-area'); await area.scroll_into_view_if_needed()
    b = await area.bounding_box()
    x0, y0, x1, y1 = b['x'] + rect[0] * b['width'], b['y'] + rect[1] * b['height'], b['x'] + rect[2] * b['width'], b['y'] + rect[3] * b['height']
    if not mob:
        await page.mouse.move(x0, y0); await page.mouse.down(); await page.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, steps=5); await page.mouse.move(x1, y1, steps=5); await page.mouse.up()
    else:
        # finger drag: pointer events of type touch through CDP
        cdp = await page.context.new_cdp_session(page)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
        for i in range(1, 9):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / 8, 'y': y0 + (y1 - y0) * i / 8}]})
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    await page.wait_for_timeout(300)


async def flow(page, tag, n, target, file, mob=False, live=False, pdf=False, linger=True):
    """Open the dialog for one target, upload, crop, preview, save; return True when saved."""
    btn = page.get_by_test_id(f'held-q-{n}-replace-{target}')
    await btn.scroll_into_view_if_needed(); await btn.click()
    dlg = page.get_by_test_id('replace-dialog'); await dlg.wait_for(timeout=5000)
    title = await page.get_by_test_id('replace-dialog-title').inner_text()
    say(f'{tag}: dialog opens with title', f'Q{n}' in title and 'badlo' in title, title)
    say(f'{tag}: live warning shown only on Live', (await page.get_by_test_id('replace-live-warning').count() == 1) == live)
    await page.get_by_test_id('replace-file-input').set_input_files(file)
    await page.get_by_test_id('replace-source-page').wait_for(timeout=30000)
    await page.wait_for_function("() => { const i = document.querySelector('[data-testid=replace-source-page]'); return i && i.complete && i.naturalWidth > 0; }", timeout=15000)
    say(f'{tag}: uploaded page image shown', True)
    if pdf:
        num = page.get_by_test_id('replace-page-number')
        say(f'{tag}: PDF page nav shows Page 1 / 2', (await num.inner_text()).strip() == 'Page 1 / 2', await num.inner_text())
        await page.get_by_test_id('replace-page-next').click(); await page.wait_for_timeout(1500)
        say(f'{tag}: next page -> Page 2 / 2, next disabled', (await num.inner_text()).strip() == 'Page 2 / 2' and await page.get_by_test_id('replace-page-next').is_disabled())
        await page.get_by_test_id('replace-source-page').wait_for(timeout=15000)
    say(f'{tag}: preview disabled before a box', await page.get_by_test_id('replace-preview-button').is_disabled())
    await drag_crop(page, mob)
    say(f'{tag}: crop box drawn by {"touch" if mob else "mouse"}', await page.get_by_test_id('replace-crop-box').count() == 1)
    if not mob:
        await page.get_by_test_id('replace-whole-page').click(); await page.wait_for_timeout(200)
        st = await page.get_by_test_id('replace-crop-box').get_attribute('style')
        say(f'{tag}: whole page box', 'width: 100%' in st and 'height: 100%' in st, st)
        await drag_crop(page, mob)
    await page.get_by_test_id('replace-preview-button').click()
    await page.get_by_test_id('replace-compare').wait_for(timeout=30000)
    ok = await page.wait_for_function("() => { const i = document.querySelector('[data-testid=replace-preview-img]'); return i && i.complete && i.naturalWidth > 0; }", timeout=10000)
    say(f'{tag}: compare shows preview image', bool(ok))
    if target.startswith('piece'):
        note = await page.get_by_test_id('replace-current-note').count()
        try:
            await page.wait_for_function("() => { const i = document.querySelector('[data-testid=replace-current-img]'); return i && i.complete && i.naturalWidth > 0; }", timeout=10000)
        except Exception:
            pass
        cur = await page.evaluate("() => { const i = document.querySelector('[data-testid=replace-current-img]'); return i ? [i.complete, i.naturalWidth] : null; }")
        say(f'{tag}: Abhi shows whole printed picture + note for a not-replaced piece', note == 1 and cur and cur[1] > 0, (note, cur))
    await page.wait_for_timeout(800)
    ov = await page.evaluate("() => { const d = document.querySelector('[data-testid=replace-dialog]').getBoundingClientRect(); return [d.left, d.right, innerWidth, document.documentElement.scrollWidth]; }")
    say(f'{tag}: dialog fits the screen', ov[0] >= -1 and ov[1] <= ov[2] + 1, ov)
    await page.screenshot(path=f'{SS}/{tag.replace(" ", "_")}_compare.jpg', quality=40)
    await page.get_by_test_id('replace-save-button').click()
    try:
        await dlg.wait_for(state='detached', timeout=20000)
    except Exception:
        err = await page.evaluate("() => [...document.querySelectorAll('.book-error, [class*=error]')].map(e => e.textContent).join(' | ')")
        say(f'{tag}: saved and dialog closed', False, err); return False
    toasts = await page.locator('[data-sonner-toast]').all_inner_texts()
    say(f'{tag}: success toast', any('badal gayi' in t for t in toasts), toasts)
    try:
        await page.get_by_test_id(f'held-q-{n}-replace-badge-{target}').wait_for(timeout=4000)
        say(f'{tag}: badge appears in the open card right after save (no reopen)', True)
    except Exception:
        say(f'{tag}: badge appears in the open card right after save (no reopen)', False)
        await reopen(page)
    say(f'{tag}: undo button shown in place', await page.get_by_test_id(f'held-q-{n}-replace-undo-{target}').count() == 1)
    if linger:
        await page.wait_for_timeout(12500)
        say(f'{tag}: row stays open after 12.5 s (badge still visible, no reopen)', await page.get_by_test_id(f'held-q-{n}-replace-badge-{target}').is_visible())
    return True


async def undo(page, tag, n, target):
    await page.get_by_test_id(f'held-q-{n}-replace-undo-{target}').click()
    await page.get_by_test_id(f'held-q-{n}-replace-undo-yes-{target}').click()
    await page.wait_for_timeout(1200)
    toasts = await page.locator('[data-sonner-toast]').all_inner_texts()
    say(f'{tag}: badge gone in place after undo (no reopen)', await page.get_by_test_id(f'held-q-{n}-replace-badge-{target}').count() == 0, toasts)
    await reopen(page)
    gone = await page.get_by_test_id(f'held-q-{n}-replace-badge-{target}').count() == 0
    say(f'{tag}: undo -> toast + badge gone', gone and any('wapas' in t for t in toasts), (gone, toasts))


def first_num(ids, kind):
    for i in ids:
        parts = i.split('-')  # held-q-<n>-replace-<kind>-<x>
        if len(parts) == 6 and parts[3] == 'replace' and parts[4] == kind:
            return int(parts[2]), parts[4] + '-' + parts[5]
    return None, None


async def draft(pw, size='desk'):
    mob = size == 'mob'; key = 'boxed_held' if not mob else 'boxed_held_mob'
    br, page, bad, logs = await U.open_as(pw, 'owner', size)
    try:
        await fixpage(page, key)
        ids = await testids(page, 'held-q-')
        rep = [i for i in ids if 'replace' in i]
        print(size, 'replace ids', rep[:30])
        say(f'draft {size}: Picture badlo panel present', any(i.endswith('-replace') for i in rep), rep[:5])
        await U.overflow(page, f'draft {size} fix screen')
        for i in rep:
            if '-replace-undo-' in i and '-yes-' not in i and '-no-' not in i:
                tt = i.split('-replace-undo-')[1]; await undo(page, f'draft {size} cleanup', int(i.split('-')[2]), tt)
        rep = [i for i in await testids(page, 'held-q-') if 'replace' in i]
        n, t = first_num(rep, 'piece')
        if n:
            if await flow(page, f'draft {size} piece', n, t, PNG if mob else PDF, mob=mob, pdf=not mob):
                part = t.split('-')[1]; part = part if part == 'q' else part.upper()
                await page.wait_for_timeout(1500)
                tg = page.get_by_test_id(f'cut-q-{n}-toggle')
                if await tg.count():
                    await tg.scroll_into_view_if_needed(); await tg.click(); await page.wait_for_timeout(3000)
                imgs = await testids(page, f'replaced-piece-{n}-')
                say(f'draft {size}: cut preview draws replaced piece as <img>', f'replaced-piece-{n}-{part}' in imgs, imgs)
                if imgs:
                    await page.wait_for_timeout(1500)
                    info = await page.get_by_test_id(f'replaced-piece-{n}-{part}').first.evaluate('e => [e.tagName, e.complete, e.naturalWidth]')
                    say(f'draft {size}: replaced piece img loaded', info[0] == 'IMG' and info[2] > 0, info)
                    await page.get_by_test_id(f'replaced-piece-{n}-{part}').first.scroll_into_view_if_needed()
                    await page.screenshot(path=f'{SS}/draft_{size}_cutpreview.jpg', quality=40)
                await page.get_by_test_id('all-questions-filter-proof').scroll_into_view_if_needed()
                await page.get_by_test_id('all-questions-filter-proof').click(); await page.wait_for_timeout(4000)
                imgs = await testids(page, f'replaced-piece-{n}-')
                say(f'draft {size}: Proof view shows replaced piece img', f'replaced-piece-{n}-{part}' in imgs, imgs)
                if imgs:
                    await page.get_by_test_id(f'replaced-piece-{n}-{part}').first.scroll_into_view_if_needed(); await page.screenshot(path=f'{SS}/draft_{size}_proof.jpg', quality=40)
                await fixpage(page, key)
                await page.get_by_test_id(f'held-q-{n}-replace-undo-{t}').scroll_into_view_if_needed()
                await undo(page, f'draft {size} piece', n, t)
                say(f'draft {size}: replaced img gone after undo', not await testids(page, f'replaced-piece-{n}-{part}'))
        else:
            say(f'draft {size}: has a piece target', False, rep[:10])
        n2, t2 = first_num(rep, 'solution')
        if n2 and not mob:
            if await flow(page, f'draft {size} solution (quick undo)', n2, t2, PNG, linger=False):
                await undo(page, f'draft {size} solution quick second action', n2, t2)
        await page.screenshot(path=f'{SS}/draft_{size}_end.jpg', quality=40)
        b, l = U.quiet(bad, logs); b = [x for x in b if 'collect/v1' not in x[1]]; l = [x for x in l if '403' not in x]
        say(f'draft {size}: no failed API calls', not b, b); say(f'draft {size}: no console errors', not l, l)
    except Exception as e:
        say(f'draft {size} walk', False, e); await page.screenshot(path=f'{SS}/draft_{size}_err.jpg', quality=40)
    await br.close()


async def live(pw):
    br, page, bad, logs = await U.open_as(pw, 'owner', 'desk')
    try:
        await fixpage(page, 'boxed')
        rep = [i for i in await testids(page, 'held-q-') if 'replace' in i]
        print('live replace ids', rep[:30])
        n, t = first_num(rep, 'solution')
        if not n:
            n, t = first_num(rep, 'piece')
        say('live: has a target', bool(n), rep[:10])
        if n:
            hint = await page.get_by_test_id(f'held-q-{n}-replace').inner_text()
            say('live: panel says Live', 'Live hai' in hint, hint)
            fz = page.get_by_test_id('all-questions-frozen')
            ft = (await fz.inner_text()) if await fz.count() else ''
            say('live: frozen note mentions Picture badlo', 'Picture badlo' in ft, ft[:300])
            before, _, _ = await student_sol(pw)
            print('   student solution assets before:', before)
            saved = await flow(page, 'live desk', n, t, PNG, live=True)
            after, b2, l2 = await student_sol(pw)
            print('   student solution assets after:', after)
            if t.startswith('solution'):
                k = ['/solution/0'] if '/solution/0' in before else []
                say('live: already-submitted student now gets a different (new) solution picture', k and after.get(k[0]) and after[k[0]] != before[k[0]], (before, after))
            say('live: student results no failed API / console errors', not b2 and not l2, (b2, l2))
            await undo(page, 'live desk', n, t)
            back, _, _ = await student_sol(pw)
            if t.startswith('solution') and k:
                say('live: after undo student gets the machine picture again', back.get(k[0]) == before[k[0]], (before, back))
            with open('/tmp/t1_live_target.json', 'w') as fh: json.dump({'n': n, 't': t, 'saved': saved}, fh)
        b, l = U.quiet(bad, logs); b = [x for x in b if 'collect/v1' not in x[1]]; l = [x for x in l if '403' not in x]
        say('live: no failed API calls', not b, b); say('live: no console errors', not l, l)
    except Exception as e:
        say('live walk', False, e); await page.screenshot(path=f'{SS}/live_err.jpg', quality=40)
    await br.close()


async def student_sol(pw, size='desk'):
    import hashlib
    br, page, bad, logs = await U.open_as(pw, 'student', size)
    got = {}
    async def on(r):
        if '/asset/solution/' in r.url and r.status == 200:
            try: got[r.url.split('/api')[-1]] = hashlib.sha256(await r.body()).hexdigest()[:16]
            except Exception: pass
    page.on('response', on)
    try:
        await page.goto(f"{BASE}/results/{F['done_attempt']}?view=solutions")
        await page.wait_for_selector('[data-testid^="review-piece-stem-"]', timeout=30000); await page.wait_for_timeout(5000)
        sec = page.locator('[data-testid="solution-content-1"]')
        if await sec.count():
            await sec.scroll_into_view_if_needed(); await page.wait_for_timeout(3000)
            hs = await page.evaluate("""async () => { const out = []; for (const e of document.querySelectorAll('[data-testid="solution-content-1"] img, [data-testid="solution-content-1"] canvas')) {
                let b; if (e.tagName === 'CANVAS') { b = await new Promise(r => e.toBlob(r)); } else { b = await (await fetch(e.currentSrc || e.src)).blob(); }
                const h = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', await b.arrayBuffer()))).map(v => v.toString(16).padStart(2, '0')).join('').slice(0, 16);
                out.push([e.tagName, e.naturalWidth || e.width, h]); } return out; }""")
            got['/solution/0'] = json.dumps(hs)
        else:
            print('   no solution-content-1 section; ids:', (await testids(page, 'solution'))[:8])
        await page.screenshot(path=f'{SS}/student_results_{size}.jpg', quality=40)
        await U.overflow(page, f'student results {size}')
    except Exception as e:
        say('student results walk', False, e)
    b, l = U.quiet(bad, logs); b = [x for x in b if 'collect/v1' not in x[1]]; l = [x for x in l if '403' not in x]
    await br.close()
    return got, b, l


async def reviewer(pw):
    br, page, bad, logs = await U.open_as(pw, 'reviewer', 'desk')
    try:
        bid, mid = F['boxed_held']
        for url in (f'{BASE}/super-admin/fix/{bid}/{mid}', f'{BASE}/super-admin/fix/{bid}/{mid}?all=1'):
            await page.goto(url); await page.wait_for_timeout(9000)
            tg = page.locator('[data-testid^="all-q-toggle-"]')
            if await tg.count(): await tg.first.click(); await page.wait_for_timeout(2500)
            print('   reviewer', url[-40:], 'held cards', len(await testids(page, 'held-q-')), 'cut tools', len(await testids(page, 'cut-q-')), 'all-q rows', await tg.count())
        rep = [i for i in await testids(page, 'held-q-') if 'replace' in i]
        body = (await page.inner_text('body'))[:300]
        say('reviewer: no Picture badlo panel', not rep and 'Picture badlo' not in await page.inner_text('body'), (rep[:5], body))
        await page.screenshot(path=f'{SS}/reviewer.jpg', quality=40)
    except Exception as e:
        say('reviewer walk', False, e)
    await br.close()


async def main():
    args = sys.argv[1:] or ['draft', 'mob', 'reviewer', 'live']
    async with async_playwright() as pw:
        for a in args:
            if a == 'discover': await discover(pw)
            if a == 'draft': await draft(pw, 'desk')
            if a == 'mob': await draft(pw, 'mob')
            if a == 'reviewer': await reviewer(pw)
            if a == 'live': await live(pw)
    f = [r for r in R if not r[1]]
    print(f'UITOTAL {len(R)} PASS {len(R) - len(f)} FAIL {len(f)}')

if __name__ == "__main__":
    asyncio.run(main())
