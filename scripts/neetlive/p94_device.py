"""TEST-ONLY Phase 94 device proofs (JRN-447, 449, 450, 451, 452): the NeetLive player's batched, durable answer queue in a real browser.
Own disposable DB + own worker (p92_weight.own_backend), the production build in /tmp/p92_build (build it first with p92_weight --build). 390 px phone.
Each scenario checks the server copy in the disposable DB against what the student did. Never the preview's data.
Run: cd /app/backend && python ../scripts/neetlive/p94_device.py"""
import asyncio, json, os, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402

OUT = '/tmp/p94_device'
WORDS = re.compile(r'^(All responses saved|Saving…|\d+ pending · not yet acknowledged|Offline · \d+ pending)$')


async def main():
    from playwright.async_api import async_playwright
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.makedirs(OUT, exist_ok=True)
    base = f'http://127.0.0.1:{W.PORT}'
    rows, bad = [], []

    def record(name, ok, info):
        row = {'scenario': name, 'ok': bool(ok), **info}
        rows.append(row); print(json.dumps(row)[:600], flush=True)
        if not ok:
            bad.append(name)

    async def server(aid):
        a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'answers': 1, 'status': 1})
        return {k: (v['normalized_value'], v.get('marked')) for k, v in (a.get('answers') or {}).items()}, a.get('status')

    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()

            async def fresh():
                api = await br.new_context(base_url=base)
                st = {'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8291'}
                r = await api.request.post('/api/auth/phone/signup', data={**st, 'confirm_pin': st['pin']}); assert r.status == 200
                state = await api.storage_state(); await api.close()
                ctx = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, storage_state=state, base_url=base)
                pg = await ctx.new_page(); errs, reqs = [], []
                pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
                pg.on('request', lambda r: reqs.append((time.time(), r.method, r.url.split('/api')[-1], r.post_data)) if '/answers' in r.url else None)
                return ctx, pg, errs, reqs

            async def open_paper(pg):
                await pg.goto(f'/sets/{W.MOCK}', wait_until='networkidle')
                await pg.click('[data-testid=set-preflight-start-button]')
                for _ in range(40):
                    if '/attempts/' in pg.url:
                        break
                    for t in ('preflight-start', 'device-check-continue', 'set-start-confirm', 'set-preflight-start-button'):
                        loc = pg.locator(f'[data-testid={t}]:not([disabled])')
                        if await loc.count() and await loc.first.is_visible():
                            await loc.first.click(); break
                    await pg.wait_for_timeout(500)
                await pg.wait_for_url(re.compile(r'/attempts/'), timeout=30000)
                if await pg.locator('[data-testid=get-ready-begin]').count():
                    await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
                await pg.wait_for_selector('[data-testid=player-question-stem]', timeout=30000)
                aid = pg.url.rstrip('/').split('/attempts/')[1].split('?')[0]
                qids = [q['id'] for q in (await H.TDB.tejas_attempts.find_one({'id': aid}, {'questions.id': 1})).get('questions') or []]
                if not qids:   # a pack attempt: the questions are in the pack
                    from tejas.packs import unpack
                    a = await H.TDB.tejas_attempts.find_one({'id': aid}, {'pack_id': 1})
                    qids = [q['id'] for q in await unpack(a['pack_id'])]
                return aid, qids

            async def answer(pg, key, move=True, gap=120):
                await pg.keyboard.press(key); await pg.wait_for_timeout(gap)
                if move:
                    await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(gap)

            async def indicator(pg):
                return (await pg.locator('[data-testid=player-save-state-indicator]').inner_text()).strip()

            async def settle(pg, aid, want, secs=40):
                for _ in range(secs * 2):
                    got, _ = await server(aid)
                    if all(got.get(q, (None,))[0] == v for q, v in want.items()):
                        return got
                    await pg.wait_for_timeout(500)
                return (await server(aid))[0]

            # S1 · JRN-447: 10 quick answers + 2 changes -> fewer requests than answers; the final choices on the server; the usual words
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            want = {}
            for k in range(10):
                if k in (3, 7):   # changes its mind while still on the question
                    await answer(pg, 'abcd'[k % 4], move=False, gap=150); want[q[k]] = 'ABCD'[(k + 1) % 4]
                    await answer(pg, 'abcd'[(k + 1) % 4], gap=120)
                else:
                    await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            got = await settle(pg, aid, want)
            await pg.wait_for_timeout(2500)
            sent = [r for r in reqs if r[1] in ('POST', 'PUT')]
            words = await indicator(pg)
            await pg.screenshot(path=f'{OUT}/s1_batched.png')
            record('S1 JRN-447 batched', all(got.get(k, (None,))[0] == v for k, v in want.items()) and 0 < len(sent) < 12 and all(r[1] == 'POST' for r in sent)
                   and words == 'All responses saved' and not errs, {'answer_events': 12, 'requests': len(sent), 'indicator': words, 'console_errors': errs[:3]})
            await ctx.close()

            # S2 · JRN-449: answers not yet sent when the page reloads, and when the tab closes -> all on the server after reopening
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            await pg.route('**/answers/batch', lambda r: r.abort())
            want = {}
            for k in range(5):
                await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            await pg.wait_for_timeout(600)
            pend = await indicator(pg)
            await pg.unroute('**/answers/batch')
            await pg.reload(wait_until='networkidle'); await pg.wait_for_selector('[data-testid=player-question-stem]', timeout=30000)
            got1 = await settle(pg, aid, want)
            await pg.route('**/answers/batch', lambda r: r.abort())
            # move to question 6 and answer 5 more, then close the tab with them unsent
            for _ in range(5):
                await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(150)
            for k in range(5, 10):
                await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            url = pg.url
            await pg.close()
            pg = await ctx.new_page(); pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
            await pg.goto(url, wait_until='networkidle'); await pg.wait_for_selector('[data-testid=player-question-stem]', timeout=30000)
            for _ in range(60):   # the 5 answered before the tab closed are wherever the player stood: count them on the server
                got2, _ = await server(aid)
                if len([v for v in got2.values() if v[0]]) >= 10:
                    break
                await pg.wait_for_timeout(500)
            first5 = all(got2.get(q[k], (None,))[0] == want[q[k]] for k in range(5))
            record('S2 JRN-449 refresh + tab close', all(got1.get(q[k], (None,))[0] == want[q[k]] for k in range(5)) and first5 and len([v for v in got2.values() if v[0]]) == 10
                   and 'pending' in pend, {'pending_before_reload': pend, 'after_reload': sum(1 for k in range(5) if got1.get(q[k], (None,))[0] == want[q[k]]),
                                           'answered_after_tab_close': len([v for v in got2.values() if v[0]]), 'first5_kept': first5})
            await ctx.close()

            # S3 · JRN-450: offline 60 s while answering 8 -> calm "Offline · n pending"; all 8 arrive after; still signed in
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            await ctx.set_offline(True)
            want = {}
            for k in range(8):
                await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            off_words = await indicator(pg)
            await pg.screenshot(path=f'{OUT}/s3_offline.png')
            await pg.wait_for_timeout(60000)
            await ctx.set_offline(False)
            got = await settle(pg, aid, want, 60)
            signed = '/attempts/' in pg.url and not await pg.locator('[data-testid=student-login-phone-input]').count()
            record('S3 JRN-450 offline 60 s', all(got.get(k, (None,))[0] == v for k, v in want.items()) and off_words.startswith('Offline · ') and signed,
                   {'offline_indicator': off_words, 'arrived': sum(1 for k, v in want.items() if got.get(k, (None,))[0] == v), 'signed_in': signed})
            await ctx.close()

            # S4 · JRN-451: 503 + Retry-After for 20 s -> the device waits (jitter), every answer arrives, no error page
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            busy_until = time.time() + 20
            hits = []

            async def busy(route):
                if time.time() < busy_until:
                    hits.append(time.time())
                    await route.fulfill(status=503, headers={'Retry-After': '20', 'Content-Type': 'application/json'},
                                        body=json.dumps({'data': None, 'error': {'code': 'busy', 'message': 'Server busy. Your answers are kept; retrying.'}}))
                else:
                    await route.continue_()
            await pg.route('**/answers/batch', busy)
            want = {}
            for k in range(6):
                await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            got = await settle(pg, aid, want, 70)
            gaps = [round(b - a, 1) for a, b in zip(hits, hits[1:])]
            posts = [t for t, m, u, _ in reqs if m == 'POST' and u.endswith('/answers/batch')]
            nxt = [t for t in posts if hits and t > hits[0] + 0.05]
            wait1 = round(nxt[0] - hits[0], 1) if nxt else None
            err_page = await pg.locator('text=Something went wrong').count()
            record('S4 JRN-451 503 + Retry-After', all(got.get(k, (None,))[0] == v for k, v in want.items()) and not err_page and len(hits) <= 3 and (wait1 or 0) >= 20,
                   {'busy_replies': len(hits), 'gaps_s': gaps, 'first_retry_after_s': wait1, 'arrived': sum(1 for k, v in want.items() if got.get(k, (None,))[0] == v)})
            await ctx.close()

            # S5 · JRN-452a: answer the last question and press Submit within 200 ms -> graded with it
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            for k in range(4):
                await answer(pg, 'abcd'[k % 4], gap=200)
            await pg.keyboard.press('a')
            t_key = time.time()
            await pg.click('[data-testid=player-navigator-toggle]')
            go = pg.get_by_role('button', name='Submit & see results')
            sub = pg.locator('[data-testid=player-submit-button]')
            if not await go.is_visible():
                await sub.click()
            await go.wait_for(state='visible', timeout=15000)
            t_sub = time.time()
            await go.click()
            await pg.wait_for_url(re.compile(r'/results/'), timeout=60000)
            got, status = await server(aid)
            record('S5 JRN-452 answer + Submit at once', status == 'completed' and len([v for v in got.values() if v[0]]) == 5,
                   {'key_to_submit_ms': round((t_sub - t_key) * 1000), 'graded_answers': len([v for v in got.values() if v[0]]), 'status': status})
            await ctx.close()

            # S6 · JRN-452b: the timer runs out with 3 answers not yet sent -> they go first (last seconds), and are graded
            ctx, pg, errs, reqs = await fresh(); aid, q = await open_paper(pg)
            from tejas.canonical import database_now
            await H.TDB.tejas_attempts.update_one({'id': aid}, {'$set': {'deadline': await database_now() + 25}})
            await pg.reload(wait_until='networkidle'); await pg.wait_for_selector('[data-testid=player-question-stem]', timeout=30000)
            hold = {'on': True}

            async def held(route):
                if hold['on']:
                    await route.abort()
                else:
                    await route.continue_()
            await pg.route('**/answers/batch', held)
            want = {}
            for k in range(3):
                await answer(pg, 'abcd'[k % 4]); want[q[k]] = 'ABCD'[k % 4]
            dl = (await H.TDB.tejas_attempts.find_one({'id': aid}, {'deadline': 1}))['deadline']
            while await database_now() < dl - 4.5:
                await asyncio.sleep(0.2)
            hold['on'] = False   # the network comes back 4.5 s before the end: the last-seconds flush sends at once (no 30 s back-off)
            for _ in range(80):
                _, status = await server(aid)
                if status == 'completed':
                    break
                await asyncio.sleep(0.5)
            got, status = await server(aid)
            record('S6 JRN-452 timer end with 3 unsent', status == 'completed' and all(got.get(k, (None,))[0] == v for k, v in want.items()),
                   {'status': status, 'graded': sum(1 for k, v in want.items() if got.get(k, (None,))[0] == v)})
            await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
    json.dump(rows, open('/app/memory/neetlive/DEVICE_P94.json', 'w'), indent=1)
    print(f'DEVICE P94 scenarios {len(rows)} problems {len(bad)} · {"PASS" if not bad else "FAIL " + ", ".join(bad)}')


if __name__ == '__main__':
    asyncio.run(main())
