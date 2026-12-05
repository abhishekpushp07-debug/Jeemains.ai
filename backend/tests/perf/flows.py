"""TEST-ONLY (speed plan, Phase 1): signed-in flow timings against a local production build whose /api is an isolated test
bridge (tests/analysis_bridge196.py: the student 'hero', a 30-question paper and a finished result in a disposable DB).
Each flow runs RUNS times per profile in a fresh browser (empty cache), same throttling as measure.py:
  player_cold       open /attempts/<active attempt> until the player (or its Get Ready screen) shows
  result_cold       open /results/<finished attempt> until the total score shows
  player_to_result  same tab as player_cold, 8 s later: go to the result page without a reload (in-app) until the score shows
Run: python tests/perf/flows.py --base http://127.0.0.1:8791 --bridge /tmp/uibridge196/bridge.json --attempt <id> --out x.json
"""
import argparse
import asyncio
import json
import statistics
import sys
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import PROFILES, NO_TRACKING  # noqa: E402

READY_PLAYER = '[data-testid="player-header"], [data-testid="get-ready-screen"]'
READY_RESULT = '[data-testid="results-score-total"], [data-testid="analysis2"]'   # a direct visit opens on Analysis, in-app on the score
SPA = """(p) => { const t = performance.now(); window.history.pushState({}, '', p);
  window.dispatchEvent(new PopStateEvent('popstate')); return t; }"""


async def page_for(ctx, prof):
    page = await ctx.new_page()
    page.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    cdp = await ctx.new_cdp_session(page)
    if prof['cpu'] > 1:
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': prof['cpu']})
    await cdp.send('Network.enable')
    await cdp.send('Network.setBlockedURLs', {'urls': NO_TRACKING})
    if prof['net']:
        await cdp.send('Network.emulateNetworkConditions', prof['net'])
    return page


async def cold(page, url, ready):
    await page.goto(url, wait_until='commit', timeout=180000)
    await page.wait_for_selector(ready, state='visible', timeout=180000)
    return round(await page.evaluate('() => performance.now()'))


async def spa(page, path, ready):
    t0 = await page.evaluate(SPA, path)
    await page.wait_for_selector(ready, state='visible', timeout=60000)
    return round(await page.evaluate('() => performance.now()') - t0)


async def one(pw, prof, cookies, fn):
    br = await pw.chromium.launch()
    try:
        ctx = await br.new_context(viewport=prof['viewport'], is_mobile=prof['mobile'], has_touch=prof['mobile'], service_workers='block')
        await ctx.add_cookies(cookies)
        return await fn(await page_for(ctx, prof))
    finally:
        await br.close()


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--bridge', required=True)
    ap.add_argument('--attempt', required=True)
    ap.add_argument('--profiles', nargs='+', default=['mob', 'desk'])
    ap.add_argument('--runs', type=int, default=3)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    b = json.load(open(a.bridge))
    cookies = [{'name': k, 'value': v, 'url': a.base} for k, v in b['hero'].items()]
    player, result = f'{a.base}/attempts/{a.attempt}', f"/results/{b['hero_attempt']}"
    out = []
    async with async_playwright() as pw:
        for pn in a.profiles:
            prof, res = PROFILES[pn], {'player_cold': [], 'result_cold': [], 'player_to_result': []}
            for _ in range(a.runs):
                async def walk(page):
                    res['player_cold'].append(await cold(page, player, READY_PLAYER))
                    await page.wait_for_timeout(8000)
                    res['player_to_result'].append(await spa(page, result, READY_RESULT))
                await one(pw, prof, cookies, walk)

                async def direct(page):
                    res['result_cold'].append(await cold(page, a.base + result, READY_RESULT))
                await one(pw, prof, cookies, direct)
            med = {k: statistics.median(v) for k, v in res.items()}
            out.append({'profile': pn, **med, 'raw': res})
            print(pn, med, flush=True)
    json.dump(out, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    asyncio.run(main())
