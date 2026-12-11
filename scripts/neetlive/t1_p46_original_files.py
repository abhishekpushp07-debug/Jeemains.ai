"""TEST-ONLY (testing agent, Phase 46 T1): after a key correction, the 'Original score' view's PDF download and share picture
must carry the original score (not the default latest). Bridge only (disposable DB).
Run: bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/t1_p46_original_files.py"""
import asyncio, os, re, subprocess, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SID = B['n180']
OUT = {}


def pdf_text(b):
    open('/tmp/t1p46.pdf', 'wb').write(b)
    return subprocess.run(['pdftotext', '-layout', '/tmp/t1p46.pdf', '-'], capture_output=True, text=True).stdout


async def fetch_bytes(pg, url):
    arr = await pg.evaluate("u => fetch(u, {credentials: 'include'}).then(async r => [r.status, Array.from(new Uint8Array(await r.arrayBuffer()))])", url)
    return arr[0], bytes(arr[1])


async def main():
    async with async_playwright() as pw:
        br, ctx, pg = await context(pw, 390, False)
        await signin(pg, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']})
        await api(pg, f'/api/sets/{SID}/preflight', {}, 'POST')
        aid = unwrap(await api(pg, f'/api/sets/{SID}/start', {'start_key': 'p46t1-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
        await pg.goto(BASE + f'/attempts/{aid}', wait_until='networkidle')
        if await pg.locator('[data-testid=get-ready-begin]').count():
            await pg.wait_for_selector('[data-testid=get-ready-begin]:not([disabled])', timeout=30000); await pg.click('[data-testid=get-ready-begin]')
        await pg.wait_for_selector('[data-testid=player-next]', timeout=30000)
        for k in 'abcd':
            await pg.keyboard.press(k); await pg.wait_for_timeout(300)
            await pg.click('[data-testid=player-next]'); await pg.wait_for_timeout(300)
        await pg.wait_for_timeout(1500)
        print('submit', (await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST'))['s'])
        for _ in range(30):
            if (await api(pg, f'/api/attempts/{aid}/results'))['s'] == 200:
                break
            await pg.wait_for_timeout(1000)
        before = unwrap(await api(pg, f'/api/attempts/{aid}/results'))['summary']
        OUT['before'] = (before['score'], before['maximum']); print('before', OUT['before'], flush=True)
        # owner correction
        br2, ctx2, op = await context(pw, 1440, False)
        await signin(op, '/api/auth/login', B['owner'])
        items = unwrap(await api(op, f'/api/admin/key-corrections/{SID}')).get('questions') or []
        q2 = next(q for q in items if q.get('number') == 2); q50 = next(q for q in items if q.get('number') == 50)
        r = await api(op, f'/api/admin/key-corrections/{SID}', {'changes': [{'question_id': q2['id'], 'disposition': 'bonus_all'}, {'question_id': q50['id'], 'disposition': 'dropped'}], 'note': 'TEST: Q2 bonus, Q50 dropped.'}, 'POST')
        OUT['correction'] = r['s']; await br2.close()
        for _ in range(40):
            j = unwrap(await api(pg, f'/api/attempts/{aid}/results'))
            if (j.get('summary') or {}).get('maximum') == 716:
                break
            await pg.wait_for_timeout(1500)
        OUT['latest'] = (j['summary']['score'], j['summary']['maximum'], j['score_version'])
        o = unwrap(await api(pg, f'/api/attempts/{aid}/results?score_version=original'))
        OUT['original'] = (o['summary']['score'], o['summary']['maximum'], o['score_version'])
        an_l = unwrap(await api(pg, f'/api/attempts/{aid}/analysis'))
        an_o = unwrap(await api(pg, f'/api/attempts/{aid}/analysis?score_version=original'))
        OUT['analysis_latest'] = (an_l['overview']['score'], an_l['overview']['maximum'], an_l['score_version'], an_l['class'].get('state'))
        OUT['analysis_original'] = (an_o['overview']['score'], an_o['overview']['maximum'], an_o['score_version'], an_o['class'].get('state'))
        lb = unwrap(await api(pg, f'/api/attempts/{aid}/leaderboard'))
        OUT['leaderboard_state'] = lb.get('state')
        # UI: original view, click the PDF + share buttons and record the URLs asked
        asked = []
        pg.on('request', lambda q: asked.append(q.url) if '/api/attempts/' in q.url else None)
        pg.on('console', lambda m: print('CONSOLE', m.type, m.text[:200]) if m.type in ('error', 'warning') else None)
        await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle'); await pg.wait_for_timeout(1000)
        await pg.click('[data-testid=score-version-original]'); await pg.wait_for_timeout(2500)
        OUT['url_after_original'] = pg.url
        OUT['page_has_720'] = '/ 720' in await pg.inner_text('body') or '/720' in await pg.inner_text('body')
        await pg.screenshot(path='/tmp/t1p46_original.jpeg', quality=40)
        for sel in ('[data-testid=a2-download-report]', '[data-testid=a2-share-scorecard]'):
            if await pg.locator(sel).count():
                print('click', sel, flush=True); await pg.locator(sel).first.evaluate('e => setTimeout(() => e.click(), 0)', timeout=5000); await pg.wait_for_timeout(6000); print('clicked', sel, [u[-80:] for u in asked if 'report.pdf' in u or 'share.png' in u], flush=True)
            else:
                OUT['missing_' + sel] = True
        OUT['ui_file_urls'] = [u.replace(BASE, '') for u in asked if 'report.pdf' in u or 'share.png' in u]
        OUT['toasts'] = await pg.eval_on_selector_all('[data-sonner-toast], [role=status]', 'es => es.map(e => e.innerText)')
        await pg.screenshot(path='/tmp/t1p46_after_click.jpeg', quality=40)
        OUT['url_end'] = pg.url
        OUT['url_end'] = pg.url
        for u in asked:
            if 'report.pdf' in u:
                s, b = await fetch_bytes(pg, u)
                t = pdf_text(b)
                OUT['ui_pdf'] = {'status': s, '716': '716' in t, '720': '720' in t, 'orig_score_in_pdf': bool(re.search(r'\b%s\s*/\s*720' % re.escape(str(OUT['original'][0])), t)),
                                 'latest_score_in_pdf': bool(re.search(r'\b%s\s*/\s*716' % re.escape(str(OUT['latest'][0])), t))}
        s, b = await fetch_bytes(pg, f'{BASE}/api/attempts/{aid}/analysis/report.pdf?score_version=original')
        t = pdf_text(b); OUT['pdf_original_named'] = {'716': '716' in t, '720': '720' in t}
        s, b = await fetch_bytes(pg, f'{BASE}/api/attempts/{aid}/analysis/report.pdf')
        t = pdf_text(b); OUT['pdf_default'] = {'716': '716' in t, '720': '720' in t}
        await br.close()
    print(json.dumps(OUT, indent=1, default=str))


asyncio.run(asyncio.wait_for(main(), int(os.environ.get("T1_WAIT", "200"))))
