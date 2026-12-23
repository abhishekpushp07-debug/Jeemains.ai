// Phase 102 perf harness: node /app/memory/product/phase102/p102_perf.mjs <web export dir> <label> [runs=3]
// A production web export served locally (gzip, as production does). The app calls the preview backend over the real
// network. Each run starts with a FRESH browser profile (empty cache). Chrome is throttled with 6× CPU and "Fast 4G"
// (9 Mbit/s down, 1.5 up, 150 ms RTT). Measured, in ms from navigation start:
//   home_tti:   the Home grid is visible and the first tile accepts a press.
//   home_art:   all six tile arts have loaded.
//   physics:    tap the Physics tile, until the chapter list is usable (subject-totals).
//   botany:     NEET, tap the Botany tile, until its chapter list is usable.
//   colleges:   tap the College tile, until the first list row is visible.
//   college:    tap the first row, until the detail facts are visible.
//   rank:       open the Rank tab, until rank-title.
//   bytes:      transferred bytes by kind, and request count, for the Home cold load.
// The results go to /tmp/p102/<label>.json, with medians printed.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, LABEL, RUNS = '3'] = process.argv.slice(2);
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.ico': 'image/x-icon' };
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const ext = path.extname(f), body = fs.readFileSync(f);
  const gz = /\.(js|html|json|css)$/.test(ext);
  res.writeHead(200, { 'content-type': T[ext] || 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}), 'cache-control': 'max-age=14400' });
  res.end(gz ? zlib.gzipSync(body) : body);
}).listen(8210);
const base = 'http://localhost:8210';
fs.mkdirSync('/tmp/p102', { recursive: true });

async function session(exam) {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  const bytes = { js: 0, img: 0, api: 0, other: 0, n: 0 };
  cdp.on('Network.loadingFinished', (e) => { bytes._t = (bytes._t || 0) + e.encodedDataLength; });
  const kinds = {};
  cdp.on('Network.responseReceived', (e) => { kinds[e.requestId] = e.type === 'Script' ? 'js' : e.type === 'Image' ? 'img' : /\/api\//.test(e.response.url) ? 'api' : 'other'; });
  const urls = []; cdp.on('Network.requestWillBeSent', (e) => urls.push(e.request.url)); bytes.urls = urls;
  cdp.on('Network.loadingFinished', (e) => { const k = kinds[e.requestId] || 'other'; bytes[k] += e.encodedDataLength; bytes.n++; });
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  await page.goto(base + '/manifest.json');
  await page.evaluate((exam) => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-' + Date.now() + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify('light')); }, exam);
  return { browser, page, bytes };
}
let T0 = Date.now();
const since = async () => Date.now() - T0; // node clock: survives navigations
async function timed(page, act, done, timeout = 90000) {
  const t0 = await since(page);
  await act();
  try { await done(); } catch { return -1; }
  return (await since(page)) - t0;
}
const out = [];
for (let r = 0; r < Number(RUNS); r++) {
  const res = {};
  { // JEE: Home, Physics, Colleges, a college, Rank
    const { browser, page, bytes } = await session('JEE');
    T0 = Date.now(); await page.goto(base + '/home', { waitUntil: 'commit' });
    try {
      await page.getByTestId('home-tile-physics').waitFor({ timeout: 90000 });
      res.home_tti = await since(page);
      await page.waitForFunction(() => ['physics', 'chemistry', 'mathematics', 'english', 'lr', 'colleges'].every((t) => { const i = document.querySelector(`[data-testid="home-tile-${t}-art"] img`); return i && i.complete && i.naturalWidth > 0; }), null, { timeout: 90000 });
      res.home_art = await since(page);
      await page.waitForTimeout(1500);
      res.bytes = { ...bytes, urls: undefined }; res.urls = [...bytes.urls];
      res.physics = await timed(page, () => page.getByTestId('home-tile-physics').click(), () => page.getByTestId('subject-totals').waitFor({ timeout: 90000 }));
      await page.goBack(); await page.getByTestId('home-tile-colleges').waitFor();
      res.colleges = await timed(page, () => page.getByTestId('home-tile-colleges').click(), () => page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 90000 }));
      res.college = await timed(page, () => page.locator('[data-testid^="colleges-row-"]').first().click(), () => page.getByTestId('college-hero-text').waitFor({ timeout: 90000 }));
      res.rank = await timed(page, () => page.goto(base + '/rank', { waitUntil: 'commit' }), () => page.getByTestId('rank-title').waitFor({ timeout: 90000 }));
    } catch (e) { res.error = String(e).split('\n')[0].slice(0, 160); }
    await browser.close();
  }
  { // NEET: Botany, fresh profile
    const { browser, page } = await session('NEET');
    T0 = Date.now(); await page.goto(base + '/home', { waitUntil: 'commit' });
    try {
      await page.getByTestId('home-tile-botany').waitFor({ timeout: 90000 });
      res.neet_home_tti = await since(page);
      res.botany = await timed(page, () => page.getByTestId('home-tile-botany').click(), () => page.getByTestId('subject-totals').waitFor({ timeout: 90000 }));
    } catch (e) { res.error2 = String(e).split('\n')[0].slice(0, 160); }
    await browser.close();
  }
  out.push(res); console.log(JSON.stringify(res));
}
const med = (k) => { const v = out.map((o) => o[k]).filter((x) => typeof x === 'number' && x >= 0).sort((a, b) => a - b); return v.length ? v[Math.floor(v.length / 2)] : null; };
const summary = Object.fromEntries(['home_tti', 'home_art', 'physics', 'colleges', 'college', 'rank', 'neet_home_tti', 'botany'].map((k) => [k, med(k)]));
summary.bytes = out[0].bytes;
fs.writeFileSync(`/tmp/p102/${LABEL}.json`, JSON.stringify({ summary, runs: out }, null, 1));
console.log('MEDIAN', JSON.stringify(summary));
srv.close();
