// Phase 133b helper: CPU profile of one tap (Home -> a tab) on the India-mid CPU, top modules by inclusive time.
// Usage: node tapprof133b.mjs <export dir> <tab testid> <target selector> <out.json>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, TAB, SEL, OUT] = process.argv.slice(2); const PORT = 8216;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
const p = await ctx.newPage(); await p.goto(`${B}/manifest.json`);
await p.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133b-tp-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p.goto(`${B}/home`); await p.waitForSelector('[data-testid="home-tile-physics"]', { timeout: 60000 }); await p.waitForTimeout(6000);
const c = await ctx.newCDPSession(p); await c.send('Emulation.setCPUThrottlingRate', { rate: 6 });
await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 500 }); await c.send('Profiler.start');
const t0 = Date.now(); await p.locator(`[data-testid="${TAB}"]`).first().click(); await p.waitForSelector(SEL, { timeout: 60000 }); const ms = Date.now() - t0;
const { profile } = await c.send('Profiler.stop'); fs.writeFileSync(OUT, JSON.stringify(profile)); console.log('tap->paint', ms);
await browser.close(); srv.close();
