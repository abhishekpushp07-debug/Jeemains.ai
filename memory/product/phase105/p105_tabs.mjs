// Phase 105 copy of phase104/p104_perf.mjs on the same-origin localhost server (port 8215, /api proxied).
// Phase 104 perf harness (web export served locally, gzip; the app calls the preview backend; fresh profile per run).
//   node /app/memory/product/phase104/p104_perf.mjs <export dir> <label> [runs=3]
// fps:   Q-10404. JEE Home at 4× CPU: settle 6 s, then 10 s idle (the ∞ turning) + ~3 s wheel scroll down/up, counting
//        requestAnimationFrame frames: fps and frames > 50 ms (idle and scroll separately).
// taps:  Q-10406. 6× CPU / Fast 4G: press the Formula, Dream and Match bubbles; Event Timing pointerdown → next paint
//        (the pressed frame); navigation is cancelled by going back before the next tap.
// tabs:  Q-10405. 6× CPU: /match, tap Chemistry, Maths, Physics (3 rounds): ms from the press to the frame where that
//        tab's chapter list is painted (two rAFs after it is displayed).
// Results: /tmp/p104/<label>.json and medians printed.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, LABEL, RUNS = '3', ONLY = ''] = process.argv.slice(2);
const cache = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: { ...req.headers, host: 'localhost:8001' } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json|css)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  const ext = path.extname(f);
  res.writeHead(200, { 'content-type': { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png' }[ext] || 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(cache.get(f));
}).listen(8215);
const BASE = 'http://localhost:8215';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const med = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : null; };

async function open(exam, cpu, net) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/manifest.json`);
  await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p104perf-' + Date.now() + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify('light')); }, exam);
  const cdp = await ctx.newCDPSession(page);
  if (net) { await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); }
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
  await page.addInitScript(() => {
    window.__ev = []; window.__tap = [];
    // the phase102 tap metric: pointerdown -> the first frame after it has painted (rAF, then a task after the paint)
    document.addEventListener('pointerdown', () => { const t = performance.now(); requestAnimationFrame(() => setTimeout(() => window.__tap.push(Math.round(performance.now() - t)), 0)); }, true);
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__ev.push({ name: e.name, start: e.startTime, dur: e.duration, target: e.target && e.target.closest && e.target.closest('[data-testid]') ? e.target.closest('[data-testid]').dataset.testid : null }); }).observe({ type: 'event', durationThreshold: 16, buffered: true });
  });
  return { ctx, page };
}
const frames = (page) => page.evaluate(() => { window.__f = []; const tick = (t) => { window.__f.push(t); window.__raf = requestAnimationFrame(tick); }; window.__raf = requestAnimationFrame(tick); });
const stop = async (page) => { const f = await page.evaluate(() => { cancelAnimationFrame(window.__raf); return window.__f; }); const d = f.slice(1).map((t, i) => t - f[i]); const span = f[f.length - 1] - f[0]; return { fps: +(1000 * d.length / span).toFixed(1), long50: d.filter((x) => x > 50).length, worst: Math.round(Math.max(...d)) }; };

async function fps() {
  const { ctx, page } = await open('JEE', 4, false);
  await page.goto(`${BASE}/home`, { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  await page.waitForTimeout(6000);
  const spinning = await page.getByTestId('match-bubble-spinning').count();
  await frames(page); await page.waitForTimeout(10000); const idle = await stop(page);
  await page.mouse.move(206, 520); await frames(page);
  for (let i = 0; i < 24; i++) { await page.mouse.wheel(0, 120); await page.waitForTimeout(60); }
  for (let i = 0; i < 24; i++) { await page.mouse.wheel(0, -120); await page.waitForTimeout(60); }
  const scroll = await stop(page);
  await ctx.close();
  return { spinning, idle, scroll };
}

async function taps() {
  const { ctx, page } = await open('JEE', 6, true);
  await page.goto(`${BASE}/home`, { waitUntil: 'commit' });
  await page.getByTestId('story-ring-dream').waitFor({ timeout: 120000 });
  await page.waitForTimeout(8000);
  const out = {};
  for (const id of ['story-ring-formula', 'story-ring-dream', 'match-bubble', 'match-portal-physics']) {
    if (!(await page.getByTestId(id).count())) continue;
    await page.evaluate(() => { window.__ev = []; window.__tap = []; });
    await page.getByTestId(id).click({ noWaitAfter: true });
    await page.waitForTimeout(2500);
    out[id] = await page.evaluate(() => window.__tap[0] ?? null);
    await page.goBack().catch(() => null); await page.getByTestId('story-ring-dream').waitFor({ timeout: 60000 }); await page.waitForTimeout(3000);
  }
  await ctx.close();
  return out;
}

async function tabs() {
  const { ctx, page } = await open('JEE', 6, false);
  await page.goto(`${BASE}/match`, { waitUntil: 'commit' });
  await page.getByTestId('match-subjects').waitFor({ timeout: 120000 });
  await page.locator('[data-testid^="match-chapter-"]').first().waitFor({ timeout: 60000 });
  await page.waitForTimeout(3000);
  const hasTabs = await page.locator('[data-testid="match-subject-physics"][aria-selected]').count();
  const out = { chemistry: [], maths: [], physics: [] };
  for (let r = 0; r < 3; r++) for (const id of ['chemistry', 'maths', 'physics']) {
    await page.evaluate((id) => {
      window.__tab = null;
      const tab = document.querySelector(`[data-testid="match-subject-${id}"]`);
      const t0 = { v: 0 };
      tab.addEventListener('pointerdown', () => { t0.v = performance.now(); }, { once: true, capture: true });
      const wait = () => { const s = document.querySelector(`[data-testid="match-section-${id}"]`); const row = s && s.querySelector('[data-testid^="match-chapter-"]');
        if (t0.v && row && row.offsetParent) requestAnimationFrame(() => requestAnimationFrame((t) => { window.__tab = t - t0.v; })); else requestAnimationFrame(wait); };
      requestAnimationFrame(wait);
    }, id);
    await page.getByTestId(`match-subject-${id}`).click();
    await page.waitForFunction(() => window.__tab != null, null, { timeout: 30000 });
    out[id].push(Math.round(await page.evaluate(() => window.__tab)));
    await page.waitForTimeout(800);
  }
  await ctx.close();
  return { hasTabs, ...out };
}

const res = [];
for (let i = 0; i < Number(RUNS); i++) {
  const r = {};
  if (!ONLY || ONLY.includes('fps')) r.fps = await fps();
  if (!ONLY || ONLY.includes('taps')) r.taps = await taps();
  if (!ONLY || ONLY.includes('tabs')) r.tabs = await tabs().catch((e) => ({ error: String(e).slice(0, 200) }));
  console.log(JSON.stringify(r));
  res.push(r);
}
fs.mkdirSync('/tmp/p104', { recursive: true });
fs.writeFileSync(`/tmp/p105/${LABEL}.json`, JSON.stringify(res, null, 1));
const summary = {
  idle_fps: med(res.map((r) => r.fps?.idle.fps)), idle_long50: med(res.map((r) => r.fps?.idle.long50)), idle_worst: med(res.map((r) => r.fps?.idle.worst)),
  scroll_fps: med(res.map((r) => r.fps?.scroll.fps)), scroll_long50: med(res.map((r) => r.fps?.scroll.long50)), scroll_worst: med(res.map((r) => r.fps?.scroll.worst)),
  taps: Object.fromEntries(['story-ring-formula', 'story-ring-dream', 'match-bubble', 'match-portal-physics'].map((k) => [k, med(res.map((r) => r.taps?.[k]))])),
  tabs: Object.fromEntries(['chemistry', 'maths', 'physics'].map((k) => [k, { med: med(res.flatMap((r) => r.tabs?.[k] ?? [])), max: Math.max(...res.flatMap((r) => r.tabs?.[k] ?? [0])) }])),
};
console.log('MEDIAN', JSON.stringify(summary));
await browser.close(); srv.close();
