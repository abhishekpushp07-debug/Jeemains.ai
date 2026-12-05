"""TEST-ONLY (speed plan, Phase 1): page-speed report card. Each case is loaded RUNS times in a fresh browser context (first visit,
empty cache) and then once more in the same context (repeat visit, warm cache), as a low-end Android on slow 4G (Lighthouse
mobile devtools throttling: CPU x4, 1.47 Mbps down, 675 kbps up, 562 ms RTT, 390x844) and as a desktop (no throttling, 1920x1080).
Prints medians of TTFB, FCP, LCP, CLS, TBT (long tasks after FCP), JS/CSS/total KB on the wire, request count; JSON to --out.
Read-only page visits; never signs in, never submits.
Run: python tests/perf/measure.py --base https://jeelive.ai --cases home=/ mocks=/jee-main/free-mock-tests --out /root/p2/perf/x.json
"""
import argparse
import asyncio
import json
import statistics
from playwright.async_api import async_playwright

PROFILES = {
    'mob': dict(viewport={'width': 390, 'height': 844}, mobile=True, cpu=4, net=dict(offline=False, latency=562.5, downloadThroughput=1474.56 * 1024 / 8, uploadThroughput=675 * 1024 / 8)),
    'desk': dict(viewport={'width': 1920, 'height': 1080}, mobile=False, cpu=1, net=None),
}
OBSERVE = """
window.__perf = {lcp: 0, cls: 0, lt: []};
new PerformanceObserver(l => { for (const e of l.getEntries()) window.__perf.lcp = e.renderTime || e.loadTime || e.startTime; }).observe({type: 'largest-contentful-paint', buffered: true});
new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__perf.cls += e.value; }).observe({type: 'layout-shift', buffered: true});
new PerformanceObserver(l => { for (const e of l.getEntries()) window.__perf.lt.push([e.startTime, e.duration]); }).observe({type: 'longtask', buffered: true});
"""
COLLECT = """() => {
  const nav = performance.getEntriesByType('navigation')[0] || {};
  const fcp = (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || 0;
  const res = performance.getEntriesByType('resource');
  const kb = f => Math.round(res.filter(f).reduce((a, r) => a + (r.transferSize || 0), 0) / 102.4) / 10;
  const p = window.__perf || {lcp: 0, cls: 0, lt: []};
  const tbt = p.lt.filter(([s]) => s >= fcp).reduce((a, [, d]) => a + Math.max(0, d - 50), 0);
  return {ttfb: Math.round(nav.responseStart || 0), fcp: Math.round(fcp), lcp: Math.round(p.lcp || fcp), cls: Math.round(p.cls * 1000) / 1000,
    tbt: Math.round(tbt), dcl: Math.round(nav.domContentLoadedEventEnd || 0), load: Math.round(nav.loadEventEnd || 0),
    js_kb: kb(r => r.initiatorType === 'script' || /\\.js(\\?|$)/.test(r.name)), css_kb: kb(r => /\\.css(\\?|$)/.test(r.name)),
    total_kb: Math.round(((nav.transferSize || 0) / 1024 + res.reduce((a, r) => a + (r.transferSize || 0), 0) / 1024) * 10) / 10,
    requests: res.length + 1};
}"""
KEYS = ('ttfb', 'fcp', 'lcp', 'cls', 'tbt', 'dcl', 'load', 'js_kb', 'css_kb', 'total_kb', 'requests')
# usage/analytics writes never leave the test browser (no rows in any jeelive DB, no PostHog/tribeapp visits); their scripts still load.
# Blocked through CDP, not page.route(): Playwright routing switches the HTTP cache off and would spoil the repeat-visit numbers.
NO_TRACKING = ['*/api/events', '*/api/events?*', '*://us.i.posthog.com/*', '*://tribeapp.pro/api/collect*']


async def visit(ctx, prof, url, settle):
    page = await ctx.new_page()
    cdp = await ctx.new_cdp_session(page)
    if prof['cpu'] > 1:
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': prof['cpu']})
    await cdp.send('Network.enable')
    await cdp.send('Network.setBlockedURLs', {'urls': NO_TRACKING})
    if prof['net']:
        await cdp.send('Network.emulateNetworkConditions', prof['net'])
    await page.add_init_script(OBSERVE)
    await page.goto(url, wait_until='load', timeout=180000)
    await page.wait_for_timeout(settle)
    m = await page.evaluate(COLLECT)
    await page.close()
    return m


async def case(pw, prof_name, base, name, path, runs, settle):
    prof = PROFILES[prof_name]
    first, repeat = [], []
    for _ in range(runs):
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport=prof['viewport'], is_mobile=prof['mobile'], has_touch=prof['mobile'], service_workers='block')
        first.append(await visit(ctx, prof, base + path, settle))
        repeat.append(await visit(ctx, prof, base + path, settle))
        await br.close()
    med = lambda xs: {k: statistics.median([x[k] for x in xs]) for k in KEYS}  # noqa: E731
    return {'case': name, 'path': path, 'profile': prof_name, 'first': med(first), 'repeat': med(repeat)}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--cases', nargs='+', required=True)
    ap.add_argument('--profiles', nargs='+', default=['mob', 'desk'])
    ap.add_argument('--runs', type=int, default=3)
    ap.add_argument('--settle', type=int, default=2500)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = []
    async with async_playwright() as pw:
        for prof in a.profiles:
            for c in a.cases:
                name, path = c.split('=', 1)
                r = await case(pw, prof, a.base.rstrip('/'), name, path, a.runs, a.settle)
                out.append(r)
                f, rp = r['first'], r['repeat']
                print(f"{prof:4} {name:14} first: ttfb {f['ttfb']:>5} fcp {f['fcp']:>5} lcp {f['lcp']:>5} tbt {f['tbt']:>5} cls {f['cls']:<5} "
                      f"js {f['js_kb']:>6} css {f['css_kb']:>5} kb {f['total_kb']:>6} req {f['requests']:>3} | repeat: fcp {rp['fcp']:>5} lcp {rp['lcp']:>5} kb {rp['total_kb']:>6}", flush=True)
    with open(a.out, 'w') as fh:
        json.dump(out, fh, indent=1)

if __name__ == '__main__':
    asyncio.run(main())
