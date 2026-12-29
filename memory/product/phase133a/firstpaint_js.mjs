// Q-13301 / JRN-13301: the JS a production web export fetches before Home paints (fresh cache, 4x CPU, Fast 3G-ish).
// Usage: node firstpaint_js.mjs <export dir> [path=/home] [exam=JEE]   (serves the dir on :8215, /api -> :8001)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [DIR, ROUTE = '/home', EXAM = 'JEE'] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'cache-control': 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(8215);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
const p0 = await ctx.newPage(); await p0.goto('http://localhost:8215/manifest.json');
await p0.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133a-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }, EXAM);
const p = await ctx.newPage(); await p0.close();
const c = await ctx.newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
const js = []; let painted = false; const errors = [];
p.on('response', (r) => { const u = new URL(r.url()); if (u.pathname.endsWith('.js')) js.push([u.pathname, painted]); });
p.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
const t0 = Date.now(); await p.goto('http://localhost:8215' + ROUTE, { waitUntil: 'commit' });
const sel = ROUTE === '/home' ? '[data-testid="home-tile-physics"]' : 'body';
await p.waitForFunction((s) => { const e = document.querySelector(s); const sp = document.querySelector('[data-testid="boot-splash"]'); if (!e || sp) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight; }, sel, { timeout: 60000 });
painted = true; const ms = Date.now() - t0; await p.waitForTimeout(4000);
const kb = (f) => { const b = fs.readFileSync(path.join(DIR, f)); return [b.length, zlib.brotliCompressSync(b, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 11 } }).length]; };
const before = js.filter(([, a]) => !a).map(([f]) => f), after = js.filter(([, a]) => a).map(([f]) => f);
const sum = (fs_) => fs_.reduce((a, f) => { const [r, b] = kb(f); return [a[0] + r, a[1] + b]; }, [0, 0]).map((x) => Math.round(x / 1024));
console.log(JSON.stringify({ route: ROUTE, exam: EXAM, home_paint_ms_wall: ms, before_paint: { files: before.map((f) => f.split('/').pop()), kb_raw_br: sum(before) }, after_paint_4s: { n: after.length, kb_raw_br: sum(after) }, errors }, null, 1));
await browser.close(); srv.close();
