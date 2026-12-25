// Phase 105 (Q-10507): the Phase 102 Colleges fling meter (p102_fling.mjs: 3 probe points, a blank = > 100 ms with no
// row under a point; 4 thumb flings down, 4 up, 4× CPU) on the same-origin localhost server of p105_audit.mjs.
//   node p105_fling.mjs <export dir> <label> [runs=3]
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const RUNS = Number(process.argv[4] || 3);
const PORT = 8215;
const cache = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { // same-origin proxy to the backend
    const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: { ...req.headers, host: 'localhost:8001' } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    p.on('error', () => { res.writeHead(502); res.end(); });
    req.pipe(p); return;
  }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json|css)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  const ext = path.extname(f);
  const hashed = /[0-9a-f]{16,}/.test(path.basename(f));
  res.writeHead(200, { 'content-type': { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.ttf': 'font/ttf' }[ext] || 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}), 'cache-control': hashed ? 'public, max-age=31536000, immutable' : 'no-cache' });
  res.end(cache.get(f));
}).listen(PORT);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const out = [];
for (let r = 0; r < RUNS; r++) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
  await page.goto(`http://localhost:8215/manifest.json`);
  await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-fling' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  await page.goto(`http://localhost:8215/colleges`, { waitUntil: 'commit' });
  await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 90000 }); await page.waitForTimeout(3000);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  // the list starts below the header: probe in the lower 2/3 of the screen, once the first row is scrolled to
  await page.mouse.move(195, 600); await page.mouse.wheel(0, 900); await page.waitForTimeout(800);
  await page.evaluate(() => {
    window.__blank = []; window.__run = [0, 0, 0]; window.__what = ['', '', '']; window.__on = true; let last = performance.now();
    const pts = [[100, 420], [195, 600], [290, 780]];
    const tick = (t) => {
      const dt = t - last; last = t; (window.__dts = window.__dts || []).push(dt);
      pts.forEach(([x, y], i) => {
        // a point over the designed 8 px gap between two rendered rows is not a blank cell (part 2 fix: the 117-233 ms
        // "flashes" were probe points resting on a gap as a fling settled); a blank is no row within 10 px either side
        const el = document.elementFromPoint(x, y);
        const at = (yy) => { const e = document.elementFromPoint(x, yy); return e && e.closest('[data-testid^="colleges-row-"]'); };
        const row = at(y) || (at(y - 10) && at(y + 10));
        if (row) { if (window.__run[i] > 100) window.__blank.push([Math.round(window.__run[i]), window.__what[i]]); window.__run[i] = 0; } else { if (!window.__run[i]) window.__what[i] = (el && (el.closest('[data-testid]')?.dataset.testid || el.tagName)) + '@' + i; window.__run[i] += dt; }
      });
      if (window.__on) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  // a thumb fling: ~7000 px/s at release, decaying by 12 % every 50 ms (about 2500 px per fling); 4 flings down, 4 up
  const fling = async (dir) => { let v = 350; while (v > 20) { await page.mouse.wheel(0, dir * v); await page.waitForTimeout(50); v *= 0.88; } };
  for (let k = 0; k < (process.env.REST ? 0 : 4); k++) { await fling(1); await page.waitForTimeout(150); }
  await page.waitForTimeout(1200);
  for (let k = 0; k < (process.env.REST ? 0 : 4); k++) { await fling(-1); await page.waitForTimeout(150); }
  await page.waitForTimeout(1200);
  const res = await page.evaluate(() => { window.__on = false; const d = window.__dts.slice(3); const tot = d.reduce((a, b) => a + b, 0); return { blanks: window.__blank, open: window.__run.map(Math.round), fps: Math.round(d.length / tot * 10000) / 10, long50: d.filter((x) => x > 50).length }; });
  // a point still off a row once the list is at rest is not a flash (it rests over a gap or the footer)
  const flashes = res.blanks.length;
  out.push({ fps: res.fps, long50: res.long50, flashes, longest: Math.max(0, ...res.blanks.map((b) => b[0])), blanks: res.blanks }); console.log(JSON.stringify(out.at(-1)));
  await ctx.close();
}
console.log('FLING', JSON.stringify(out)); fs.writeFileSync(`/tmp/p105/fling_${process.argv[3] || 'x'}.json`, JSON.stringify(out, null, 1));
await browser.close(); srv.close();
