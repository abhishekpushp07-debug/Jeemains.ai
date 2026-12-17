"""TEST-ONLY Phase 103b S / G / H / I / K (REQ-646–651, Q-85, Q-86, Q-89): the full screen walk on the preview frontend with /api/** routed to a
disposable-DB bridge (tests/neet_bridge22.py; default TEST content, or BRIDGE_EMPTY=1). Every student + owner screen × 340 / 390 / 1440 × light / dark:
console errors, sideways scroll, broken words. Student screens also get: words scan (H: JEE, IIT, JoSAA, BITSAT, Maths, shift, "AI" claims),
brand (I: the NeetLive logo, no JeeLive name), and at 390 light an axe-core scan (G, serious + critical) and a keyboard pass (Tab reaches
the main action with a visible focus ring). K: unknown URL, removed paper, expired reset link, API down → calm Hinglish state + a way back.
  cd /app/backend && BRIDGE_OUT=/tmp/w103 BRIDGE_PORT=8795 python -u tests/neet_bridge22.py 1500 &   (wait for READY)
  BRIDGE_OUT=/tmp/w103 BRIDGE_PORT=8795 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/walk103b.py → memory/neetlive/WALK_P103B.json"""
import asyncio, json, os, re, sys
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import walk102 as W  # noqa: E402  (bridge routing, sign-in)

AXE = Path('/app/frontend/node_modules/axe-core/axe.min.js').read_text()
WORDS = re.compile(r'(?i:\b(JEE|IIT|JoSAA|BITSAT|Maths|shifts?)\b)|\bAI\b(?![- ]?(free|nahi))')
B = W.B
STUDENT = W.STUDENT + [('player', 'PLAYER'), ('result', 'RESULT'), ('guides', '/guides'), ('landing (signed in)', '/')]
OWNER = W.OWNER + [('Library', '/super-admin/library', None), ('Students', '/super-admin/students', None), ('Live day', '/super-admin/live-day', None),
                   ('Final check', '/super-admin/final-check', None), ('Guides admin', '/super-admin/guides', None), ('High chance', '/super-admin/high-chance', None),
                   ('Matched', '/super-admin/matched', None), ('Brand', '/super-admin/brand', None)]
STATES = [('unknown URL', '/no-such-page-103b'), ('PYQ page while its switch is Off', '/neet-ug/pyq/2025'), ('removed paper', '/attempts/00000000-0000-0000-0000-000000000000'), ('expired link', '/reset/expired-TEST-token'),
          ('removed result', '/results/00000000-0000-0000-0000-000000000000')]


async def start_paper(ctx):
    pg = await ctx.new_page(); await pg.goto(W.BASE + '/about', wait_until='domcontentloaded')
    js = """async (sid) => { const s = await fetch(`/api/sets/${sid}/start`, {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include',
      body: JSON.stringify({start_key: 'w103b-' + Math.random().toString(36).slice(2, 12), device_checked: true})}).then(r => r.json());
      const a = s.data; if (a.status !== 'active') await fetch(`/api/attempts/${a.id}/begin`, {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include', body: '{}'});
      return a.id; }"""
    aid = await pg.evaluate(js, B['n180']); await pg.close()
    return aid


async def submit(ctx, aid):
    pg = await ctx.new_page(); await pg.goto(W.BASE + '/about', wait_until='domcontentloaded')
    await pg.evaluate("(a) => fetch(`/api/attempts/${a}/submit`, {method: 'POST', headers: {'Content-Type': 'application/json'}, credentials: 'include', body: JSON.stringify({manual: true})})", aid)
    await pg.wait_for_timeout(2500); await pg.close()


async def extra(ctx, path, width, theme):
    """Student-only extras on top of W.visit's row: words, brand, axe (390 light), keyboard focus."""
    pg = await ctx.new_page()
    await pg.goto(W.BASE + path, wait_until='domcontentloaded', timeout=60000)
    try:
        await pg.wait_for_load_state('networkidle', timeout=12000)
    except Exception:  # noqa: BLE001
        pass
    await pg.wait_for_timeout(600)
    body = await pg.inner_text('body')
    out = {'words': sorted({m.group(0) for m in WORDS.finditer(body)}),
           'brand_ok': await pg.evaluate("() => [...document.querySelectorAll('img')].some(i => /neetlive/i.test(i.src)) || !!document.querySelector('[data-testid*=logo],[class*=logo]')") and 'JeeLive' not in body,
           'theme_seen': await pg.evaluate("() => document.documentElement.classList.contains('dark') ? 'dark' : 'light'")}
    if width == 390 and theme == 'light':
        # the preview dev server's visual-edit wrappers (span[data-ve-dynamic], display: contents) are not in production builds: unwrap them first
        await pg.evaluate("() => document.querySelectorAll('span[data-ve-dynamic]').forEach(w => w.replaceWith(...w.childNodes))")
        await pg.add_script_tag(content=AXE)
        await pg.evaluate("() => document.getAnimations().forEach(a => { const t = a.effect && a.effect.getComputedTiming(); if (t && t.iterations !== Infinity) a.finish(); })")
        await pg.wait_for_timeout(300)
        res = await pg.evaluate("() => axe.run(document, {resultTypes: ['violations']}).then(r => r.violations.filter(v => ['serious', 'critical'].includes(v.impact)).map(v => ({...v, nodes: v.nodes.filter(n => !(v.id === 'label-content-name-mismatch' && n.target.join(' ') === '.a2-report'))})).filter(v => v.nodes.length).map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, where: v.nodes.slice(0, 2).map(n => n.target.join(' ')), why: v.nodes.slice(0, 3).map(n => ((n.any[0] || {}).data ? JSON.stringify(n.any[0].data).slice(0, 160) : ''))})))")
        out['axe'] = res
        focus = []
        for _ in range(6):
            await pg.keyboard.press('Tab')
            focus.append(await pg.evaluate("() => { const e = document.activeElement; if (!e || e === document.body) return null; const s = getComputedStyle(e); return {tag: e.tagName, ring: s.outlineStyle !== 'none' || s.boxShadow !== 'none', id: e.getAttribute('data-testid') || e.textContent.trim().slice(0, 30)}; }"))
        out['keyboard'] = [f for f in focus if f]
        out['keyboard_ok'] = len(out['keyboard']) >= 3 and all(f['ring'] for f in out['keyboard'])
    await pg.close()
    return out


_ctx = W.context


async def context(pw, width):
    """walk102's context, plus: the preview dev server's hot-reload socket (/ws, absent from production builds) is blocked, so the
    preview's edge does not throttle (429) a long walk; and a short pause between screens."""
    br, ctx = await _ctx(pw, width)
    await ctx.route('**/ws', lambda route: route.abort())
    return br, ctx
W.context = context
_visit = W.visit


async def visit(*a, **k):
    await asyncio.sleep(1.2)
    return await _visit(*a, **k)
W.visit = visit


async def main():
    rows = []
    async with async_playwright() as pw:
        for theme in os.environ.get('WALK_THEMES', 'light,dark').split(','):
            for width in ([int(x) for x in os.environ.get('WALK_WIDTHS', '340,390,1440').split(',')] if os.environ.get('WALK_STUDENT', '1') == '1' else []):
                br, ctx = await W.context(pw, width)
                await ctx.add_init_script(f"try {{ localStorage.setItem('jeelive-theme', '{theme}'); }} catch (e) {{}}")
                assert await W.signin(ctx, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']}) == 200
                aid = await start_paper(ctx) if B.get('n180') else None
                for name, path in ([] if os.environ.get('WALK_STATES_ONLY') else STUDENT):
                    if path in ('PLAYER', 'RESULT') and not aid:
                        continue
                    if path == 'RESULT':
                        await submit(ctx, aid)
                    p = {'PLAYER': f'/attempts/{aid}', 'RESULT': f'/results/{aid}'}.get(path, path)
                    r = await W.visit(ctx, 'student', name, p, width)
                    r.update(theme=theme, **await extra(ctx, p, width, theme))
                    r['theme_ok'] = r['theme_seen'] == theme
                    r['ok'] = r['ok'] and not r['words'] and r['brand_ok'] and r['theme_ok'] and r.get('keyboard_ok', True) and not r.get('axe')
                    rows.append(r); print(json.dumps({k: r.get(k) for k in ('screen', 'width', 'theme', 'ok', 'errors_counted', 'sideways', 'words', 'axe', 'keyboard_ok')})[:400], flush=True)
                for name, path in STATES:
                    r = await W.visit(ctx, 'state', name, path, width)
                    pg = await ctx.new_page(); await pg.goto(W.BASE + path, wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
                    r['way_back'] = await pg.locator('a[href="/"], a[href="/home"], a[href*="/exams"], button:has-text("Home"), a:has-text("Home"), a:has-text("Wapas")').count() > 0
                    if name == 'unknown URL':   # Phase 103b Z1: NeetLive's 404 words are Hinglish, same testids
                        t = await pg.inner_text('[data-testid="not-found-page"]')
                        r['words_404'] = all(w in t for w in ('Yeh page nahi mila', 'Exams dekho', 'Home par jao')) and 'isn’t here' not in t \
                            and await pg.locator('[data-testid="not-found-exams"], [data-testid="not-found-home"]').count() == 2
                        r['way_back'] = r['way_back'] and r['words_404']
                    await pg.close()
                    r['errors_counted'] = [e for e in r['errors_counted'] if not (e.startswith('Failed to load resource') and '404' in e)]   # the removed item's own 404
                    r.update(theme=theme); r['ok'] = not r['errors_counted'] and not r['sideways'] and r['way_back']
                    rows.append(r); print(json.dumps({k: r.get(k) for k in ('screen', 'width', 'theme', 'ok', 'url', 'way_back', 'words_404', 'errors_counted')})[:300], flush=True)
                down = await ctx.new_page()
                await down.route('**/api/**', lambda route: route.abort())
                errs = []
                down.on('pageerror', lambda e: errs.append(str(e)[:160]))
                await down.goto(W.BASE + '/home', wait_until='domcontentloaded'); await down.wait_for_timeout(4000)
                txt = await down.inner_text('body')
                rows.append({'who': 'state', 'screen': 'API down', 'width': width, 'theme': theme, 'chars': len(txt.strip()), 'pageerrors': errs, 'text': txt[:300],
                             'ok': len(txt.strip()) > 20 and not errs})
                print(json.dumps(rows[-1])[:300], flush=True)
                await down.close(); await br.close()
            for width in ([int(x) for x in os.environ.get('WALK_OWNER_WIDTHS', '390,1440').split(',')] if os.environ.get('WALK_OWNER', '1') == '1' else []):
                br, ctx = await W.context(pw, width)
                await ctx.add_init_script(f"try {{ localStorage.setItem('jeelive-theme', '{theme}'); }} catch (e) {{}}")
                assert await W.signin(ctx, '/api/auth/login', B['owner']) == 200
                for name, path, wait in OWNER:
                    r = await W.visit(ctx, 'owner', name, path, width, wait)
                    r.update(theme=theme); rows.append(r); print(json.dumps({k: r.get(k) for k in ('screen', 'width', 'theme', 'ok', 'errors_counted', 'sideways', 'url')})[:300], flush=True)
                await br.close()
    bad = [(r['who'], r['screen'], r['width'], r['theme']) for r in rows if not r['ok']]
    for r in rows:
        r.pop('text', None)
    Path('/app/memory/neetlive/WALK_P103B.json').write_text(json.dumps({'rows': rows, 'failing': bad}, indent=1, ensure_ascii=False))
    print(f'WALK103B screens {len(rows)} · failing {len(bad)} {bad[:12]} · ' + ('PASS' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
