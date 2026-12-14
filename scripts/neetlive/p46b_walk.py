"""TEST-ONLY (NeetLive Phase 46b, JRN-335 / JRN-336, T5–T7) on the NEET bridge: the result page of the TEST student (untagged paper):
no console error and no failing question-tags call; each result info button has a 44 px hit area (the point 21 px left / right / up / down of
its centre still lands on it) and opens its info, at 390 and 1440; the owner's PYQ page heading reads "PYQ Papers", Mocks stays "Mocks".
Run: bash /root/p2/solo.sh bash /app/scripts/neetlive/neet_bridge_run.sh scripts/neetlive/p46b_walk.py"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from p22_walk import BASE, B, context, signin  # noqa: E402
from p24_walk import api, unwrap  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

HIT = """(sel) => { const e = document.querySelector(sel); e.scrollIntoView({block: 'center', behavior: 'instant'}); const r = e.getBoundingClientRect(), cx = r.x + r.width / 2, cy = r.y + r.height / 2;
  const on = (x, y) => { const t = document.elementFromPoint(x, y); return !!t && (t === e || e.contains(t)); };
  const what = (x, y) => { const t = document.elementFromPoint(x, y); return t ? (t.dataset.testid || t.className || t.tagName).toString().slice(0, 40) : null; };
  const clip = []; let p = e.parentElement; while (p) { const s = getComputedStyle(p); if (s.overflow !== 'visible') clip.push((p.className || p.tagName).toString().slice(0, 30) + ':' + s.overflow); p = p.parentElement; }
  return {id: e.dataset.testid, w: Math.round(r.width), h: Math.round(r.height), hit: [on(cx - 21, cy), on(cx + 21, cy), on(cx, cy - 21), on(cx, cy + 21)], at: [what(cx - 21, cy), what(cx, cy - 21)], clip: clip.slice(0, 3)}; }"""


async def student(pw, width, bad):
    br, ctx, pg = await context(pw, width, False)
    errs, fails = [], []
    pg.on('console', lambda m: errs.append(m.text[:160]) if m.type == 'error' else None)
    pg.on('response', lambda r: fails.append((r.status, r.url.split('/api')[-1][:80])) if '/api/question-tags/' in r.url and r.status >= 400 else None)
    await signin(pg, '/api/auth/phone', {'phone': B['phones'][width % 3], 'pin': B['pin']})
    sid = B['n180']
    await api(pg, f'/api/sets/{sid}/preflight', {}, 'POST')
    aid = unwrap(await api(pg, f'/api/sets/{sid}/start', {'start_key': 'p46b-' + os.urandom(4).hex(), 'device_checked': True}, 'POST')).get('id')
    await api(pg, f'/api/attempts/{aid}/submit', {'manual': True}, 'POST')
    for _ in range(30):
        r = await api(pg, f'/api/attempts/{aid}/results')
        if r['s'] == 200:
            break
        await pg.wait_for_timeout(1000)
    await pg.goto(BASE + f'/results/{aid}', wait_until='networkidle', timeout=60000)
    await pg.wait_for_timeout(2500)
    infos = await pg.eval_on_selector_all('[data-testid^=a2-info-]', 'es => es.filter(e => e.offsetWidth).map(e => e.dataset.testid)')
    o = {'infos': len(infos), 'tags_fail': fails, 'console_errors': [e for e in errs if 'question-tags' in e or '404' in e]}
    if infos:
        o['all'] = {i: (await pg.evaluate(HIT, f'[data-testid="{i}"]'))['hit'] for i in infos}
        small = [i for i, h in o['all'].items() if not all(h)]
        if small:
            bad.append((width, 'info hit area < 44 px', small))
        sel = f'[data-testid="{infos[0]}"]'
        o['first'] = await pg.evaluate(HIT, sel)
        await pg.click(sel); await pg.wait_for_timeout(400)
        o['opens'] = await pg.locator(sel).get_attribute('data-state') == 'open'
        if not all(o['first']['hit']) or not o['opens']:
            bad.append((width, 'info hit area / opens', o['first'], o.get('opens')))
    else:
        bad.append((width, 'no info button on the result page'))
    if fails or o['console_errors']:
        bad.append((width, 'untagged paper noise', fails, o['console_errors'][:3]))
    print(width, o, flush=True)
    await br.close()


async def owner(pw, bad):
    br, ctx, pg = await context(pw, 1440, False)
    await signin(pg, '/api/auth/login', B['owner'])
    out = {}
    for slug in ('neet-ug:pyq', 'neet-ug:mocks'):
        await pg.goto(BASE + f'/super-admin/exam/neet-ug/{slug}', wait_until='networkidle', timeout=60000)
        h = pg.locator('[data-testid=master-type-panel-heading]')
        out[slug] = (await h.first.inner_text()) if await h.count() else None
    print('headings', out, flush=True)
    if out.get('neet-ug:pyq') != 'PYQ Papers' or out.get('neet-ug:mocks') != 'Mocks':
        bad.append(('heading', out))
    await br.close()


async def main():
    bad = []
    async with async_playwright() as pw:
        for w in (390, 1440):
            await student(pw, w, bad)
        await owner(pw, bad)
    print('P46B WALK', 'OK' if not bad else 'FAIL', bad, flush=True)


asyncio.run(main())
