// Phase 105 part 2: a stricter start meter. Home is "ready" once the splash has gone (no [data-testid=boot-splash] and no
// #boot-splash HTML splash), the Physics tile is on screen, and the main thread then has 100 ms with no long task (a tap
// would be handled at once). Cold = fresh profile; warm = same browser, tab closed and reopened. 6x CPU, Fast 4G.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const DIRS = process.argv.slice(2); let DIR;
const srv = http.createServer((req, res) => { if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; } let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html'); const b = fs.readFileSync(f); const h = { 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }; if (/\.(js|html|json)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) { h['content-encoding'] = 'gzip'; h['content-type'] = f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : 'application/json'; res.writeHead(200, h); res.end(zlib.gzipSync(b)); } else { res.writeHead(200, h); res.end(b); } }).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const init = () => { window.__lt = []; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true }); } catch {} };
const ready = (page) => page.evaluate(() => new Promise((res) => { const tick = () => { const t = performance.now(); const splash = document.querySelector('[data-testid="boot-splash"]') || document.getElementById('boot-splash'); const tile = document.querySelector('[data-testid="home-tile-physics"]'); const r = tile && tile.getBoundingClientRect(); if (!splash && r && r.width > 0 && r.top < innerHeight) { const busy = window.__lt.some(([s, d]) => s + d > t - 100); if (!busy) return res(Math.round(t - 100)); } if (t > 30000) return res(null); setTimeout(tick, 20); }; tick(); }));
const out = {};
for (const d of DIRS) for (const exam of ['JEE', 'NEET']) for (let run = 0; run < 2; run++) {
  DIR = d;
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 } });
  await ctx.addInitScript(init);
  const net = async (p) => { const c = await ctx.newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); await c.send('Emulation.setCPUThrottlingRate', { rate: 6 }); };
  const p0 = await ctx.newPage(); await p0.goto('http://localhost:8215/manifest.json');
  await p0.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('sq-' + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }, exam);
  const p = await ctx.newPage(); await p0.close(); await net(p);
  await p.goto('http://localhost:8215/home', { waitUntil: 'commit' }); const cold = await ready(p); await p.waitForTimeout(5000); await p.close();
  const p2 = await ctx.newPage(); await net(p2); await p2.goto('http://localhost:8215/home', { waitUntil: 'commit' }); const warm = await ready(p2);
  const k = `${path.basename(d)} ${exam}`; (out[k] ??= []).push([cold, warm]); await ctx.close();
}
for (const k in out) console.log('STARTQ', k, JSON.stringify(out[k]));
await b.close(); srv.close();
