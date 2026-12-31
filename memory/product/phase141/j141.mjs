// Phase 141 (Q-14103, JRN-14105): Home repeat open and Wit Cards open, before vs after, the Phase 135 lab profile.
// Usage: node j141.mjs <export dir> <label> [runs=5]
// Same method as phase135/j135.mjs: an exported production web build served like production (gzip, immutable /_expo +
// /assets, no-cache HTML / sw.js) on :8235 with /api proxied to the backend on :8001 (localhost only); India-mid profile:
// 4x CPU slowdown, 190 ms latency, 9 / 1.5 Mbps, 412x915. Signed out (guest): the perf135 heavy users are gone (closed).
//   J2 = repeat open: the same context after the service worker installed, /home -> the Physics tile painted on top.
//   JW = Wit Cards open: warm context, /stories/jee-physics-11?chapter=<CH> (the viewer at a chapter) -> the card painted.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [DIR, LABEL = 'run', RUNS = '5'] = process.argv.slice(2);
const PORT = 8235, API_PORT = 8001, CPU = 4, LAT = 190;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const gz = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const h = { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' };
  if (/\.(js|html|json|css|svg)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) { if (!gz.has(f)) gz.set(f, zlib.gzipSync(fs.readFileSync(f), { level: 6 })); h['content-encoding'] = 'gzip'; res.writeHead(200, h); res.end(gz.get(f)); }
  else { res.writeHead(200, h); res.end(fs.readFileSync(f)); }
}).listen(PORT);
const B = `http://localhost:${PORT}`, CH = 'jee-phy-11-laws-of-motion';
const onTop = (sel) => { for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0)) continue; const h = document.elementFromPoint(Math.min(Math.max(r.left + r.width / 2, 1), innerWidth - 1), Math.min(Math.max(r.top + Math.min(r.height / 2, 20), 1), innerHeight - 1)); if (h && (e === h || e.contains(h))) return true; } return false; };
const paintNow = (p) => p.evaluate(() => new Promise((r) => requestAnimationFrame(() => r(performance.now()))));
async function page(ctx) {
  const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
  await c.send('Emulation.setCPUThrottlingRate', { rate: CPU }); await c.send('Network.enable');
  await c.send('Network.emulateNetworkConditions', { offline: false, latency: LAT, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  return p;
}
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const out = { J2: [], JW: [] };
for (let i = 0; i < Number(RUNS); i++) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'no-preference' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p141t-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); localStorage.setItem('witcards.look', JSON.stringify('light')); });
  await p0.close();
  // first (cold) open: installs the service worker, not measured
  let p = await page(ctx); await p.goto(B + '/home', { waitUntil: 'commit' }); await p.waitForFunction(onTop, '[data-testid="home-tile-physics"]', { timeout: 90000, polling: 16 }); await p.waitForTimeout(9000); await p.close();
  // J2: repeat open
  p = await page(ctx); await p.goto(B + '/home', { waitUntil: 'commit' }); await p.waitForFunction(onTop, '[data-testid="home-tile-physics"]', { timeout: 60000, polling: 16 }); out.J2.push(Math.round(await paintNow(p))); await p.waitForTimeout(3000); await p.close();
  // JW: Wit Cards open (warm)
  p = await page(ctx); await p.goto(B + `/stories/jee-physics-11?chapter=${CH}`, { waitUntil: 'commit' }); await p.waitForFunction(onTop, '[data-testid="story-slide-title"]', { timeout: 60000, polling: 16 }); out.JW.push(Math.round(await paintNow(p))); await p.close();
  await ctx.close(); console.log(LABEL, 'run', i + 1, out.J2.at(-1), out.JW.at(-1));
}
const med = (a) => { const s = [...a].sort((x, y) => x - y); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const res = { label: LABEL, dir: DIR, cpu: CPU, lat: LAT, J2: out.J2, JW: out.JW, median: { J2: med(out.J2), JW: med(out.JW) }, load: fs.readFileSync('/proc/loadavg', 'utf8').trim() };
fs.mkdirSync('/app/memory/product/phase141/runs', { recursive: true }); fs.writeFileSync(`/app/memory/product/phase141/runs/${LABEL}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res.median)); await browser.close(); srv.close();
