// Phase 133b shots (root's hard gate for the "one look" pocket): before/after PNGs of the key screens + the Match board, the
// RF card and the Home bubbles, light and dark, 390 and 673 px. Runs against the preview's dev server (the Match board needs
// the dev portal override). "before" = the live-blur/animated look (HEAD MotionProvider), "after" = the one static look.
// Usage: node shots133b.mjs <label> [base=http://localhost:3000] [only,comma,list]
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [LABEL, BASE = 'http://localhost:3000', ONLY = ''] = process.argv.slice(2);
const OUT = '/app/memory/product/phase133b/shots';
const SHOTS = [
  ['home', '/home', 'JEE'], ['home_bubbles', '/home', 'JEE', 'BUBBLES'], ['subject', '/subject/physics', 'JEE'],
  ['chapter', '/chapter/jee-phy-11-units-and-measurements', 'JEE'], ['stories', '/stories/jee-chemistry-11', 'JEE'], ['formula', '/formula', 'JEE'],
  ['quiz', '/quiz', 'JEE'], ['rf_card', '/quiz', 'JEE', 'RF'], ['match', '/match', 'JEE'],
  ['match_board', '/match/play?chapter_ids=jee-phy-11-gravitation&level=15', 'JEE', 'MB'], ['rank', '/rank', 'JEE'],
  ['chances', '/rank-neet-chances', 'NEET'], ['colleges', '/colleges', 'JEE'], ['battles', '/battles', 'JEE'], ['me', '/me', 'JEE'], ['settings', '/settings', 'JEE'],
].filter(([n]) => !ONLY || ONLY.split(',').includes(n));
const SIZES = [[390, 844], [673, 841]];
fs.mkdirSync(path.join(OUT, LABEL), { recursive: true });
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--font-render-hinting=none'] });
for (const [name, route, exam, mode] of SHOTS) for (const scheme of ['light', 'dark']) for (const [w, h] of SIZES) {
  if (fs.existsSync(path.join(OUT, LABEL, `${name}_${scheme}_${w}.png`))) continue;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, colorScheme: scheme, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  try {
    await p.goto(BASE + '/manifest.json');
    await p.evaluate(([e, g]) => { localStorage.setItem('witcards.guest_id', JSON.stringify(g)); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true));
      localStorage.setItem('match.guide.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); }, [exam, `p133shot-${LABEL}-${name}-${scheme}-${w}-${Date.now() % 100000}`]);
    await p.goto(BASE + route); await p.waitForTimeout(14000);
    if (mode === 'RF') {
      const exit = p.getByText('EXIT', { exact: true }).first(); if (await exit.isVisible().catch(() => false)) { await exit.click(); await p.waitForTimeout(1500); }
      await p.locator('[data-testid="rf-start-button"]').click({ timeout: 20000 }); await p.waitForTimeout(3000);
      await p.getByText('Select all', { exact: true }).first().click({ timeout: 15000 }); await p.waitForTimeout(800);
      await p.getByText('START SOLO SPRINT', { exact: true }).first().click({ timeout: 15000 }); await p.waitForTimeout(9000);
    }
    if (mode === 'MB') { const sk = p.getByText('Skip', { exact: true }).first(); if (await sk.isVisible().catch(() => false)) { await sk.click(); await p.waitForTimeout(3000); } }
    if (mode === 'BUBBLES') {
      const b = await p.locator('[data-testid="match-bubble"]').first().boundingBox({ timeout: 15000 }).catch(() => null);
      const y = b ? Math.max(0, b.y - 160) : 0;
      await p.screenshot({ path: path.join(OUT, LABEL, `${name}_${scheme}_${w}.png`), clip: { x: 0, y, width: w, height: Math.min(360, h - y) } });
    } else await p.screenshot({ path: path.join(OUT, LABEL, `${name}_${scheme}_${w}.png`) });
    console.log('ok', name, scheme, w);
  } catch (e) { console.log('FAIL', name, scheme, w, String(e).slice(0, 160)); }
  await ctx.close();
}
await browser.close(); console.log('done', LABEL);
