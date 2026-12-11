"""TEST-ONLY (T1 iteration 392, Phase 34 JRN-279/280): Fix list tabs clicked by data-testid, held mock only under "Fix karna hai",
clean only under "Live ke liye taiyaar"; FixMock Q50 reason; the hissa drawn BY HAND in the UI at 390 px (CutTool), preview -> save -> ready.
Run on the bridge: cd /app/backend && BRIDGE_BOOKS=1 bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/t1_p34_walk.py"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin, SIDE  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SHOT = '/root/p2/t1_p34/'
os.makedirs(SHOT, exist_ok=True)
BK = B['books']; CR, OK = BK['crossing'], BK['base']
R = []


def check(name, ok, detail=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:500]), flush=True)


async def api(pg, path):
    return await pg.evaluate("""async (p)=>{const r=await fetch('/api'+p,{credentials:'include'});let j=null;try{j=await r.json()}catch(e){};return {s:r.status,j:j&&j.data!==undefined?j.data:j}}""", path)


async def tabs(pw, width):
    br, ctx, pg = await context(pw, width, False)
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        await pg.goto(BASE + '/super-admin/fix', wait_until='networkidle')
        await pg.wait_for_selector('[data-testid="fix-list-fix"]', timeout=20000)
        fix_ids = await pg.eval_on_selector_all('[data-testid="fix-list-fix"] [data-testid^="fix-item-"]', 'e=>e.map(x=>x.dataset.testid)')
        check(f'{width}: held crossing mock listed under Fix karna hai', f"fix-item-{CR['mock']}" in fix_ids, fix_ids)
        check(f'{width}: clean base mock NOT under Fix karna hai', f"fix-item-{OK['mock']}" not in fix_ids, fix_ids)
        await pg.click('[data-testid="fix-tab-ready"]'); await pg.wait_for_selector('[data-testid="fix-list-ready"]', timeout=15000)
        rd = await pg.eval_on_selector_all('[data-testid="fix-list-ready"] [data-testid^="fix-item-"]', 'e=>e.map(x=>x.dataset.testid)')
        check(f'{width}: tab click -> ?tab=ready, base listed, crossing absent', 'tab=ready' in pg.url and f"fix-item-{OK['mock']}" in rd and f"fix-item-{CR['mock']}" not in rd, (pg.url, rd))
        await pg.click('[data-testid="fix-tab-fix"]'); await pg.wait_for_selector('[data-testid="fix-list-fix"]', timeout=15000)
        check(f'{width}: tab back to Fix karna hai', 'tab=ready' not in pg.url)
        await pg.click(f"[data-testid='fix-open-{CR['mock']}']"); await pg.wait_for_selector('[data-testid="fix-mock-page"]', timeout=15000)
        await pg.wait_for_selector('[data-testid="held-q-50"]', timeout=20000)
        reason = await pg.inner_text('[data-testid="cut-q-50-held-reason"]')
        check(f'{width}: FixMock Q50 held reason shown', 'Option C ke bahut door' in reason, reason)
        await pg.locator('[data-testid="held-q-50"]').scroll_into_view_if_needed()
        await pg.screenshot(path=SHOT + f'q50_{width}.jpg', quality=40)
        check(f'{width}: no sideways scroll on FixMock', not await pg.evaluate(SIDE))
        check(f'{width}: no page errors', not pg.errs, pg.errs)
    finally:
        await br.close()


async def hand_fix(pw, width):
    br, ctx, pg = await context(pw, width, False)
    t = 'cut-q-50'
    try:
        await signin(pg, '/api/auth/login', B['owner'])
        pg.on('request', lambda rq: print('CUTPOST', rq.post_data[:400], flush=True) if rq.method == 'POST' and rq.url.endswith('/cut') and '"save":true' in (rq.post_data or '') else None)
        await pg.goto(BASE + f"/super-admin/fix/{CR['book']}/{CR['mock']}", wait_until='networkidle')
        await pg.wait_for_selector(f'[data-testid="{t}-toggle"]', timeout=20000)
        if await pg.get_attribute(f'[data-testid="{t}-toggle"]', 'aria-expanded') != 'true':
            await pg.click(f'[data-testid="{t}-toggle"]')
        try:
            await pg.wait_for_selector(f'[data-testid="{t}-scroll"]', timeout=45000)
        except Exception:
            await pg.screenshot(path=SHOT + f'scroll_fail_{width}.jpg', quality=40)
            print('LOADING?', await pg.locator(f'[data-testid="{t}-page-loading"]').count(), await pg.inner_text(f'[data-testid="{t}"]'))
            raise
        await pg.click(f'[data-testid="{t}-view-full"]'); await pg.wait_for_timeout(500)
        await pg.click(f'[data-testid="{t}-mode-draw"]')
        boxes = CR['boxes']; print('BOXES', json.dumps(boxes))
        for k in ['q', 'A', 'B', 'C', 'D']:
            if k not in boxes:
                continue
            await pg.click(f'[data-testid="{t}-assign-{k}"]')
            fr = await pg.locator(f'[data-testid="{t}"] [data-testid="cut-frame"]').bounding_box()
            x0, y0, x1, y1 = boxes[k]
            await pg.locator(f'[data-testid="{t}"] [data-testid="cut-frame"]').scroll_into_view_if_needed()
            fr = await pg.locator(f'[data-testid="{t}"] [data-testid="cut-frame"]').bounding_box()
            # put the target line at ~35% of the viewport, above the sticky assign bar (a real user scrolls)
            await pg.mouse.wheel(0, fr['y'] + y0 * fr['height'] - 0.35 * 844); await pg.wait_for_timeout(300)
            fr = await pg.locator(f'[data-testid="{t}"] [data-testid="cut-frame"]').bounding_box()
            sx, sy = fr['x'] + x0 * fr['width'], fr['y'] + y0 * fr['height']
            ex, ey = fr['x'] + x1 * fr['width'], fr['y'] + y1 * fr['height']
            top_el = await pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return e?(e.dataset.testid||e.className||e.tagName):null}", [sx, sy])
            top_end = await pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return e?(e.dataset.testid||e.className||e.tagName):null}", [ex, ey])
            await pg.mouse.move(sx, sy)
            await pg.mouse.down(); await pg.mouse.move(ex, ey, steps=6); await pg.mouse.up()
            await pg.wait_for_timeout(250)
            placed = await pg.eval_on_selector_all(f'[data-testid^="{t}-assign-"] svg', 'e=>e.length')
            print('DRAW', k, 'start-on', top_el, 'end-on', top_end, 'box px', round(ex - sx), 'x', round(ey - sy), 'checks', placed, flush=True)
        good = reason = None
        for _ in range(30):
            await pg.wait_for_timeout(500)
            if await pg.locator(f'[data-testid="{t}-good"]').count():
                good = True; break
            if await pg.locator(f'[data-testid="{t}-reason"]').count() and not await pg.locator(f'[data-testid="{t}-checking"]').count():
                reason = await pg.inner_text(f'[data-testid="{t}-reason"]')
        await pg.screenshot(path=SHOT + f'hand_preview_{width}.jpg', quality=40)
        check(f'{width}: hand-drawn hissa preview checks clean (good shown)', bool(good), reason)
        if good:
            await pg.click(f'[data-testid="{t}-save"]')
            await pg.wait_for_selector(f'[data-testid="{t}-saved"]', timeout=30000)
            check(f'{width}: Boxes save karo -> saved', True)
            state = None
            for _ in range(40):
                await pg.wait_for_timeout(1500)
                fx = await api(pg, '/admin/master/fix')
                if CR['mock'] in json.dumps((fx['j'] or {}).get('ready', [])):
                    state = 'ready'; break
            check(f'{width}: after hand fix the mock moves to Live ke liye taiyaar', state == 'ready', state)
            await pg.goto(BASE + '/super-admin/fix?tab=ready', wait_until='networkidle')
            await pg.wait_for_selector('[data-testid="fix-list-ready"]', timeout=15000)
            check(f'{width}: crossing mock shown in ready tab UI', await pg.locator(f"[data-testid='fix-item-{CR['mock']}']").count() == 1)
            await pg.screenshot(path=SHOT + f'ready_after_{width}.jpg', quality=40)
        check(f'{width}: no page errors in hand fix', not pg.errs, pg.errs)
    finally:
        await br.close()


async def main():
    async with async_playwright() as pw:
        for w in (1440, 390):
            try:
                await tabs(pw, w)
            except Exception as e:  # noqa: BLE001
                check(f'{w}: tabs walk ran', False, e)
        try:
            await hand_fix(pw, 390)
        except Exception as e:  # noqa: BLE001
            check('390: hand fix walk ran', False, e)
    print(f'T1 P34 TOTAL {len(R)} PASS {sum(R)} FAIL {len(R) - sum(R)}')

asyncio.run(main())
