"""TEST-ONLY (speed plan): one throttled load (low-end Android + slow 4G, same as measure.py) and a waterfall of every request
(start, end, KB, priority hint) next to FCP / LCP / DOMContentLoaded, to see what the first paint waits for. Read-only visit.
Run: python tests/perf/waterfall.py https://jeelive.ai/
"""
import asyncio
import sys
from playwright.async_api import async_playwright
from measure import PROFILES, OBSERVE, NO_TRACKING

URL = sys.argv[1]


async def main():
    prof = PROFILES['mob']
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport=prof['viewport'], is_mobile=True, has_touch=True, service_workers='block')
        page = await ctx.new_page()
        cdp = await ctx.new_cdp_session(page)
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': prof['cpu']})
        await cdp.send('Network.enable')
        await cdp.send('Network.setBlockedURLs', {'urls': NO_TRACKING})
        await cdp.send('Network.emulateNetworkConditions', prof['net'])
        prio = {}
        cdp.on('Network.requestWillBeSent', lambda e: prio.__setitem__(e['request']['url'], e['request'].get('initialPriority')))
        await page.add_init_script(OBSERVE)
        await page.goto(URL, wait_until='load', timeout=180000)
        await page.wait_for_timeout(3000)
        rows = await page.evaluate("""() => performance.getEntriesByType('resource').map(r => [Math.round(r.startTime), Math.round(r.responseEnd), Math.round((r.transferSize||0)/102.4)/10, r.initiatorType, r.name])""")
        nav = await page.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0]; const f = performance.getEntriesByName('first-contentful-paint')[0];
          return {html_end: Math.round(n.responseEnd), dcl: Math.round(n.domContentLoadedEventEnd), fcp: f ? Math.round(f.startTime) : 0, lcp: Math.round(window.__perf.lcp), load: Math.round(n.loadEventEnd), html_kb: Math.round(n.transferSize/102.4)/10}; }""")
        print('NAV', nav)
        for s, e, kb, kind, name in sorted(rows):
            print(f'{s:>6} {e:>6} {kb:>7} {kind:10} {str(prio.get(name, "")):9} {name[:110]}')
        await br.close()

asyncio.run(main())
