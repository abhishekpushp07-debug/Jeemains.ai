"""Phase 103e F (REQ-598, JRN-532): prove the decided switch defaults on the preview, read-only (GET only; owner + TEST student sessions).
Rapid Fire hidden, Play Store badge hidden, NEET series "coming soon", Witcircle feed / relays Off, Redis / CDN / queue in fallback (not set),
Student Choice tile visible, plus every owner switch the ledger can read Off. → memory/neetlive/SWITCH_PROOF_P103.json
Run: cd /app/backend && python ../scripts/neetlive/switch_proof103.py"""
import asyncio, json, sys
from pathlib import Path
import httpx
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL']
ENV = dotenv_values('/app/backend/.env')
ROWS = []


def row(name, ok, seen):
    ROWS.append({'switch': name, 'ok': bool(ok), 'seen': seen}); print(('PASS ' if ok else 'FAIL ') + name + ' :: ' + json.dumps(seen)[:300], flush=True)


def J(r):
    j = r.json(); return j.get('data', j) if isinstance(j, dict) else j


async def browser_checks():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True)
        await ctx.request.post(BASE + '/api/auth/phone', data={'phone': '9000054054', 'pin': '5454'})
        pg = await ctx.new_page()
        await pg.goto(BASE + '/home', wait_until='domcontentloaded')
        await pg.wait_for_selector('[data-testid="exam-home-exam-card-student-choice"]', timeout=30000)
        seen = {t: await pg.locator(f'[data-testid="{t}"]').count() for t in ('exam-home-exam-card-student-choice', 'play-badge')}
        seen['rapid-fire words'] = await pg.locator('text=/Rapid Fire/i').count()
        await br.close()
        return seen


def main():
    own = httpx.Client(base_url=BASE, timeout=30); stu = httpx.Client(base_url=BASE, timeout=30); anon = httpx.Client(base_url=BASE, timeout=30)
    assert own.post('/api/auth/login', json={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']}).status_code == 200
    assert stu.post('/api/auth/phone', json={'phone': '9000054054', 'pin': '5454'}).status_code == 200
    w = J(stu.get('/api/witcircle/status'))
    row('Rapid Fire hidden + Rank relay Off (/api/witcircle/status)', w.get('rapid_fire') is False and w.get('rank') is False, w)
    f = anon.get('/api/feed/v1')
    row('Witcircle feed Off (GET /api/feed/v1 → 503 off)', f.status_code == 503 and '"off":true' in f.text.replace(' ', ''), [f.status_code, f.text[:80]])
    wf = J(own.get('/api/admin/witcircle-feed'))
    row('Witcircle feed switch Off on the owner card', str(wf.get('on')).lower() in ('false', 'none') or wf.get('on') is False, {k: wf.get(k) for k in ('on', 'key_set', 'rank', 'rapid_fire') if k in wf})
    s = J(anon.get('/api/series/all-india-neet'))
    row('NEET series "coming soon" (placeholder dates, no live day)', s.get('placeholder') or s.get('placeholder_dates') or not s.get('today_slot'),
        {k: s.get(k) for k in ('placeholder', 'placeholder_dates', 'first_date', 'today_slot', 'shown') if k in s})
    inf = J(own.get('/api/admin/infra'))
    txt = json.dumps(inf)
    row('Redis / CDN / queue not set → today\'s fallback path (Infra card)', 'not set' in txt or '"set": false' in txt or '"configured": false' in txt, txt[:300])
    seen = asyncio.run(browser_checks())
    row('Student Choice tile visible on Home (exam-home-exam-card-student-choice)', seen['exam-home-exam-card-student-choice'] >= 1, seen)
    row('Play Store badge hidden (no play-badge; no Play Store address configured)', seen['play-badge'] == 0, seen)
    row('Rapid Fire tile hidden on Home', seen['rapid-fire words'] == 0, seen)
    ld = J(own.get('/api/admin/live-day'))
    row('Live day control room: every pause switch Off (starts, pdf, share, analysis, board, email)', ld.get('switches') and not any(ld['switches'].values()), ld.get('switches'))
    for path, keys in (('/api/admin/seo', ('google_pages', 'pyq')), ('/api/admin/one-solution', ('on',)),
                       ('/api/admin/matched/card-ai-students', ('on',)), ('/api/admin/matched/yaad', ('on',)), ('/api/app-first', ('on',))):
        d = J(own.get(path))
        row(f'Off by default: {path} {"/".join(keys)}', all(d.get(k) is False for k in keys), {k: d.get(k) for k in keys})
    bad = [r for r in ROWS if not r['ok']]
    Path('/app/memory/neetlive/SWITCH_PROOF_P103.json').write_text(json.dumps({'base': 'preview', 'rows': ROWS}, indent=1))
    print(f'TOTAL {len(ROWS)} PASS {len(ROWS) - len(bad)} FAIL {len(bad)}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
