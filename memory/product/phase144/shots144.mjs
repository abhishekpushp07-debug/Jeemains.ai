// Phase 141: the 12-screen pixel review (+ Home / Wit Cards at the unfolded Fold7 width), light and dark, on an exported
// web build served locally with /api proxied to the preview backend on :8001 (read-only use; guest session).
// Usage: node shots141.mjs <export dir> <label> [only=home,viewer,...]
//   -> /app/memory/product/phase141/shots/<label>/<scheme>_<w>_<screen>.png  and  <label>/report.json (contrast + layers)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL, ONLY = ''] = process.argv.slice(2); const PORT = Number(process.env.PORT || 8244), API_PORT = Number(process.env.API_PORT || 8001);
const OUT = `/app/memory/product/phase144/shots`; fs.mkdirSync(OUT, { recursive: true });
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.css': 'text/css' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
// Phase 144: the Report sheet (Trophy board "…") and Me → Blocked players, light + dark at 390, signed in as test-1.
const sel = (id) => `[data-testid="${id}"]`;
const has = async (p, s, t = 20000) => p.locator(s).first().waitFor({ state: 'visible', timeout: t }).then(() => true).catch(() => false);
const tap = async (p, s, t = 15000) => { if (!(await has(p, s, t))) return false; await p.locator(s).first().click({ force: true }).catch(() => undefined); return true; };
const TOKEN = process.env.T1_TOKEN;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
for (const scheme of ['light', 'dark']) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, colorScheme: scheme, serviceWorkers: 'block', reducedMotion: 'reduce' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(([s, t]) => { localStorage.setItem('wc_session_token', JSON.stringify(t)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('witcards.look', JSON.stringify(s)); }, [scheme, TOKEN]); await p0.close();
  const p = await ctx.newPage();
  try {
    await p.goto(B + '/blocked-players'); console.log('blocked ready', await has(p, '[data-testid^="blocked-row-"]', 45000));
    await p.waitForTimeout(1500); await p.screenshot({ path: `${OUT}/${scheme}_390_blocked-players.png` });
    await p.goto(B + '/quiz'); await has(p, sel('arena-screen'), 45000); await p.waitForTimeout(2500);
    { const bb = await p.locator(sel('arena-tab-trophy')).first().boundingBox().catch(() => null); console.log('bb', JSON.stringify(bb)); if (bb) { await p.keyboard.press('Escape'); await p.mouse.move(bb.x + bb.width / 2, bb.y + 25); await p.mouse.down(); await p.waitForTimeout(120); await p.mouse.up(); await p.waitForTimeout(600); await p.getByRole('tab', { name: 'Trophy' }).click({ timeout: 4000 }).catch(() => undefined); } } await p.waitForTimeout(3500); await p.screenshot({ path: `/tmp/dbg_${scheme}.png` }); console.log('rows', await p.locator('[data-testid^="rf-board-row-"]').count(), await p.locator('[data-testid^="rf-board-menu-"]').count());
    const m = await tap(p, '[data-testid^="rf-board-menu-"]', 30000); console.log('menu', m);
    await p.waitForTimeout(800); await tap(p, sel('player-sheet-report')); await p.waitForTimeout(500);
    await tap(p, sel('report-reason-abusive-name')); await p.locator(sel('report-note-input')).fill('Rude name on the board').catch(() => undefined);
    await p.waitForTimeout(800); await p.screenshot({ path: `${OUT}/${scheme}_390_report-sheet.png` });
  } catch (e) { console.error('fail', scheme, String(e).slice(0, 200)); }
  await ctx.close();
}
await browser.close(); srv.close(); console.log('done');
