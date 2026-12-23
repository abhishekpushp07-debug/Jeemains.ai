// Phase 102 part 2 (P5, Q-10209): memory soak. node p102_soak.mjs <export dir> [minutes=30]
// Loops Home -> Physics -> back -> Colleges -> a college -> back -> back -> a Stories ring -> back -> Rank -> Quiz -> Home,
// with a forced GC + JS heap reading after every loop. Prints the heap trend (first loops vs last loops) and DOM nodes.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const MIN = Number(process.argv[3] ?? 30); const PORT = 8215; const cache = new Map();
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(cache.get(f));
}).listen(PORT);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--js-flags=--expose-gc'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
const errors = []; page.on('pageerror', (e) => errors.push(String(e).slice(0, 160)));
await page.goto(`http://localhost:${PORT}/manifest.json`);
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-soak' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
await page.goto(`http://localhost:${PORT}/home`, { waitUntil: 'commit' });
await page.getByTestId('home-tile-colleges').waitFor({ timeout: 90000 }); await page.waitForTimeout(4000);
const heap = async () => { await cdp.send('HeapProfiler.collectGarbage'); await page.waitForTimeout(300); const h = await cdp.send('Runtime.getHeapUsage'); const dom = await page.evaluate(() => document.querySelectorAll('*').length); return [Math.round(h.usedSize / 1e5) / 10, dom]; };
let step = ''; const tap = async (id) => { step = id; await page.getByTestId(id).first().click({ timeout: 30000 }); };
const back = async () => { await page.goBack(); };
const samples = [await heap()]; const t0 = Date.now(); let loops = 0, fails = 0;
while (Date.now() - t0 < MIN * 60000) {
  try {
    await tap('home-tile-physics'); await page.waitForTimeout(1500); await back(); await page.getByTestId('home-tile-colleges').waitFor();
    await tap('home-tile-colleges'); await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 30000 });
    await page.locator('[data-testid^="colleges-row-"]').first().click(); await page.getByTestId('college-hero-text').waitFor({ timeout: 30000 });
    await back(); await page.waitForTimeout(500); await back(); await page.getByTestId('home-tile-colleges').waitFor();
    const ring = page.locator('[data-testid^="story-ring-jee-"][data-testid$="-bubble"]').first();
    if (await ring.count()) { await ring.click(); await page.waitForTimeout(1500); await back(); await page.getByTestId('home-tile-colleges').waitFor(); }
    await tap('tab-rank'); await page.waitForTimeout(1500); await tap('tab-quiz'); await page.getByTestId('arena-bar').waitFor({ timeout: 30000 }); await page.waitForTimeout(1000); const pop = page.getByTestId('rf-daily-popup-exit'); if (await pop.count()) { await pop.first().click({ timeout: 10000 }).catch(() => undefined); await page.waitForTimeout(600); } await tap('arena-tab-home'); await page.getByTestId('arena-bar').waitFor({ state: 'detached', timeout: 30000 }).catch(() => undefined);
    await page.getByTestId('home-tile-colleges').waitFor({ timeout: 30000 });
    loops++; samples.push(await heap());
  } catch (e) {
    fails++; console.log('loop error at', step, String(e).split('\n')[0].slice(0, 160)); await page.screenshot({ path: '/tmp/p102/soak_fail.png' }).catch(() => undefined);
    await page.goto(`http://localhost:${PORT}/home`, { waitUntil: 'commit' }); await page.getByTestId('home-tile-colleges').waitFor({ timeout: 90000 }).catch(() => undefined);
  }
  if (loops % 10 === 0) console.log(`loop ${loops} heap ${samples.at(-1)[0]} MB dom ${samples.at(-1)[1]} (${Math.round((Date.now() - t0) / 60000)} min)`);
}
const k = Math.min(5, Math.floor(samples.length / 3)); const avg = (a) => Math.round(a.reduce((x, y) => x + y[0], 0) / a.length * 10) / 10;
const first = avg(samples.slice(1, 1 + k)), last = avg(samples.slice(-k));
const out = { minutes: MIN, loops, fails, heap_start_mb: samples[0][0], heap_first_loops_mb: first, heap_last_loops_mb: last, growth_pct: Math.round((last - first) / first * 1000) / 10,
  dom_first: samples[1]?.[1], dom_last: samples.at(-1)[1], page_errors: errors.slice(0, 5), trend: samples.filter((_, i) => i % Math.max(1, Math.floor(samples.length / 12)) === 0).map((s) => s[0]) };
console.log('SOAK', JSON.stringify(out)); fs.writeFileSync('/app/memory/product/phase102/soak.json', JSON.stringify(out, null, 1));
await browser.close(); srv.close();
