"""Phase 103e K (REQ-605, JRN-534): console-error sweep on the preview at 390 and 1440 px (read-only screens, TEST accounts).
Student (TEST G5 Student 9000054054): landing, sign-in, home, the paper player (its in-progress TEST attempt; nothing is answered),
result + leaderboard (its completed TEST attempt), Student Choice. Owner: Super Admin home, the live-day control room.
Counts console errors and page errors per screen → memory/neetlive/CONSOLE_P103.json.
Run: cd /app/backend && python ../scripts/neetlive/console_sweep103.py --player <attempt id> --result <attempt id>"""
import asyncio, json, os, sys
from pathlib import Path
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL']
ENV = dotenv_values('/app/backend/.env')
PLAYER = sys.argv[sys.argv.index('--player') + 1]
RESULT = sys.argv[sys.argv.index('--result') + 1]
STUDENT = {'phone': '9000054054', 'pin': '5454'}
SCREENS = {'anon': [('landing', '/'), ('sign-in', '/login')],
           'student': [('home', '/home'), ('player', f'/attempts/{PLAYER}'), ('result + leaderboard', f'/results/{RESULT}'), ('Student Choice', '/choice')],
           'owner': [('Super Admin home', '/super-admin'), ('live-day control room', '/super-admin/live-day')]}


async def visit(ctx, name, path, width):
    pg = await ctx.new_page()
    errors = []
    pg.on('console', lambda m: errors.append(m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)[:200]))
    await pg.goto(BASE + path, wait_until='domcontentloaded', timeout=60000)
    try:
        await pg.wait_for_load_state('networkidle', timeout=15000)
    except Exception:  # noqa: BLE001  live screens poll; the settle wait is best effort
        pass
    await pg.wait_for_timeout(1500)
    ids = await pg.evaluate("() => [...document.querySelectorAll('[data-testid]')].length")
    await pg.close()
    return {'screen': name, 'path': path, 'width': width, 'errors': errors, 'testids': ids}


async def main():
    out = []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for width, height in ((390, 844), (1440, 900)):
            for who, screens in SCREENS.items():
                ctx = await br.new_context(viewport={'width': width, 'height': height}, is_mobile=width < 800, has_touch=width < 800)
                if who == 'student':
                    r = await ctx.request.post(BASE + '/api/auth/phone', data=STUDENT)
                    assert r.status == 200, await r.text()
                if who == 'owner':
                    r = await ctx.request.post(BASE + '/api/auth/login', data={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
                    assert r.status == 200, r.status
                for name, path in screens:
                    row = await visit(ctx, name, path, width)
                    out.append(row)
                    print(f"{width} {name:24} errors {len(row['errors'])} testids {row['testids']}", *row['errors'][:3], flush=True)
                await ctx.close()
        await br.close()
    total = sum(len(r['errors']) for r in out)
    Path('/app/memory/neetlive/CONSOLE_P103.json').write_text(json.dumps({'base': 'preview', 'screens': out, 'console_errors': total}, indent=1))
    print(f'CONSOLE SWEEP screens {len(out)} · console errors {total} · ' + ('PASS' if total == 0 else 'FAIL'))
    return 0 if total == 0 else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
