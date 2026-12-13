"""TEST-ONLY Phase 94 Q-37 (pocket T): player input → visual ack at 390 px, CPU 4×, slow 4G. 5 runs per build, interleaved before / after.
The time runs from the key press to the second frame that shows the chosen option as selected (the save itself runs after, unseen).
Own disposable DB + own worker; builds: --before (default /tmp/p93c_build), --after (default /tmp/p94_build).
Run: cd /app/backend && python ../scripts/neetlive/p94_input.py"""
import asyncio, json, os, re, statistics, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p92_weight as W  # noqa: E402

BEFORE = sys.argv[sys.argv.index('--before') + 1] if '--before' in sys.argv else '/tmp/p93c_build'
WIDTH = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 390
AFTER = sys.argv[sys.argv.index('--after') + 1] if '--after' in sys.argv else '/tmp/p94_build'
ARM = """(key) => {
  window.__ack = null; window.__t0 = null;
  window.addEventListener('keydown', () => { window.__t0 = performance.now(); }, {capture: true, once: true});
  const sel = '[data-testid=player-option-' + key.toUpperCase() + ']';
  const tick = () => {
    const el = document.querySelector(sel);
    if (window.__t0 !== null && el && el.checked && (el.closest('label')?.className || '').includes('selected')) {
      requestAnimationFrame(() => { window.__ack = performance.now() - window.__t0; });   // the frame after the one that shows it
      return;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}"""


async def main():
    from playwright.async_api import async_playwright
    H, proc = await W.own_backend()
    srv = W.ThreadingHTTPServer(('127.0.0.1', W.PORT), W.Proxy); srv.handle_error = lambda *a: None
    W.threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{W.PORT}'
    out = {'before': [], 'after': []}
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            for run in range(5):
                for side, build in (('before', BEFORE), ('after', AFTER)):
                    W.BUILD = build
                    api = await br.new_context(base_url=base)
                    st = {'phone': '93' + str(uuid.uuid4().int)[:8], 'pin': '8291'}
                    assert (await api.request.post('/api/auth/phone/signup', data={**st, 'confirm_pin': st['pin']})).status == 200
                    state = await api.storage_state(); await api.close()
                    ctx = await br.new_context(viewport={'width': WIDTH, 'height': 844}, is_mobile=True, has_touch=True, storage_state=state, base_url=base)
                    pg = await ctx.new_page()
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
                    cdp = await ctx.new_cdp_session(pg)
                    await cdp.send('Network.enable')
                    await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 1.6e6 / 8, 'uploadThroughput': 750e3 / 8})
                    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
                    ms = []
                    for k in range(8):
                        await pg.evaluate(ARM, 'abcd'[k % 4])
                        await pg.keyboard.press('abcd'[k % 4])
                        v = None
                        for _ in range(100):
                            v = await pg.evaluate('window.__ack')
                            if v is not None:
                                break
                            await pg.wait_for_timeout(50)
                        ms.append(v if v is not None else -1)
                        await pg.wait_for_timeout(400)
                        await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(500)
                    out[side].append(statistics.median([m for m in ms if m and m > 0] or [0]))
                    print(side, run, [round(m, 1) for m in ms], flush=True)
                    await ctx.close()
            await br.close()
    finally:
        proc.terminate(); proc.wait(10)
        await H.tdbmod.client.drop_database(H.TEST_DB)
    b, a = statistics.median(out['before']), statistics.median(out['after'])
    res = {'width': WIDTH, 'before_ms_median_of_5': round(b, 1), 'after_ms_median_of_5': round(a, 1), 'runs': out, 'change': f'{(a - b) / b * 100:+.1f}%' if b else None}
    json.dump(res, open(f'/app/memory/neetlive/INPUT_P94_{WIDTH}.json', 'w'), indent=1)
    print('INPUT P94', json.dumps(res)[:300])
    print('INPUT P94', 'PASS' if b and a <= b * 1.05 else 'FAIL')


if __name__ == '__main__':
    asyncio.run(main())
