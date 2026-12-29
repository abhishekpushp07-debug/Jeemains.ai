// Phase 133b helper: where the repeat visit's time goes on the India-mid profile (6x CPU, 190 ms, 9 Mbps).
// Usage: node where133b.mjs <export dir>   -> HTML / JS / FCP / long tasks / Home ready, repeat visit (after a first visit + SW install)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR] = process.argv.slice(2); const PORT = Number(process.env.PORT || 8216);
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
await ctx.addInitScript(() => { window.__lt = []; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch {} });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133b-w-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p0.close();
for (const visit of ['first', 'repeat', 'repeat2']) {
  const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
  await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 190, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); await c.send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.CPU || 6) });
  const prof = visit === 'repeat2' && process.env.PROFILE; if (prof) { await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 500 }); await c.send('Profiler.start'); }
  await p.goto(`${B}/home`, { waitUntil: 'commit' });
  await p.waitForFunction(() => { const s = document.querySelector('[data-testid="boot-splash"]') || document.getElementById('boot-splash'); const e = document.querySelector('[data-testid="home-tile-physics"]'); const r = e && e.getBoundingClientRect(); return !s && r && r.width > 0 && r.top < innerHeight; }, null, { timeout: 60000, polling: 20 });
  const out = await p.evaluate(() => {
    const n = performance.getEntriesByType('navigation')[0]; const res = performance.getEntriesByType('resource');
    const js = res.filter((e) => /_expo\/static\/js/.test(e.name)).map((e) => [e.name.split('/').pop().slice(0, 30), Math.round(e.startTime), Math.round(e.responseEnd), e.transferSize]);
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    return { ready: Math.round(performance.now()), html: [Math.round(n.responseStart), Math.round(n.responseEnd), n.transferSize], dcl: Math.round(n.domContentLoadedEventEnd), fcp: fcp ? Math.round(fcp.startTime) : null, js, lt: window.__lt.slice(0, 12), ltSum: window.__lt.reduce((s, [, d]) => s + d, 0), sw: !!navigator.serviceWorker?.controller };
  });
  console.log(visit, JSON.stringify(out));
  if (prof) { const { profile } = await c.send('Profiler.stop'); fs.writeFileSync(process.env.PROFILE, JSON.stringify(profile)); }
  await p.waitForTimeout(7000); await p.close();
}
await browser.close(); srv.close();
