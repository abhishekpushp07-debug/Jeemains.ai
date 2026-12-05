"""TEST-ONLY (speed plan, Phase 1): the 20 API reads a signed-in student's pages call most, timed on one app process.
1) discover: a desktop browser (no throttling) opens the student's pages on a local production build whose /api is an isolated test
   bridge (tests/analysis_bridge196.py, disposable DB) and records every /api GET (ids folded, e.g. /attempts/:id);
2) time: the 20 most called are each asked 20 times in a row straight from the bridge -> median / p95 ms, bytes, status.
Run once per build+bridge pair (before / after) and compare by endpoint. Read-only pages; nothing leaves 127.0.0.1.
Run: python tests/perf/top20.py --base http://127.0.0.1:8791 --api http://127.0.0.1:8773 --bridge b.json --attempt <id> --origin <o> --out x.json
"""
import argparse
import asyncio
import json
import re
import statistics
import time
from collections import Counter
from urllib.parse import urlsplit
import httpx
from playwright.async_api import async_playwright

PAGES = ['/home', '/', '/exams/jee-main', '/exams/jee-main/mocks', '/exams/jee-main/chapters', '/my-tests', '/results/{done}',
         '/attempts/{active}', '/series/all-india-jee', '/profile', '/rank', '/misfire', '/choice', '/high-chance', '/score-200', '/guides']
ID = re.compile(r'/(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{16,}|\d{3,}|TEST_[A-Za-z0-9_]+)(?=/|$)')


def fold(path):
    return ID.sub('/:id', path)


async def discover(base, cookies, ids):
    seen, example = Counter(), {}
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(viewport={'width': 1920, 'height': 1080}, service_workers='block')
        await ctx.add_cookies(cookies)
        page = await ctx.new_page()
        page.on('dialog', lambda d: asyncio.ensure_future(d.accept()))

        def on_request(req):
            u = urlsplit(req.url)
            if req.method == 'GET' and u.path.startswith('/api/') and not u.path.startswith('/api/events'):
                key = fold(u.path)
                seen[key] += 1
                example.setdefault(key, u.path + ('?' + u.query if u.query else ''))
        page.on('request', on_request)
        for p in PAGES:
            try:
                await page.goto(base + p.format(**ids), wait_until='networkidle', timeout=60000)
            except Exception as exc:  # noqa: BLE001  a page that never goes quiet still counts what it asked for
                print('page', p, type(exc).__name__, flush=True)
            await page.wait_for_timeout(1500)
        await br.close()
    return seen, example


async def time_it(api, cookies, origin, url):
    xs, r = [], None
    async with httpx.AsyncClient(base_url=api, cookies=cookies, headers={'Origin': origin, 'Referer': origin + '/'}, timeout=30) as c:
        await c.get(url)
        for _ in range(20):
            t = time.perf_counter()
            r = await c.get(url)
            xs.append((time.perf_counter() - t) * 1000)
    xs.sort()
    return {'status': r.status_code, 'bytes': len(r.content), 'median_ms': round(statistics.median(xs), 1), 'p95_ms': round(xs[18], 1)}


async def main():
    ap = argparse.ArgumentParser()
    for k in ('--base', '--api', '--bridge', '--attempt', '--origin', '--out'):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    b = json.load(open(a.bridge))
    origin = a.origin.rstrip('/')
    cookies = [{'name': k, 'value': v, 'url': a.base} for k, v in b['hero'].items()]
    seen, example = await discover(a.base, cookies, {'done': b['hero_attempt'], 'active': a.attempt})
    top = seen.most_common(20)
    rows = []
    for key, calls in top:
        rows.append({'endpoint': key, 'calls_seen': calls, 'example': example[key], **await time_it(a.api, b['hero'], origin, example[key])})
        print(rows[-1], flush=True)
    json.dump({'pages': PAGES, 'distinct_get_endpoints': len(seen), 'top20': rows}, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    asyncio.run(main())
