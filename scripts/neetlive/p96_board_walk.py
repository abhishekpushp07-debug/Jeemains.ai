"""TEST-ONLY Phase 96 U / T / JRN-474: the paper's board on the result screen at 340 / 390 / 1440 × light / dark, with the live board on.
Own disposable DB + own worker + own bundle (p95_calm.ensure_build). 12 TEST students with ties sit the TEST mock. For each screen: the board
shows (a2-board-top, a2-board-around), its words are the board's, no console errors, no phone / PIN / session in the board reply, and the reply
is byte-identical to the old per-request board computed on the same DB (flag Off, fresh class stats), so the screen is the same one as before.
Run: cd /app/backend && python ../scripts/neetlive/p96_board_walk.py       Screens: /root/p2/p96_board_out/"""
import asyncio, json, os, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p95_calm as C  # noqa: E402

W = C.W
OUT = '/root/p2/p96_board_out'
MODES = [(340, 'light'), (340, 'dark'), (390, 'light'), (390, 'dark'), (1440, 'light'), (1440, 'dark')]


def data(r):
    j = r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def pdata(r):   # a browser (Playwright) reply
    j = await r.json()
    return j.get('data', j) if isinstance(j, dict) else j


async def main():
    from playwright.async_api import async_playwright
    C.ensure_build(); os.makedirs(OUT, exist_ok=True)
    H, proc = await W.own_backend()
    import book_publishing_iso170 as T
    from tejas import exam_site, class_stats
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, rows, bad = f'http://127.0.0.1:{W.PORT}', [], []
    try:
        sid = W.MOCK
        qs = (await H.TDB.tejas_sets.find_one({'id': sid}, {'questions': 1}))['questions']
        studs = []
        for i, k in enumerate((20, 20, 15, 15, 15, 10, 8, 8, 5, 3, 2, 0)):
            phone = '93' + str(uuid.uuid4().int)[:8]; c = T.client()
            assert (await c.post('/api/auth/phone/signup', json={'phone': phone, 'pin': '8261', 'confirm_pin': '8261'})).status_code == 200
            await c.post(f'/api/sets/{sid}/preflight', json={})
            a = data(await c.post(f'/api/sets/{sid}/start', json={'start_key': 'p96w-' + uuid.uuid4().hex[:8], 'device_checked': True}))
            items = [{'question_id': q['id'], 'value': q['answer'], 'marked': False, 'revision': 1, 'request_id': str(uuid.uuid4())} for q in qs[:k]]
            if items:
                await c.post(f"/api/attempts/{a['id']}/answers/batch", json={'batch_id': str(uuid.uuid4()), 'answers': items}, headers={'X-NL-Batch': '1'})
            await c.post(f"/api/attempts/{a['id']}/submit", json={'manual': True})
            studs.append({'c': c, 'aid': a['id'], 'phone': phone})
        import httpx
        async with httpx.AsyncClient(base_url=W.API, timeout=30) as w:   # the worker builds the class statistics on the first reads
            jar = studs[0]['c'].cookies
            for _ in range(60):
                lb = data(await w.get(f"/api/attempts/{studs[0]['aid']}/leaderboard", cookies=dict(jar)))
                if lb.get('state') == 'ready':
                    break
                await asyncio.sleep(0.5)
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for i, (wd, scheme) in enumerate(MODES):
                st = studs[[0, 2, 5, 7, 9, 11][i]]
                ctx = await br.new_context(viewport={'width': wd, 'height': 900}, color_scheme=scheme, base_url=base)
                await ctx.request.post('/api/auth/phone', data={'phone': st['phone'], 'pin': '8261'})
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                exam_site.SITE['board_live'] = False   # the old per-request board, in this process, on the same DB
                cid = (await H.TDB.tejas_attempts.find_one({'id': st['aid']}))['class_indexed']
                jid = 'p96w-cs-' + uuid.uuid4().hex[:6]
                await H.TDB.tejas_jobs.insert_one({'id': jid, 'kind': 'class_stats', 'status': 'running', 'lease': 'L', 'lease_until': time.time() + 600, 'payload': {'cohort_id': cid}})
                await class_stats.refresh({'id': jid, 'lease': 'L', 'payload': {'cohort_id': cid}})
                old = data(await st['c'].get(f"/api/attempts/{st['aid']}/leaderboard"))
                exam_site.SITE['board_live'] = True
                live = await pdata(await ctx.request.get(f"/api/attempts/{st['aid']}/leaderboard"))
                await pg.goto(f"/results/{st['aid']}", wait_until='domcontentloaded')
                top = pg.get_by_test_id('a2-board-top')
                shown = False
                try:
                    await top.wait_for(timeout=60000); shown = True
                    await top.scroll_into_view_if_needed()
                except Exception:  # noqa: BLE001
                    pass
                await pg.wait_for_timeout(800)
                await pg.screenshot(path=f'{OUT}/board_{wd}_{scheme}.png')
                seen_rows, wrong = 0, []
                for r in live.get('rows') or []:   # each board row on screen shows the reply's place (ties share it)
                    loc = pg.get_by_test_id('a2-board-row-' + r['handle'])
                    if await loc.count() and await loc.first.is_visible():
                        seen_rows += 1
                        if not (await loc.first.inner_text()).strip().startswith(f"#{r['rank']}"):
                            wrong.append((r['rank'], (await loc.first.inner_text())[:20]))
                text = json.dumps(live)
                row = {'mode': f'{wd} {scheme}', 'board_shown': shown, 'around_shown': await pg.get_by_test_id('a2-board-around').count() > 0,
                       'rows': len(live.get('rows') or []), 'same_as_old': json.dumps(live, sort_keys=True) == json.dumps(old, sort_keys=True),
                       'rows_on_screen': seen_rows, 'ranks_on_screen': seen_rows >= 6 and not wrong, 'wrong': wrong, 'private_fields': [k for k in ('phone', 'pin', 'session', 'token') if f'"{k}"' in text],
                       'console_errors': errs}
                rows.append(row); print(json.dumps(row), flush=True)
                if not (shown and row['same_as_old'] and row['ranks_on_screen'] and not row['private_fields'] and not errs and row['rows'] == 12):
                    bad.append(row['mode'])
                await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB); print('disposable DB dropped', H.TEST_DB)
    print(f'BOARD WALK P96 screens {len(rows)} problems {len(bad)} · {"PASS" if not bad and len(rows) == 6 else "FAIL"}')


if __name__ == '__main__':
    asyncio.run(main())
