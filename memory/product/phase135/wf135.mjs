// Phase 135 (REQ-13510/13512): cold open waterfall -- what loads before Home is usable, and where the main thread goes.
// Usage: node wf135.mjs <export dir> [runs=3]   (India-mid: CPU 4x, 190 ms, 9 / 1.5 Mbps; perf135 student A signed in)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [DIR, RUNS = '3'] = process.argv.slice(2); const PORT = 8235, API_PORT = Number(process.env.API_PORT || 8001);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/') && process.env.HOLD && req.url.startsWith(process.env.HOLD) && !req.__held) { req.__held = 1; setTimeout(() => srv.emit('request', req, res), Number(process.env.HOLD_MS || 1000)); return; } // critical-path probe
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const h = { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' };
  let body = fs.readFileSync(f);
  if (f.endsWith('index.html') && process.env.PRELOAD) body = Buffer.from(String(body).replace('</head>', process.env.PRELOAD.split(',').map((u) => `<link rel="preload" as="script" href="${u}">`).join('') + '</head>'));
  if (/\.(js|html|json|css|svg)$/.test(f)) { h['content-encoding'] = 'gzip'; res.writeHead(200, h); res.end(zlib.gzipSync(body, { level: 6 })); } else { res.writeHead(200, h); res.end(body); }
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const tok = (await (await fetch(`http://127.0.0.1:${API_PORT}/api/account/signin`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ phone: '6000000391', pin: '3519' }) })).json()).token;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const all = [];
for (let i = 0; i < Number(RUNS); i++) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
  await ctx.addInitScript(() => { window.__lt = []; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch {} });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate((t) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135wf-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('wc_session_token', JSON.stringify(t)); }, tok); await p0.close();
  const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
  await c.send('Emulation.setCPUThrottlingRate', { rate: 4 }); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 190, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  const enc = new Map(), url = new Map(); c.on('Network.requestWillBeSent', (e) => url.set(e.requestId, e.request.url)); c.on('Network.loadingFinished', (e) => enc.set(url.get(e.requestId), e.encodedDataLength));
  await p.goto(B + '/home', { waitUntil: 'commit' });
  await p.waitForFunction(() => { const e = document.querySelector('[data-testid="home-tile-physics"]'); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight; }, null, { timeout: 90000, polling: 16 });
  const ready = await p.evaluate(() => performance.now());
  await p.waitForTimeout(4000);
  const r = await p.evaluate((ready) => ({ ready: Math.round(ready), fcp: Math.round((performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || 0),
    nav: (({ responseEnd, domInteractive, domContentLoadedEventEnd }) => ({ responseEnd: Math.round(responseEnd), domInteractive: Math.round(domInteractive), dcl: Math.round(domContentLoadedEventEnd) }))(performance.getEntriesByType('navigation')[0]),
    res: performance.getEntriesByType('resource').map((e) => ({ n: e.name.replace(location.origin, '').slice(0, 90), t: e.initiatorType, s: Math.round(e.startTime), e: Math.round(e.responseEnd), before: e.responseEnd <= ready })),
    lt: window.__lt.filter(([s]) => s <= ready) }), ready);
  r.res.forEach((x) => { x.enc = enc.get(B + x.n) ?? enc.get(x.n); });
  all.push(r); console.error('run', i, r.ready, 'fcp', r.fcp, 'longtasks before ready', r.lt.reduce((a, [, d]) => a + d, 0), 'ms in', r.lt.length);
  await ctx.close();
}
fs.writeFileSync('/app/memory/product/phase135/runs/waterfall' + (process.env.HOLD ? '_hold' + process.env.HOLD.replace(/\W+/g, '_') : '') + '.json', JSON.stringify(all, null, 1));
await browser.close(); process.exit(0);
