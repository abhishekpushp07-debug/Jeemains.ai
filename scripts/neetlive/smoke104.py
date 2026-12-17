"""TEST-ONLY Phase 104 W (JRN-578, REQ-663): the final smoke on the PREVIEW, 390 light, on the bridge's own disposable DB (never production).
Student: sign-in → the TEST 180-question paper (4 subjects) → player → submit → result out of 720 → leaderboard → Student Choice.
Owner: Super Admin home → content check → handbook → live-day room → Witcircle card + Wit Card card.
Every screen: 0 console errors, 0 sideways scroll, the expected testid on screen.
Run: start tests/neet_bridge22.py (BRIDGE_OUT=/tmp/w103 BRIDGE_PORT=8795), then
     cd /app/backend && BRIDGE_OUT=/tmp/w103 BRIDGE_PORT=8795 PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/smoke104.py"""
import asyncio, json, os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk103b as WB  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

W, B = WB.W, WB.B
RES = []


def check(name, ok, detail=''):
    RES.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f' :: {str(detail)[:300]}'), flush=True)


async def api(ctx, path):
    pg = await ctx.new_page(); await pg.goto(W.BASE + '/about', wait_until='domcontentloaded')
    j = await pg.evaluate("(p) => fetch(p, {credentials: 'include'}).then(r => r.json())", path); await pg.close()
    return j.get('data') or {}


async def screen(ctx, who, name, path, wait):
    r = await W.visit(ctx, who, name, path, 390, wait)
    check(f'{who} · {name}: opens, testid "{wait}", 0 console errors, 0 sideways', r['ok'], {k: r.get(k) for k in ('url', 'found', 'errors_counted', 'sideways', 'failed_requests')})


async def main():
    async with async_playwright() as pw:
        br, ctx = await W.context(pw, 390)
        check('student signs in (TEST phone + PIN)', await W.signin(ctx, '/api/auth/phone', {'phone': B['phones'][0], 'pin': B['pin']}) == 200)
        await screen(ctx, 'student', 'home', '/home', None)
        await screen(ctx, 'student', 'mock tests', '/exams/neet-ug/mocks', None)
        aid = await WB.start_paper(ctx)
        a = await api(ctx, f'/api/attempts/{aid}')
        qs = a.get('questions') or []
        subj = sorted({q.get('subject') or q.get('section') for q in qs} - {None})
        check('the paper has 180 questions in 4 subjects', len(qs) == 180 and len(subj) == 4, (len(qs), subj))
        await screen(ctx, 'student', 'player', f'/attempts/{aid}', None)
        await WB.submit(ctx, aid)
        a = await api(ctx, f'/api/attempts/{aid}')
        summ = a.get('summary') or {}
        check('submitted, and the result is out of 720', a.get('status') in ('completed', 'submitted') and (summ.get('maximum') or summ.get('max_score')) == 720,
              (a.get('status'), {k: summ.get(k) for k in ('score', 'maximum', 'max_score')}))
        await screen(ctx, 'student', 'result', f'/results/{aid}', None)
        await screen(ctx, 'student', 'leaderboard', '/rank', None)
        await screen(ctx, 'student', 'Student Choice', '/choice', None)
        await br.close()
        br, ctx = await W.context(pw, 390)
        check('owner signs in (TEST owner)', await W.signin(ctx, '/api/auth/login', B['owner']) == 200)
        for name, path, wait in (('Super Admin home', '/super-admin', 'next-steps'), ('content check', '/super-admin/content-check', 'content-check-page'),
                                 ('handbook', '/super-admin/handbook', None), ('live-day room', '/super-admin/live-day', None),
                                 ('Witcircle card', '/super-admin/witcircle', 'witcircle-feed-card'), ('Wit Card card', '/super-admin/witcircle', 'witcard-feed-card')):
            await screen(ctx, 'owner', name, path, wait)
        await br.close()
    bad = [r for r in RES if not r[1]]
    Path('/app/memory/neetlive/SMOKE_P104.json').write_text(json.dumps([{'check': n, 'ok': o, 'detail': str(d)[:300]} for n, o, d in RES], indent=1))
    print(f'SMOKE104 TOTAL {len(RES)} PASS {len(RES) - len(bad)} FAIL {len(bad)}', flush=True)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
