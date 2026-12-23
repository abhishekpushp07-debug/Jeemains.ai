// Phase 102 part 2 (Q-10207): blank flashes > 100 ms while flinging the Colleges list at 4x CPU.
// node p102_fling.mjs <export dir> [runs=3]. Opens /colleges, flings down and back up with big wheel steps, and every
// frame checks 3 points of the list area for a college row under them; a stretch of frames with no row at a point
// (and no other card/header) longer than 100 ms is a blank flash.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const RUNS = Number(process.argv[3] ?? 3); const PORT = 8217; const cache = new Map();
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(cache.get(f));
}).listen(PORT);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const out = [];
for (let r = 0; r < RUNS; r++) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
  await page.goto(`http://localhost:${PORT}/manifest.json`);
  await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-fling' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  await page.goto(`http://localhost:${PORT}/colleges`, { waitUntil: 'commit' });
  await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 90000 }); await page.waitForTimeout(3000);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  // the list starts below the header: probe in the lower 2/3 of the screen, once the first row is scrolled to
  await page.mouse.move(195, 600); await page.mouse.wheel(0, 900); await page.waitForTimeout(800);
  await page.evaluate(() => {
    window.__blank = []; window.__run = [0, 0, 0]; window.__on = true; let last = performance.now();
    const pts = [[100, 420], [195, 600], [290, 780]];
    const tick = (t) => {
      const dt = t - last; last = t;
      pts.forEach(([x, y], i) => {
        const el = document.elementFromPoint(x, y);
        const row = el && el.closest('[data-testid^="colleges-row-"]');
        if (row) { if (window.__run[i] > 100) window.__blank.push(Math.round(window.__run[i])); window.__run[i] = 0; } else window.__run[i] += dt;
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
  const res = await page.evaluate(() => { window.__on = false; return { blanks: window.__blank, open: window.__run.map(Math.round) }; });
  // a point still off a row once the list is at rest is not a flash (it rests over a gap or the footer)
  const flashes = res.blanks.length;
  out.push({ flashes, longest: Math.max(0, ...res.blanks), blanks: res.blanks }); console.log(JSON.stringify(out.at(-1)));
  await ctx.close();
}
console.log('FLING', JSON.stringify(out)); fs.writeFileSync('/app/memory/product/phase102/fling.json', JSON.stringify(out, null, 1));
await browser.close(); srv.close();
