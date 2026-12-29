// Phase 133b helper (Q-13324): which /api calls a screen makes before it is usable, first and repeat visit (no throttling).
// Usage: node apilog133b.mjs <export dir> [route=/home] [selector=[data-testid="home-tile-physics"]]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, ROUTE = '/home', SEL = '[data-testid="home-tile-physics"]'] = process.argv.slice(2);
const PORT = Number(process.env.PORT || 8216);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain', '.xml': 'application/xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133b-api-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p0.close();
for (const visit of ['first', 'repeat']) {
  const p = await ctx.newPage(); const log = []; const t0 = Date.now();
  p.on('request', (r) => { if (r.url().includes('/api/') && !r.url().includes('perf/v1')) log.push([Date.now() - t0, r.url().replace(B, '')]); });
  await p.goto(B + ROUTE, { waitUntil: 'commit' });
  p.on('pageerror', (e) => console.log('pageerror', String(e).slice(0, 300)));
  try { await p.waitForFunction((s) => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight; }, SEL, { timeout: 60000 }); }
  catch (e) { await p.screenshot({ path: '/tmp/p133b/apilog_fail.png' }); console.log('FAIL', p.url(), JSON.stringify(log.slice(0, 20))); break; }
  const ready = Date.now() - t0; await p.waitForTimeout(4000);
  console.log(JSON.stringify({ visit, ready, before: log.filter(([t]) => t <= ready), after: log.filter(([t]) => t > ready).map(([t, u]) => t + ' ' + u.slice(0, 70)) }));
  await p.close();
}
await browser.close(); srv.close();
