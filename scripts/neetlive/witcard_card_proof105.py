"""Phase 105 F (REQ-620, JRN-540 / 548): the Wit Card card on the preview as the TEST owner at 390 and 1440 px. Read-only.
Checks: the Wit Card card sits next to the Witcircle card, shows Off / key not set / health Off / switch disabled, never a key; the Witcircle
card is still there with its own testids; 0 console errors. → memory/neetlive/WITCARD_CARD_P105.json + screenshots in /root/p2/wc105_*.png.
Run: cd /app/backend && python ../scripts/neetlive/witcard_card_proof105.py"""
import asyncio, json, sys
from pathlib import Path
from dotenv import dotenv_values
from playwright.async_api import async_playwright

BASE = dotenv_values('/app/frontend/.env')['REACT_APP_BACKEND_URL']
ENV = dotenv_values('/app/backend/.env')
WC_IDS = ['witcircle-feed-card', 'witcircle-switch-state', 'witcircle-switch', 'witcircle-key-state', 'witcircle-last-pull', 'witcircle-errors', 'witcircle-refused',
          'witcircle-ready', 'witcircle-health', 'witcircle-relays']


async def main():
    out, bad = [], []
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for width, height in ((390, 844), (1440, 900)):
            ctx = await br.new_context(viewport={'width': width, 'height': height}, is_mobile=width < 800, has_touch=width < 800)
            r = await ctx.request.post(BASE + '/api/auth/login', data={'email': ENV['ADMIN_EMAIL'], 'password': ENV['ADMIN_PASSWORD']})
            assert r.status == 200, r.status
            pg = await ctx.new_page()
            errors = []
            pg.on('console', lambda m: errors.append(m.text[:200]) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)[:200]))
            await pg.goto(BASE + '/super-admin/witcircle', wait_until='domcontentloaded', timeout=60000)
            await pg.wait_for_selector('[data-testid="witcard-feed-card"]', timeout=30000)
            await pg.wait_for_timeout(1200)
            t = lambda i: pg.locator(f'[data-testid="{i}"]').first.inner_text()   # noqa: E731
            row = {'width': width, 'errors': errors,
                   'witcard': {i: await t(i) for i in ('witcard-switch-state', 'witcard-health', 'witcard-key-current', 'witcard-key-next', 'witcard-sandbox', 'witcard-rate')},
                   'witcard_switch_disabled': await pg.locator('[data-testid="witcard-switch"]').is_disabled(),
                   'witcircle_ids_present': {i: await pg.locator(f'[data-testid="{i}"]').count() > 0 for i in WC_IDS},
                   'order_witcircle_then_witcard': await pg.evaluate("() => { const a = document.querySelector('[data-testid=witcircle-feed-card]'), b = document.querySelector('[data-testid=witcard-feed-card]'); return !!(a && b && (a.compareDocumentPosition(b) & 4)); }"),
                   'text_has_key_word': 'TEST-' in await pg.locator('[data-testid="witcard-feed-card"]').inner_text()}
            await pg.locator('[data-testid="witcard-feed-card"]').scroll_into_view_if_needed()
            await pg.screenshot(path=f'/root/p2/wc105_{width}.png', full_page=False)
            ok = (not errors and row['witcard']['witcard-switch-state'] == 'Off' and row['witcard']['witcard-health'] == 'Off' and row['witcard']['witcard-key-current'] == 'not set'
                  and row['witcard_switch_disabled'] and all(row['witcircle_ids_present'].values()) and row['order_witcircle_then_witcard'] and not row['text_has_key_word'])
            row['ok'] = ok
            bad += [] if ok else [width]
            out.append(row)
            print(width, 'PASS' if ok else 'FAIL', json.dumps(row)[:600], flush=True)
            await ctx.close()
        await br.close()
    Path('/app/memory/neetlive/WITCARD_CARD_P105.json').write_text(json.dumps({'base': 'preview', 'rows': out}, indent=1))
    print(f'WITCARD CARD widths {len(out)} · failing {bad} · ' + ('PASS' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
