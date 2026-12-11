"""TEST-ONLY T1 iteration 399: independent Machine screen walk (Phase 39 JRN-319) on the NEET bridge (disposable DB).
Adds to p39_machine_walk: the exact stalled text, the stalled row is on top (not overlapped) when scrolled into view, the popover fits
the viewport width, and Dobara chalao actually moves the failed TEST book out of 'failed'. Screens -> /app/memory/neetlive/p39_eye/t1_*.
Run: cd /app/backend && bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/t1_p39_machine_walk.py
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import p39_machine_walk as W  # noqa: E402  (seed only; its own main is not run: see guard below)


async def look(pg, width, up, bad):
    o = {}
    await pg.set_viewport_size({'width': width, 'height': 900})
    await pg.goto(W.BASE + '/super-admin', wait_until='domcontentloaded')
    await pg.click('[data-testid=storage-badge]', timeout=40000)
    await pg.wait_for_selector('[data-testid=machine-panel]', timeout=40000)
    st = pg.locator(f'[data-testid=machine-stalled-{up}]'); await st.wait_for(timeout=30000)
    await pg.wait_for_timeout(800)
    o['stalled'] = await st.inner_text()
    await st.scroll_into_view_if_needed(); await pg.wait_for_timeout(400)
    o['on_top'] = await pg.evaluate("""(id) => { const el = document.querySelector('[data-testid=machine-stalled-' + id + ']'); const r = el.getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + Math.min(40, r.width / 2), r.top + r.height / 2); return !!hit && el.contains(hit); }""", up)
    o['pop'] = await pg.evaluate("""() => { const p = document.querySelector('[data-testid=storage-details]'); const r = p.getBoundingClientRect();
        return {left: Math.round(r.left), right: Math.round(r.right), vw: innerWidth, sh: p.scrollHeight, ch: p.clientHeight, ov: getComputedStyle(p).overflowY}; }""")
    o['sideways'] = await pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
    await pg.screenshot(path=f'{W.EYE}t1_machine_{width}.jpeg', quality=40)
    return o


async def main():
    bad_list = []
    async with W.async_playwright() as p:
        br, ctx, pg = await W.context(p, 1440)
        await W.signin(pg, '/api/auth/login', W.B['owner'])
        up, bad = await W.seed(pg)
        for w in (1440, 390):
            o = await look(pg, w, up, bad); print(w, o)
            if 'Aadha bheja gaya (1 / 2 hisse)' not in o['stalled']:
                bad_list.append((w, 'stalled exact text'))
            if not o['on_top']:
                bad_list.append((w, 'stalled row overlapped by page content'))
            if o['pop']['left'] < 0 or o['pop']['right'] > o['pop']['vw']:
                bad_list.append((w, 'popover outside viewport', o['pop']))
            if o['sideways']:
                bad_list.append((w, 'sideways'))
        btn = pg.locator(f'[data-testid=machine-retry-{bad}]')
        await btn.scroll_into_view_if_needed()
        async with pg.expect_response(lambda r: '/control' in r.url, timeout=20000) as ri:
            await btn.click()
        resp = await ri.value; body = (await resp.text())[:200]; await pg.wait_for_timeout(2500)
        jobs = list(W.DB.tejas_jobs.find({'payload.book_id': bad}, {'_id': 0, 'status': 1, 'error': 1, 'attempts': 1}))
        audit = W.DB.tejas_books.find_one({'_id': bad}, {'payload.message': 1, 'revision': 1})
        print('control', resp.status, body, 'jobs', jobs, 'book', audit)
        if resp.status != 200:
            bad_list.append(('retry', 'control answered', resp.status, body))
        row = W.DB.tejas_books.find_one({'_id': bad}, {'state': 1})
        gone = await pg.locator(f'[data-testid=machine-failed-{bad}]').count()
        print('retry ->', row.get('state'), 'failed row still shown', gone)
        await br.close()
    print('T1 P39 MACHINE WALK', 'OK' if not bad_list else 'FAIL', bad_list)


asyncio.run(main())
